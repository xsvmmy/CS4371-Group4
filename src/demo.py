"""Quick demo: train the medium CNN for one epoch and score it on the test set.

Usage (from the src folder, with the virtual environment active):
    python demo.py                    # 2-class task (benign vs attack)
    python demo.py --class_config 6   # or 6 / 19 classes

Nothing is saved to results/. This only shows that the pipeline runs end to end.
"""
import argparse
import os

import tensorflow as tf
from sklearn.metrics import accuracy_score, f1_score

from data_loader import load_and_preprocess_data
import new_model

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the medium CNN for one epoch (demo).")
    parser.add_argument("--class_config", type=int, choices=[2, 6, 19], default=2,
                        help="Number of classes for classification (2, 6, or 19)")
    args = parser.parse_args()

    tf.keras.utils.set_random_seed(1)
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

    print("Loading data...")
    (X_train, X_val, X_test, y_train, y_val, y_test,
     label_encoder) = load_and_preprocess_data(data_dir, args.class_config)

    # Medium CNN: 24/48 conv filters, Dense(64) (same widths as main.py --model medium)
    model = new_model.create_cnn_model((X_train.shape[1], 1), y_train.shape[1],
                                       base_filters=24, dense_units=64)
    model.summary()

    print("Training for 1 epoch...")
    model = new_model.train_model(model, X_train, y_train, X_val, y_val, epochs=1, batch_size=32)

    print("Evaluating on the test set...")
    y_pred = model.predict(X_test, verbose=0).argmax(axis=1)
    y_true = y_test.argmax(axis=1)
    print(f"Test accuracy: {accuracy_score(y_true, y_pred):.4f}")
    print(f"Macro F1:      {f1_score(y_true, y_pred, average='macro'):.4f}")
