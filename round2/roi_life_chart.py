"""Chart for roi_and_risk.md section 5: LIFE margin per year, 2 applications today vs 2 and 4 with the copilot.
Numbers follow the inputs of roi_model.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

RATE, AI = 75, 100
FEE = 0.20 * 0.05 * 2_000_000                      # expected success fee per application
heute_fix, heute_fee = 2 * (35000 - 250 * RATE), 2 * FEE
n = [2, 4]
fix = [k * (20000 - 175 * RATE - AI) for k in n]
fee = [k * FEE for k in n]

BLAU, ORANGE, TEXT, GRAU = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.family": "Arial", "font.size": 10.5, "text.color": TEXT, "axes.labelcolor": GRAU, "xtick.color": TEXT, "ytick.color": GRAU})
fig, ax = plt.subplots(figsize=(7.2, 4.7), dpi=200)
x = [0, 1.4, 2.4]                                   # today's bar stands apart on the left
namen = ["Today\n2 at €35,000", "2 at €20,000\n(same volume)", "4 at €20,000\n(plan)"]
unten, oben = [heute_fix] + fix, [heute_fee] + fee
b1 = ax.bar(x, unten, 0.62, color=BLAU, edgecolor="white", linewidth=2)
b2 = ax.bar(x, oben, 0.62, bottom=unten, color=ORANGE, edgecolor="white", linewidth=2)
for r in (b1[0], b2[0]):
    r.set_alpha(0.55)                               # today = reference, the copilot bars carry the message
heute = heute_fix + heute_fee
ax.axhline(heute, color=GRAU, linewidth=1, linestyle=(0, (4, 3)), zorder=0)
for xi, u, o in zip(x, unten, oben):
    ax.text(xi, u + o + 2000, f"€{u + o:,.0f}", ha="center", va="bottom", fontsize=10.5, fontweight="bold")
    ax.text(xi, u / 2, f"€{u:,.0f}", ha="center", va="center", fontsize=9, color="white")
    ax.text(xi, u + o / 2, f"€{o:,.0f}", ha="center", va="center", fontsize=9, color="white")
for xi, u, o in zip(x[1:], unten[1:], oben[1:]):    # difference to today
    d = u + o - heute
    ax.text(xi + 0.36, u + o - 4500, f"{'+' if d > 0 else '−'}€{abs(d):,.0f}\nvs today", ha="left", va="top", fontsize=9, color=GRAU)
ax.set_xticks(x, namen)
ax.plot([0.7, 0.7], [0, 80000], color="#dddddd", linewidth=1)
ax.text(1.9, -0.2, "With the copilot (175 h instead of 250 h per application)", transform=ax.get_xaxis_transform(), ha="center", va="top", color=GRAU, fontsize=9.5)
ax.set_ylim(0, 135000)
ax.set_xlim(-0.55, 3.25)
ax.yaxis.set_major_formatter(lambda v, _: f"€{v / 1000:,.0f}k")
ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cccccc")
ax.tick_params(length=0)
ax.set_title("LIFE: the lower price pays only with more applications", loc="left", fontsize=12.5, fontweight="bold", pad=26)
ax.text(0, 1.045, "Expected margin per year, base case (30% time saved)", transform=ax.transAxes, color=GRAU, fontsize=10)
ax.legend(handles=[Patch(color=ORANGE, label="Expected success fees (20% chance each)"), Patch(color=BLAU, label="Margin from fixed fees")],
          loc="upper left", frameon=False, fontsize=9.5, bbox_to_anchor=(0.0, 0.99))
fig.tight_layout()
fig.savefig("round2/roi_life_margin.png", facecolor="white")
print([round(u + o) for u, o in zip(unten, oben)])
