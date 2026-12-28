import pandas as pd, json
R=pd.read_csv("../05_Results/rotation.csv"); g=R.groupby("fold")[["substitution","refit","auroc_native","auroc_sub"]].mean(); e=g.substitution-g.refit
json.dump(dict(excess_mean=e.mean(),excess_range=[e.min(),e.max()],substitution_mean=g.substitution.mean(),refit_mean=g.refit.mean(),auroc_native=g.auroc_native.mean(),auroc_sub=g.auroc_sub.mean()),open("../05_Results/rotation_summary.json","w"),indent=1); print(g.round(4))
