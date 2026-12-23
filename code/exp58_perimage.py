"""R2-A (revision, reviewer-requested, post hoc; descriptive): per-image values behind Table 11 (e56) and Table 23 (e54).
Repeats the computations of exp54_quality.py and exp56_gamix.py and writes one CSV row per IXI T2 test slice.
Run from the project root after exp24 seed 0 has cached the GA keys."""
import os, sys, csv, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab24 as L, stegmorph as SM
from skimage_free import ssim
OUT = "results/e58_perimage"; os.makedirs(OUT, exist_ok=True)
d = L.load_split("ixi", "test"); X = d["images"]; subj, site, sl = d["subject"], d["site"], d["slice"]
ident = lambda i: dict(index=i, subject=str(subj[i]), site=str(site[i]), slice=int(sl[i]))
check = {}
# Table 23 (as exp54_quality.py: no cached key passed)
with open(f"{OUT}/table23_quality_per_image.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["index", "subject", "site", "slice", "bpp", "scheme", "psnr_db", "ssim", "mse", "changed_pixels", "max_abs_change", "pvd_pairs", "lsb_pairs"]); w.writeheader()
    for bpp in (0.01, 0.02):
        for sch in ("RANDSEQ", "ORIG", "COSTKEY", "ANTIKEY"):
            ps, ss = [], []
            for i, im in enumerate(X):
                s, (nP, nL) = L.make_stego(im, sch, L.message(0, bpp, 2, i, im.size), 0, bpp, 2, i)
                e = s.astype(float) - im; mse = float((e ** 2).mean()); p = 10 * np.log10(255 ** 2 / max(mse, 1e-12)); q = ssim(im, s)
                ps.append(p); ss.append(q)
                w.writerow(dict(ident(i), bpp=bpp, scheme=sch, psnr_db=repr(float(p)), ssim=repr(float(q)), mse=repr(mse), changed_pixels=int((s != im).sum()), max_abs_change=int(np.abs(e).max()), pvd_pairs=int(nP), lsb_pairs=int(nL)))
            check[f"t23|{sch}|{bpp}"] = (float(np.mean(ps)), float(np.min(ps)), float(np.mean(ss)), float(np.min(ss)))
            print("T23", sch, bpp, check[f"t23|{sch}|{bpp}"], flush=True)
# Table 11 (as exp56_gamix.py: cached seed-0 GA keys)
cache = [p for p in glob.glob("cache/keys_ixi_test_ORIG_s0_*.npy") if len(np.load(p, mmap_mode="r")) == len(X)]; K = np.load(cache[0])
with open(f"{OUT}/table11_gacontrol_per_image.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["index", "subject", "site", "slice", "bpp", "scheme", "changed_pixels", "pvd_pairs", "lsb_pairs", "mse", "psnr_db", "ssim"]); w.writeheader()
    for bpp in (0.01, 0.02):
        rows = {s: [] for s in ("RANDSEQ", "ORIG", "M:ORIG")}
        for i, im in enumerate(X):
            msg = L.message(0, bpp, 2, i, im.size); k = K[i][K[i] >= 0].astype(np.int64)
            for s in rows:
                st, (nP, nL) = L.make_stego(im, s, msg, 0, bpp, 2, i, k)
                mse = float(((st.astype(float) - im) ** 2).mean()); ch = int((st != im).sum()); rows[s].append((ch, nP, nL, mse))
                w.writerow(dict(ident(i), bpp=bpp, scheme=s, changed_pixels=ch, pvd_pairs=int(nP), lsb_pairs=int(nL), mse=repr(mse), psnr_db=repr(float(10 * np.log10(255 ** 2 / max(mse, 1e-12)))), ssim=repr(float(ssim(im, st)))))
        for s, v in rows.items():
            v = np.array(v, dtype=float); check[f"t11|{s}|{bpp}"] = tuple(float(v[:, j].mean()) for j in range(4)); print("T11", s, bpp, check[f"t11|{s}|{bpp}"], flush=True)
# acceptance check against the stored summaries
e54 = json.load(open("results/e54_quality/summary.json"))["quality"]; e56 = json.load(open("results/e56_gamix/summary.json"))["per_image"]
rep = {}
for key, v in check.items():
    t, s, b = key.split("|")
    if t == "t23":
        ref = e54[f"{s}|{b}"]; r = (ref["psnr_mean"], ref["psnr_min"], ref["ssim_mean"], ref["ssim_min"])
    else:
        st = e56[b]["stats"][s]; r = tuple(st[n]["mean"] for n in ("changed", "pvd", "lsb", "mse"))
    rep[key] = dict(new=v, stored=r, max_abs_diff=float(max(abs(a - c) for a, c in zip(v, r))))
ok = all(x["max_abs_diff"] < 1e-9 for x in rep.values())
json.dump(dict(matches_stored=ok, cache_file=os.path.basename(cache[0]), comparisons=rep), open(f"{OUT}/check.json", "w"), indent=1)
print("MATCHES STORED SUMMARIES:", ok)
