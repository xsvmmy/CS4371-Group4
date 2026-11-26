"""Make report figures from the CSVs that main.py / run_all.py write to results/.

Usage (from the src folder, with the virtual environment active):
    python make_charts.py                 # confusion matrices for seed 1 + all comparison charts
    python make_charts.py --cm_seed 2     # confusion matrices from another seed
    python make_charts.py --cm_seed all   # confusion matrices for every seed

Output goes to results/figures/:
  Like the CS4371 paper
    confusion_<model>_c<N>_s<seed>.png   Figs 2-4: seaborn heatmaps, same colormaps, titles and axis labels
    table1_comparison.md / .csv          Table 1: accuracy + weighted precision/recall/F1 (the averaging
                                         the paper uses for its CNN), mean +/- std over seeds, next to the
                                         values the paper reports. Macro columns are included because the
                                         paper's Random Forest/LR/AdaBoost/DNN rows from [15] are macro.
  Extra, for the size/speed/accuracy comparison
    fig_accuracy_f1.png                  accuracy and macro F1 per task, one dot per seed
    fig_model_size.png                   on-disk model size (log scale)
    fig_inference_time.png               batch throughput and single-sample latency
    fig_size_vs_accuracy.png             trade-off: size vs 19-class macro F1
    fig_per_class_recall_c19.png         recall per class for the 19-class task (where models differ)

Requires matplotlib and seaborn (pip install matplotlib seaborn).
"""
import argparse
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RESULTS = os.path.normpath(os.path.join(SRC_DIR, "..", "results"))

MODELS = ["small", "medium", "original", "rf", "rf_full"]  # ordered by kind, then size
MODEL_NAMES = {"small": "Small CNN (ours)", "medium": "Medium CNN (ours)", "original": "Paper CNN",
               "rf": "Random Forest (80%)", "rf_full": "Random Forest (100%)"}
# checked with a colour-vision-deficiency validator for neighbouring bars in this order
COLORS = {"small": "#2a78d6", "medium": "#1baf7a", "original": "#eb6834", "rf": "#6250d6",
          "rf_full": "#eda100"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
TASKS = [2, 6, 19]
# colormaps the paper's Figs 2, 3 and 4 use
PAPER_CMAPS = {2: "crest", 6: "flare", 19: "rocket_r"}

# Table 1 of the CS4371 paper (as printed). CNN rows are weighted averages; the [15] rows are macro.
PAPER_TABLE1 = [
    ("Proposed CNN (paper)", 2, 0.99, 0.99, 0.99, 0.99),
    ("Proposed CNN (paper)", 6, 0.99, 0.99, 0.99, 0.99),
    ("Proposed CNN (paper)", 19, 0.99, 0.98, 0.99, 0.98),
    ("Random Forest [15] (paper)", 2, 0.996, 0.971, 0.951, 0.961),
    ("Random Forest [15] (paper)", 6, 0.735, 0.735, 0.713, 0.676),
    ("Random Forest [15] (paper)", 19, 0.733, 0.691, 0.577, 0.551),
]


def style_axes(ax, grid_axis="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, out_dir, name):
    path = os.path.join(out_dir, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  wrote", os.path.relpath(path))


# --------------------------------------------------------------- confusion matrices (Figs 2-4)
def confusion_figures(results_dir, out_dir, summary, seeds):
    sns.set_theme(style="white")
    for _, run in summary.iterrows():
        if seeds != "all" and run["seed"] != int(seeds):
            continue
        path = os.path.join(results_dir, "confusion", f"{run['run_id']}.csv")
        if not os.path.exists(path):
            continue
        cm = pd.read_csv(path, index_col=0)
        n = int(run["class_config"])
        labels = [("Attack" if c == "attack" else c) for c in cm.columns]
        size = {2: (7, 7), 6: (8, 8), 19: (16, 16)}[n]
        fig, ax = plt.subplots(figsize=size)
        sns.heatmap(cm.values, annot=True, fmt="d", cmap=PAPER_CMAPS[n], square=True, linewidths=0.5,
                    xticklabels=labels, yticklabels=labels, ax=ax,
                    annot_kws={"size": 9 if n == 19 else 11})
        ax.set_title(f"Confusion Matrix ({n} Classes)\n{MODEL_NAMES[run['model']]}, seed {run['seed']}",
                     fontsize=16, fontweight="bold")
        ax.set_xlabel("Predicted Label", fontsize=14, fontweight="bold")
        ax.set_ylabel("True Label", fontsize=14, fontweight="bold")
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        plt.setp(ax.get_yticklabels(), rotation=0 if n != 2 else 90, va="center")
        save(fig, out_dir, f"confusion_{run['model']}_c{n}_s{run['seed']}.png")
    sns.reset_orig()


# --------------------------------------------------------------- Table 1
def table1(summary, out_dir):
    cols = ["test_accuracy", "precision_weighted", "recall_weighted", "f1_weighted",
            "precision_macro", "recall_macro", "f1_macro"]
    g = summary.groupby(["model", "class_config"])[cols]
    mean, std, n = g.mean(), g.std(), g.size()
    rows = []
    for m in MODELS:
        for t in TASKS:
            if (m, t) not in mean.index:
                continue
            row = {"model": MODEL_NAMES[m], "task": f"{t} Class", "n_seeds": int(n[(m, t)])}
            for c in cols:
                s = std.loc[(m, t), c]
                row[c] = f"{mean.loc[(m, t), c]:.4f} ± {0 if np.isnan(s) else s:.4f}"
            rows.append(row)
    for name, t, acc, p, r, f in PAPER_TABLE1:
        weighted = "CNN" in name
        row = {"model": name, "task": f"{t} Class", "n_seeds": "",
               "test_accuracy": f"{acc}"}
        for kind in ("weighted", "macro"):
            for metric, v in (("precision", p), ("recall", r), ("f1", f)):
                row[f"{metric}_{kind}"] = f"{v}" if (kind == "weighted") == weighted else ""
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, "table1_comparison.csv"), index=False)

    header = ["Model", "Task", "Accuracy", "Precision (w)", "Recall (w)", "F1 (w)",
              "Precision (macro)", "Recall (macro)", "F1 (macro)", "Seeds"]
    lines = ["# Table 1 replica: performance by model and classification task", "",
             "Our rows: mean ± std over seeds on the 1,614,182-row test set. (w) = weighted average, the",
             "averaging the paper uses for its CNN. The paper's Random Forest [15] row is macro-averaged, so",
             "compare it with the macro columns (and with Random Forest (100%), which trains on the same rows).",
             "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in [
            r["model"], r["task"], r["test_accuracy"], r["precision_weighted"], r["recall_weighted"],
            r["f1_weighted"], r["precision_macro"], r["recall_macro"], r["f1_macro"], r["n_seeds"]]) + " |")
    with open(os.path.join(out_dir, "table1_comparison.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("  wrote", os.path.relpath(os.path.join(out_dir, "table1_comparison.md")), "and .csv")


# --------------------------------------------------------------- comparison charts
def grouped_dots(ax, summary, metric, tasks, ylabel, ylim=None, paper=None):
    """Bars = mean over seeds, dots = individual seeds."""
    present = [m for m in MODELS if m in set(summary["model"])]
    width = 0.8 / len(present)
    x = np.arange(len(tasks))
    for i, m in enumerate(present):
        means, pts = [], []
        for j, t in enumerate(tasks):
            vals = summary[(summary.model == m) & (summary.class_config == t)][metric].to_numpy()
            means.append(vals.mean() if len(vals) else np.nan)
            pts += [(x[j] + (i - (len(present) - 1) / 2) * width, v) for v in vals]
        pos = x + (i - (len(present) - 1) / 2) * width
        ax.bar(pos, means, width * 0.9, color=COLORS[m], label=MODEL_NAMES[m], zorder=2)
        if pts:
            px, py = zip(*pts)
            ax.scatter(px, py, s=14, color="white", edgecolor=INK, linewidth=0.8, zorder=3)
    if paper:
        for j, t in enumerate(tasks):
            if t in paper:
                ax.hlines(paper[t], x[j] - 0.42, x[j] + 0.42, colors=INK, linestyles="--", linewidth=1.2,
                          zorder=4, label="Paper CNN (as published)" if j == 0 else None)
    ax.set_xticks(x, [f"{t}-class" for t in tasks])
    ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    style_axes(ax)


def comparison_charts(summary, per_class, out_dir):
    # accuracy + macro F1 per task. Paper CNN reference: accuracy recomputed from its Figs 2-4.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    lo = max(0.0, np.floor(summary["test_accuracy"].min() * 20) / 20 - 0.02)
    grouped_dots(axes[0], summary, "test_accuracy", TASKS, "Test accuracy", (lo, 1.0),
                 paper={2: 0.9962, 6: 0.9954, 19: 0.9869})
    axes[0].set_title("Accuracy (dashed = paper CNN, from its confusion matrices)", fontsize=11, loc="left")
    grouped_dots(axes[1], summary, "f1_macro", TASKS, "Macro F1", (0, 1.0),
                 paper={2: 0.959, 6: 0.885, 19: 0.710})
    axes[1].set_title("Macro F1 (every class counts equally)", fontsize=11, loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 1.06))
    fig.text(0.5, -0.02, "Bars: mean over seeds. White dots: individual seeds.", ha="center",
             color=MUTED, fontsize=9)
    save(fig, out_dir, "fig_accuracy_f1.png")

    # model size, log scale
    fig, ax = plt.subplots(figsize=(8, 4.5))
    grouped_dots(ax, summary.assign(saved_mb=summary.saved_model_kb / 1024), "saved_mb", TASKS,
                 "Saved model size (MB, log scale)")
    ax.set_yscale("log")
    ax.grid(axis="y", which="minor", color=GRID, linewidth=0.4)
    ax.set_title("Model size on disk (.keras / .joblib)", fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=9)
    save(fig, out_dir, "fig_model_size.png")

    # inference time: batch throughput and single-sample latency
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    grouped_dots(axes[0], summary, "inference_us_per_sample", TASKS, "µs per row (batched)")
    axes[0].set_title("Batch inference cost on the whole test set", fontsize=11, loc="left")
    grouped_dots(axes[1], summary.assign(lat_ms=summary.single_sample_latency_us_median / 1000),
                 "lat_ms", TASKS, "ms per flow (median)")
    axes[1].set_title("Single-sample latency (one flow at a time)", fontsize=11, loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.06))
    save(fig, out_dir, "fig_inference_time.png")

    # trade-off scatter: size vs 19-class macro F1 (falls back to the largest task present)
    t = max(set(summary.class_config))
    sub = summary[summary.class_config == t]
    fig, ax = plt.subplots(figsize=(8, 5))
    for m in MODELS:
        d = sub[sub.model == m]
        if d.empty:
            continue
        ax.scatter(d.saved_model_kb / 1024, d.f1_macro, s=60, color=COLORS[m], edgecolor="white",
                   linewidth=1.5, label=MODEL_NAMES[m], zorder=3)
        offset, ha = {"rf": ((-10, 0), "right"), "rf_full": ((10, 0), "left")}.get(m, ((10, 0), "left"))
        ax.annotate(MODEL_NAMES[m], (d.saved_model_kb.mean() / 1024, d.f1_macro.mean()),
                    textcoords="offset points", xytext=offset, ha=ha, va="center", fontsize=9, color=INK)
    ax.set_xscale("log")
    ax.set_xlabel("Saved model size (MB, log scale)")
    ax.set_ylabel(f"Macro F1, {t}-class")
    ax.set_title(f"Size vs. accuracy trade-off ({t}-class, one dot per seed)", fontsize=11, loc="left")
    style_axes(ax, grid_axis="both")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    save(fig, out_dir, "fig_size_vs_accuracy.png")

    # per-class recall, 19-class: models x classes, mean over seeds
    pc = per_class[per_class.class_config == 19]
    if not pc.empty:
        piv = (pc.groupby(["model", "class"])["recall"].mean().unstack("class")
               .reindex([m for m in MODELS if m in set(pc.model)]))
        piv.index = [MODEL_NAMES[m] for m in piv.index]
        fig, ax = plt.subplots(figsize=(16, 4))
        sns.heatmap(piv, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, linewidths=1,
                    linecolor="white", cbar_kws={"label": "Recall"}, ax=ax, annot_kws={"size": 8})
        ax.set_title("Recall per class, 19-class task (mean over seeds)", fontsize=12, loc="left")
        ax.set_xlabel("")
        ax.set_ylabel("")
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
        save(fig, out_dir, "fig_per_class_recall_c19.png")


def main():
    ap = argparse.ArgumentParser(description="Make report figures from results/*.csv")
    ap.add_argument("--results_dir", default=DEFAULT_RESULTS)
    ap.add_argument("--cm_seed", default="1", help="seed whose confusion matrices to plot, or 'all'")
    args = ap.parse_args()

    summary = pd.read_csv(os.path.join(args.results_dir, "run_summary.csv"))
    per_class = pd.read_csv(os.path.join(args.results_dir, "per_class_metrics.csv"))
    # if a combination was re-run, keep only its latest run
    summary = summary.sort_values("timestamp").drop_duplicates(["model", "class_config", "seed"], keep="last")
    per_class = per_class[per_class.run_id.isin(summary.run_id)]

    out_dir = os.path.join(args.results_dir, "figures")
    os.makedirs(out_dir, exist_ok=True)
    print(f"{len(summary)} runs found. Writing to {out_dir}")
    confusion_figures(args.results_dir, out_dir, summary, args.cm_seed)
    table1(summary, out_dir)
    comparison_charts(summary, per_class, out_dir)


if __name__ == "__main__":
    main()
