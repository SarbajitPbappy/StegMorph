"""Revision R1 (PONE-D-26-58164) macros and tables from stored result files. Run from the project root AFTER code/make_macros.py:
    python code/make_macros.py && python code/make_revision.py
Appends macros (prefix rv) to Overleaf/article/numbers.tex and writes the revision tables. Blocks for runs that have not finished are skipped and listed."""
import json, os, numpy as np
from sklearn.metrics import roc_auc_score
R = lambda p: json.load(open(p))
T = "Overleaf/article/tables/"; M = {}; SRC = {}; skipped = []
def m(x, nd=3, signed=False):
    s = f"{abs(x):.{nd}f}"
    if round(abs(x), nd) == 0: return s
    return f"$-{s}$" if x < 0 else (f"$+{s}$" if signed else s)
def put(name, val, src): M[name] = val if isinstance(val, str) else str(val); SRC[name] = src
def table(name, spec, head, rows):
    open(T + name + ".tex", "w").write(f"\\begin{{tabular}}{{{spec}}}\n\\toprule\n{head} \\\\\n\\midrule\n" + "".join((r if r.startswith("\\midrule") else r + " \\\\\n") for r in rows) + "\\bottomrule\n\\end{tabular}\n")
def auc(pc, ps, ix=None):
    if ix is not None: pc, ps = pc[ix], ps[ix]
    return roc_auc_score(np.r_[np.zeros(len(pc)), np.ones(len(ps))], np.r_[pc, ps])
def boot(subjects, fn, seed, nb=1000):
    subj = sorted(set(subjects)); idx = {s: np.where(subjects == s)[0] for s in subj}; r = np.random.default_rng(seed + 5)
    x = [fn(np.concatenate([idx[s] for s in r.choice(subj, len(subj))])) for _ in range(nb)]
    return float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))

# ---- R1-A: five seeds and ORIGMIX ------------------------------------------------------------------------------------
if os.path.exists("results/e51_rev_features/done.txt"):
    S = [R(f"results/e51_rev_features/e24_seed{s}.json")["results"] for s in range(5)]
    def c(det, bpp, name): v = [s[f"ixi|{det}|{bpp}"]["contrasts"][name] for s in S]; return float(np.mean([x["diff"] for x in v])), min(x["ci95_subject_bootstrap"][0] for x in v), max(x["ci95_subject_bootstrap"][1] for x in v), [x["diff"] for x in v]
    cols = [("ORIG-RANDSEQ", "P"), ("ORIG-M:ORIG", "Pm"), ("COSTKEY-RANDSEQ", "Qone"), ("COSTKEY-COSTMIX", "Qtwo"), ("ANTIKEY-RANDSEQ", "Qfour"), ("ANTIKEY-ANTIMIX", "Qanti")]
    rows = []
    for bpp, bn in (("0.01", "x"), ("0.02", "y")):
        for det in "ADBS":
            cells = [det, bpp]
            for name, short in cols:
                mean, lo, hi, _ = c(det, bpp, name); cells.append(f"{m(mean, 3, True)}" + (f" [{m(lo, 3, True)}, {m(hi, 3, True)}]" if short in ("P", "Pm") else ""))
            rows.append(" & ".join(cells))
        if bn == "x": rows.append("\\midrule\n")
    table("tab_matched", "@{}llcccccc@{}", "Det. & bpp & $P_1$ (GA $-$ random) & $P_1^{m}$ (GA $-$ ORIGMIX) & $Q_1$ & $Q_2$ & $Q_4$ & smooth $-$ ANTIMIX", rows)
    allc = lambda name, dets: [c(d, b, name) for d in dets for b in ("0.01", "0.02")]
    for name, short in (("ORIG-RANDSEQ", "P"), ("ORIG-M:ORIG", "Pm"), ("M:ORIG-RANDSEQ", "Mix")):
        for grp, dets in (("AD", "AD"), ("All", "ADBS")):
            v = allc(name, dets); seeds = [x for t in v for x in t[3]]
            put(f"rv{short}{grp}Lo", m(min(t[0] for t in v), 3, True), f"e51 {name} {dets}: lowest seed mean")
            put(f"rv{short}{grp}Hi", m(max(t[0] for t in v), 3, True), f"e51 {name} {dets}: highest seed mean")
            put(f"rv{short}{grp}Bound", m(max(0.0, -min(t[1] for t in v))), f"e51 {name} {dets}: largest reduction not excluded by a per-seed lower 95% bound, 5 seeds")
            put(f"rv{short}{grp}SeedMin", m(min(seeds), 3, True), "lowest single-seed estimate")
    for det in "ADBS":
        v = allc("ORIG-M:ORIG", det); put(f"rvPmBound{det}", m(max(0.0, -min(t[1] for t in v))), f"e51 ORIG-M:ORIG {det} bound")
    mde = R("results/e41/mde_orig_vs_random.json"); f3 = max(mde[k]["max_gain_bound"] for k in mde if k.split("|")[1] == "F")
    put("rvBoundFixed", m(max(f3, max(0.0, -min(t[1] for t in allc("ORIG-RANDSEQ", "AD"))))), "P1 fixed-detector bound: A and D with 5 seeds (e51), F with 3 seeds (e41)")
    # reproducibility check against E24, seeds 0-2
    d = [abs(S[s][k]["auc"][sc] - R(f"results/e24/e24_seed{s}.json")["results"][k]["auc"][sc]) for s in range(3) for k in S[s] for sc in S[s][k]["auc"] if sc in R(f"results/e24/e24_seed{s}.json")["results"][k]["auc"]]
    put("rvReproN", len(d), "AUCs compared between e51 and e24, seeds 0-2"); put("rvReproMax", f"{max(d):.4f}", "largest absolute AUC difference")
    q = [abs(c(d_, b, "COSTKEY-RANDSEQ")[0]) for d_ in "AD" for b in ("0.01", "0.02")]; put("rvQoneLo", m(min(q), 2), "e51 |Q1| A, D, 5 seeds"); put("rvQoneHi", m(max(q), 2), "same")
else: skipped.append("R1-A (e51)")

# ---- refit-aware bounds ------------------------------------------------------------------------------------------------
lo = {"A": [], "D": []}
for s in (0, 1, 2): lo["D"] += [R(f"results/e43/e31_D_seed{s}.json")["results"][f"IXI|D|{b}"]["contrasts"]["P1_ORIG-RANDSEQ"]["ci95"][0] for b in ("0.01", "0.02")]
for p in ("results/e23/e23_seed0.json", "results/e31/e31_A_seed1.json", "results/e31/e31_A_seed2.json"):
    lo["A"] += [v["contrasts"]["P1_ORIG-RANDSEQ"]["ci95"][0] for k, v in R(p)["results"].items() if "|A|" in k]
for d in "AD": put(f"rvRefit{d}", m(max(0.0, -min(lo[d]))), f"refit-aware bootstrap, P1, detector {d}, seeds 0-2, 0.01 and 0.02 bpp (e23, e31, e43)")

# ---- R1-D, F, G: quality, per-image accounting, payload -------------------------------------------------------------------
q = R("results/e54_quality/summary.json")
rows = []
for sch, lab in (("RANDSEQ", "Random key"), ("ORIG", "GA contrast key"), ("COSTKEY", "Cost-guided key"), ("ANTIKEY", "Smooth-pixel key")):
    a, b = q["quality"][f"{sch}|0.01"], q["quality"][f"{sch}|0.02"]
    rows.append(f"{lab} & {a['psnr_mean']:.1f} / {b['psnr_mean']:.1f} & {a['psnr_min']:.1f} / {b['psnr_min']:.1f} & {a['ssim_min']:.5f} / {b['ssim_min']:.5f} & {a['max_abs_change']} / {b['max_abs_change']}")
table("tab_quality", "@{}lcccc@{}", "Key (0.01 / 0.02 bpp) & Mean PSNR (dB) & Lowest PSNR (dB) & Lowest SSIM & Largest change (grey levels)", rows)
put("rvPsnrMin", f"{min(v['psnr_min'] for v in q['quality'].values()):.1f}", "e54 lowest PSNR over keys, payloads, test slices")
put("rvSsimMin", f"{int(min(v['ssim_min'] for v in q['quality'].values()) * 10000) / 10000:.4f}", "e54 lowest SSIM (rounded down)")
g = R("results/e56_gamix/summary.json")
rows = []
for bpp in ("0.01", "0.02"):
    for sch, lab in (("RANDSEQ", "Random key"), ("ORIG", "GA key"), ("M:ORIG", "ORIGMIX")):
        s = g["per_image"][bpp]["stats"][sch]; f = lambda k, nd: f"{s[k]['median']:.{nd}f} ({s[k]['q25']:.{nd}f}--{s[k]['q75']:.{nd}f})"
        rows.append(f"{lab} & {bpp} & {f('changed', 0)} & {f('pvd', 0)} & {f('lsb', 0)} & {f('mse', 4)}")
    if bpp == "0.01": rows.append("\\midrule\n")
table("tab_gamix", "@{}llcccc@{}", "Key & bpp & Changed pixels & PVD pairs & LSB pairs & MSE", rows)
pi = g["per_image"]
put("rvNimg", pi["0.01"]["n_images"], "e56"); put("rvSameLo", min(v["same_branch_counts"] for v in pi.values()), "e56 images with identical branch counts (min over payloads)")
put("rvDiffImgHi", max(v["n_images"] - v["same_branch_counts"] for v in pi.values()), "e56 images differing by one LSB pair (max over payloads)")
assert all(v["max_pvd_diff"] == 0 and v["max_lsb_diff"] <= 1 and v["fallback"] == 0 for v in pi.values())
labs = (("ixi", "IXI T2"), ("ixit1", "IXI T1"), ("oasis", "OASIS"), ("ct", "CT"), ("msdt2", "MSD"), ("bratst2", "BraTS"))
table("tab_source", "@{}lcccccc@{}", "Test set & Slices & Exact zeros (\\%) & Foreground (\\%) & Mean grey & Grey levels per slice & Mean neighbour difference",
      [f"{l} & {v['n_test']} & {v['zero_pct']:.1f} & {v['fg_pct']:.1f} & {v['mean']:.0f} & {v['levels']:.0f} & {v['neigh_diff']:.1f}" for k, l in labs for v in [g["sources"][k]]])
pay = R("results/e57_payload/summary.json"); nm = {"RANDSEQ": "Hybrid, random key", "HILLR": "HILL (simulator)", "SUNIR": "S-UNIWARD (simulator)"}
table("tab_payload", "@{}lccccccc@{}", "Benchmark & Nominal bpp & Message bits & Framing bits & Channel bits & Channel bpp & Changed pixels & Message bits per change",
      [f"{nm[r['scheme']]} & {r['nominal_bpp']:g} & {r['useful_bits']} & {r['framing_bits']} & {r['channel_bits']} & {r['channel_bpp']:.4f} & {r['changed_px']:.0f} ({r['changed_pct']:.2f}\\%) & {r['useful_per_change']:.2f}" for r in pay])
po = q["pools"]
rows = [f"IXI & random & all pixels & {po['ixi']['randseq']}", f"IXI & GA contrast & all pixels & at most {po['ixi']['randseq']}", f"IXI & cost-guided / smooth & lowest / highest-cost third of all pixels & {po['ixi']['costkey']}", "\\midrule\n"]
for ds, l in (("msdt2", "MSD"), ("bratst2", "BraTS")):
    p = po[ds]; rows += [f"{l} & RANDFG & foreground & {p['randfg']:.0f}", f"{l} & COSTFG / ANTIFG & lowest / highest-cost third of the foreground & {p['costfg']:.0f}", f"{l} & GAFG (new) & foreground & at most {p['gafg_max']:.0f}", f"{l} & GA contrast (ORIG) & all pixels, background included & at most {p['randseq']}"]
    if ds == "msdt2": rows.append("\\midrule\n")
table("tab_pools", "@{}lllr@{}", "Collection & Key & Pool & Pool size (pixels, mean)", rows)
put("rvFgMsd", f"{g['sources']['msdt2']['fg_pct']:.0f}", "e56"); put("rvFgBrats", f"{g['sources']['bratst2']['fg_pct']:.0f}", "e56")

# ---- R1-E and R1-C: foreground-baseline AUCs with intervals, and the foreground GA ------------------------------------------
def fg_scores(ds, old, det, seed, sch):
    p = f"results/e55_fg_auc/{ds}" if det in "AD" else f"results/{old}"
    z = np.load(f"{p}/scores_s{seed}_b0.005.npz", allow_pickle=True); return z[f"{det}|{sch}|pc"], z[f"{det}|{sch}|ps"], z["subjects"]
rows = []
for ds, old, lab in (("msdt2", "e46_msd", "MSD"), ("bratst2", "e48_brats", "BraTS")):
    for det in "ADFM":
        cells = [lab, det]
        for sch in ("RANDFG", "COSTFG", "ORIG"):
            v = []; ci = []
            for s in (0, 1, 2):
                pc, ps, subj = fg_scores(ds, old, det, s, sch); v.append(auc(pc, ps)); ci.append(boot(subj, lambda ix: auc(pc, ps, ix), s))
            cells.append(f"{np.mean(v):.3f} [{min(x[0] for x in ci):.3f}, {max(x[1] for x in ci):.3f}]")
        rows.append(" & ".join(cells))
    if ds == "msdt2": rows.append("\\midrule\n")
table("tab_fgauc", "@{}llccc@{}", "Collection & Det. & Foreground random key & Cost-guided foreground key & GA key (all pixels)", rows)
if os.path.exists("results/e53_gafg/done.txt"):
    rows = []; allm = []; alllo = []; allhi = []
    for ds, lab, key in (("msdt2", "MSD", "Msd"), ("bratst2", "BraTS", "Brats")):
        cells = [lab]
        for det in "ADFM":
            d = []; ci = []; pre = "e24" if det in "AD" else "e37"
            for s in (0, 1, 2):
                z = np.load(f"results/e53_gafg/{ds}/scores_s{s}_b0.005.npz", allow_pickle=True)
                if det in "AD":
                    x = R(f"results/e53_gafg/{ds}/e24_seed{s}.json")["results"][f"{ds}|{det}|0.005"]["contrasts"]["GAFG-RANDFG"]; d.append(x["diff"]); ci.append(x["ci95_subject_bootstrap"])
                else:
                    a = (z[f"{det}|GAFG|pc"], z[f"{det}|GAFG|ps"]); b = (z[f"{det}|RANDFG|pc"], z[f"{det}|RANDFG|ps"]); d.append(auc(*a) - auc(*b)); ci.append(boot(z["subjects"], lambda ix: auc(*a, ix) - auc(*b, ix), s))
            mean = float(np.mean(d)); allm.append(mean); alllo.append(min(x[0] for x in ci)); allhi.append(max(x[1] for x in ci))
            cells.append(f"{m(mean, 3, True)} [{m(min(x[0] for x in ci), 3, True)}, {m(max(x[1] for x in ci), 3, True)}]")
        rows.append(" & ".join(cells))
    table("tab_gafg", "@{}lcccc@{}", "Collection & A & D & F & M", rows)
    put("rvGafgLo", m(min(allm), 3, True), "e53 GAFG-RANDFG lowest seed mean"); put("rvGafgHi", m(max(allm), 3, True), "e53 highest seed mean"); put("rvGafgCiLo", m(min(alllo), 3, True), "e53 lowest per-seed lower bound")
else: skipped.append("R1-C (e53)")

# ---- R1-B: SRNet-style equal-exposure control ------------------------------------------------------------------------------
if os.path.exists("results/e52_srnet_equal/done.txt"):
    rows = []; q = []; cis = []; cont = []; val = []; eps = []; orig = R("results/e42/summary_srnet_a2.json")["seeds"]
    for s in (0, 1, 2):
        j = R(f"results/e52_srnet_equal/srnet_RANDSEQ_s{s}_cont.json"); zc = np.load(f"results/e42/srnet_COSTKEY_s{s}_a2_scores.npz", allow_pickle=True); zr = np.load(f"results/e52_srnet_equal/srnet_RANDSEQ_s{s}_cont_scores.npz", allow_pickle=True)
        assert (zc["subjects"] == zr["subjects"]).all()
        a = auc(zc["pc"], zc["ps"]); b = auc(zr["pc"], zr["ps"]); ci = boot(zr["subjects"], lambda ix: auc(zc["pc"], zc["ps"], ix) - auc(zr["pc"], zr["ps"], ix), s)
        q.append(a - b); cis.append(ci); cont.append(b); val.append(j["best_val_auc"]); eps.append(j["stages"][-1]["epochs_run"])
        rows.append(f"{s} & {orig[s]['auc_random']:.3f} & {b:.3f} & {a:.3f} & {m(orig[s]['q1'], 3, True)} & {m(a - b, 3, True)} [{m(ci[0], 3, True)}, {m(ci[1], 3, True)}]")
        json.dump(dict(seed=s, auc_cost=a, auc_random_continued=b, q1_equal=a - b, ci=ci), open(f"results/e52_srnet_equal/contrast_s{s}.json", "w"))
    table("tab_srnet", "@{}cccccc@{}", "Seed & Random key (original) & Random key (continued) & Cost-guided key & $Q_1$ original & $Q_1$ equal exposure [95\\% interval]", rows)
    put("rvSrQ", m(float(np.mean(q)), 3, True), "e52 equal-exposure Q1, mean over seeds"); put("rvSrQlo", m(min(q), 3, True), "same, minimum"); put("rvSrQhi", m(max(q), 3, True), "same, maximum")
    put("rvSrCIlo", m(min(c_[0] for c_ in cis), 3, True), "widest lower bound"); put("rvSrCIhi", m(max(c_[1] for c_ in cis), 3, True), "widest upper bound")
    put("rvSrAucCont", f"{np.mean(cont):.3f}", "e52 continued random-key test AUC, mean"); put("rvSrValLo", f"{min(val):.3f}", "e52 best validation AUC min"); put("rvSrValHi", f"{max(val):.3f}", "max")
    put("rvSrEps", ", ".join(map(str, eps)), "e52 epochs run per seed")
    json.dump(dict(q1=q, ci=cis, cont=cont, val=val, epochs=eps), open("results/e52_srnet_equal/summary.json", "w"), indent=1)
    # supporting figure: stage-3 validation trajectories
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(7.5, 2.6), sharey=True)
    for s in (0, 1, 2):
        for p, lab, col in ((f"results/e42/srnet_RANDSEQ_s{s}_a2.json", "random, original", "0.55"), (f"results/e52_srnet_equal/srnet_RANDSEQ_s{s}_cont.json", "random, continued", "tab:blue"), (f"results/e42/srnet_COSTKEY_s{s}_a2.json", "cost-guided", "tab:orange")):
            ax[s].plot(R(p)["stages"][-1]["val_auc"], label=lab, color=col, lw=1)
        ax[s].set_title(f"seed {s}", fontsize=9); ax[s].set_xlabel("stage-4 epoch", fontsize=8); ax[s].tick_params(labelsize=8); ax[s].axhline(0.85, ls=":", color="k", lw=0.8)
    ax[0].set_ylabel("validation AUC (0.01 bpp)", fontsize=8); ax[0].legend(fontsize=8, loc="lower right"); fig.tight_layout(); fig.savefig("Overleaf/article/figures/S1_Fig.pdf"); plt.close(fig)
else: skipped.append("R1-B (e52)")

with open("Overleaf/article/numbers.tex", "a") as f:
    f.write("% ---- revision R1: generated by code/make_revision.py; do not edit by hand\n")
    for k in sorted(M): f.write(f"\\newcommand{{\\{k}}}{{{M[k]}}} % {SRC[k]}\n")
print(len(M), "revision macros; skipped:", skipped or "none")
