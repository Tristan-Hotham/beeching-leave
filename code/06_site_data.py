"""Step 6. Web map data: simplified constituency polygons (mapshaper), station points and towns, in data/web/."""
import subprocess
import pandas as pd
import geopandas as gpd
from common import *

WEB = os.path.join(DATA, "web"); os.makedirs(WEB, exist_ok=True)
D = pd.read_csv(f"{DATA}/constituencies.csv")
S = gpd.read_file(f"{SCR}/seats_27700.gpkg")[["code", "geometry"]].to_crs(4326)
r1 = lambda v, k=1: None if pd.isna(v) else round(float(v), k)
region_mean = D.groupby("region")["leave"].mean().round(1).to_dict()
D["p"] = D.apply(lambda r: {"c": r.code, "n": r["name"], "rg": r.region, "la": r.lad_name, "region_mean": region_mean[r.region],
                            "x": r1(r.share_5575 * 100 if pd.notna(r.share_5575) else None), "s55": int(r.st1955), "cl": int(r.closed_5575),
                            "ro": int(r.closed_5575_reopened), "p50": int(r.closed_pre1950), "nr": int(r.nr_today), "uk": r1(r.ukip15),
                            "bx": r1(r.brexit_19) if r.brexit_stood else None, "rf": r1(r.reform24), "lt": r.lost_town_names if isinstance(r.lost_town_names, str) else "",
                            "up": bool(r.unparsed_area)}, axis=1)
S = S.merge(D[["code", "p"]], on="code")
for k in ["c", "n", "rg", "la", "region_mean", "x", "s55", "cl", "ro", "p50", "nr", "uk", "bx", "rf", "lt", "up"]:
    S[k] = S.p.map(lambda d: d[k])
S = S.drop(columns=["p", "code"])
raw = f"{SCR}/seats_4326.geojson"
S.to_file(raw, driver="GeoJSON")
out = f"{WEB}/seats.geojson"
subprocess.run(["mapshaper", raw, "-simplify", "3%", "keep-shapes", "-o", "precision=0.0001", "format=geojson", out], check=True, capture_output=True)
os.remove(raw)

st = pd.read_csv(f"{DATA}/stations.csv", low_memory=False)
feats = []
for _, r in st.iterrows():
    if r.kind == "closed":
        y = int(r.year_closed)
        k = "b" if 1955 <= y <= 1975 else ("e" if y < 1955 else "l")
        p = {"n": r["name"], "y": y, "k": k}
        if r.nr_reopened: p["r"] = 1
        if isinstance(r.link, str): p["w"] = r.link
    else:
        p = {"n": r["name"], "k": "o", "s": {"open_in_1975": "o", "reopened_after_1975": "r", "new_after_1975": "n"}[r.status_1975]}
    feats.append({"type": "Feature", "properties": p, "geometry": {"type": "Point", "coordinates": [round(r.lon, 4), round(r.lat, 4)]}})
jsave({"type": "FeatureCollection", "features": feats}, f"{WEB}/stations.geojson")

T = pd.read_csv(f"{DATA}/towns.csv")
T = T[T.group.isin(["lost", "regained", "kept", "lost_early"])]
tf = []
for _, r in T.iterrows():
    p = {"n": r.bua22, "g": r.group, "c": int(r.n_closed_1955_75)}
    if pd.notna(r.pop2021): p["p"] = int(r.pop2021)
    if isinstance(r.closed_1955_75, str): p["cl"] = r.closed_1955_75[:220]
    tf.append({"type": "Feature", "properties": p, "geometry": {"type": "Point", "coordinates": [round(r.lon, 4), round(r.lat, 4)]}})
jsave({"type": "FeatureCollection", "features": tf}, f"{WEB}/towns.geojson")
for f in os.listdir(WEB):
    print(f, os.path.getsize(f"{WEB}/{f}") // 1024, "KB")
