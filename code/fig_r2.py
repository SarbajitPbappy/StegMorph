"""R2 (revision, reviewer-requested): redraw the control-design figure and the contrast heatmap with Q3 labelled as
not pair-matched (Reviewer 2, point 1). Data and layout are those of fig_control_r1.py and make_paper_figs2.heatmap;
only the Q3 labels change. Run from the project root: python code/fig_r2.py OUTDIR"""
import sys, os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = sys.argv[1] if len(sys.argv) > 1 else "Overleaf/article/figures/"; os.makedirs(OUT, exist_ok=True)
TIF = dict(dpi=300, pil_kwargs={"compression": "tiff_lzw"})

def save(name, tif):
    plt.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    f = os.path.join(OUT, tif + ".tif"); plt.savefig(f, bbox_inches="tight", **TIF); plt.close("all")
    from PIL import Image   # PLOS: at most 7.5 in (2250 px at 300 dpi) wide
    im = Image.open(f); im.load()
    if im.width > 2250: im.resize((2250, round(im.height * 2250 / im.width)), Image.LANCZOS).save(f, dpi=(300, 300), compression="tiff_lzw")

# ---- control design (from fig_control_r1.py; matched / not-matched lines corrected)
src = open("code/fig_control_r1.py").read()
src = src.replace('Q2 = COSTKEY - COSTMIX     Q3 = COSTMIX - RANDSEQ     ANTIKEY - ANTIMIX', 'Q2 = COSTKEY - COSTMIX     ANTIKEY - ANTIMIX')
src = src.replace('Q1 = COSTKEY - RANDSEQ     Q4 = ANTIKEY - RANDSEQ"', 'Q1 = COSTKEY - RANDSEQ     Q3 = COSTMIX - RANDSEQ (branch mix)     Q4 = ANTIKEY - RANDSEQ"')
assert "Q3 = COSTMIX - RANDSEQ (branch mix)" in src and "COSTMIX     Q3" not in src
src = src.replace('plt.savefig(OUT + "fig2_control_design.pdf", dpi=250, bbox_inches="tight"); plt.close(); print("ok")', '')
src = src.replace('OUT = "Overleaf/article/figures/"; ', '')
g = {"__name__": "fig_r2_control"}; exec(compile(src, "fig_control_r1.py", "exec"), g)
save("fig2_control_design", "Fig3")

# ---- heatmap (from make_paper_figs2.heatmap; Q3 row label corrected)
sys.path.insert(0, "code"); import make_paper_figs2 as F
F.ROWS = [(("Q3  COSTMIX - random (branch mix)",) + r[1:]) if r[1] == "COSTMIX-RANDSEQ" else r for r in F.ROWS]
_sv, _cl = plt.savefig, plt.close
plt.savefig = lambda *a, **k: None; plt.close = lambda *a, **k: None   # heatmap() saves a PNG and closes; keep the figure instead
try: F.heatmap()
finally: plt.savefig, plt.close = _sv, _cl
save("fig_heatmap", "Fig4")
print("wrote", OUT)
