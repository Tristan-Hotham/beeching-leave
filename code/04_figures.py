"""Step 4. Figures for the paper (release/paper/f_*.png, 300 dpi) and the blog (release/blog/b_*.png, same images)."""
import shutil
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import statsmodels.formula.api as smf
from common import *

for f in ("SourceSerif4-Regular.ttf", "SourceSerif4-Semibold.ttf", "SourceSerif4-It.ttf", "IBMPlexMono-Regular.ttf"):
    fm.fontManager.addfont(f"{FONTS}/{f}")
INK, MUT, GRID, PAPER = "#22201c", "#6b655c", "#e4ddd0", "#fbf8f2"
RUST, BLUE, ORANGE, GREY = "#a5462b", "#2f6690", "#c8742c", "#b9b2a6"
plt.rcParams.update({"font.family": "Source Serif 4", "font.size": 10.5, "axes.edgecolor": MUT, "axes.labelcolor": INK,
                     "xtick.color": MUT, "ytick.color": MUT, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white", "axes.unicode_minus": False})
R = jload(f"{DATA}/results.json")
D = pd.read_csv(f"{DATA}/constituencies.csv")
D["x"] = D.share_5575 * 100
SEQ = LinearSegmentedColormap.from_list("rust", ["#f6efe4", "#e9c39a", "#d48a57", "#a5462b", "#5e1f12"])
DIV = LinearSegmentedColormap.from_list("lr", ["#1f4e79", "#7ea6c9", "#eeeae2", "#e3a26b", "#9c4a12"])


def save(fig, name, blog=None):
    p = f"{FIG}/f_{name}.png"
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    if blog:
        shutil.copy(p, f"{BLOG}/b_{blog}.png")
    print("saved", p)


# ---------------------------------------------------------------- 1. maps
S = gpd.read_file(f"{SCR}/seats_27700.gpkg")[["code", "geometry"]]
S["geometry"] = S.geometry.simplify(400)
S = S.merge(D[["code", "x", "leave", "st1955"]], on="code")
st = pd.read_csv(f"{DATA}/stations.csv", low_memory=False)
c5 = st[(st.kind == "closed") & st.year_closed.between(1955, 1975)]
g5 = gpd.GeoSeries(gpd.points_from_xy(c5.lon, c5.lat), crs=4326).to_crs(27700)
fig, axs = plt.subplots(1, 2, figsize=(10, 7.6))
for ax, col, cmap, norm, title in ((axs[0], "x", SEQ, plt.Normalize(0, 100), "Share of 1955 stations closed by 1975 (%)"),
                                    (axs[1], "leave", DIV, TwoSlopeNorm(50, 25, 75), "Estimated Leave vote, 2016 (%)")):
    S[S.st1955 == 0].plot(ax=ax, color="#e8e4dc", edgecolor="white", linewidth=0.15, hatch="////") if col == "x" else None
    S[S[col].notna()].plot(ax=ax, column=col, cmap=cmap, norm=norm, edgecolor="white", linewidth=0.15)
    if col == "x":
        ax.scatter(g5.x, g5.y, s=0.6, color=INK, alpha=0.55, linewidths=0)
    ax.set_axis_off(); ax.set_aspect("equal")
    ax.set_xlim(-10000, 670000); ax.set_ylim(0, 1220000)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.035, pad=0.01, aspect=30)
    cb.outline.set_visible(False); cb.ax.tick_params(labelsize=8.5)
    ax.set_title(title, fontsize=11, color=INK, loc="left")
axs[0].text(0.0, -0.17, "Dots: stations closed 1955 to 1975. Hatched: no station in 1955.", transform=axs[0].transAxes, fontsize=8, color=MUT)
save(fig, "maps", "maps")

# ---------------------------------------------------------------- 2. raw vs adjusted binned scatter
M = D[D.st1955 >= 1].copy()
M["ldens"] = np.log(M.density); M["lcity"] = np.log1p(M.km_city); M["lstd"] = np.log(M.st1955_per_km2)
COMP = ["pct_65plus", "pct_degree", "pct_noqual", "pct_routine", "pct_whitebrit", "pct_foreignborn", "pct_social", "pct_manuf", "pct_agri", "pct_mining", "pct_sick"]
RHS = "C(region) + cr(ldens, df=4, constraints='center') + lcity + lstd + " + " + ".join(COMP)
ry = smf.ols(f"leave ~ {RHS}", M).fit().resid
rx = smf.ols(f"x ~ {RHS}", M).fit().resid
M["ry"], M["rx"] = ry + M.leave.mean(), rx + M.x.mean()


def binned(ax, xs, ys, color, nb=20):
    q = pd.qcut(xs.rank(method="first"), nb, labels=False)
    bx, by = xs.groupby(q).mean(), ys.groupby(q).mean()
    ax.scatter(xs, ys, s=7, color=GREY, alpha=0.45, linewidths=0, zorder=1)
    ax.scatter(bx, by, s=34, color=color, edgecolor="white", linewidth=1, zorder=3)
    b = np.polyfit(xs, ys, 1)
    xx = np.linspace(xs.min(), xs.max(), 10)
    ax.plot(xx, np.polyval(b, xx), color=color, lw=2, zorder=2)
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)


fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=False)
binned(axs[0], M.x, M.leave, RUST)
axs[0].set_xlabel("Share of 1955 stations closed 1955 to 1975 (%)"); axs[0].set_ylabel("Estimated Leave vote (%)")
h = R["headline"]
axs[0].set_title(f"Raw: +{h['raw_b']:.2f} points per 10 points of closures", loc="left", fontsize=11)
binned(axs[1], M.rx, M.ry, BLUE)
axs[1].set_xlabel("Closure share, adjusted (%)"); axs[1].set_ylabel("Leave vote, adjusted (%)")
axs[1].set_title(f"After region, density and census: {h['main_b']:+.2f} [{h['main_lo']:.2f}, {h['main_hi']:.2f}]", loc="left", fontsize=11)
fig.text(0.01, -0.03, f"Each grey dot is a constituency (N = {R['main']['n']}); coloured dots are means of 20 equal-sized bins. Right panel: both variables residualised on all controls (Frisch-Waugh-Lovell), means added back.", fontsize=8, color=MUT)
fig.tight_layout()
save(fig, "binscatter", "raw_adjusted")

# ---------------------------------------------------------------- 3. regions
rg = pd.DataFrame(R["regions"])
fig, ax = plt.subplots(figsize=(6.6, 4.6))
ax.scatter(rg.x, rg.leave, s=rg.seats * 2.2, color=RUST, alpha=0.8, edgecolor="white", linewidth=1)
POS = {"East Midlands": (77.3, 58.6, "left"), "Wales": (70.8, 52.0, "left"), "South West": (65.8, 54.4, "center"),
       "Yorkshire and The Humber": (62.6, 57.1, "left"), "Scotland": (63.0, 38.1, "left"), "West Midlands": (57.5, 61.0, "center"),
       "North East": (54.6, 58.0, "right"), "North West": (44.8, 53.7, "left"), "East of England": (37.0, 56.7, "right"),
       "South East": (28.2, 51.7, "left"), "London": (7.6, 40.3, "left")}
for _, r in rg.iterrows():
    px, py, ha = POS[r.region]
    ax.text(px, py, r.region, fontsize=8.5, color=INK, ha=ha, va="center")
ax.set_xlabel("Mean share of 1955 stations closed 1955 to 1975 (%)"); ax.set_ylabel("Mean estimated Leave vote (%)")
ax.set_xlim(-5, 95); ax.set_ylim(34, 64)
ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.set_title("Regions: where the cuts fell hardest and how they voted", loc="left", fontsize=11)
fig.text(0.01, -0.07, "Circle area: seats. London's closures are undercounted (its own Wikipedia list was not parsed).", fontsize=8, color=MUT)
save(fig, "regions", "regions")

# ---------------------------------------------------------------- 4. forest plot (per SD of each exposure)
rows = [("Models (main exposure)", None, None)]
lab = {"M1": "M1 no controls", "M2": "M2 + region", "M3": "M3 + density, city distance, rail density", "M4": "M4 + 2011 census (main)"}
for k in ("M1", "M2", "M3", "M4"):
    rows.append((lab[k], R["ladder"][k], "main" if k == "M4" else "model"))
rows.append(("Placebos and decomposition", None, None))
rows += [("Closures before 1950", R["placebo"]["pre1950"], "placebo"), ("Closures 1920 to 1949", R["placebo"]["interwar"], "placebo"),
         ("Closures later reopened", R["placebo"]["reopened"], "placebo"), ("Lasting closures (with reopened)", R["placebo"]["joint_lasting"], "model")]
rows.append(("Robustness", None, None))
for k in ("known", "parsed", "decile", "ctype", "weighted", "ge3", "england", "cl_county", "cooks", "x_6370", "x_lasting", "x_popshare", "x_per10k"):
    rows.append((R["robust"][k]["label"], R["robust"][k], "model"))
rows.append(("Other outcomes (same controls)", None, None))
for k in ("ukip15", "brexit_19", "reform24"):
    rows.append((R["outcomes"][k]["label"], R["outcomes"][k], "model"))
fig, ax = plt.subplots(figsize=(8.4, 9.4))
y = 0
yt, yl = [], []
for lbl, c, kind in rows:
    if c is None:
        ax.text(-2.75, y, lbl, fontsize=9.5, weight="semibold", color=INK, va="center")
    else:
        col = {"main": RUST, "placebo": BLUE, "model": INK}[kind]
        ax.plot([c["lo_sd"], c["hi_sd"]], [y, y], color=col, lw=1.6)
        ax.scatter([c["b_sd"]], [y], color=col, s=26, zorder=3, edgecolor="white", linewidth=0.8)
        yt.append(y); yl.append(f"{lbl}  (N={c['n']})")
    y -= 1
ax.axvline(0, color=MUT, lw=0.8)
ax.axvspan(-1, 1, color="#f2ece1", zorder=0)
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=8.5)
ax.set_xlim(-2.8, 3.8)
ax.set_xlabel("Change in vote share (points) per standard deviation of the exposure, 95% CI")
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.text(0, 1.2, "shaded: smaller than the pre-set smallest effect of interest (1 point)", ha="center", fontsize=8, color=MUT)
save(fig, "forest", "forest")

# ---------------------------------------------------------------- 5. timeline of closures
by = {int(k): v for k, v in R["by_year"].items()}
yrs = np.arange(1900, 2001)
vals = np.array([by.get(int(t), 0) for t in yrs])
fig, ax = plt.subplots(figsize=(9, 3.4))
cols = [RUST if 1955 <= t <= 1975 else (BLUE if t < 1950 else GREY) for t in yrs]
ax.bar(yrs, vals, color=cols, width=0.82)
ax.set_ylabel("Stations closed"); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.text(1964, R["listed"]["peak_n"] + 12, f"1964: {R['listed']['peak_n']}", ha="center", fontsize=9, color=INK)
ax.text(1905, max(vals) * 0.8, "Placebo period: before 1950", color=BLUE, fontsize=9)
ax.text(1977, max(vals) * 0.8, "Beeching era: 1955 to 1975", color=RUST, fontsize=9)
ax.set_xlim(1899, 2001)
save(fig, "timeline", "timeline")

# ---------------------------------------------------------------- 6. towns
TW = R["towns"]
items = [("Lost every station 1955 to 1975", "lost"), ("Lost every station before 1955 (placebo)", "lost_early"), ("Lost all, later regained one", "regained")]
fig, axs = plt.subplots(1, 3, figsize=(10, 2.9), sharey=True)
for ax, (y_, ttl) in zip(axs, (("leave", "Leave 2016"), ("ukip15", "UKIP 2015"), ("reform24", "Reform UK 2024"))):
    for i, (lbl, k) in enumerate(items):
        c = TW[f"{k}_{y_}"]
        col = RUST if k == "lost" else BLUE
        ax.plot([c["lo"], c["hi"]], [-i, -i], color=col, lw=1.6)
        ax.scatter([c["b"]], [-i], color=col, s=26, zorder=3, edgecolor="white")
        r0 = c["raw"]
        ax.scatter([r0["b"]], [-i - 0.22], marker="x", color=MUT, s=18)
    ax.axvline(0, color=MUT, lw=0.8); ax.set_title(ttl, fontsize=10, loc="left")
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
axs[0].set_yticks([0, -1, -2]); axs[0].set_yticklabels([f"{l}\n({TW[k + '_leave']['n_treat']} towns)" for l, k in items], fontsize=8.5)
axs[1].set_xlabel("Difference from towns that kept a station (points), 95% CI;  x = no controls")
for a in axs: a.tick_params(axis="y", length=0)
save(fig, "towns", "towns")

# ---------------------------------------------------------------- 7. confounding: closure share and Leave by density decile
dd = pd.DataFrame(R["by_density_decile"])
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.plot(dd.dens_dec + 1, dd.x, color=RUST, marker="o", lw=2, label="Closure share 1955 to 1975 (%)")
ax.plot(dd.dens_dec + 1, dd.leave, color=BLUE, marker="o", lw=2, label="Estimated Leave (%)")
ax.text(1.1, dd.x.iloc[0] + 3, "Closure share (%)", color=RUST, fontsize=9)
ax.text(1.1, dd.leave.iloc[0] - 5, "Leave (%)", color=BLUE, fontsize=9)
ax.set_xlabel("Population density decile (1 = sparsest)"); ax.set_xticks(range(1, 11))
ax.set_ylim(0, 100); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
save(fig, "density", None)

# ---------------------------------------------------------------- 8. matching balance
bal = R["match"]["balance"]
names = {"ldens": "log density", "lcity": "log km to city", "lstd": "log 1955 stations per km2", "pct_65plus": "% 65+", "pct_degree": "% degree",
         "pct_noqual": "% no qualifications", "pct_routine": "% routine jobs", "pct_whitebrit": "% white British", "pct_foreignborn": "% born abroad",
         "pct_social": "% social rent", "pct_manuf": "% manufacturing", "pct_agri": "% agriculture", "pct_mining": "% mining", "pct_sick": "% long-term sick"}
fig, ax = plt.subplots(figsize=(6, 4.6))
ks = list(bal)
for i, k in enumerate(ks):
    ax.plot([bal[k]["before"], bal[k]["after"]], [-i, -i], color=GRID, lw=1)
    ax.scatter(bal[k]["before"], -i, color=GREY, s=22, label="before" if i == 0 else None)
    ax.scatter(bal[k]["after"], -i, color=RUST, s=22, label="after matching" if i == 0 else None)
ax.set_yticks([-i for i in range(len(ks))]); ax.set_yticklabels([names[k] for k in ks], fontsize=8.5)
ax.axvline(0, color=MUT, lw=0.8); ax.axvspan(-0.1, 0.1, color="#f2ece1", zorder=0)
ax.set_xlabel("Standardised mean difference, top vs bottom third of closures"); ax.legend(frameon=False, fontsize=8.5, loc="lower right")
ax.tick_params(axis="y", length=0)
save(fig, "balance", None)
