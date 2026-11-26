"""Benchmark helpers: inference timing, model size, per-attack-type results, CSV logging.

Everything here works on a plain `predict_fn(X) -> class probabilities`, so the
same code times the paper's CNN, our small CNN and the Random Forest
(rf_model.make_rf_predict_fn).

Output files (all appended to, one set of rows per run, joined by run_id):
  results/run_summary.csv       one row per run: size, training time, overall metrics, timing
  results/per_attack_type.csv   one row per (run, attack type): accuracy + inference time
  results/per_class_metrics.csv one row per (run, class of this task): precision/recall/F1
  results/confusion/<run_id>.csv  confusion matrix for that run
"""
import csv
import os
import platform
import resource
import sys
import time

import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, log_loss,
                             precision_recall_fscore_support)


# ---------------------------------------------------------------- CSV output

def append_rows(path, rows):
    """Append dict rows to a CSV, writing the header if the file is new.

    Rows may have different columns (e.g. CNN runs have epochs, RF runs have
    tree counts). Missing values are left blank. If a row brings a column the
    file doesn't have yet, the file is rewritten with the extra column added.
    """
    if not rows:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = []
    for row in rows:
        fields += [k for k in row if k not in fields]

    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            old_fields = reader.fieldnames or []
            old_rows = None if set(fields) <= set(old_fields) else list(reader)
        if old_rows is None:  # common case: same columns, just append
            with open(path, "a", newline="") as f:
                csv.DictWriter(f, fieldnames=old_fields, restval="").writerows(rows)
            return
        fields = old_fields + [k for k in fields if k not in old_fields]
        rows = old_rows + rows

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(rows)


def save_confusion_matrix(path, y_true, y_pred, labels):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["true\\predicted", *labels])
        for label, row in zip(labels, cm):
            writer.writerow([label, *row.tolist()])


# ------------------------------------------------------- environment / memory

def peak_memory_mb():
    """Peak resident memory of this process so far (MB)."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # macOS reports bytes, Linux reports kilobytes
    return peak / 1024 ** 2 if sys.platform == "darwin" else peak / 1024


def environment_info():
    info = {"python": platform.python_version(),
            "platform": f"{platform.system()} {platform.machine()}",
            "processor": platform.processor() or platform.machine(),
            "cpu_count": os.cpu_count()}
    try:
        import tensorflow as tf
        info["tf_version"] = tf.__version__
    except ImportError:
        info["tf_version"] = ""
    return info


# ------------------------------------------------------------- Keras helpers

def make_keras_predict_fn(model, batch_size=8192):
    """Batched inference without model.predict()'s per-call overhead (callbacks,
    progress bar), which would otherwise dominate timings for small attack types."""
    def predict(X):
        chunks = [np.asarray(model.predict_on_batch(X[i:i + batch_size]))
                  for i in range(0, len(X), batch_size)]
        return np.concatenate(chunks)
    return predict


def make_keras_single_fn(model):
    """Compiled one-sample inference, i.e. classifying one flow as it arrives."""
    import tensorflow as tf
    spec = tf.TensorSpec([1, *model.input_shape[1:]], tf.float32)

    @tf.function(input_signature=[spec])
    def infer(x):
        return model(x, training=False)

    return lambda x: infer(tf.constant(x, dtype=tf.float32)).numpy()


def keras_model_size(model, save_path):
    """Parameter counts plus the on-disk size of the saved model."""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    model.save(save_path)
    n_params = int(model.count_params())
    n_trainable = int(sum(np.prod(w.shape) for w in model.trainable_weights))
    return {
        "n_params": n_params,
        "n_trainable_params": n_trainable,
        "weights_kb_fp32": round(n_params * 4 / 1024, 2),          # raw float32 weights
        "saved_model_kb": round(os.path.getsize(save_path) / 1024, 2),  # .keras file incl. metadata
    }


# ------------------------------------------------------------------- timing

def _median_time(fn, X, repeats):
    times, out = [], None
    for _ in range(repeats):
        start = time.perf_counter()
        out = fn(X)
        times.append(time.perf_counter() - start)
    return out, float(np.median(times))


def time_per_attack_type(predict_fn, X_test, attack_types, repeats=3):
    """Run inference separately on each attack type's test rows.

    Returns (probabilities for all of X_test in the original row order,
             {attack_type: (n_samples, median_seconds)}).
    """
    warm = predict_fn(X_test[:1024])  # first call builds/compiles the graph; don't time it
    probs = np.empty((len(X_test), warm.shape[1]), dtype=np.float32)
    timings = {}
    for attack in sorted(np.unique(attack_types)):
        idx = np.flatnonzero(attack_types == attack)
        out, seconds = _median_time(predict_fn, X_test[idx], repeats)
        probs[idx] = out
        timings[attack] = (len(idx), seconds)
        print(f"  {attack:<28} {len(idx):>9,} rows  {seconds:8.3f} s  "
              f"{seconds / len(idx) * 1e6:8.2f} us/row")
    return probs, timings


def single_sample_latency(single_fn, X, n=500, seed=0):
    """Median and 95th-percentile latency (microseconds) for one flow at a time."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=min(n, len(X)), replace=False)
    for i in idx[:20]:  # warm-up
        single_fn(X[i:i + 1])
    lat = []
    for i in idx:
        start = time.perf_counter()
        single_fn(X[i:i + 1])
        lat.append((time.perf_counter() - start) * 1e6)
    return float(np.median(lat)), float(np.percentile(lat, 95))


# ------------------------------------------------------------------- metrics

def per_attack_type_rows(base, y_true, y_pred, attack_types, timings):
    """One row per fine-grained attack type, whatever the class_config."""
    rows = []
    for attack, (n, seconds) in timings.items():
        idx = attack_types == attack
        true_label = y_true[idx][0]
        wrong = y_pred[idx][y_pred[idx] != y_true[idx]]
        if len(wrong):
            labels, counts = np.unique(wrong, return_counts=True)
            top_wrong, top_wrong_n = labels[counts.argmax()], int(counts.max())
        else:
            top_wrong, top_wrong_n = "", 0
        n_correct = int((y_pred[idx] == y_true[idx]).sum())
        rows.append({
            **base,
            "attack_type": attack,
            "task_label": true_label,              # its label in this 2/6/19-class task
            "n_samples": n,
            "n_correct": n_correct,
            "accuracy": round(n_correct / n, 6),   # = detection rate for this attack type
            "most_common_wrong_prediction": top_wrong,
            "most_common_wrong_count": top_wrong_n,
            "inference_s": round(seconds, 6),
            "us_per_sample": round(seconds / n * 1e6, 4),
        })
    return rows


def per_class_rows(base, y_true, y_pred, labels):
    p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=labels, zero_division=0)
    return [{**base, "class": lbl, "support": int(si), "precision": round(pi, 6),
             "recall": round(ri, 6), "f1": round(fi, 6)}
            for lbl, pi, ri, fi, si in zip(labels, p, r, f, s)]


def overall_metrics(y_true, y_pred, y_true_encoded, probs, attack_types):
    out = {"n_test": len(y_true),
           "test_loss": round(float(log_loss(y_true_encoded, probs,
                                             labels=list(range(probs.shape[1])))), 6),
           "test_accuracy": round(accuracy_score(y_true, y_pred), 6)}
    for avg in ("weighted", "macro"):
        p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, average=avg, zero_division=0)
        out.update({f"precision_{avg}": round(p, 6), f"recall_{avg}": round(r, 6),
                    f"f1_{avg}": round(f, 6)})
    # Clinically relevant error rates, comparable across 2/6/19-class tasks:
    benign = attack_types == "Benign"
    out["benign_false_alarm_rate"] = round(float((y_pred[benign] != "Benign").mean()), 6) if benign.any() else ""
    out["attack_missed_as_benign_rate"] = round(float((y_pred[~benign] == "Benign").mean()), 6) if (~benign).any() else ""
    return out
