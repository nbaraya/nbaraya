"""analyse.py runs_dir results_dir : all tables and results.json from the saved replicate summaries."""
import sys, os, json, warnings
import numpy as np, pandas as pd
from scipy.stats import norm, t as tdist
import contrasts as C
warnings.filterwarnings("ignore")
RUN, OUT = sys.argv[1:3]; R = np.array([1, 5, 10, 100, 1000]); Z = 1.96
GEN = ["saturated", "cart", "logit", "chowliu", "arf"]; N = [500, 1000, 5000]
def wilson(x, n, z=1.96):
    p = x / n; c = (p + z*z/2/n) / (1 + z*z/n); h = z*np.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n)
    return c - h, c + h

def label(z, panel):
    """z: replicate x contrast standardised gaps. Returns d2 and q95 per replicate x contrast; own term left out for panel contrasts."""
    zp = np.where(np.isfinite(z), z, np.nan)[:, panel]; d2 = np.empty(z.shape); q = np.empty(z.shape)
    d2[:] = np.nanmean(zp**2, 1)[:, None]; q[:] = np.nanquantile(abs(zp), .95, axis=1)[:, None]
    for i, k in enumerate(panel):
        o = np.delete(zp, i, 1); d2[:, k] = np.nanmean(o**2, 1); q[:, k] = np.nanquantile(abs(o), .95, axis=1)
    return d2, q

def intervals(z, n):
    """dict method -> (centre, halfwidth) arrays replicate x ratio x contrast (first RM or RB replicates for MI / bootstrap)."""
    m = (R * n)[None, :, None]; e, v = z["syn_e"], z["syn_v"]; sn = np.sqrt(v / m); s1 = np.sqrt(v / n)
    gap = (z["gen_e"] - z["real_e"]) / np.sqrt(z["real_v"] / n); d2, q = label(gap, C.PANEL)
    one = np.ones((1, 5, 1)); o = {}
    o["real"] = z["real_e"][:, None] * one, Z * np.sqrt(z["real_v"] / n)[:, None] * one
    o["independent"] = z["ind_e"], Z * np.sqrt(z["ind_v"] / m)
    o["naive"] = e, Z * sn
    o["ratio"] = e, Z * np.sqrt(v / m + v / n)
    o["label"] = e, Z * np.sqrt(v / m + v / n * (1 + d2[:, None]))
    o["union"] = e, Z * sn + s1 * (Z + q[:, None])
    o["oracle"] = e, Z * np.nanstd(e, 0, ddof=1)[None] * np.ones_like(e)
    if "mi_q" in z:
        M = 10; u = z["mi_u"] / m; b = z["mi_b"]; tf = (1 + 1/M) * b - u; neg = tf <= 0
        df = (M - 1) * (1 - u / ((1 + 1/M) * b))**2
        o["mi_Tf"] = z["mi_q"], np.where(neg, Z * np.sqrt(R[None, :, None] * u), tdist.ppf(.975, np.clip(df, 1, None)) * np.sqrt(np.where(neg, 0, tf)))
        o["mi_Tp"] = z["mi_q"], Z * np.sqrt(R[None, :, None] * u + b / M)
    if "boot_var" in z:
        k = len(z["boot_var"]); h = Z * np.sqrt(z["boot_var"][:, None] + (v / m)[:k])
        o["boot"] = e[:k], h
        o["boot_bc"] = e[:k] - (z["boot_mean"] - z["gen_e"][:k])[:, None], h
    return o, d2, gap

rows, mse, fam, diag, res, cov1 = [], [], [], [], {}, {}
for g in GEN:
    for n in N:
        f = f"{RUN}/{g}_{n}.npz"
        z = dict(np.load(f)); th = z["truth"]; I, d2, gap = intervals(z, n)
        real_mse = np.nanmean((z["real_e"] - th)**2, 0)
        for meth, (c, h) in I.items():
            ok = np.isfinite(c) & np.isfinite(h); hit = ok & (abs(c - th) <= h); nr = len(hit)
            null = ok & (abs(c) > h)
            cv = hit.mean(0); lo, hi = wilson(hit.sum(0), nr); cov1[g, n, meth] = hit
            sd = np.nanstd(c, 0, ddof=1); se = np.sqrt(np.nanmean((h / Z)**2, 0))
            for i, r in enumerate(R):
                for k in range(C.K):
                    rows.append(dict(generator=g, n=n, method=meth, ratio=r, contrast=C.NAMES[k], family=C.FAMILY[k], truth=th[k], replicates=nr,
                        coverage=cv[i, k], lo=lo[i, k], hi=hi[i, k], reject_zero=null[:, i, k].mean(), bias=np.nanmean(c[:, i, k]) - th[k], sd=sd[i, k],
                        rms_se=se[i, k], se_ratio=se[i, k] / sd[i, k], median_width=np.nanmedian(2 * h[:, i, k]), undefined=1 - ok[:, i, k].mean()))
                for fm in ["panel", "subgroup"]:
                    ks = np.where(C.FAMILY == fm)[0]; a = hit[:, i][:, ks]; per = a.mean(1); s = per.std(ddof=1) / np.sqrt(nr); cc = a.mean(0)
                    fam.append(dict(generator=g, n=n, method=meth, ratio=r, family=fm, contrasts=len(ks), replicates=nr, mean_coverage=per.mean(), lo=per.mean() - 1.96*s, hi=per.mean() + 1.96*s,
                        share_below_90=(cc < .90).mean(), share_below_925=(cc < .925).mean(), min_coverage=cc.min(), worst=C.NAMES[ks[cc.argmin()]], median_width=np.nanmedian(2 * h[:, i][:, ks])))
        for i, r in enumerate(R):
            e = z["syn_e"][:, i]; b2 = (np.nanmean(z["gen_e"], 0) - th)**2; vg = np.nanvar(z["gen_e"], 0, ddof=1); vs = np.nanmean(z["syn_v"][:, i], 0) / (r * n); tot = np.nanmean((e - th)**2, 0)
            for k in range(C.K):
                mse.append(dict(generator=g, n=n, ratio=r, contrast=C.NAMES[k], family=C.FAMILY[k], mse=tot[k], mse_real=real_mse[k], synthesis=vs[k], generator_var=vg[k], bias_sq=b2[k],
                                n_eff=n * real_mse[k] / tot[k], bias=np.nanmean(z["gen_e"], 0)[k] - th[k]))
        for fm in ["panel", "subgroup"]:
            ks = np.where(C.FAMILY == fm)[0]; dd = d2[:, ks]; m = 1000 * n
            pred = (2 * norm.cdf(Z * np.sqrt((1/m + 1/n) / (1/m + (1 + dd) / n))) - 1).mean()
            obs = [x for x in fam if (x["generator"], x["n"], x["method"], x["ratio"], x["family"]) == (g, n, "ratio", 1000, fm)][0]
            diag.append(dict(generator=g, n=n, family=fm, d2_mean=np.nanmean(z_ := np.nanmean(np.where(np.isfinite(gap), gap, np.nan)[:, C.PANEL]**2, 1)), d2_p10=np.quantile(z_, .1), d2_p90=np.quantile(z_, .9),
                             flagged_safe=(z_ <= .25).mean(), implied_n_eff=n / (1 + np.nanmean(z_)), predicted_coverage=pred, observed_coverage=obs["mean_coverage"], share_below_90=obs["share_below_90"]))
rows, mse, fam, diag = map(pd.DataFrame, (rows, mse, fam, diag)); os.makedirs(OUT, exist_ok=True)
rows.round(6).to_csv(f"{OUT}/coverage_by_contrast.csv", index=False); mse.to_csv(f"{OUT}/mse_decomposition.csv", index=False)
fam.round(6).to_csv(f"{OUT}/family_coverage.csv", index=False); diag.round(6).to_csv(f"{OUT}/diagnostic.csv", index=False)

def pick(g, n, m, r, c="dm|obese"):
    q = rows[(rows.generator == g) & (rows.n == n) & (rows.method == m) & (rows.ratio == r) & (rows.contrast == c)].iloc[0]
    return {k: (float(q[k]) if not isinstance(q[k], str) else q[k]) for k in ["coverage", "lo", "hi", "replicates", "reject_zero", "bias", "sd", "se_ratio", "median_width", "undefined"]}
def verdict(p): return "restores" if p["lo"] > .925 else "fails" if p["hi"] < .925 else "inconclusive"
P = {}
for m in rows[(rows.generator == "cart") & (rows.n == 1000)].method.unique():
    P[m] = {int(r): pick("cart", 1000, m, r) for r in R}; P[m]["verdict_r1000"] = verdict(P[m][1000])
res["primary"] = dict(contrast="dm|obese", truth=float(rows[rows.contrast == "dm|obese"].truth.iloc[0]), generator="cart", n=1000, methods=P)
h = {m: cov1["cart", 1000, m][:, :, C.PRIMARY].astype(float) for m in ("naive", "ratio", "label")}
def pair(a, b):
    d = h[a] - h[b]; s = d.std(0, ddof=1) / np.sqrt(len(d)); return {int(r): [float(d[:, i].mean()), float(d[:, i].mean() - 1.96*s[i]), float(d[:, i].mean() + 1.96*s[i])] for i, r in enumerate(R)}
res["primary"]["paired_ratio_minus_naive"] = pair("ratio", "naive"); res["primary"]["paired_label_minus_ratio"] = pair("label", "ratio")
res["decomposition"] = {g: {n: {int(r): dict(variance_shortfall=(o := pick(g, n, "oracle", r)["coverage"]) - (a := pick(g, n, "naive", r)["coverage"]), bias_shortfall=.95 - o) for r in R} for n in N} for g in GEN}
res["all_generators_primary_contrast_r1000"] = {g: {n: {m: pick(g, n, m, 1000) for m in rows[(rows.generator == g) & (rows.n == n)].method.unique()} for n in N} for g in GEN}
for nm, c in [("rare", "macro|dm"), ("null", "htn|arm"), ("null2", "dm|arm"), ("rare2", "macro|age65")]:
    res[nm] = {g: {m: {int(r): pick(g, 1000, m, r, c) for r in R} for m in ("real", "naive", "ratio", "label")} for g in GEN}
res["family_r1000"] = fam[fam.ratio == 1000].to_dict("records"); res["diagnostic"] = diag.to_dict("records")
q = mse[(mse.contrast == "dm|obese")]; res["n_eff_primary"] = {g: {n: {int(r): float(q[(q.generator == g) & (q.n == n) & (q.ratio == r)].n_eff.iloc[0]) for r in R} for n in N} for g in GEN}
q = mse[(mse.ratio == 1000)]; res["n_eff_median_over_contrasts_r1000"] = {f"{g}_{n}_{fm}": float(q[(q.generator == g) & (q.n == n) & (q.family == fm)].n_eff.median()) for g in GEN for n in N for fm in ("panel", "subgroup")}
dd = diag[diag.generator != "saturated"]; res["diagnostic_summary"] = dict(conditions=len(dd), mean_abs_error=float(abs(dd.predicted_coverage - dd.observed_coverage).mean()), max_abs_error=float(abs(dd.predicted_coverage - dd.observed_coverage).max()), spearman=float(dd[["predicted_coverage", "observed_coverage"]].corr("spearman").iloc[0, 1]))
z = np.load(f"{RUN}/numeric_1000.npz"); o = {}
for a, nm in enumerate(z["names"]):
    e, v = z["syn"][:, :, a, 0], z["syn"][:, :, a, 1]; r = z["ratios"]; t = z["truth"][a]; rr = {}
    rr["real"] = float((abs(z["real"][:, a, 0] - t) <= Z * np.sqrt(z["real"][:, a, 1])).mean())
    for i, q in enumerate(r):
        for m, k in (("naive", 1), ("ratio", 1 + q)):
            x = (abs(e[:, i] - t) <= Z * np.sqrt(v[:, i] * k)); rr[f"{m}_{q}"] = [float(x.mean()), *map(float, wilson(x.sum(), len(x)))]
    rr["bias"] = float(np.nanmean(e[:, -1]) - t); rr["truth"] = float(t); o[str(nm)] = rr
res["numeric_sensitivity"] = o
res["cpu_seconds"] = {f"{g}_{n}": float(np.load(f"{RUN}/{g}_{n}.npz")["cpu"]) for g in GEN for n in N}
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=float)
