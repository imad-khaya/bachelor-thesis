"""Figure 4: AUC heatmap (full vs pre-attack) for bachelor thesis."""

import csv
from pathlib import Path

csv.field_size_limit(10_000_000)

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

ROOT = Path(__file__).resolve().parents[1]
FULL_PATH = ROOT / "reports" / "step_14" / "full_auc.csv"
PRE_PATH  = ROOT / "reports" / "step_14" / "pre_attack_auc.csv"
OUT_PATH  = ROOT / "template-thesis" / "fig4_heatmap.png"

# ── Signal order (matching dominance chart: toxicity top → sentiment bottom) ─
SIGNAL_ORDER = [
    "toxicity", "anger", "emo_anger", "emo_disgust",
    "emo_sadness", "emo_fear", "emo_surprise", "emo_joy", "sentiment",
]

SIGNAL_LABELS = {
    "toxicity":    "Toxicity",
    "anger":       "Anger (Baber)",
    "emo_anger":   "P(anger)",
    "emo_disgust": "P(disgust)",
    "emo_sadness": "P(sadness)",
    "emo_fear":    "P(fear)",
    "emo_surprise":"P(surprise)",
    "emo_joy":     "P(joy)",
    "sentiment":   "Sentiment",
}

METRIC_ORDER = [
    "population_sd", "range", "mssd",
    "mean_absolute_change", "maximum_shift", "slope",
]

METRIC_LABELS = {
    "population_sd":       "Pop. SD",
    "range":               "Range",
    "mssd":                "MSSD",
    "mean_absolute_change": "Mean abs.\nchange",
    "maximum_shift":       "Max.\nshift",
    "slope":               "Slope",
}


def read_auc(path):
    """Read AUC CSV into a dict keyed by (signal, metric) → float."""
    data = {}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data[(row["signal"], row["metric"])] = float(row["roc_auc"])
    return data


def build_matrix(data):
    """Return a 2-D numpy array [signals x metrics]."""
    mat = np.full((len(SIGNAL_ORDER), len(METRIC_ORDER)), np.nan)
    for i, sig in enumerate(SIGNAL_ORDER):
        for j, met in enumerate(METRIC_ORDER):
            key = (sig, met)
            if key in data:
                mat[i, j] = data[key]
    return mat


# ── Load data ──────────────────────────────────────────────────────────
full_data = read_auc(FULL_PATH)
pre_data  = read_auc(PRE_PATH)
full_mat  = build_matrix(full_data)
pre_mat   = build_matrix(pre_data)

# ── Shared colour normalisation ────────────────────────────────────────
vmin, vmax, vcenter = 0.3, 1.0, 0.5
norm = TwoSlopeNorm(vmin=vmin, vcenter=vcenter, vmax=vmax)
cmap = plt.cm.RdYlBu_r

# ── Figure ─────────────────────────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7.5),
                                gridspec_kw={"wspace": 0.12})
fig.patch.set_facecolor("white")

y_labels = [SIGNAL_LABELS[s] for s in SIGNAL_ORDER]
x_labels = [METRIC_LABELS[m] for m in METRIC_ORDER]

for ax, mat, subtitle in [(ax1, full_mat, "Full conversation"),
                           (ax2, pre_mat, "Pre-attack")]:
    ax.set_facecolor("white")
    im = ax.imshow(mat, cmap=cmap, norm=norm, aspect="auto")

    # Annotate cells
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            if np.isnan(val):
                continue
            # Choose text colour for readability
            text_color = "white" if val > 0.85 or val < 0.38 else "black"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=12, color=text_color, fontweight="bold")

    ax.set_xticks(range(len(x_labels)))
    ax.set_xticklabels(x_labels, fontsize=12, ha="center")
    ax.set_yticks(range(len(y_labels)))
    ax.set_title(subtitle, fontsize=14, fontweight="bold", pad=12)

    # Only show y-labels on the left panel
    if ax is ax1:
        ax.set_yticklabels(y_labels, fontsize=13)
    else:
        ax.set_yticklabels([])

    ax.tick_params(axis="x", bottom=False, top=False)
    ax.tick_params(axis="y", left=False, right=False)

    # Remove spines
    for spine in ax.spines.values():
        spine.set_visible(False)

# ── Shared colorbar ────────────────────────────────────────────────────
cbar = fig.colorbar(im, ax=[ax1, ax2], shrink=0.75, pad=0.02,
                    label="AUC (ROC)")
cbar.ax.tick_params(labelsize=12)
cbar.set_label("AUC (ROC)", fontsize=13)

fig.suptitle("Figure 4: AUC heatmap \u2014 full conversation vs pre-attack",
             fontsize=15, fontweight="bold", y=0.99)

plt.savefig(OUT_PATH, dpi=200, facecolor="white", bbox_inches="tight")
plt.close()

print(f"Saved  {OUT_PATH}")
