"""derived.py results_dir : regroups saved results (no new analysis) into derived.json for the manuscript tokens."""
import sys, json, pandas as pd, numpy as np
R = sys.argv[1]; c = pd.read_csv(f"{R}/coverage_by_contrast.csv"); f = pd.read_csv(f"{R}/family_coverage.csv"); m = pd.read_csv(f"{R}/mse_decomposition.csv"); d = pd.read_csv(f"{R}/diagnostic.csv"); r = json.load(open(f"{R}/results.json"))
o = dict(primary={}, primary5={}, family={}, neff={}, rare={}, null={}, diag={}, htn50={})
q = c[(c.contrast == "dm|obese")]
for x in q.itertuples():
    if x.ratio == 1000 or x.n == 1000: o["primary"].setdefault(x.generator, {}).setdefault(str(x.n), {}).setdefault(x.method, {})[str(x.ratio)] = dict(est=x.coverage, ci=[x.lo, x.hi], width=x.median_width, reject=x.reject_zero, bias=x.bias, sd=x.sd, se_ratio=x.se_ratio, reps=x.replicates)
for x in f[f.ratio == 1000].itertuples():
    o["family"].setdefault(x.generator, {}).setdefault(str(x.n), {}).setdefault(x.method, {})[x.family] = dict(mean=x.mean_coverage, ci=[x.lo, x.hi], below90=round(x.share_below_90 * x.contrasts), contrasts=x.contrasts, min=x.min_coverage, worst=x.worst, reps=x.replicates)
for con, k in (("dm|obese", "primary"), ("htn|obese@age_lt50", "htn50")):
    for x in m[(m.contrast == con)].itertuples(): o["neff"].setdefault(k, {}).setdefault(x.generator, {}).setdefault(str(x.n), {})[str(x.ratio)] = dict(n_eff=x.n_eff, bias=x.bias, mse_ratio=x.mse / x.mse_real)
for con, k in (("macro|dm", "rare"), ("htn|arm", "null")):
    for x in c[(c.contrast == con) & (c.n == 1000)].itertuples(): o[k].setdefault(x.generator, {}).setdefault(x.method, {})[str(x.ratio)] = dict(est=x.coverage, ci=[x.lo, x.hi], reject=x.reject_zero)
for x in c[(c.contrast == "htn|obese@age_lt50") & (c.ratio == 1000)].itertuples(): o["htn50"].setdefault(x.generator, {}).setdefault(str(x.n), {})[x.method] = dict(est=x.coverage, ci=[x.lo, x.hi], truth=x.truth, bias=x.bias)
for x in d.itertuples(): o["diag"].setdefault(x.generator, {}).setdefault(str(x.n), {})[x.family] = dict(d2=x.d2_mean, d2_range=[x.d2_p10, x.d2_p90], safe=x.flagged_safe, neff=x.implied_n_eff, predicted=x.predicted_coverage, observed=x.observed_coverage)
flex = c[c.generator.isin(["cart", "arf"]) & (c.method == "ratio") & c.family.isin(["panel", "subgroup"])]
o["flexible_ratio"] = dict(min=float(flex.coverage.min()), cells=len(flex), min_r1000=float(flex[flex.ratio == 1000].coverage.min()))
w = o["primary"]["cart"]["1000"]; o["label_extra_width_cart"] = w["label"]["1000"]["width"] / w["ratio"]["1000"]["width"] - 1; o["real_width"] = w["real"]["1000"]["width"]; o["naive_width_fraction"] = w["naive"]["1000"]["width"] / w["real"]["1000"]["width"]
dd = d[d.generator != "saturated"]; s = dd[(dd.d2_mean <= .25)]; o["diag_summary"] = dict(conditions=len(dd), safe=len(s), safe_ok=int((s.observed_coverage >= .925).sum()), unsafe=len(dd) - len(s), unsafe_bad=int((dd[dd.d2_mean > .25].observed_coverage < .925).sum()), mae=r["diagnostic_summary"]["mean_abs_error"], max=r["diagnostic_summary"]["max_abs_error"], rho=r["diagnostic_summary"]["spearman"])
z = r["numeric_sensitivity"]; v = {k: x["ratio_100"][0] for k, x in z.items()}; k = min(v, key=v.get)
o["numeric"] = dict(contrasts=len(v), below90=sum(x < .9 for x in v.values()), min=v[k], worst=k, worst_bias=z[k]["bias"], worst_truth=z[k]["truth"], primary={a: dict(est=z["dm|obese"][a][0], ci=z["dm|obese"][a][1:]) for a in ("naive_100", "ratio_1", "ratio_100")})
und = c[c.family.isin(["panel", "subgroup", "rare", "null"])]; o["max_undefined"] = float(und.undefined.max()); o["max_undefined_n1000"] = float(und[(und.n >= 1000)].undefined.max())
o["cpu_minutes"] = sum(r["cpu_seconds"].values()) / 60; o["decomp"] = r["decomposition"]
json.dump(o, open(f"{R}/derived.json", "w"), indent=1, default=float)
print({k: o[k] for k in ("flexible_ratio", "label_extra_width_cart", "naive_width_fraction", "diag_summary", "numeric", "max_undefined", "max_undefined_n1000", "cpu_minutes")})
