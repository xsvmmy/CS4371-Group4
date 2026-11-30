import os
import argparse
import functools
import time
from datetime import datetime

import numpy as np
from data_loader import load_and_preprocess_data
import original_model  # paper's CNN (copy of Securing-Healthcare.../src/model.py)
import new_model       # our smaller CNN
import rf_model        # Random Forest baseline
import benchmark
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
#Course connection: Availability
#In this file we have benchmark.time_per_attack_type that track response time
#for attacks, and the same is done with latency. Tracking these two figures
#aids in the determining availability as a summary is constructed based off
#of results to determine whether the smaller model is fast enough to deal
#with a surge of traffic and provide real time results.
#
# Columns every run_summary row has (blank when they don't apply to a model),
# so the CSV has the same shape whichever model runs first.
# Widths of the two CNNs built by new_model.py (base_filters, dense_units). The paper's CNN
# is 32/64 conv filters with Dense(128) and no BatchNorm (original_model.py).
#   small  : 16/32 filters, Dense(32)  -> 11,090-11,651 params  (~7x smaller than the paper's)
#   medium : 24/48 filters, Dense(64)  -> 31,658-32,763 params  (~2.5x smaller; roughly the
#            geometric midpoint between small and the paper's 80,450-82,643)
NEW_MODEL_WIDTHS = {"small": (16, 32), "medium": (24, 64)}

SIZE_COLUMNS = ["n_params", "n_trainable_params", "weights_kb_fp32",   # CNNs
                "n_trees", "n_tree_nodes", "max_tree_depth",           # Random Forest
                "saved_model_kb"]                                       # both

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train and evaluate a CNN or Random Forest for network intrusion detection.")
    parser.add_argument("--class_config", type=int, choices=[2, 6, 19], default=2,
                        help="Number of classes for classification (2, 6, or 19)")
    parser.add_argument("--model", choices=["original", "small", "medium", "rf", "rf_full"], default="small",
                        help="'original' = the paper's CNN (original_model.py), "
                             "'small' = our compact CNN (new_model.py, 16/32 filters, Dense(32)), "
                             "'medium' = the same design, wider (new_model.py, 24/48 filters, Dense(64)), "
                             "'rf' = Random Forest trained on the same 80%% of training rows as the CNNs, "
                             "'rf_full' = Random Forest trained on 100%% of training rows, like the "
                             "Dadkhah et al. [15] baseline that the paper's Table 1 quotes")
    parser.add_argument("--seed", type=int, default=42,
                        help="seed for weight init / shuffling / tree building (repeat runs with different seeds)")
    parser.add_argument("--epochs", type=int, default=10, help="CNN training epochs (paper: 10)")
    parser.add_argument("--batch_size", type=int, default=32, help="CNN training batch size (paper: 32)")
    parser.add_argument("--rf_trees", type=int, default=100, help="Random Forest: number of trees (sklearn default 100)")
    parser.add_argument("--rf_max_depth", type=int, default=None,
                        help="Random Forest: max tree depth (default: unlimited, sklearn default)")
    parser.add_argument("--timing_repeats", type=int, default=3,
                        help="inference timings are the median of this many repeats")
    parser.add_argument("--results_dir", default=None, help="where CSVs go (default: ../results)")
    args = parser.parse_args()
    is_cnn = args.model in ("original", "small", "medium")
    rf_full_train = args.model == "rf_full"

    import tensorflow as tf
    tf.keras.utils.set_random_seed(args.seed)

    if is_cnn:
        model_module = original_model if args.model == "original" else new_model
        create_cnn_model, train_model = model_module.create_cnn_model, model_module.train_model
        if args.model in NEW_MODEL_WIDTHS:
            base_filters, dense_units = NEW_MODEL_WIDTHS[args.model]
            create_cnn_model = functools.partial(new_model.create_cnn_model, base_filters=base_filters,
                                                 dense_units=dense_units)
            print(f"Using {args.model} CNN from new_model.py ({base_filters}/{base_filters * 2} filters, "
                  f"Dense({dense_units}))")
        else:
            print(f"Using {args.model} CNN from {model_module.__name__}.py")
    else:
        print(f"Using Random Forest ({args.rf_trees} trees, max_depth={args.rf_max_depth}, "
              f"trained on {'100% of training rows' if rf_full_train else 'the 80% CNN training split'})")

    # Get the absolute path of the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Construct the full path to your data directory
    data_dir = os.path.join(script_dir, '..', 'data')
    results_dir = args.results_dir or os.path.join(script_dir, '..', 'results')
    run_id = f"{args.model}_c{args.class_config}_s{args.seed}_{datetime.now():%Y%m%d-%H%M%S}"

    # Pass data_dir to the function:
    load_start = time.perf_counter()
    (X_train, X_val, X_test, y_train_categorical, y_val_categorical, y_test_categorical,
     label_encoder, test_attack_types) = load_and_preprocess_data(
        data_dir, args.class_config, return_test_attack_types=True)
    load_time = time.perf_counter() - load_start
    X_test = X_test.astype(np.float32)

    if is_cnn:
        input_shape = (X_train.shape[1], 1)
        model = create_cnn_model(input_shape, y_train_categorical.shape[1])
        model.summary()  # layer-by-layer parameter counts

        if tf.test.gpu_device_name():
            print('GPU is available!')
        else:
            print('GPU is not available. Using CPU.')

        # ---- Training (timed)
        train_start = time.perf_counter()
        model = train_model(model, X_train, y_train_categorical, X_val, y_val_categorical,
                            epochs=args.epochs, batch_size=args.batch_size)
        train_time = time.perf_counter() - train_start
        history = getattr(getattr(model, "history", None), "history", {}) or {}
        n_train_rows = len(X_train)
        final_train_acc = history["accuracy"][-1] if "accuracy" in history else None
        final_val_acc = history["val_accuracy"][-1] if "val_accuracy" in history else None

        size = benchmark.keras_model_size(model, os.path.join(results_dir, "models", f"{run_id}.keras"))
        predict_fn = benchmark.make_keras_predict_fn(model)
        single_fn = benchmark.make_keras_single_fn(model)
    else:
        model = rf_model.create_rf_model(args.rf_trees, args.rf_max_depth, args.seed)
        if rf_full_train:
            # Dadkhah et al. [15] mention no validation split, so train on every training row
            X_fit = np.concatenate([X_train, X_val])
            y_fit = np.concatenate([y_train_categorical, y_val_categorical])
        else:
            X_fit, y_fit = X_train, y_train_categorical

        # ---- Training (timed)
        train_start = time.perf_counter()
        model = rf_model.train_rf(model, X_fit, y_fit)
        train_time = time.perf_counter() - train_start
        n_train_rows = len(X_fit)
        del X_fit, y_fit
        final_train_acc = None  # predicting all 5.7M training rows again would take a long time
        # with rf_full the validation rows were trained on, so a validation score would be meaningless
        final_val_acc = None if rf_full_train else rf_model.rf_accuracy(model, X_val, y_val_categorical)

        print("Saving model to measure its size...")
        size = rf_model.rf_model_size(model, os.path.join(results_dir, "models", f"{run_id}.joblib"))
        print(f"Random Forest: {size['n_trees']} trees, {size['n_tree_nodes']:,} nodes, "
              f"max depth {size['max_tree_depth']}, {size['saved_model_kb'] / 1024:.1f} MB on disk")
        predict_fn = rf_model.make_rf_predict_fn(model)
        single_fn = rf_model.make_rf_single_fn(model)

    # ---- Inference, timed separately for every attack type
    print("\nInference time per attack type:")
    probs, timings = benchmark.time_per_attack_type(predict_fn, X_test, test_attack_types,
                                                    repeats=args.timing_repeats)
    lat_median, lat_p95 = benchmark.single_sample_latency(single_fn, X_test)
    total_inference = sum(seconds for _, seconds in timings.values())

    # ---- Paper-identical evaluation. The original main.py scores the CNN with
    # model.evaluate() (test loss) and model.predict() (predictions for the metrics),
    # both at Keras's default batch size. Use exactly those calls for every reported
    # metric. The batched timing pass above is used for timing only.
    timing_pred = probs.argmax(axis=1)
    keras_test_loss = None
    if is_cnn:
        keras_test_loss, _ = model.evaluate(X_test, y_test_categorical, verbose=0)
        probs = model.predict(X_test, verbose=0)
    else:
        probs = model.predict_proba(X_test.reshape(len(X_test), -1))
    n_disagree = int((probs.argmax(axis=1) != timing_pred).sum())
    if n_disagree:
        print(f"Note: {n_disagree} of {len(X_test):,} predictions differ between the timing pass "
              f"and the paper-style evaluation (floating-point rounding); reported metrics use the latter.")

    y_true_encoded = y_test_categorical.argmax(axis=1)
    y_pred = label_encoder.inverse_transform(probs.argmax(axis=1))
    y_test_decoded = label_encoder.inverse_transform(y_true_encoded)
    labels = list(label_encoder.classes_)

    # ---- Write CSVs
    base = {"run_id": run_id, "model": args.model, "class_config": args.class_config, "seed": args.seed}
    metrics = benchmark.overall_metrics(y_test_decoded, y_pred, y_true_encoded, probs, test_attack_types)
    if keras_test_loss is not None:
        metrics["test_loss"] = round(float(keras_test_loss), 6)  # Keras's own loss, as the paper prints
    summary = {
        **base,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "epochs": args.epochs if is_cnn else "",
        "batch_size": args.batch_size if is_cnn else "",
        "rf_max_depth_setting": "" if is_cnn else (args.rf_max_depth if args.rf_max_depth is not None else "None"),
        **{col: size.get(col, "") for col in SIZE_COLUMNS},
        "n_train_rows": n_train_rows,
        "timing_vs_eval_disagreements": n_disagree,
        "data_load_s": round(load_time, 3),
        "train_time_s": round(train_time, 3),
        "train_s_per_epoch": round(train_time / args.epochs, 3) if is_cnn else "",
        "final_train_accuracy": round(final_train_acc, 6) if final_train_acc is not None else "",
        "final_val_accuracy": round(final_val_acc, 6) if final_val_acc is not None else "",
        **metrics,
        "inference_total_s": round(total_inference, 4),
        "inference_us_per_sample": round(total_inference / len(X_test) * 1e6, 4),
        "single_sample_latency_us_median": round(lat_median, 2),
        "single_sample_latency_us_p95": round(lat_p95, 2),
        "peak_memory_mb": round(benchmark.peak_memory_mb(), 1),
        **benchmark.environment_info(),
    }
    benchmark.append_rows(os.path.join(results_dir, "run_summary.csv"), [summary])
    benchmark.append_rows(os.path.join(results_dir, "per_attack_type.csv"),
                          benchmark.per_attack_type_rows(base, y_test_decoded, y_pred, test_attack_types, timings))
    benchmark.append_rows(os.path.join(results_dir, "per_class_metrics.csv"),
                          benchmark.per_class_rows(base, y_test_decoded, y_pred, labels))
    benchmark.save_confusion_matrix(os.path.join(results_dir, "confusion", f"{run_id}.csv"),
                                    y_test_decoded, y_pred, labels)

    # ---- Console report (same metrics the paper prints)
    print(f"\nTest Loss: {metrics['test_loss']:.4f}")
    accuracy = accuracy_score(y_test_decoded, y_pred)
    precision = precision_score(y_test_decoded, y_pred, average='weighted')
    recall = recall_score(y_test_decoded, y_pred, average='weighted')
    f1 = f1_score(y_test_decoded, y_pred, average='weighted')

    print("Accuracy:", accuracy)
    print("Precision:", precision)
    print("Recall:", recall)
    print("F1-Score:", f1)
    print("(weighted averages, as the paper reports its CNN in Table 1)")
    print(f"Macro Precision / Recall / F1: {metrics['precision_macro']:.4f} / "
          f"{metrics['recall_macro']:.4f} / {metrics['f1_macro']:.4f}")
    print("(macro averages, as Table 1's Random Forest/LR/AdaBoost/DNN rows from [15] are reported)")
    print("\nClassification Report:\n", classification_report(y_test_decoded, y_pred))
    print("\nConfusion Matrix:\n", confusion_matrix(y_test_decoded, y_pred))
    size_text = (f"{size['n_params']:,} params" if is_cnn else f"{size['n_tree_nodes']:,} tree nodes")
    print(f"\n{size_text}, {size['saved_model_kb']:,.1f} KB on disk  |  train {train_time:.1f}s  |  "
          f"inference {summary['inference_us_per_sample']} us/row  |  "
          f"single-sample {lat_median:.0f} us")
    print(f"Results appended to {os.path.abspath(results_dir)} (run_id {run_id})")
