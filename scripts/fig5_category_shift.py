"""Figure 5: Mean AUC by metric category — full conversation vs pre-attack.

Shows mean AUC per metric category (variability, instability, direction)
for signals with meaningful separation (anger, emo_anger, toxicity, disgust).
"""

from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FULL_AUC = ROOT / "reports" / "step_14" / "full_auc.csv"
PA_AUC = ROOT / "reports" / "step_14" / "pre_attack_auc.csv"
OUT_PATH = ROOT / "template-thesis" / "fig5_category_shift.png"

SIGNALS = {"anger", "emo_anger", "toxicity", "emo_disgust"}

CATEGORIES = ["variability", "instability", "direction"]
DISPLAY = [
    "Variability\n(SD, range)",
    "Instability\n(MSSD, MAC, max shift)",
    "Direction\n(slope)",
]


def load_auc(path):
    """Return {(signal, category): [auc, ...]} from a step-14 AUC CSV."""
    groups = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            sig, cat = row["signal"], row["category"]
            if sig in SIGNALS and cat in CATEGORIES:
                groups.setdefault((sig, cat), []).append(float(row["roc_auc"]))
    return groups


def mean_auc_by_category(groups):
    """Return {category: mean_auc} averaged across signals and metrics."""
    cat_vals = {c: [] for c in CATEGORIES}
    for (sig, cat), vals in groups.items():
        cat_vals[cat].extend(vals)
    return {c: np.mean(v) for c, v in cat_vals.items() if v}


full = mean_auc_by_category(load_auc(FULL_AUC))
pa = mean_auc_by_category(load_auc(PA_AUC))

x = np.arange(len(CATEGORIES))
width = 0.32

fig, ax = plt.subplots(figsize=(10, 6))
bars_full = ax.bar(x - width / 2, [full[c] for c in CATEGORIES], width,
                   label="Full conversation", color="#2166AC")
bars_pa = ax.bar(x + width / 2, [pa[c] for c in CATEGORIES], width,
                 label="Pre-attack", color="#D7263D")

# Value labels
for bar in bars_full:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
            f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=12)
for bar in bars_pa:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
            f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=12)

ax.axhline(y=0.5, color="grey", linestyle="--", linewidth=1, label="Chance level")
ax.set_ylabel("Mean AUC", fontsize=13)
ax.set_xticks(x)
ax.set_xticklabels(DISPLAY, fontsize=12)
ax.set_ylim(0.4, 0.9)
ax.tick_params(axis="y", labelsize=12)
ax.legend(fontsize=12, frameon=True, edgecolor="grey")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(OUT_PATH, dpi=200, facecolor="white", bbox_inches="tight")
plt.close()
print(f"Saved {OUT_PATH}")
