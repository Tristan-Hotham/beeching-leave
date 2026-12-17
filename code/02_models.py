"""Step 2. The pre-registered models (NOTES.md section 0), robustness, placebos, matching and the town design.

Reads data/constituencies.csv and data/towns.csv; writes data/results_models.json (merged into results.json by step 3)
and data/model_tables.json (full coefficient tables for the paper appendix).
"""
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from common import *

warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
D0 = pd.read_csv(f"{DATA}/constituencies.csv")
D0["x"] = D0.share_5575 * 100
D0["x_pre1950"] = D0.share_pre1950 * 100
D0["x_2049"] = D0.share_2049 * 100
D0["x_reop"] = D0.share_reopened * 100
D0["x_6370"] = D0.share_6370 * 100
D0["x_lasting"] = D0.share_lasting * 100
D0["x_per10k"] = np.log1p(D0.closures_per10k)
D0["x_popshare"] = D0.pop_share_lost
D0["ldens"] = np.log(D0.density)
D0["lcity"] = np.log1p(D0.km_city)
D0["lstd"] = np.log(D0.st1955_per_km2.where(D0.st1955 > 0))
D0["county_seat"] = (D0.ctype == "County").astype(int)
D0["dens_dec"] = pd.qcut(D0.density, 10, labels=False)
D0["n1955"] = D0.st1955

COMP = ["pct_65plus", "pct_degree", "pct_noqual", "pct_routine", "pct_whitebrit", "pct_foreignborn", "pct_social",
        "pct_manuf", "pct_agri", "pct_mining", "pct_sick"]
RUR = "cr(ldens, df=4, constraints='center') + lcity + lstd"
FULL = f"C(region) + {RUR} + " + " + ".join(COMP)
MAIN = D0[(D0.st1955 >= 1)].copy()
R = {"n": {"seats_all": int(len(D0)), "main": int(len(MAIN)), "no_station_1955": int((D0.st1955 == 0).sum()),
           "lads": int(MAIN.lad.nunique()), "regions": int(MAIN.region.nunique())}}
TAB = {}


def fit(formula, data, cluster="lad", weights=None):
    d = data.copy()
    cols = [c for c in d.columns if c in formula or c == cluster]
    if weights is not None:
        m = smf.wls(formula, d, weights=d[weights])
    else:
        m = smf.ols(formula, d)
    # drop rows with missing values the same way patsy does, then cluster
    res0 = m.fit()
    idx = res0.model.data.row_labels
    g = pd.factorize(d.loc[idx, cluster])[0]
    return m.fit(cov_type="cluster", cov_kwds={"groups": g}), len(idx), len(np.unique(g))


def coef(res, n, ng, var="x", scale=10.0, sd=None):
    b, se = res.params[var], res.bse[var]
    q = stats.t.ppf(0.975, ng - 1)
    out = {"b": b * scale, "se": se * scale, "lo": (b - q * se) * scale, "hi": (b + q * se) * scale,
           "p": float(2 * stats.t.sf(abs(b / se), ng - 1)), "n": int(n), "clusters": int(ng), "r2": float(res.rsquared)}
    if sd is not None:
        out.update(b_sd=b * sd, lo_sd=(b - q * se) * sd, hi_sd=(b + q * se) * sd)
    return out


def table(res, name, keep=None):
    rows = []
    for k in res.params.index:
        if keep and not any(k.startswith(p) for p in keep):
            continue
        rows.append({"term": k, "b": float(res.params[k]), "se": float(res.bse[k]), "p": float(res.pvalues[k])})
    TAB[name] = {"rows": rows, "n": int(res.nobs), "r2": float(res.rsquared), "r2_adj": float(res.rsquared_adj)}


SDX = float(MAIN.x.std())
R["sd"] = {"x": SDX, "leave": float(MAIN.leave.std()), "x_pre1950": float(MAIN.x_pre1950.std()), "x_reop": float(MAIN.x_reop.std())}
R["desc"] = {
    "leave_mean": float(MAIN.leave.mean()), "x_mean": float(MAIN.x.mean()), "x_median": float(MAIN.x.median()),
    "st1955_total": int(D0.st1955.sum()), "closed_5575_total": int(D0.closed_5575.sum()),
    "closed_pre1950_total": int(D0.closed_pre1950.sum()), "reopened_total": int(D0.closed_5575_reopened.sum()),
    "seats_all_closed": int((MAIN.x == 100).sum()), "seats_none_closed": int((MAIN.x == 0).sum()),
    "seats_half_plus": int((MAIN.x >= 50).sum()),
}

# ---------------------------------------------------------------- correlates of the exposure (how confounded is it?)
R["corr_x"] = {v: float(MAIN[["x", v]].corr().iloc[0, 1]) for v in ["ldens", "lcity", "pct_65plus", "pct_degree", "pct_agri", "pct_whitebrit", "pct_routine", "lstd"]}
dd = MAIN.groupby("dens_dec").agg(x=("x", "mean"), leave=("leave", "mean"), dens=("density", "median"), n=("x", "size")).reset_index()
R["by_density_decile"] = dd.to_dict(orient="records")
MAIN["x_q"] = pd.qcut(MAIN.x.rank(method="first"), 5, labels=False)
qq = MAIN.groupby("x_q").agg(x=("x", "mean"), leave=("leave", "mean"), dens=("density", "median"), n=("x", "size"),
                             deg=("pct_degree", "mean"), age=("pct_65plus", "mean")).reset_index()
R["by_x_quintile"] = qq.to_dict(orient="records")

# ---------------------------------------------------------------- model ladder (M4 = pre-registered main)
L = {}
for name, rhs in (("M1", "x"), ("M2", "x + C(region)"), ("M3", f"x + C(region) + {RUR}"), ("M4", f"x + {FULL}")):
    res, n, ng = fit(f"leave ~ {rhs}", MAIN)
    L[name] = coef(res, n, ng, sd=SDX)
    table(res, name, keep=["x", "cr(", "lcity", "lstd"] + COMP)
    if name == "M4":
        MAINRES = res
R["ladder"] = L
R["main"] = L["M4"]

# equivalence test (TOST, SESOI = 1 point of Leave per SD of the exposure)
b, se = MAINRES.params["x"] * SDX, MAINRES.bse["x"] * SDX
ng = L["M4"]["clusters"]
q90 = stats.t.ppf(0.95, ng - 1)
p_lo = stats.t.sf((b + 1) / se, ng - 1)
p_hi = stats.t.cdf((b - 1) / se, ng - 1)
R["tost"] = {"sesoi": 1.0, "lo90": b - q90 * se, "hi90": b + q90 * se, "p": float(max(p_lo, p_hi)),
             "equivalent": bool(max(p_lo, p_hi) < 0.05)}

# Oster (2019) delta for beta = 0 with Rmax = 1.3 R2(full), short model = bivariate (and region-only)
def oster(short, full, rmax_mult=1.3):
    b0, r0 = short["b"] / 10, short["r2"]
    b1, r1 = full["b"] / 10, full["r2"]
    rmax = min(1.0, rmax_mult * r1)
    if (b0 - b1) == 0 or (rmax - r1) == 0:
        return None
    return float(b1 * (r1 - r0) / ((b0 - b1) * (rmax - r1)))
R["oster"] = {"delta_vs_M1": oster(L["M1"], L["M4"]), "delta_vs_M2": oster(L["M2"], L["M4"]),
              "bstar_delta1": None}
# bias-adjusted beta at delta = 1 (approximation in Oster 2019, eq. for beta*)
b0, r0, b1, r1 = L["M1"]["b"], L["M1"]["r2"], L["M4"]["b"], L["M4"]["r2"]
R["oster"]["bstar_delta1"] = float(b1 - (b0 - b1) * (min(1, 1.3 * r1) - r1) / (r1 - r0))

# ---------------------------------------------------------------- placebos
P = {}
res, n, ng = fit(f"leave ~ x_pre1950 + {FULL}", MAIN[MAIN.x_pre1950.notna()])
P["pre1950"] = coef(res, n, ng, "x_pre1950", sd=R["sd"]["x_pre1950"])
res, n, ng = fit(f"leave ~ x + x_pre1950 + {FULL}", MAIN[MAIN.x_pre1950.notna()])
P["joint_x"] = coef(res, n, ng, "x", sd=SDX)
P["joint_pre1950"] = coef(res, n, ng, "x_pre1950", sd=R["sd"]["x_pre1950"])
res, n, ng = fit(f"leave ~ x_2049 + {FULL}", MAIN[MAIN.x_2049.notna()])
P["interwar"] = coef(res, n, ng, "x_2049", sd=float(MAIN.x_2049.std()))
res, n, ng = fit(f"leave ~ x_reop + {FULL}", MAIN)
P["reopened"] = coef(res, n, ng, "x_reop", sd=R["sd"]["x_reop"])
res, n, ng = fit(f"leave ~ x_lasting + x_reop + {FULL}", MAIN)
P["joint_lasting"] = coef(res, n, ng, "x_lasting", sd=float(MAIN.x_lasting.std()))
P["joint_reop"] = coef(res, n, ng, "x_reop", sd=R["sd"]["x_reop"])
# bivariate pre-1950 (to show it carries the same raw rural gradient)
res, n, ng = fit("leave ~ x_pre1950", MAIN[MAIN.x_pre1950.notna()])
P["pre1950_raw"] = coef(res, n, ng, "x_pre1950", sd=R["sd"]["x_pre1950"])
R["placebo"] = P

# ---------------------------------------------------------------- robustness (planned)
RB = {}
def rb(key, label, formula, data, var="x", weights=None, cluster="lad", sd=None):
    res, n, ng = fit(formula, data, cluster=cluster, weights=weights)
    c = coef(res, n, ng, var, sd=sd if sd is not None else float(data[var].std()))
    c["label"] = label
    RB[key] = c

rb("main", "Main specification (M4)", f"leave ~ x + {FULL}", MAIN)
rb("known", "Counted ward results only", f"leave ~ x + {FULL}", MAIN[MAIN.leave_known])
rb("parsed", "Drop areas with unparsed station lists", f"leave ~ x + {FULL}", MAIN[~MAIN.unparsed_area])
rb("decile", "Density decile fixed effects", f"leave ~ x + C(region) + C(dens_dec) + lcity + lstd + " + " + ".join(COMP), MAIN)
rb("ctype", "Add borough/county seat type", f"leave ~ x + county_seat + {FULL}", MAIN)
rb("weighted", "Weighted by stations in 1955", f"leave ~ x + {FULL}", MAIN, weights="n1955")
rb("ge3", "Seats with 3+ stations in 1955", f"leave ~ x + {FULL}", MAIN[MAIN.st1955 >= 3])
rb("england", "England only", f"leave ~ x + {FULL}", MAIN[MAIN.country == "England"])
rb("cl_county", "Cluster by historic county", f"leave ~ x + {FULL}", MAIN, cluster="county")
rb("x_6370", "Exposure: closures 1963 to 1970 only", f"leave ~ x_6370 + {FULL}", MAIN, var="x_6370")
rb("x_lasting", "Exposure: lasting closures only", f"leave ~ x_lasting + {FULL}", MAIN, var="x_lasting")
rb("x_per10k", "Exposure: log(1 + closures per 10,000 people)", f"leave ~ x_per10k + {FULL}", D0.assign(lstd=np.log(D0.st1955_per_km2 + 0.001)), var="x_per10k")
EW = MAIN[MAIN.x_popshare.notna()]
rb("x_popshare", "Exposure: share of town population in towns that lost all stations (E&W)", f"leave ~ x_popshare + {FULL}", EW, var="x_popshare")
# Cook's distance: drop the top 1%
infl = MAINRES.get_influence().cooks_distance[0]
idx = MAINRES.model.data.row_labels
cut = np.quantile(infl, 0.99)
keep = idx[infl <= cut]
rb("cooks", "Drop top 1% Cook's distance", f"leave ~ x + {FULL}", MAIN.loc[keep])
for k in RB:
    if k.startswith("x_"):
        RB[k]["per"] = "per SD"
R["robust"] = RB

# leave-one-region-out
LORO = {}
for r in sorted(MAIN.region.unique()):
    res, n, ng = fit(f"leave ~ x + {FULL}", MAIN[MAIN.region != r])
    LORO[r] = coef(res, n, ng, sd=SDX)
R["loro"] = LORO
R["loro_range"] = {"min": min(v["b"] for v in LORO.values()), "max": max(v["b"] for v in LORO.values()),
                   "n_sig": int(sum(v["p"] < 0.05 for v in LORO.values()))}

# ---------------------------------------------------------------- other outcomes
O = {}
for y, lab, dat in (("ukip15", "UKIP 2015", MAIN), ("brexit_19", "Brexit Party 2019 (seats contested)", MAIN[MAIN.brexit_stood]),
                    ("reform24", "Reform UK 2024 (approximate)", MAIN), ("leave_ch", "Leave, Hanretty model only", MAIN)):
    res, n, ng = fit(f"{y} ~ x + {FULL}", dat)
    c = coef(res, n, ng, sd=SDX)
    c["label"] = lab
    c["mean"] = float(dat[y].mean())
    res1, n1, ng1 = fit(f"{y} ~ x", dat)
    c["raw"] = coef(res1, n1, ng1, sd=SDX)
    res2, n2, ng2 = fit(f"{y} ~ x_pre1950 + {FULL}", dat[dat.x_pre1950.notna()])
    c["placebo_pre1950"] = coef(res2, n2, ng2, "x_pre1950", sd=R["sd"]["x_pre1950"])
    O[y] = c
R["outcomes"] = O

# ---------------------------------------------------------------- matched comparison: top vs bottom third of exposure
Z = MAIN.dropna(subset=["x", "lstd"]).copy()
t1, t2 = Z.x.quantile([1 / 3, 2 / 3])
Z["treat"] = np.where(Z.x >= t2, 1, np.where(Z.x <= t1, 0, np.nan))
Z = Z[Z.treat.notna()]
MV = ["ldens", "lcity", "lstd"] + COMP
S = Z[MV].std()
Xs = (Z[MV] - Z[MV].mean()) / S
VI = np.linalg.pinv(np.cov(Xs.T.values))
tr, co = Z[Z.treat == 1], Z[Z.treat == 0]
pairs = []
for i, r in tr.iterrows():
    c = co[co.region == r.region]
    if len(c) == 0:
        continue
    dx = Xs.loc[c.index].values - Xs.loc[i].values
    d2 = np.einsum("ij,jk,ik->i", dx, VI, dx)
    pairs.append((i, c.index[int(np.argmin(d2))], float(np.sqrt(d2.min()))))
pt = np.array([p[0] for p in pairs]); pc = np.array([p[1] for p in pairs])
# bias correction (Abadie and Imbens 2011): regress Y on covariates among controls
bc = smf.ols("leave ~ " + " + ".join(MV), co).fit()
mu_t = bc.predict(Z.loc[pt]).values; mu_c = bc.predict(Z.loc[pc]).values
diff = Z.loc[pt, "leave"].values - Z.loc[pc, "leave"].values
diff_bc = diff - (mu_t - mu_c)
boots = []
for _ in range(2000):
    s = rng.integers(0, len(diff_bc), len(diff_bc))
    boots.append(diff_bc[s].mean())
smd = lambda a, b, v: float((a[v].mean() - b[v].mean()) / np.sqrt((a[v].var() + b[v].var()) / 2))
R["match"] = {"n_treated": int(len(tr)), "n_control_pool": int(len(co)), "n_pairs": len(pairs),
              "n_controls_used": int(len(set(pc))), "cut_low": float(t1), "cut_high": float(t2),
              "x_treated": float(tr.x.mean()), "x_control": float(Z.loc[pc, "x"].mean()),
              "att_raw": float(diff.mean()), "att": float(diff_bc.mean()),
              "lo": float(np.percentile(boots, 2.5)), "hi": float(np.percentile(boots, 97.5)),
              "naive": float(tr.leave.mean() - co.leave.mean()),
              "balance": {v: {"before": smd(tr, co, v), "after": smd(Z.loc[pt], Z.loc[pc], v)} for v in MV}}
R["match"]["max_abs_smd_before"] = max(abs(v["before"]) for v in R["match"]["balance"].values())
R["match"]["max_abs_smd_after"] = max(abs(v["after"]) for v in R["match"]["balance"].values())

# ---------------------------------------------------------------- town design (E&W built-up areas with a station in 1955)
T = pd.read_csv(f"{DATA}/towns.csv")
T = T[T.pop2021.between(2000, 100000) & T.seat_code.notna()]
T = T.merge(D0[["code", "leave", "ukip15", "reform24", "ldens", "lcity", "lad", "region"] + COMP].rename(columns={"code": "seat_code", "region": "seat_region"}), on="seat_code")
T["lpop"] = np.log(T.pop2021)
T["ltc"] = np.log1p(T.km_to_city100k)
TF = "lpop + I(lpop**2) + C(region) + ltc + cr(ldens, df=4, constraints='center') + lcity + " + " + ".join(COMP)
TW = {}
for key, grp in (("lost", "lost"), ("lost_early", "lost_early"), ("regained", "regained")):
    d = T[T.group.isin([grp, "kept"])].copy()
    d["treat"] = (d.group == grp).astype(int)
    for y in ("leave", "ukip15", "reform24"):
        res, n, ng = fit(f"{y} ~ treat + {TF}", d, cluster="seat_code")
        c = coef(res, n, ng, "treat", scale=1.0)
        c["n_treat"] = int(d.treat.sum()); c["n_kept"] = int((1 - d.treat).sum())
        res0, n0, ng0 = fit(f"{y} ~ treat + lpop + I(lpop**2) + C(region)", d, cluster="seat_code")
        c["size_region_only"] = coef(res0, n0, ng0, "treat", scale=1.0)
        res1, n1, ng1 = fit(f"{y} ~ treat", d, cluster="seat_code")
        c["raw"] = coef(res1, n1, ng1, "treat", scale=1.0)
        TW[f"{key}_{y}"] = c
# nearest-neighbour match on population within region (lost vs kept), outcome Leave
d = T[T.group.isin(["lost", "kept"])].copy()
mp = []
for i, r in d[d.group == "lost"].iterrows():
    c = d[(d.group == "kept") & (d.region == r.region) & (d.seat_code != r.seat_code)]
    if len(c):
        j = (c.lpop - r.lpop).abs().idxmin()
        mp.append(r.leave - c.loc[j, "leave"])
mp = np.array(mp)
bt = [mp[rng.integers(0, len(mp), len(mp))].mean() for _ in range(2000)]
TW["nn_pop_leave"] = {"b": float(mp.mean()), "lo": float(np.percentile(bt, 2.5)), "hi": float(np.percentile(bt, 97.5)), "n": int(len(mp))}
TW["counts"] = {g: int((T.group == g).sum()) for g in ["lost", "kept", "regained", "lost_early", "lost_late"]}
TW["n_towns_with_seat"] = int(len(T))
R["towns"] = TW

# ---------------------------------------------------------------- added at independent review (exploratory, not in the plan)
RV = {}
# (a) controls that are plausibly fixed before the closures only: region, distance to a city, 1955 network density
res, n, ng = fit("leave ~ x + C(region) + lcity + lstd", MAIN)
RV["pretreat"] = coef(res, n, ng, sd=SDX)
# (b) Conley (1999) spatial HAC standard errors for M4, uniform kernel at 50 km and 100 km
Xm = MAINRES.model.exog; e = MAINRES.resid.values; ix = list(MAINRES.model.exog_names).index("x")
xy = MAIN.loc[MAINRES.model.data.row_labels, ["cx", "cy"]].values
dist = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))
bread = np.linalg.inv(Xm.T @ Xm); u = Xm * e[:, None]
for km in (50, 100):
    K = (dist <= km * 1000).astype(float)
    V = bread @ (u.T @ K @ u) @ bread
    se = float(np.sqrt(V[ix, ix])); b = float(MAINRES.params["x"])
    RV[f"conley{km}"] = {"b": b * 10, "se": se * 10, "lo": (b - 1.96 * se) * 10, "hi": (b + 1.96 * se) * 10,
                         "p": float(2 * stats.norm.sf(abs(b / se))), "n": int(len(e))}
# (c) power: minimum detectable effect (two-sided 5%, 80% power) per SD and per 10 points, main model
se_sd = L["M4"]["se"] / 10 * SDX
q = stats.t.ppf(0.975, L["M4"]["clusters"] - 1) + stats.t.ppf(0.80, L["M4"]["clusters"] - 1)
RV["mde80_sd"] = float(q * se_sd); RV["mde80_10"] = float(q * L["M4"]["se"])
RV["mde80_sd_share_of_sd_leave"] = float(q * se_sd / R["sd"]["leave"] * 100)
R["review"] = RV
print("REVIEW", {k: (round(v["b"], 3), round(v["lo"], 3), round(v["hi"], 3), round(v["p"], 3)) if isinstance(v, dict) else round(v, 3) for k, v in RV.items()})

jsave(R, f"{DATA}/results_models.json", indent=1)
jsave(TAB, f"{DATA}/model_tables.json", indent=1)
pr = lambda k, c: print(f"{k:28s} b={c['b']:+.3f} [{c['lo']:+.3f},{c['hi']:+.3f}] p={c['p']:.3f} n={c['n']}")
for k, c in L.items(): pr(k, c)
print("TOST", R["tost"]); print("Oster", R["oster"])
for k, c in P.items(): pr("placebo " + k, c)
for k, c in RB.items(): pr(k, c)
print("LORO", R["loro_range"])
for k, c in O.items(): pr(k, c); pr("   raw", c["raw"]); pr("   pre1950", c["placebo_pre1950"])
print("match", {k: v for k, v in R["match"].items() if k != "balance"})
for k, c in TW.items():
    if isinstance(c, dict) and "b" in c: print(k, round(c["b"], 3), round(c["lo"], 3), round(c["hi"], 3), c.get("n"), c.get("n_treat"))
