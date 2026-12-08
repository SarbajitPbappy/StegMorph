"""R1-F (revision): per-image GA-control accounting (seed 0, IXI T2 test) and image-source statistics. Run from the project root after exp24 seed 0 has cached the GA keys."""
import os, sys, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab24 as L, stegmorph as SM
out = {"per_image": {}, "sources": {}}
X = L.load_split("ixi", "test")["images"]; ids = np.arange(len(X))
cache = [p for p in glob.glob("cache/keys_ixi_test_ORIG_s0_*.npy") if len(np.load(p, mmap_mode="r")) == len(X)]; K = np.load(cache[0])
for bpp in (0.01, 0.02):
    rows = {s: [] for s in ("RANDSEQ", "ORIG", "M:ORIG")}; same = 0; fallback = 0; maxd = [0, 0]
    for i, im in enumerate(X):
        msg = L.message(0, bpp, 2, i, im.size); k = K[i][K[i] >= 0].astype(np.int64); cnt = {}
        for s in rows:
            st, (nP, nL) = L.make_stego(im, s, msg, 0, bpp, 2, i, k)
            rows[s].append((int((st != im).sum()), nP, nL, float(((st.astype(float) - im) ** 2).mean()))); cnt[s] = (nP, nL)
        same += cnt["ORIG"] == cnt["M:ORIG"]; maxd[0] = max(maxd[0], abs(cnt["ORIG"][0] - cnt["M:ORIG"][0])); maxd[1] = max(maxd[1], abs(cnt["ORIG"][1] - cnt["M:ORIG"][1])); nP, nL = L.used_pairs(im, k, len(SM._text_to_bits(msg))); fallback += L.mix_key(im, nP, nL, L.rng_for(0, bpp, 2, i, "M:ORIG")) is None
    r = {s: {n: dict(mean=float(v[:, j].mean()), sd=float(v[:, j].std()), q25=float(np.percentile(v[:, j], 25)), median=float(np.median(v[:, j])), q75=float(np.percentile(v[:, j], 75))) for j, n in enumerate(("changed", "pvd", "lsb", "mse"))} for s, v in ((s, np.array(v)) for s, v in rows.items())}
    d = np.array(rows["ORIG"]) - np.array(rows["M:ORIG"])
    out["per_image"][str(bpp)] = dict(stats=r, n_images=len(X), same_branch_counts=int(same), fallback=int(fallback), max_pvd_diff=int(maxd[0]), max_lsb_diff=int(maxd[1]), diff_changed_mean=float(d[:, 0].mean()), diff_changed_sd=float(d[:, 0].std()), diff_mse_mean=float(d[:, 3].mean()), diff_mse_sd=float(d[:, 3].std()))
    print(bpp, same, fallback, {s: (round(r[s]["changed"]["mean"], 1), round(r[s]["mse"]["mean"], 5)) for s in r}, flush=True)
for ds in ("ixi", "ixit1", "oasis", "ct", "msdt2", "bratst2"):
    X = L.load_split(ds, "test")["images"]; x = X.astype(np.float64)
    out["sources"][ds] = dict(n_test=len(X), zero_pct=float((X == 0).mean() * 100), fg_pct=float(np.mean([len(L.fg_pixels(a)) / a.size for a in X]) * 100), mean=float(x.mean()), sd=float(np.mean([a.std() for a in x])),
        levels=float(np.mean([len(np.unique(a)) for a in X])), neigh_diff=float(np.abs(np.diff(x, axis=2)).mean()))
    print(ds, {k: round(v, 2) for k, v in out["sources"][ds].items()}, flush=True)
json.dump(out, open("results/e56_gamix/summary.json", "w"), indent=1)
