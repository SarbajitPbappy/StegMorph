"""R1: control-design diagram with every matched control and the matched / unmatched contrasts. Run from the project root."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
OUT = "Overleaf/article/figures/"; C = {"b": "#e8eef8", "r": "#f6d7da", "g": "#d5ebdc", "y": "#fff0cc", "p": "#e6dcf0"}
def box(ax, x, y, w, h, t, c="b", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=C[c], ec="#2b3a55", lw=1.2)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def arr(ax, a, b): ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, lw=1.2, color="#2b3a55"))
plt.rcParams["font.family"] = "DejaVu Sans"
# ---- control design
fig, ax = plt.subplots(figsize=(10, 5.9)); ax.set_xlim(0, 10); ax.set_ylim(-0.25, 5.65); ax.axis("off")
box(ax, 0.1, 1.9, 1.1, 0.8, "Cover x"); rows = [("RANDSEQ  random key (reference)", "g", 5.2), ("ORIG  GA contrast key", "r", 4.45), ("ORIGMIX  random positions, ORIG's\nPVD/LSB pair counts", "r", 3.65), ("COSTKEY  lowest-cost third, random order", "y", 2.85), ("COSTMIX  random positions, COSTKEY's\nPVD/LSB pair counts", "y", 2.05), ("ANTIKEY  highest-cost (smooth) third", "p", 1.25), ("ANTIMIX  random positions, ANTIKEY's\nPVD/LSB pair counts", "p", 0.45)]
for t, c, y in rows: box(ax, 1.7, y - 0.3, 3.9, 0.6, t, c, 8.5); arr(ax, (1.2, 2.3), (1.7, y))
box(ax, 6.1, 1.8, 1.4, 1.0, "Same message,\nsame embedding\nfunction", fs=8.5); box(ax, 7.8, 1.8, 1.0, 1.0, "Detectors\n(feature,\nnetwork)", fs=8); box(ax, 9.05, 1.8, 0.9, 1.0, "Test AUC", fs=8.5)
for t, c, y in rows: arr(ax, (5.6, y), (6.1, 2.3))
arr(ax, (7.5, 2.3), (7.8, 2.3)); arr(ax, (8.8, 2.3), (9.05, 2.3))
ax.text(5.0, 0.0, "Matched:  P1m = ORIG - ORIGMIX     Q2 = COSTKEY - COSTMIX     Q3 = COSTMIX - RANDSEQ     ANTIKEY - ANTIMIX", ha="center", fontsize=8.5)
ax.text(5.0, -0.2, "Not matched:  P1 = ORIG - RANDSEQ     Q1 = COSTKEY - RANDSEQ     Q4 = ANTIKEY - RANDSEQ", ha="center", fontsize=8.5)
plt.savefig(OUT + "fig2_control_design.pdf", dpi=250, bbox_inches="tight"); plt.close(); print("ok")
