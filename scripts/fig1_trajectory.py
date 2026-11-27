"""
Figure 1: Example anger trajectories for a stable and derailed conversation.
Reads cga_extended_scores.csv and plots anger_score by turn_number for two
specific conversations, marking the attack turn on the derailed one.
"""

import csv
from pathlib import Path
import matplotlib.pyplot as plt

csv.field_size_limit(10_000_000)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "processed" / "cga_extended_scores.csv"
OUT_PATH = ROOT / "template-thesis" / "fig1_trajectory.png"

STABLE_ID = "11590681.121810.121810"
DERAILED_ID = "118488229.39633.39633"

stable_turns, stable_anger = [], []
derailed_turns, derailed_anger = [], []
attack_turn = None

with open(SOURCE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        cid = row["conversation_id"]
        if cid == STABLE_ID:
            stable_turns.append(int(row["turn_number"]))
            stable_anger.append(float(row["anger_score"]))
        elif cid == DERAILED_ID:
            t = int(row["turn_number"])
            a = float(row["anger_score"])
            derailed_turns.append(t)
            derailed_anger.append(a)
            if row["comment_has_personal_attack"] == "True":
                attack_turn = t

fig, ax = plt.subplots(figsize=(8, 5))

ax.plot(stable_turns, stable_anger, marker="o", linewidth=2, color="#2176AE",
        label="Stable", markersize=7)
ax.plot(derailed_turns, derailed_anger, marker="s", linewidth=2, color="#D7263D",
        label="Derailed", markersize=7)

if attack_turn is not None:
    ax.axvline(x=attack_turn, color="#D7263D", linestyle="--", linewidth=1.2,
               alpha=0.6)
    attack_idx = derailed_turns.index(attack_turn)
    ax.plot(attack_turn, derailed_anger[attack_idx], marker="X", color="#D7263D",
            markersize=14, zorder=5, label="Attack turn")

ax.set_xlabel("Turn number", fontsize=13)
ax.set_ylabel("Anger intensity", fontsize=13)
ax.set_title("Figure 1: Example anger trajectories for a stable and derailed conversation",
             fontsize=13, pad=12)
ax.legend(fontsize=12, frameon=True, edgecolor="grey")
ax.tick_params(labelsize=12)
ax.set_xticks(range(1, max(max(stable_turns), max(derailed_turns)) + 1))
ax.set_ylim(0.35, 0.75)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(OUT_PATH, dpi=200, facecolor="white")
print(f"Saved {OUT_PATH}")
plt.close(fig)
