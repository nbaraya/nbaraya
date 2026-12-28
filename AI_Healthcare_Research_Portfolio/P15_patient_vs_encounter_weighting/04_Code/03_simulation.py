"""Simulated controls with known truth. S0: number of encounters unrelated to risk. S1: hidden patient risk raises both encounters and outcome; predictors act alike in everyone.
S2 and S3: as S1, and frequent attenders' risk depends on x1 while other patients' risk depends on x2, so the training weights decide whose risk is learned.
Frequent attenders are 7% of patients with about 21 encounters each in S2 (a small group supplying most encounters), and 20% with about 8 each in S3 (about half of patients with a positive encounter are frequent attenders). Usage: 03_simulation.py [runs]"""
import sys, json
from common import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "05_Results")
def draw(sc, N, r):
    u = r.normal(size=N); z = r.random(N) < (.07 if sc == "S2" else .2)
    if sc == "S0": n = 1+np.minimum(r.poisson(np.exp(-.6+.8*r.normal(size=N))), 30)
    elif sc == "S1": n = 1+np.minimum(r.poisson(np.exp(-.6+.8*u)), 30)
    else: n = 1+np.minimum(r.poisson(np.where(z, 20. if sc == "S2" else 7., .15)*np.exp(.2*u-.02)), 30)
    i = np.repeat(np.arange(N), n); X = r.normal(size=(len(i), 3)); b1, b2 = (np.where(z[i], 1., 0.), np.where(z[i], 0., 1.)) if sc in ("S2", "S3") else (.7, .7)
    eta = -2.6+b1*X[:, 0]+b2*X[:, 1]+(.8*u[i] if sc != "S0" else 0); return i, X, (r.random(len(i)) < expit(eta)).astype(int)
def main(R):
    rows = []; sig = []
    for sc in ("S0", "S1", "S2", "S3"):
        for q in range(R):
            r = np.random.default_rng([15, q, int(sc[1])]); p, X, y = draw(sc, 12000, r); pt, Xt, yt = draw(sc, 12000, r)
            for arm in ("encounter", "equal", "cap2", "one_random"):
                s = Logit().fit(X, y, weights(arm, p, y, q)).predict(Xt); F = Fold(s, pt, yt)
                for pol in ("all", "first"): a, b = F.primary(pol, .1); rows.append((sc, q, arm, pol, a/b, s.mean()/yt.mean(), np.sum((s >= F.tau("all", .1, np.ones(len(F.n), int)))*(F.n[F.i] >= 3))/(.1*len(s))))
            if q < 10 and sc in ("S0", "S1"): sig.append((sc, RandomIntercept().fit(X, y, pid=p).sigma))
    D = pd.DataFrame(rows, columns="scenario run arm policy found pred_obs share3".split()); o = {}
    for sc, g in D.groupby("scenario"):
        o[sc] = {}
        for pol, h in g.groupby("policy"):
            t = h.pivot(index="run", columns="arm", values="found"); o[sc][pol] = {}
            for a in t: e = t[a]-t["encounter"]; o[sc][pol][a] = dict(found=t[a].mean(), diff=e.mean(), mc_ci=[e.mean()-1.96*e.std()/R**.5, e.mean()+1.96*e.std()/R**.5], runs_above_zero=float((e > 0).mean()))
        for a in ("encounter", "equal"): x = g[(g.arm == a) & (g.policy == "all")]; o[sc][a+"_predicted_over_observed"] = x.pred_obs.mean(); o[sc][a+"_share_flags_n3plus"] = x.share3.mean()
    for sc in ("S0", "S1"): v = [b for a, b in sig if a == sc]; o[sc]["random_intercept_sd_fitted"] = dict(mean=float(np.mean(v)), truth=0. if sc == "S0" else .8)
    o["runs"] = R; return o
if __name__ == "__main__":
    o = main(int(sys.argv[1]) if len(sys.argv) > 1 else 100); print(json.dumps(o, indent=1)); json.dump(o, open(f"{OUT}/simulation.json", "w"), indent=1)
