"""
Medivue AI — Evaluation Module
All metrics, confusion matrix, ROC curves, and training history plots.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix,
    classification_report,
)
from sklearn.preprocessing import label_binarize

ROOT        = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VISUALS_DIR = os.path.join(ROOT, "visuals")
os.makedirs(VISUALS_DIR, exist_ok=True)

# ─── Colour palette ───────────────────────────────────────────────────────────
PALETTE = {
    "bg":      "#0F172A",
    "panel":   "#1E293B",
    "accent":  "#38BDF8",
    "green":   "#22C55E",
    "yellow":  "#F59E0B",
    "red":     "#EF4444",
    "text":    "#F1F5F9",
    "muted":   "#94A3B8",
}


def _dark_style():
    plt.rcParams.update({
        "figure.facecolor":  PALETTE["bg"],
        "axes.facecolor":    PALETTE["panel"],
        "axes.edgecolor":    PALETTE["muted"],
        "axes.labelcolor":   PALETTE["text"],
        "xtick.color":       PALETTE["muted"],
        "ytick.color":       PALETTE["muted"],
        "text.color":        PALETTE["text"],
        "grid.color":        "#334155",
        "grid.linestyle":    "--",
        "grid.alpha":        0.5,
        "font.family":       "DejaVu Sans",
    })


# ─── Core Metrics ──────────────────────────────────────────────────────────────

def compute_metrics(y_true, y_pred, y_proba=None, model_name="Model") -> dict:
    avg = "weighted"
    metrics = {
        "Model":     model_name,
        "Accuracy":  round(accuracy_score(y_true, y_pred), 4),
        "Precision": round(precision_score(y_true, y_pred, average=avg, zero_division=0), 4),
        "Recall":    round(recall_score(y_true, y_pred, average=avg, zero_division=0), 4),
        "F1-Score":  round(f1_score(y_true, y_pred, average=avg, zero_division=0), 4),
    }
    if y_proba is not None:
        classes = np.unique(y_true)
        y_bin   = label_binarize(y_true, classes=classes)
        try:
            metrics["ROC-AUC"] = round(
                roc_auc_score(y_bin, y_proba, multi_class="ovr", average=avg), 4
            )
        except Exception:
            metrics["ROC-AUC"] = "N/A"
    return metrics


def print_classification_report(y_true, y_pred, class_names=None):
    print(classification_report(y_true, y_pred, target_names=class_names, zero_division=0))


# ─── Confusion Matrix ──────────────────────────────────────────────────────────

def plot_confusion_matrix(y_true, y_pred, class_names, model_name="Model",
                          save: bool = True, max_classes: int = 20):
    """Plot and optionally save a styled confusion matrix."""
    _dark_style()
    cm = confusion_matrix(y_true, y_pred)

    # Trim to top-N classes if needed
    if len(class_names) > max_classes:
        counts   = np.bincount(y_true)
        top_idx  = np.argsort(counts)[-max_classes:]
        mask     = np.isin(y_true, top_idx)
        y_t      = y_true[mask]
        y_p      = y_pred[mask]
        names    = [class_names[i] for i in top_idx]
        cm       = confusion_matrix(y_t, y_p, labels=top_idx)
    else:
        names = class_names

    fig, ax = plt.subplots(figsize=(max(10, len(names) * 0.7), max(8, len(names) * 0.6)))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=names, yticklabels=names,
        ax=ax, linewidths=0.3,
        annot_kws={"size": 7},
    )
    ax.set_title(f"Confusion Matrix — {model_name}", fontsize=13, pad=12,
                 color=PALETTE["text"], fontweight="bold")
    ax.set_xlabel("Predicted", fontsize=10)
    ax.set_ylabel("Actual", fontsize=10)
    plt.xticks(rotation=45, ha="right", fontsize=7)
    plt.yticks(rotation=0, fontsize=7)
    plt.tight_layout()

    if save:
        safe = model_name.lower().replace(" ", "_")
        path = os.path.join(VISUALS_DIR, f"confusion_matrix_{safe}.png")
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"[evaluation] Saved confusion matrix → {path}")
    plt.close()
    return fig


# ─── ROC Curve ────────────────────────────────────────────────────────────────

def plot_roc_comparison(results: list, save: bool = True):
    """
    results = [{"name": str, "y_true": arr, "y_proba": arr, "classes": arr}, ...]
    """
    _dark_style()
    colors = [PALETTE["accent"], PALETTE["green"], PALETTE["yellow"], PALETTE["red"]]
    fig, ax = plt.subplots(figsize=(8, 6))

    for i, r in enumerate(results):
        classes = r["classes"]
        y_bin   = label_binarize(r["y_true"], classes=classes)
        try:
            auc = roc_auc_score(y_bin, r["y_proba"], multi_class="ovr", average="macro")
        except Exception:
            continue
        ax.plot([], [], color=colors[i % len(colors)],
                linewidth=2, label=f"{r['name']}  (AUC={auc:.3f})")

    ax.plot([0, 1], [0, 1], "--", color=PALETTE["muted"], linewidth=1, label="Random")
    ax.set_xlim([0, 1])
    ax.set_ylim([0, 1.02])
    ax.set_xlabel("False Positive Rate", fontsize=11)
    ax.set_ylabel("True Positive Rate", fontsize=11)
    ax.set_title("ROC-AUC Comparison", fontsize=13, fontweight="bold",
                 color=PALETTE["text"])
    ax.legend(loc="lower right", fontsize=9, facecolor=PALETTE["panel"])
    ax.grid(True)
    plt.tight_layout()

    if save:
        path = os.path.join(VISUALS_DIR, "roc_curve.png")
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"[evaluation] Saved ROC curve → {path}")
    plt.close()
    return fig


# ─── Training History (Keras) ──────────────────────────────────────────────────

def plot_training_history(history, save: bool = True):
    """Plot Keras training/validation accuracy and loss."""
    _dark_style()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.patch.set_facecolor(PALETTE["bg"])

    # Accuracy
    ax = axes[0]
    ax.plot(history.history["accuracy"],     color=PALETTE["accent"],  lw=2, label="Train Acc")
    ax.plot(history.history["val_accuracy"], color=PALETTE["green"],   lw=2, label="Val Acc",
            linestyle="--")
    ax.set_title("Accuracy over Epochs", fontsize=12, fontweight="bold")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Accuracy")
    ax.legend(fontsize=9, facecolor=PALETTE["panel"])
    ax.grid(True)

    # Loss
    ax2 = axes[1]
    ax2.plot(history.history["loss"],     color=PALETTE["yellow"], lw=2, label="Train Loss")
    ax2.plot(history.history["val_loss"], color=PALETTE["red"],    lw=2, label="Val Loss",
             linestyle="--")
    ax2.set_title("Loss over Epochs", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Loss")
    ax2.legend(fontsize=9, facecolor=PALETTE["panel"])
    ax2.grid(True)

    plt.suptitle("Neural Network Training History", fontsize=14, fontweight="bold",
                 color=PALETTE["text"], y=1.01)
    plt.tight_layout()

    if save:
        path = os.path.join(VISUALS_DIR, "training_history.png")
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"[evaluation] Saved training history → {path}")
    plt.close()
    return fig


# ─── Model Comparison Table ────────────────────────────────────────────────────

def build_comparison_table(metrics_list: list) -> pd.DataFrame:
    """
    metrics_list: list of dicts returned by compute_metrics().
    Returns a styled DataFrame.
    """
    df = pd.DataFrame(metrics_list).set_index("Model")
    return df


def plot_model_comparison_bar(metrics_list: list, save: bool = True):
    """Bar chart comparing all models on key metrics."""
    _dark_style()
    df = pd.DataFrame(metrics_list)
    numeric_cols = ["Accuracy", "Precision", "Recall", "F1-Score"]
    df_num = df[["Model"] + numeric_cols].set_index("Model")

    ax = df_num.plot(
        kind="bar", figsize=(10, 5),
        color=[PALETTE["accent"], PALETTE["green"], PALETTE["yellow"], PALETTE["red"]],
        edgecolor="none", width=0.7,
    )
    ax.set_ylim(0, 1.1)
    ax.set_title("Model Performance Comparison", fontsize=13, fontweight="bold",
                 color=PALETTE["text"])
    ax.set_xlabel("")
    ax.set_ylabel("Score", fontsize=10)
    ax.legend(loc="lower right", fontsize=9, facecolor=PALETTE["panel"])
    plt.xticks(rotation=20, ha="right", fontsize=9)
    plt.tight_layout()

    if save:
        path = os.path.join(VISUALS_DIR, "model_comparison.png")
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"[evaluation] Saved model comparison → {path}")
    plt.close()
    return ax
