"""Build the R1 submission package. Run from the project root with a Python that has pymupdf and pillow:
    python tools/build_r1.py
PLOS ONE rules followed: figures are not embedded in the manuscript (captions stay), figures are LZW TIFF at 300 dpi, at most 2250 x 2625 px,
named Fig1.tif ...; the LaTeX source is one .tex file (macros and tables inlined). latexdiff compares the submitted and revised files prepared in the same way."""
import io, os, re, shutil, subprocess, sys, zipfile
import pymupdf
from PIL import Image
ROOT = os.getcwd(); NEW = "Overleaf/article"; OLD = "Submission/PLoS One/v2_revision/submitted_source"; MAIN = "plos_latex_template"
OUT = "Submission/PLoS One/v2_revision/submission_out"; REF = "PONE-D-26-58164"; PKG = f"{OUT}/{REF}_R1"; WORK = os.environ.get("R1WORK", "/private/tmp/r1build")
ENV = dict(os.environ, PATH="/Library/TeX/texbin:/opt/homebrew/bin:" + os.environ["PATH"])
fail = []

def flatten(d):
    """One self-contained .tex: numbers.tex macros expanded in place, tables inlined, figure graphics removed (captions kept)."""
    s = open(f"{d}/{MAIN}.tex").read()
    macros = dict(re.findall(r"^\\newcommand\{\\([A-Za-z]+)\}\{(.*?)\} %", open(f"{d}/numbers.tex").read(), re.M))
    figs = []
    def drop_fig(m):
        figs.append(m.group(2) or m.group(3)); return ""
    s = re.sub(r"(\\resizebox\{[^}]*\}\{!\}\{\\input\{(figures/[^}]+\.tikz)\}\})|\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", drop_fig, s)
    for _ in range(3):
        s = re.sub(r"\\input\{(tables/[^}]+?)(?:\.tex)?\}", lambda m: "\n".join(l for l in open(f"{d}/{m.group(1)}.tex").read().strip().split("\n") if not l.startswith("%")) + "%\n", s)
    s = s.replace("\\input{numbers.tex}\n", "")
    for k in sorted(macros, key=len, reverse=True):
        s = re.sub(r"\\" + k + r"(?![A-Za-z])(\{\})?", lambda m, v=macros[k]: v, s)
    return s, figs

def latex(d, name, bib=True):
    run = lambda c: subprocess.run(c, cwd=d, env=ENV, capture_output=True)
    run(["pdflatex", "-interaction=nonstopmode", name + ".tex"])
    if bib: run(["bibtex", name])
    for _ in range(3): run(["pdflatex", "-interaction=nonstopmode", name + ".tex"])
    log = open(f"{d}/{name}.log", errors="replace").read()
    errs = [l for l in log.split("\n") if l.startswith("!")]; undef = "undefined" in log and ("Reference" in log or "Citation" in log) and "There were undefined" in log
    return os.path.exists(f"{d}/{name}.pdf"), errs, undef

shutil.rmtree(WORK, ignore_errors=True); shutil.rmtree(PKG, ignore_errors=True)
for sub in ("04_LaTeX_source", "05_Figures", "06_Supporting_information"): os.makedirs(f"{PKG}/{sub}")
for tag, d in (("new", NEW), ("old", OLD)):
    shutil.copytree(d, f"{WORK}/{tag}", ignore=shutil.ignore_patterns("._*", ".DS_Store"))
new_tex, figs = flatten(f"{WORK}/new"); old_tex, _ = flatten(f"{WORK}/old")
open(f"{WORK}/new/manuscript.tex", "w").write(new_tex); open(f"{WORK}/old/manuscript.tex", "w").write(old_tex)
ok, errs, undef = latex(f"{WORK}/new", "manuscript")
if not ok or errs or undef: fail.append(f"clean build: errors={errs[:5]} undefined={undef}")
shutil.copy(f"{WORK}/new/manuscript.pdf", f"{PKG}/03_Manuscript.pdf")

# tracked changes
r = subprocess.run(["latexdiff", "--type=UNDERLINE", "--math-markup=whole", "--graphics-markup=none", "--config", "PICTUREENV=(?:picture|DIFnomarkup|align)[\\w\\d*@]*", f"{WORK}/old/manuscript.tex", f"{WORK}/new/manuscript.tex"], env=ENV, capture_output=True, text=True)
open(f"{WORK}/new/diff.tex", "w").write(r.stdout)
ok, errs, undef = latex(f"{WORK}/new", "diff")
if not ok or errs: fail.append(f"tracked-changes build: errors={errs[:5]}")
if ok: shutil.copy(f"{WORK}/new/diff.pdf", f"{PKG}/02_Revised_Manuscript_with_Track_Changes.pdf")

# LaTeX source
src = f"{PKG}/04_LaTeX_source"
for f in ("manuscript.tex", "manuscript.bbl", "plos_bibtex_sample.bib", "plos2025.bst"): shutil.copy(f"{WORK}/new/{f}", f"{src}/{f}")

# figures
def tiff(pdf, name, outdir):
    page = pymupdf.open(pdf)[0]; w, h = page.rect.width, page.rect.height
    dpi = 300
    scale = min(2250 / (w * dpi / 72), 2625 / (h * dpi / 72), 1.0); eff = dpi * scale
    if w * eff / 72 < 789: eff = 789 * 72 / w
    pm = page.get_pixmap(matrix=pymupdf.Matrix(eff / 72, eff / 72), alpha=False)
    im = Image.frombytes("RGB", (pm.width, pm.height), pm.samples); im.save(f"{outdir}/{name}.tif", dpi=(300, 300), compression="tiff_lzw")
    mb = os.path.getsize(f"{outdir}/{name}.tif") / 1e6
    if mb > 10 or im.width > 2250 or im.height > 2625 or im.width < 789: fail.append(f"figure {name}: {im.width}x{im.height}, {mb:.1f} MB")
fmap = []
for i, f in enumerate(figs, 1):
    path = f"{NEW}/{f}"
    if f.endswith(".tikz"): path = f"{NEW}/" + f.replace(".tikz", "_standalone.pdf")
    tiff(path, f"Fig{i}", f"{PKG}/05_Figures"); fmap.append(f"Fig{i} <- {f}")
open(f"{OUT}/figure_map.txt", "w").write("\n".join(fmap) + "\n")
tiff(f"{NEW}/figures/S1_Fig.pdf", "S1_Fig", f"{PKG}/06_Supporting_information")

if os.path.exists(f"{OUT}/Response_to_Reviewers.pdf"): shutil.copy(f"{OUT}/Response_to_Reviewers.pdf", f"{PKG}/01_Response_to_Reviewers.pdf")
else: fail.append("Response_to_Reviewers.pdf missing")

# placeholder and abstract checks
pdftext = "\n".join(p.get_text() for p in pymupdf.open(f"{PKG}/03_Manuscript.pdf"))
for pat in ("SRPENDING", "TODO", "XXX", "Table X", "[result]", "[tag]", "[DOI]", "[URL]", "??"):
    if pat in pdftext: fail.append(f"placeholder in manuscript: {pat}")
ab = new_tex.split("\\section*{Abstract}")[1].split("\\section*{Keywords}")[0]
n_hyp = pdftext.count("Summary of hypothesis testing outcomes")
if n_hyp != 3 or "OUTSIDE" in pdftext: fail.append(f"inlined tables wrong: {n_hyp} hypothesis captions")
words = len(re.sub(r"\\[A-Za-z]+\*?|[{}$\\]", " ", ab).split())
print("abstract words:", words, "| figures:", len(figs), "| manuscript pages:", len(pymupdf.open(f"{PKG}/03_Manuscript.pdf")))
if words > 300: fail.append(f"abstract has {words} words")

# Overleaf zip (self-contained) and test compile of it; master zip
with zipfile.ZipFile(f"{OUT}/{REF}_R1_overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in os.listdir(src): z.write(f"{src}/{f}", f)
shutil.rmtree(f"{WORK}/ovl", ignore_errors=True); zipfile.ZipFile(f"{OUT}/{REF}_R1_overleaf.zip").extractall(f"{WORK}/ovl")
ok, errs, undef = latex(f"{WORK}/ovl", "manuscript")
if not ok or errs or undef: fail.append("Overleaf zip does not compile on its own")
with zipfile.ZipFile(f"{OUT}/{REF}_R1_submission.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for base, _, files in os.walk(PKG):
        for f in files:
            if not f.startswith("._"): p = os.path.join(base, f); z.write(p, os.path.relpath(p, OUT))
print("ALL CHECKS PASSED" if not fail else "PROBLEMS:\n - " + "\n - ".join(fail))
