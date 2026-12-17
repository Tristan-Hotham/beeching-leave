"""Reddit collage (r/dataisbeautiful style, light background) and a looping GIF of the closures year by year.
Run from the study root: python3 reddit/collage.py   Writes reddit/beeching_leave_collage.png and reddit/beeching_leave_closures.gif"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from PIL import Image
from common import *

for f in ("SourceSerif4-Regular.ttf", "SourceSerif4-Semibold.ttf", "IBMPlexMono-Regular.ttf"):
    fm.fontManager.addfont(f"{FONTS}/{f}")
fm.fontManager.addfont(f"{FONTS}/FrauncesVar.ttf")
INK, MUT, PAPER, RUST, BLUE = "#22201c", "#6b655c", "#fbf8f2", "#a5462b", "#2f6690"
plt.rcParams.update({"font.family": "Source Serif 4", "axes.unicode_minus": False})
DISP = fm.FontProperties(fname=f"{FONTS}/FrauncesVar.ttf", weight="black")
MONO = fm.FontProperties(fname=f"{FONTS}/IBMPlexMono-Regular.ttf")
SEQ = LinearSegmentedColormap.from_list("rust", ["#f6efe4", "#e9c39a", "#d48a57", "#a5462b", "#5e1f12"])
DIV = LinearSegmentedColormap.from_list("lr", ["#1f4e79", "#7ea6c9", "#eeeae2", "#e3a26b", "#9c4a12"])
R = jload(f"{DATA}/results.json")
D = pd.read_csv(f"{DATA}/constituencies.csv")
D["x"] = D.share_5575 * 100
S = gpd.read_file(f"{SCR}/seats_27700.gpkg")[["code", "geometry"]]
S["geometry"] = S.geometry.simplify(500)
S = S.merge(D[["code", "x", "leave", "st1955"]], on="code")
st = pd.read_csv(f"{DATA}/stations.csv", low_memory=False)
c5 = st[(st.kind == "closed") & st.year_closed.between(1955, 1975)].copy()
g5 = gpd.GeoSeries(gpd.points_from_xy(c5.lon, c5.lat), crs=4326).to_crs(27700)
c5["X"], c5["Y"] = g5.x.values, g5.y.values
XL, YL = (-10000, 670000), (0, 1000000)   # mainland GB without Shetland


def basemap(ax, col=None, cmap=None, norm=None):
    ax.set_facecolor(PAPER)
    if col:
        S[S.st1955 == 0].plot(ax=ax, color="#e3dfd7", edgecolor="white", linewidth=0.2) if col == "x" else None
        S[S[col].notna()].plot(ax=ax, column=col, cmap=cmap, norm=norm, edgecolor="white", linewidth=0.2)
    else:
        S.plot(ax=ax, color="#ebe6dc", edgecolor="white", linewidth=0.25)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()


def cbar(fig, rect, cmap, norm, ticks, labels, title, tsize=19):
    cax = fig.add_axes(rect)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal", ticks=ticks)
    cb.ax.set_xticklabels(labels, fontsize=17, color=INK); cb.outline.set_visible(False)
    cax.set_title(title, fontsize=tsize, color=INK, loc="left", pad=8)


def collage():
    W, H = 24, 15.6
    fig = plt.figure(figsize=(W, H), dpi=110, facecolor=PAPER)
    fig.text(0.03, 0.955, "Places that lost their railway voted Leave. But no more than similar places that kept it.", fontproperties=DISP, fontsize=33, color=INK, va="top")
    fig.text(0.03, 0.895, f"Great Britain, 2010 constituencies. {R['desc']['closed_5575_total']:,} of {R['desc']['st1955_total']:,} stations open in 1955 closed by 1975; Leave vote 2016 (estimated).",
             fontsize=21, color=MUT, va="top")
    a1 = fig.add_axes([0.02, 0.12, 0.30, 0.70]); basemap(a1, "x", SEQ, plt.Normalize(0, 100))
    a1.scatter(c5.X, c5.Y, s=3.2, color=INK, alpha=0.55, linewidths=0)
    a1.text(0.02, 1.06, "1  How much railway each seat lost", transform=a1.transAxes, fontsize=22, color=INK, weight="semibold", va="top")
    cbar(fig, [0.04, 0.085, 0.24, 0.016], SEQ, plt.Normalize(0, 100), [0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], "Share of 1955 stations closed by 1975 (dots: closures; grey: no station)", tsize=17)
    a2 = fig.add_axes([0.33, 0.12, 0.30, 0.70]); basemap(a2, "leave", DIV, TwoSlopeNorm(50, 25, 75))
    a2.text(0.02, 1.06, "2  How each seat voted", transform=a2.transAxes, fontsize=22, color=INK, weight="semibold", va="top")
    cbar(fig, [0.35, 0.085, 0.24, 0.016], DIV, TwoSlopeNorm(50, 25, 75), [25, 37.5, 50, 62.5, 75], ["25%", "37.5%", "50%", "62.5%", "75%"], "Estimated Leave vote, 2016 (blue: Remain, orange: Leave)")
    # panel 3: bar chart of the estimates
    a3 = fig.add_axes([0.70, 0.18, 0.27, 0.52]); a3.set_facecolor(PAPER)
    rows = [("No comparison", R["ladder"]["M1"], RUST), ("Same region", R["ladder"]["M2"], MUT), ("+ density, distance\nto a city, rail network", R["ladder"]["M3"], MUT),
            ("+ age, degrees, jobs,\nethnicity, industry", R["ladder"]["M4"], BLUE)]
    for i, (lab, c, col) in enumerate(rows):
        y = -i
        a3.plot([c["lo"], c["hi"]], [y, y], color=col, lw=4, solid_capstyle="round")
        a3.scatter([c["b"]], [y], s=240, color=col, edgecolor="white", linewidth=2, zorder=3)
        a3.text(-1.33, y, lab, fontsize=18, color=INK, ha="left", va="center")
        a3.text(c["hi"] + 0.06, y + 0.02, f"{c['b']:+.2f}", fontsize=18, color=col, va="center", fontproperties=MONO)
    a3.axvline(0, color=MUT, lw=1.2)
    a3.set_xlim(-1.35, 1.35); a3.set_ylim(-3.6, 0.6)
    a3.set_yticks([]); [a3.spines[s].set_visible(False) for s in ("left", "right", "top")]
    a3.tick_params(axis="x", labelsize=16, colors=MUT); a3.spines["bottom"].set_color(MUT)
    a3.set_xlabel("Extra Leave vote (points) per 10% more stations closed,\nwith 95% range", fontsize=17, color=INK)
    fig.text(0.70, 0.835, "3  Comparing like with like", fontsize=22, color=INK, weight="semibold", va="top")
    fig.text(0.70, 0.80, "The link vanishes once seats are compared with\nsimilar seats. Closures before 1950 and closures\nlater reversed show nothing either.", fontsize=17, color=MUT, va="top")
    fig.text(0.03, 0.022, "Data: Wikipedia closed station lists (CC BY-SA) placed with Wikidata and OpenStreetMap; National Rail stations (uk-railway-stations, ODbL);\nLeave estimates: Hanretty (2017) via parlitools; Census 2011; ONS/OS boundaries (OGL). Regressions with standard errors clustered by council.",
             fontsize=14, color=MUT)
    fig.text(0.97, 0.025, "maps.tristanhotham.com/beeching-leave", fontsize=16, color=RUST, ha="right", fontproperties=MONO)
    out = os.path.join(ROOT, "reddit", "beeching_leave_collage.png")
    fig.savefig(out, dpi=110, facecolor=PAPER); plt.close(fig)
    print(out, Image.open(out).size)


def gif():
    frames = []
    yrs = list(range(1955, 1976))
    for k, y in enumerate(yrs + [1975] * 6):
        fig = plt.figure(figsize=(6.4, 8.2), dpi=90, facecolor=PAPER)
        ax = fig.add_axes([0.02, 0.08, 0.96, 0.8]); basemap(ax)
        old = c5[c5.year_closed < y]; new = c5[c5.year_closed == y]
        ax.scatter(old.X, old.Y, s=3, color=RUST, alpha=0.75, linewidths=0)
        ax.scatter(new.X, new.Y, s=14, color="#e0442b", edgecolor=INK, linewidths=0.3)
        n = int((c5.year_closed <= y).sum())
        fig.text(0.05, 0.965, "Britain's lost stations", fontproperties=DISP, fontsize=21, color=INK, va="top")
        fig.text(0.05, 0.915, f"{y}", fontproperties=DISP, fontsize=30, color=RUST, va="top")
        fig.text(0.33, 0.905, f"{n:,} closed since 1955", fontsize=14, color=INK, va="top")
        if k >= len(yrs):
            fig.text(0.5, 0.035, "They voted Leave, but no more than similar places.", fontsize=12.5, color=BLUE, ha="center")
        else:
            fig.text(0.5, 0.035, "maps.tristanhotham.com/beeching-leave", fontsize=11, color=MUT, ha="center", fontproperties=MONO)
        fig.canvas.draw()
        im = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
        plt.close(fig)
        frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=64))
    out = os.path.join(ROOT, "reddit", "beeching_leave_closures.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=[450] * len(yrs) + [500] * 5 + [2600], loop=0, optimize=True)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    collage()
    gif()
