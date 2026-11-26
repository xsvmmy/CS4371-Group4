"""Random Forest baseline for the CNN comparison.

Uses the same preprocessed data as the CNNs (data_loader.py). Scaling makes no
difference to a Random Forest, but sharing the pipeline keeps the comparison
fair. The (N, 45, 1) CNN arrays are flattened to (N, 45) here.

Defaults are scikit-learn's (100 trees, unlimited depth). The CICIoMT2024
dataset paper (Dadkhah et al., preprint 10.20944/preprints202402.0898.v1, which
is the source of the RF baseline the CNN paper cites as [15]) does not state its
RF library or hyperparameters. It lists "hyperparameter optimization of ML
models" as future work, which suggests untuned defaults. Its RF results use
macro-averaged precision/recall/F1 (reproduced exactly from its Tables 9-10),
so compare against the *_macro columns in results/run_summary.csv.

One likely difference: Dadkhah et al. mention no validation split, so they
presumably trained on all training rows. main.py therefore offers two runs:
  --model rf       same 80% training portion as the CNNs (compare with your CNNs)
  --model rf_full  100% of training rows (compare with the paper's Table 1 RF row)

Fully grown trees on ~5.7M rows can be
very large (potentially hundreds of MB to several GB on disk), which is itself
a key result for an on-device comparison. Use --rf_trees / --rf_max_depth in
main.py to try smaller forests.
"""
import os

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier


def _flatten(X):
    return X.reshape(len(X), -1)


def create_rf_model(n_estimators=100, max_depth=None, seed=42):
    # n_jobs=-1: train on all CPU cores (training happens off-device)
    return RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth,
                                  random_state=seed, n_jobs=-1, verbose=1)


def train_rf(model, X_train, y_train_categorical):
    model.fit(_flatten(X_train), y_train_categorical.argmax(axis=1))
    model.verbose = 0  # keep inference timing output quiet
    # predict_proba columns follow model.classes_; they must line up with the label encoder
    assert np.array_equal(model.classes_, np.arange(y_train_categorical.shape[1])), \
        "a class is missing from the training data"
    return model


def rf_accuracy(model, X, y_categorical):
    return float((model.predict(_flatten(X)) == y_categorical.argmax(axis=1)).mean())


def rf_model_size(model, save_path):
    """Tree statistics plus the on-disk size of the pickled model (uncompressed)."""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    joblib.dump(model, save_path)
    trees = [est.tree_ for est in model.estimators_]
    return {
        "n_trees": len(trees),
        "n_tree_nodes": int(sum(t.node_count for t in trees)),
        "max_tree_depth": int(max(t.max_depth for t in trees)),
        "saved_model_kb": round(os.path.getsize(save_path) / 1024, 2),
    }


def make_rf_predict_fn(model, n_jobs=-1):
    """Batched inference. Uses all cores by default, as TensorFlow does for the CNNs."""
    def predict(X):
        model.n_jobs = n_jobs
        return model.predict_proba(_flatten(X)).astype(np.float32)
    return predict


def make_rf_single_fn(model):
    """One flow at a time. Single-threaded, because spreading one sample over
    worker processes only adds overhead."""
    def predict(x):
        model.n_jobs = 1
        return model.predict_proba(_flatten(x))
    return predict
