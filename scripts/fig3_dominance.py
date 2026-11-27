"""Figure 3: Attack-turn dominance bar chart for bachelor thesis."""

import csv
from pathlib import Path

csv.field_size_limit(10_000_000)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "reports" / "step_14" / "attack_dominance.csv"
OUT_PATH  = ROOT / "template-thesis" / "fig3_dominance.png"

rows = []
with open(DATA_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

# ── Clean signal names ─────────────────────────────────────────────────
LABEL_MAP = {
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

signals = [r["signal"] for r in rows]
pcts    = [float(r["pct"]) for r in rows]
labels  = [LABEL_MAP[s] for s in signals]

# ── Sort by pct descending ─────────────────────────────────────────────
combined = sorted(zip(pcts, labels), reverse=True)
pcts_sorted   = [p for p, _ in combined]
labels_sorted = [l for _, l in combined]

# Reverse for horizontal bar (matplotlib draws bottom-to-top)
pcts_sorted.reverse()
labels_sorted.reverse()

# ── Plot ───────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor("white")
ax.set_facecolor("white")

bars = ax.barh(labels_sorted, pcts_sorted, color="steelblue", edgecolor="white",
               height=0.65)

# Label each bar with its percentage
for bar, pct in zip(bars, pcts_sorted):
    # Place label inside if bar is long enough, otherwise outside
    if pct > 12:
        ax.text(pct - 1.5, bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}%", va="center", ha="right", fontsize=11,
                color="white", fontweight="bold")
    else:
        ax.text(pct + 1.0, bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}%", va="center", ha="left", fontsize=11,
                color="black")

# Chance-level line (1/6 ~ 16.7%)
ax.axvline(x=100 / 6, color="grey", linestyle="--", linewidth=1.2,
           label="Chance level (16.7%)")

ax.set_xlabel("Conversations where attack turn has the highest value (%)",
              fontsize=12)
ax.set_xlim(0, 105)
ax.tick_params(axis="both", labelsize=12)
ax.legend(fontsize=11, loc="lower right")

ax.set_title("Figure 3: Attack-turn dominance by signal",
             fontsize=14, fontweight="bold", pad=12)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig(OUT_PATH, dpi=200, facecolor="white", bbox_inches="tight")
plt.close()

print(f"Saved  {OUT_PATH}")
