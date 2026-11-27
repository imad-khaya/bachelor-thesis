"""
Figure 2: Best AUC per signal -- full conversation vs pre-attack.
Reads full_auc.csv and pre_attack_auc.csv, picks the best AUC per signal,
and creates a grouped bar chart comparing the two conditions.
"""

import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

csv.field_size_limit(10_000_000)

ROOT = Path(__file__).resolve().parents[1]

SIGNAL_ORDER = [
    "toxicity", "anger", "emo_anger", "emo_disgust", "emo_fear",
    "emo_joy", "emo_sadness", "emo_surprise", "sentiment",
]

DISPLAY_LABELS = [
    "Toxicity", "Anger", "Emo:\nanger", "Emo:\ndisgust", "Emo:\nfear",
    "Emo:\njoy", "Emo:\nsadness", "Emo:\nsurprise", "Sentiment",
]


def best_auc_per_signal(path):
    """Return dict mapping signal -> best roc_auc."""
    best = {}
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sig = row["signal"]
            auc = float(row["roc_auc"])
            if sig not in best or auc > best[sig]:
                best[sig] = auc
    return best


full = best_auc_per_signal(ROOT / "reports" / "step_14" / "full_auc.csv")
pre = best_auc_per_signal(ROOT / "reports" / "step_14" / "pre_attack_auc.csv")

full_vals = [full[s] for s in SIGNAL_ORDER]
pre_vals = [pre[s] for s in SIGNAL_ORDER]

x = np.arange(len(SIGNAL_ORDER))
width = 0.35

fig, ax = plt.subplots(figsize=(11, 5.5))

bars_full = ax.bar(x - width / 2, full_vals, width, label="Full conversation",
                   color="#2176AE", edgecolor="white", linewidth=0.5)
bars_pre = ax.bar(x + width / 2, pre_vals, width, label="Pre-attack only",
                  color="#F17105", edgecolor="white", linewidth=0.5)

# Chance-level line
ax.axhline(y=0.5, color="grey", linestyle="--", linewidth=1, label="Chance (0.5)")

ax.set_xlabel("Signal", fontsize=13)
ax.set_ylabel("Best AUC (ROC)", fontsize=13)
ax.set_title("Figure 2: Best AUC per signal \u2014 full conversation vs pre-attack",
             fontsize=13, pad=12)
ax.set_xticks(x)
ax.set_xticklabels(DISPLAY_LABELS, fontsize=11)
ax.tick_params(axis="y", labelsize=12)
ax.set_ylim(0.38, 1.02)
ax.legend(fontsize=11, frameon=True, edgecolor="grey", loc="upper right")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Value labels on bars
for bar in list(bars_full) + list(bars_pre):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, height + 0.008,
            f"{height:.2f}", ha="center", va="bottom", fontsize=8.5)

fig.tight_layout()
OUT_PATH = ROOT / "template-thesis" / "fig2_auc_comparison.png"
fig.savefig(OUT_PATH, dpi=200, facecolor="white")
print(f"Saved {OUT_PATH}")
plt.close(fig)
