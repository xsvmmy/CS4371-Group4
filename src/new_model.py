import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import (Input, Conv1D, BatchNormalization, Activation,
                                     MaxPooling1D, Flatten, Dense)

#Course Connection: Software security and availability
#Reducing the size of the model by reducing the amount of parameters
#addresses availability concerns with the limited power that medical devices have.
#A smaller parameter set to work with has the model be set to more specified
#categories of attacks that static firewalls would struggle to detect.
def create_cnn_model(input_shape, num_classes, base_filters=16, dense_units=32):
    """Compact 1D-CNN for IoMT intrusion detection (a smaller variant of the paper's model).

    Drop-in replacement for model.create_cnn_model: same arguments, same input
    shape (N, 45, 1), same softmax output, same compile settings.
    """
    """
    PROPOSED METHOD: shrinking the CNN while keeping accuracy as high as possible
    ===========================================================================

    1. Find where the parameters are (baseline = paper's model, model.py)
       For 45 input features and C = 19 classes the baseline has 82,643 params:
           Conv1D(32)          128      (0.2%)
           Conv1D(64)        6,208      (7.5%)
           Dense(128)       73,856     (89.4%)  <- Flatten(9x64=576) -> 128
           Dense(C)          2,451      (3.0%)
       Almost all of the model is the single Flatten->Dense(128) layer. Its size
       is (time_steps_after_pooling * last_conv_filters) * dense_units, so
       shrinking the last conv layer AND the dense layer gives a multiplicative
       reduction. Trimming the conv layers on their own barely helps.

    2. Structural changes (implemented below)
       a) Halve the conv widths: 32/64 -> 16/32 filters. The input is only 45
          tabular features, so 64 feature maps is a lot of capacity. Halving
          the last conv layer also halves the Flatten vector (576 -> 288).
       b) Shrink the hidden dense layer: 128 -> 32 units. Together with (a)
          this cuts the dominant layer from 73,856 to 9,248 params (~8x).
       c) Keep Flatten instead of GlobalAveragePooling. Each position in the
          45-length "signal" is a specific flow feature (e.g. a rate or a flag
          count), not a time step, so averaging across positions would throw
          away which feature produced an activation. GAP would make the model
          even smaller (~2-3K params), but on tabular data it is likely to cost
          accuracy, especially on the 19-class task. Try it as an ablation.
       d) Add BatchNormalization after each conv (Conv -> BN -> ReLU, conv bias
          off). Narrow networks are harder to train in a fixed 10 epochs. BN
          makes the optimization better behaved and helps the smaller model
          reach the baseline's accuracy. The BN layers are folded into the
          conv weights when the model is converted to TFLite (that is why BN
          sits before the activation), so they cost nothing on the device.

       Resulting architecture (C = 19):
           Input 45x1
           Conv1D(16, k=3, no bias) -> BN -> ReLU    43x16      48 + 64 BN
           MaxPool1D(2)                              21x16
           Conv1D(32, k=3, no bias) -> BN -> ReLU    19x32   1,536 + 128 BN
           MaxPool1D(2)                               9x32
           Flatten                                     288
           Dense(32, ReLU)                              32   9,248
           Dense(C, softmax)                             C     627
           Total ~11,651 params (11,555 trainable), about 7x smaller than the
           baseline (~46 KB vs ~331 KB as float32 weights).
           C = 2  -> ~11,090 params;  C = 6 -> ~11,222 params.

       Medium variant (main.py --model medium): base_filters=24, dense_units=64,
       i.e. 24/48 filters and Dense(64). Same design, ~2.8x the small model and
       ~2.5x smaller than the paper's: 31,658 / 31,918 / 32,763 params for
       C = 2 / 6 / 19. It tests whether the small model's accuracy gap comes
       from too little capacity.

    3. Deployment compression (applied after training, no retraining needed)
       a) Post-training int8 quantization with the TFLite converter
          (tf.lite.Optimize.DEFAULT + a representative dataset of ~500 scaled
          training rows). That makes the weights 4x smaller again (~12 KB) and
          usually speeds up CPU inference. Accuracy loss on models like this is
          typically < 0.5 percentage points; measure it, don't assume it.
       b) Optional: magnitude pruning (tensorflow_model_optimization) of the
          Dense(32) layer to 50-70% sparsity, then fine-tune for 2-3 epochs.
          Pruning shrinks only the compressed file size unless the runtime
          supports sparse kernels.
       c) Optional: knowledge distillation. Train this small model to match the
          baseline CNN's softmax outputs (temperature ~3-5) as well as the true
          labels. This is the most reliable way to recover the last fraction
          of a percent if the small model trails the baseline.

    4. How to verify that accuracy holds (the experiment to run)
       - Use exactly the same protocol as the paper: same data_loader, same
         80/20 split (random_state=42), Adam, 10 epochs, batch 32. The only
         difference between runs should be the architecture.
       - Fix the architecture (defaults 16/32) BEFORE looking at test
         results, and report it as the pre-chosen design. Choosing the model
         by test scores turns the test set into a tuning set and makes the
         reported results optimistic. The validation split is no substitute:
         it is a random row split of the same captures, so it is nearly a
         copy of the training data and scores close to 100% for any model.
       - Optionally, report a width sweep (base_filters in {8, 16, 32},
         dense_units in {16, 32, 64, 128}) as an exploration: plot
         accuracy/macro-F1 against the parameter count for the 2-, 6- and
         19-class tasks to show the size/accuracy trade-off curve, without
         re-picking the model from it.
       - Report macro F1 and the per-class recall, not just accuracy. The
         dataset is dominated by DDoS/DoS rows, so a model can keep 99%
         accuracy while getting worse on rare classes (ARP spoofing, Recon,
         MQTT-Malformed). Those rare classes are where a smaller model fails
         first.
       - Run each configuration with 3+ random seeds and report mean +/- std,
         since sub-1% differences are within run-to-run noise.
    """
    f1, f2 = base_filters, base_filters * 2

    model = Sequential()
    model.add(Input(shape=input_shape))

    # Block 1
    model.add(Conv1D(filters=f1, kernel_size=3, use_bias=False))
    model.add(BatchNormalization())
    model.add(Activation('relu'))
    model.add(MaxPooling1D(pool_size=2))

    # Block 2
    model.add(Conv1D(filters=f2, kernel_size=3, use_bias=False))
    model.add(BatchNormalization())
    model.add(Activation('relu'))
    model.add(MaxPooling1D(pool_size=2))

    # Classifier head
    model.add(Flatten())
    model.add(Dense(dense_units, activation='relu'))
    model.add(Dense(num_classes, activation='softmax'))

    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model


def train_model(model, X_train, y_train_categorical, X_val, y_val_categorical, epochs=10, batch_size=32):
    """Train the CNN model (same protocol as the paper's model.py, for a fair comparison)."""
    model.fit(X_train, y_train_categorical, epochs=epochs, batch_size=batch_size,
              validation_data=(X_val, y_val_categorical))
    return model
