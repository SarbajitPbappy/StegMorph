"""R1-D (revision): image-quality and key-pool facts. Run from the project root."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab24 as L, stegmorph as SM
from skimage_free import ssim
out = {"quality": {}, "pools": {}}
d = L.load_split("ixi", "test"); X = d["images"]
for bpp in (0.01, 0.02):
    for sch in ("RANDSEQ", "ORIG", "COSTKEY", "ANTIKEY"):
        psnr, ss, mx = [], [], 0
        for i, im in enumerate(X):
            s, _ = L.make_stego(im, sch, L.message(0, bpp, 2, i, im.size), 0, bpp, 2, i)
            e = s.astype(float) - im; psnr.append(10 * np.log10(255 ** 2 / max((e ** 2).mean(), 1e-12))); ss.append(ssim(im, s)); mx = max(mx, int(np.abs(e).max()))
        out["quality"][f"{sch}|{bpp}"] = dict(psnr_mean=float(np.mean(psnr)), psnr_min=float(np.min(psnr)), ssim_mean=float(np.mean(ss)), ssim_min=float(np.min(ss)), max_abs_change=mx)
        print(sch, bpp, out["quality"][f"{sch}|{bpp}"], flush=True)
for ds in ("ixi", "msdt2", "bratst2"):
    X = L.load_split(ds, "test")["images"]; n = X[0].size; fg = np.array([len(L.fg_pixels(x)) for x in X])
    out["pools"][ds] = dict(npix=int(n), fg_mean=float(fg.mean()), randseq=n // 3, costkey=int(round(0.33 * n)), randfg=float(np.minimum(fg, n // 3).mean()), costfg=float((fg // 3).mean()), gafg_max=float(np.minimum(fg, n // 3).mean()))
json.dump(out, open("results/e54_quality/summary.json", "w"), indent=1); print(out["pools"])
