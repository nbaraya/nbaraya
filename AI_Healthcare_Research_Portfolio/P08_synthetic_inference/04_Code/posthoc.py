"""posthoc.py runs_dir results_dir : analyses added after the main results were seen (PROTOCOL.md, addendum). r = 1,000."""
import sys, json, warnings, numpy as np
import contrasts as C
warnings.filterwarnings("ignore")
RUN, OUT = sys.argv[1:3]; Z = 1.96; SUB = np.where(C.FAMILY == "subgroup")[0]; res = dict(subgroup_label={}, contrast_check={}, selection={})
def fam(hit):
    per = hit.mean(1); s = 1.96 * per.std(ddof=1) / np.sqrt(len(per)); c = hit.mean(0)
    return dict(mean=float(per.mean()), ci=[float(per.mean() - s), float(per.mean() + s)], below90=int((c < .9).sum()), min=float(c.min()), worst=C.NAMES[SUB[c.argmin()]])
for g in ["cart", "logit", "chowliu", "arf"]:
    for n in [500, 1000, 5000]:
        z = np.load(f"{RUN}/{g}_{n}.npz"); th = z["truth"]; e, v = z["syn_e"][:, 4], z["syn_v"][:, 4]; m = 1000 * n
        gap = (z["gen_e"] - z["real_e"]) / np.sqrt(z["real_v"] / n); gap = np.where(np.isfinite(gap), gap, np.nan); q = gap**2
        # A. label whose panel is the subgroup family itself, contrast under study left out
        d2 = np.stack([np.nanmean(q[:, [j for j in SUB if j != k]], 1) for k in SUB], 1)
        hit = abs(e - th)[:, SUB] <= Z * np.sqrt(v[:, SUB] / m + v[:, SUB] / n * (1 + d2))
        a = fam(hit); a["d2"] = float(np.nanmean(q[:, SUB])); a["flagged_safe"] = float((np.nanmean(q[:, SUB], 1) <= .25).mean()); res["subgroup_label"][f"{g}_{n}"] = a
        # B. custodian checks each requested contrast: does the generator-implied value lie within half a real SE of the real estimate?
        ks = np.r_[C.PANEL, SUB]; ok = abs(gap[:, ks]) <= .5; h = abs(e - th)[:, ks] <= Z * np.sqrt(v[:, ks] / m + v[:, ks] / n)
        res["contrast_check"][f"{g}_{n}"] = dict(passed=float(ok.mean()), coverage_passed=float(h[ok].mean()), coverage_failed=float(h[~ok].mean()))
        # C. how variable is the generator-implied primary contrast compared with the real estimate?
        k = C.PRIMARY; res["selection"][f"{g}_{n}"] = dict(sd_ratio=float(z["gen_e"][:, k].std() / z["real_e"][:, k].std()), share_near_zero=float((abs(z["gen_e"][:, k]) < .01).mean()), truth=float(th[k]), bias=float(z["gen_e"][:, k].mean() - th[k]), relative_bias=float(z["gen_e"][:, k].mean() / th[k] - 1))
tot = [r for r in res["contrast_check"].values()]
json.dump(res, open(f"{OUT}/posthoc.json", "w"), indent=1)
