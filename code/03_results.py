"""Step 3. Assemble data/results.json: every number quoted anywhere (page, paper, blog, collage, README, Reddit post).
Merges the build statistics, the model results and descriptive tables, and checks key facts with asserts."""
import numpy as np
import pandas as pd
from common import *

M = jload(f"{DATA}/results_models.json")
B = jload(f"{SCR}/build_stats.json")
D = pd.read_csv(f"{DATA}/constituencies.csv")
cl = pd.read_csv(f"{SRC}/data/closed_stations.csv")
R = {"build": B, **M}

# closures by year (all listed entries with a year, GB), for the timeline figure
y = cl.year_closed.dropna().astype(int)
R["by_year"] = {str(k): int(v) for k, v in y[(y >= 1900) & (y <= 2000)].value_counts().sort_index().items()}
R["listed"] = {"rows": int(len(cl)), "c5575": int(y.between(1955, 1975).sum()), "pre1950": int((y < 1950).sum()),
               "peak_year": int(y.value_counts().idxmax()), "peak_n": int(y.value_counts().max())}

# regional picture
M_ = D[D.st1955 >= 1].copy()
M_["x"] = M_.share_5575 * 100
reg = M_.groupby("region").agg(seats=("x", "size"), x=("x", "mean"), leave=("leave", "mean")).reset_index().sort_values("x", ascending=False)
R["regions"] = reg.to_dict(orient="records")
R["region_corr"] = float(np.corrcoef(reg.x, reg.leave)[0, 1])
# within-region raw correlations
R["within_region_corr"] = {r: float(g[["x", "leave"]].corr().iloc[0, 1]) for r, g in M_.groupby("region")}

# examples
def ex(df, n=5):
    return [{"name": r["name"], "x": float(r.x), "leave": float(r.leave), "closed": int(r.closed_5575), "st1955": int(r.st1955)} for _, r in df.head(n).iterrows()]
R["examples"] = {
    "most_closed": ex(M_[M_.st1955 >= 10].sort_values(["x", "st1955"], ascending=[False, False])),
    "most_closed_remain": ex(M_[(M_.st1955 >= 8) & (M_.leave < 50)].sort_values("x", ascending=False)),
    "least_closed_leave": ex(M_[(M_.st1955 >= 8)].sort_values(["x", "leave"], ascending=[True, False])),
}
for k in ("Moray", "Central Devon", "Brecon and Radnorshire", "Boston and Skegness", "Clacton", "Dwyfor Meirionnydd"):
    r = D[D.name == k]
    if len(r):
        r = r.iloc[0]
        R.setdefault("named", {})[k] = {"x": float(r.share_5575 * 100), "leave": float(r.leave), "closed": int(r.closed_5575), "st1955": int(r.st1955)}

# convenient headline numbers (per 10 points of closure share and per SD)
m = R["main"]
R["headline"] = {
    "raw_b": R["ladder"]["M1"]["b"], "raw_lo": R["ladder"]["M1"]["lo"], "raw_hi": R["ladder"]["M1"]["hi"],
    "main_b": m["b"], "main_lo": m["lo"], "main_hi": m["hi"], "main_p": m["p"],
    "main_b_sd": m["b_sd"], "main_lo_sd": m["lo_sd"], "main_hi_sd": m["hi_sd"],
    "raw_gap_terciles": R["match"]["naive"], "match_att": R["match"]["att"],
    "share_explained_region": 1 - R["ladder"]["M2"]["b"] / R["ladder"]["M1"]["b"],
    "max_effect_sd": max(abs(R["tost"]["lo90"]), abs(R["tost"]["hi90"])),
}
# full-range contrast: all stations closed vs none (100 points)
R["headline"]["full_range_b"] = m["b"] * 10
R["headline"]["full_range_lo"] = m["lo"] * 10
R["headline"]["full_range_hi"] = m["hi"] * 10

R["headline"]["share_explained_region_pc"] = 100 * R["headline"]["share_explained_region"]
R["ladder"]["M4"]["r2_pc"] = 100 * R["ladder"]["M4"]["r2"]
ks = ["decile", "weighted", "ge3", "england", "cl_county", "cooks", "ctype"]
R["robust_minmax"] = {"min": min(R["robust"][k]["b"] for k in ks), "max": max(R["robust"][k]["b"] for k in ks)}
# robustness summary
rb = R["robust"]
R["robust_summary"] = {"n_checks": len(rb) - 1, "n_sig_pos": sum(1 for v in rb.values() if v["p"] < 0.05 and v["b"] > 0),
                       "n_sig_neg": sum(1 for v in rb.values() if v["p"] < 0.05 and v["b"] < 0)}

# sanity asserts
assert R["n"]["main"] == m["n"]
assert m["lo"] < 0 < m["hi"], "main CI should include zero (as computed)"
assert R["tost"]["equivalent"]
assert R["ladder"]["M1"]["lo"] > 0
assert all(v["p"] >= 0.05 for k, v in R["placebo"].items() if k != "pre1950_raw")
jsave(R, f"{DATA}/results.json", indent=1)
print(json.dumps(R["headline"], indent=1)); print(R["robust_summary"]); print(R["regions"]); print(R["examples"]); print(R.get("named"))
print(R["listed"], R["region_corr"])
