"""Step 1. Build the constituency and town datasets.

Places every closed station (Wikipedia lists, placed by the beeching-cuts study) and every National Rail station into a
2010 Westminster constituency (point in polygon; points up to 2 km offshore go to the nearest seat), counts stations by
period, joins the 2011 census, the Leave estimates, UKIP 2015, Brexit Party 2019 and Reform UK 2024 (mapped from 2024
seat centroids), assigns each seat to the 2013 local authority holding most of its area, and links E&W built-up areas
to the seat containing their centre.

Writes data/constituencies.csv, data/towns.csv, data/stations.csv and SCR/seats_27700.gpkg (for figures and the page).
"""
import warnings
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from common import *

warnings.filterwarnings("ignore")
st = {}

# ---------------------------------------------------------------- boundaries
seats = gpd.read_file(f"{RAW}/wpc2010_gb.json")[["PCON13CD", "PCON13NM", "geometry"]]
seats = seats[seats.PCON13CD.str[0].isin(list("EWS"))].rename(columns={"PCON13CD": "code", "PCON13NM": "seat"})
seats = seats.to_crs(27700)
seats["geometry"] = seats.geometry.buffer(0)
seats["area_km2"] = seats.area / 1e6
rp = seats.representative_point()
seats["cx"], seats["cy"] = rp.x, rp.y
st["n_seats_geo"] = len(seats)

lad = gpd.read_file(f"{RAW}/lad_gb.json")[["LAD13CD", "LAD13NM", "geometry"]]
lad = lad[lad.LAD13CD.str[0].isin(list("EWS"))].to_crs(27700)
lad["geometry"] = lad.geometry.simplify(20).buffer(0)
sim = seats[["code", "geometry"]].copy()
sim["geometry"] = sim.geometry.simplify(20).buffer(0)
ov = gpd.overlay(sim, lad, how="intersection", keep_geom_type=True)
ov["a"] = ov.area
best = ov.sort_values("a", ascending=False).drop_duplicates("code").set_index("code")
seats["lad"] = seats.code.map(best.LAD13CD)
seats["lad_name"] = seats.code.map(best.LAD13NM)
seats["lad_share"] = seats.code.map(best.a) / seats.code.map(sim.set_index("code").area)
st["n_lads"] = int(seats.lad.nunique())
seats.to_file(f"{SCR}/seats_27700.gpkg", driver="GPKG")


def place(df, lon="lon", lat="lat"):
    g = gpd.GeoDataFrame(df.copy(), geometry=gpd.points_from_xy(df[lon], df[lat]), crs=4326).to_crs(27700)
    j = gpd.sjoin(g, seats[["code", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    miss = j.code.isna()
    if miss.any():
        nn = gpd.sjoin_nearest(g[miss], seats[["code", "geometry"]], how="left", max_distance=2000, distance_col="d")
        nn = nn[~nn.index.duplicated()]
        j.loc[miss, "code"] = nn.code
    return j.code.values, g.geometry.x.values, g.geometry.y.values


# ---------------------------------------------------------------- stations
cl = pd.read_csv(f"{SRC}/data/closed_stations.csv")
st["n_closed_rows"] = len(cl)
cl = cl[cl.lat.notna() & cl.year_closed.notna()].copy()
cl["code"], cl["x"], cl["y"] = place(cl)
st["n_closed_placed"] = len(cl)
st["n_closed_in_seat"] = int(cl.code.notna().sum())
cl = cl[cl.code.notna()]
yc = cl.year_closed.astype(int)
op = pd.read_csv(f"{SRC}/data/open_stations.csv")
op["code"], op["x"], op["y"] = place(op)
st["n_open_rows"] = len(op)
st["n_open_in_seat"] = int(op.code.notna().sum())
op = op[op.code.notna()]

# closures of 1955 to 1975 later reversed by a National Rail reopening (station named in an NR station's closed_list_match)
reop_names = set()
for m in op.loc[op.status_1975 == "reopened_after_1975", "closed_list_match"].dropna():
    reop_names.add(re.sub(r"\s*\(\d{4}.*$", "", m).strip())
cl["nr_reopened"] = cl.name.isin(reop_names)
b5575 = yc.between(1955, 1975)
st["n_closed_5575_in_seat"] = int(b5575.sum())
st["n_reopened_5575"] = int((b5575 & cl.nr_reopened).sum())
st["n_closed_pre1950_in_seat"] = int((yc < 1950).sum())
st["n_open1975_in_seat"] = int((op.status_1975 == "open_in_1975").sum())

g = lambda mask: cl[mask].groupby("code").size()
S = pd.DataFrame(index=seats.code)
S["closed_5575"] = g(b5575)
S["closed_6370"] = g(yc.between(1963, 1970))
S["closed_5575_lasting"] = g(b5575 & ~cl.nr_reopened)
S["closed_5575_reopened"] = g(b5575 & cl.nr_reopened)
S["closed_ge1955"] = g(yc >= 1955)
S["closed_ge1950"] = g(yc >= 1950)
S["closed_pre1950"] = g(yc < 1950)
S["closed_2049"] = g(yc.between(1920, 1949))
S["closed_ge1920"] = g(yc >= 1920)
S["closed_5054"] = g(yc.between(1950, 1954))
S["closed_post1975"] = g(yc > 1975)
S["open1975"] = op[op.status_1975 == "open_in_1975"].groupby("code").size()
S["nr_today"] = op.groupby("code").size()
S = S.fillna(0).astype(int)
S["st1955"] = S.closed_ge1955 + S.open1975
S["st1950"] = S.closed_ge1950 + S.open1975
S["st1920"] = S.closed_ge1920 + S.open1975
S["share_5575"] = S.closed_5575 / S.st1955.where(S.st1955 > 0)
S["share_6370"] = S.closed_6370 / S.st1955.where(S.st1955 > 0)
S["share_lasting"] = S.closed_5575_lasting / S.st1955.where(S.st1955 > 0)
S["share_reopened"] = S.closed_5575_reopened / S.st1955.where(S.st1955 > 0)
S["share_pre1950"] = S.closed_pre1950 / (S.closed_pre1950 + S.st1950).where(S.closed_pre1950 + S.st1950 > 0)
S["share_2049"] = S.closed_2049 / S.st1920.where(S.st1920 > 0)
S = S.reset_index()

# ---------------------------------------------------------------- census, Leave, 2019
cen = pd.read_csv(f"{RAW}/census_11.csv")
lv = pd.read_csv(f"{RAW}/leave_votes_west.csv")
bes = pd.read_csv(f"{RAW}/bes_2019.csv")
c = cen.rename(columns={"ons_const_id": "code"})
D = pd.DataFrame({"code": c.code, "name": c.constituency_name, "country": c.country, "region": c.region,
                  "ctype": c.constituency_type, "pop2011": c.population, "density": c.population_density})
D["pct_65plus"] = c[["age_65_to_74", "age_75_to_84", "age_85_to_89", "age_90_plus"]].sum(axis=1)
D["pct_degree"] = c.qual_level_4
D["pct_noqual"] = c.qual_none
nssec = c[["nssechigher_manager", "nssechigher_professional", "nsseclower_manager", "nssecintermediate", "nssecsmall_employer",
           "nsseclower_supervisor", "nssecsemi_routine", "nssecroutine", "nssecnever_worked", "nsseclongterm_unemployed"]]
D["pct_routine"] = (c.nssecsemi_routine + c.nssecroutine) / nssec.sum(axis=1) * 100
D["pct_whitebrit"] = c.ethnicity_white_british
D["pct_foreignborn"] = 100 - c.born_uk
D["pct_social"] = c.house_social
D["pct_manuf"] = c.industry_manufacturing
D["pct_agri"] = c.industry_agriculture
D["pct_mining"] = c.industry_mining
D["pct_sick"] = c.long_term_sick
D["pct_nocar"] = c.cars_none
D["pct_retired"] = c.retired
D = D.merge(lv[["ons_const_id", "figure_to_use", "known_leave_vote", "ch_leave_vote", "party_2016"]].rename(columns={"ons_const_id": "code"}), on="code", how="left")
D["leave"] = D.figure_to_use * 100
D["leave_known"] = D.known_leave_vote.eq("Yes")
D["leave_ch"] = D.ch_leave_vote * 100
bb = bes.rename(columns={"ons_const_id": "code"})[["code", "county", "brexit_19", "con_19", "lab_19", "con_17", "ukip_17", "turnout_19"]]
D = D.merge(bb, on="code", how="left")
D["brexit_stood"] = D.brexit_19.notna() & (D.brexit_19 > 0)

# ---------------------------------------------------------------- UKIP 2015 and Reform UK 2024
cand = pd.read_csv(f"{ELEC}/candidates.csv", low_memory=False)
cont = pd.read_csv(f"{ELEC}/contests.csv", low_memory=False)
cand["election"] = cand.election.astype(str)
cont["election"] = cont.election.astype(str)
k15 = cand[cand.election == "2015"]
ukip = k15[k15.party == "UKIP"].groupby("constituency").share.max()
c15 = cont[cont.election == "2015"].copy()
c15["ukip15"] = c15.constituency.map(ukip).fillna(0.0)
tok = lambda s: " ".join(sorted(norm_name(s).split()))
c15["nn"] = c15.constituency.map(tok)
nm = dict(zip(c15.nn, c15.ukip15))
D["ukip15"] = D.name.map(lambda s: nm.get(tok(s)))
miss = D.ukip15.isna()
st["ukip_name_matched"] = int((~miss).sum())
c15["code"], _, _ = place(c15)
c15u = c15[~c15.nn.isin({tok(s) for s in D.name})].dropna(subset=["code"])
bycode = c15u[~c15u.code.duplicated(keep=False)].set_index("code").ukip15
D.loc[miss, "ukip15"] = D.loc[miss, "code"].map(bycode)
st["ukip_point_matched"] = int((miss & D.ukip15.notna()).sum())

k24 = cand[cand.election == "2024"]
ref = k24[k24.party == "Reform UK"].groupby("constituency").share.max()
c24 = cont[cont.election == "2024"].copy()
c24 = c24[c24.nation.isin(["England", "Wales", "Scotland"])]
c24["reform24"] = c24.constituency.map(ref).fillna(0.0)
c24["code"], c24["x"], c24["y"] = place(c24)
inside = c24.dropna(subset=["code"]).groupby("code").reform24.mean()
D["reform24"] = D.code.map(inside)
D["reform24_method"] = np.where(D.reform24.notna(), "centroid_inside", "nearest")
from scipy.spatial import cKDTree
tr = cKDTree(np.c_[c24.x, c24.y])
pos = seats.set_index("code").loc[D.code, ["cx", "cy"]].values
_, ix = tr.query(pos)
D.loc[D.reform24.isna(), "reform24"] = c24.reform24.values[ix][D.reform24.isna().values]
st["reform_inside"] = int((D.reform24_method == "centroid_inside").sum())

# ---------------------------------------------------------------- distance to a city of 100,000+
tw = pd.read_csv(f"{SRC}/data/towns.csv")
city = tw[(tw.pop2021 >= 100000) | ((tw.country == "Scotland") & tw.bua22.isin(SCOT_CITIES))]
st["n_cities"] = len(city)
cg = gpd.GeoSeries(gpd.points_from_xy(city.lon, city.lat), crs=4326).to_crs(27700)
ct = cKDTree(np.c_[cg.x, cg.y])
d, _ = ct.query(pos)
D["km_city"] = d / 1000

# ---------------------------------------------------------------- assemble
G = seats[["code", "area_km2", "lad", "lad_name", "lad_share", "cx", "cy"]]
D = D.merge(G, on="code", how="inner").merge(S, on="code", how="left")
D["st1955_per_km2"] = D.st1955 / D.area_km2
D["closures_per10k"] = D.closed_5575 / D.pop2011 * 1e4
D["unparsed_area"] = D.county.isin(UNPARSED_COUNTIES)
st["n_seats"] = len(D)

# ---------------------------------------------------------------- towns (E&W built-up areas)
tw["seat_code"], tw["x"], tw["y"] = place(tw)
T = tw[["bua22cd", "bua22", "country", "region", "lat", "lon", "pop2021", "group", "group_1km", "group_3km", "n_closed_all",
        "n_closed_1955_75", "closed_1955_75", "n_open_1975", "n_open_today", "km_to_city100k", "seat_code"]]
T.to_csv(f"{DATA}/towns.csv", index=False)
# share of each seat's built-up-area population (2021) in towns that lost every station
ew = T[T.pop2021.notna() & T.seat_code.notna()]
tot = ew.groupby("seat_code").pop2021.sum()
lost = ew[ew.group == "lost"].groupby("seat_code").pop2021.sum()
D["bua_pop"] = D.code.map(tot)
D["pop_share_lost"] = (D.code.map(lost).fillna(0) / D.bua_pop) * 100
D.loc[D.country == "Scotland", "pop_share_lost"] = np.nan
D["n_lost_towns"] = D.code.map(ew[ew.group == "lost"].groupby("seat_code").size()).fillna(0).astype(int)
D["lost_town_names"] = D.code.map(ew[ew.group == "lost"].sort_values("pop2021", ascending=False).groupby("seat_code").bua22.apply(lambda s: "; ".join(s[:6])))

D = D.drop(columns=["figure_to_use", "ch_leave_vote", "known_leave_vote"])
D.to_csv(f"{DATA}/constituencies.csv", index=False, float_format="%.6g")

# stations file (for the map and the data zip)
a = cl[["name", "link", "company", "year_closed", "reopened_year", "nr_reopened", "lat", "lon", "code"]].copy()
a["kind"] = "closed"
b = op[["stationName", "crsCode", "status_1975", "lat", "lon", "code"]].rename(columns={"stationName": "name"})
b["kind"] = "national_rail"
pd.concat([a, b]).to_csv(f"{DATA}/stations.csv", index=False)
jsave(st, f"{SCR}/build_stats.json", indent=1)
print(st)
print(D[["leave", "share_5575", "share_pre1950", "share_reopened", "st1955", "ukip15", "reform24", "brexit_19", "km_city", "pop_share_lost"]].describe().T)
