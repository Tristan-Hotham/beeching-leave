"""Step 8. header.png, the 1200 x 630 social card."""
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from common import *

for f in ("SourceSerif4-Regular.ttf", "IBMPlexMono-Regular.ttf", "FrauncesVar.ttf"):
    fm.fontManager.addfont(f"{FONTS}/{f}")
DISP = fm.FontProperties(fname=f"{FONTS}/FrauncesVar.ttf", weight="black")
MONO = fm.FontProperties(fname=f"{FONTS}/IBMPlexMono-Regular.ttf")
plt.rcParams.update({"font.family": "Source Serif 4"})
INK, MUT, PAPER, RUST, BLUE = "#22201c", "#6b655c", "#fbf8f2", "#a5462b", "#2f6690"
SEQ = LinearSegmentedColormap.from_list("rust", ["#f6efe4", "#e9c39a", "#d48a57", "#a5462b", "#5e1f12"])
R = jload(f"{DATA}/results.json")
D = pd.read_csv(f"{DATA}/constituencies.csv"); D["x"] = D.share_5575 * 100
S = gpd.read_file(f"{SCR}/seats_27700.gpkg")[["code", "geometry"]]
S["geometry"] = S.geometry.simplify(800)
S = S.merge(D[["code", "x", "st1955"]], on="code")
fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor=PAPER)
ax = fig.add_axes([0.60, 0.02, 0.38, 0.96])
S[S.st1955 == 0].plot(ax=ax, color="#e3dfd7", edgecolor="white", linewidth=0.2)
S[S.x.notna()].plot(ax=ax, column="x", cmap=SEQ, vmin=0, vmax=100, edgecolor="white", linewidth=0.2)
ax.set_xlim(-10000, 670000); ax.set_ylim(0, 1000000); ax.set_aspect("equal"); ax.set_axis_off()
fig.text(0.05, 0.86, "RAILWAYS AND THE REFERENDUM", fontproperties=MONO, fontsize=13, color=MUT)
fig.text(0.05, 0.80, "Did Beeching's\ncuts make places\nvote Leave?", fontproperties=DISP, fontsize=40, color=INK, va="top", linespacing=1.05)
fig.text(0.05, 0.33, f"{R['desc']['closed_5575_total']:,} stations closed 1955 to 1975 (map).", fontsize=18, color=INK)
fig.text(0.05, 0.265, f"Raw link with Leave:  +{R['ladder']['M1']['b']:.2f}", fontsize=18, color=RUST)
fig.text(0.05, 0.20, f"Comparing like with like:  {R['main']['b']:+.2f}", fontsize=18, color=BLUE)
fig.text(0.05, 0.145, "points of Leave per 10% of a seat's stations closed", fontsize=13, color=MUT)
fig.text(0.05, 0.06, "Dr Tristan Hotham · maps.tristanhotham.com/beeching-leave", fontproperties=MONO, fontsize=12, color=MUT)
fig.savefig(os.path.join(ROOT, "header.png"), dpi=100, facecolor=PAPER)
from PIL import Image
print(Image.open(os.path.join(ROOT, "header.png")).size)
