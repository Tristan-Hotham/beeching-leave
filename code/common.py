"""Shared paths, constants and helpers for the beeching-leave study ("Did Beeching's cuts make places vote Leave?").

Inputs (read in place, never modified):
  SRC/data/closed_stations.csv   every entry in Wikipedia's lists of closed stations in Great Britain, with closure year,
                                 reopening notes and coordinates (beeching-cuts study; CC BY-SA 4.0 / ODbL)
  SRC/data/open_stations.csv     National Rail stations today with their status at the end of 1975 (ODbL)
  SRC/data/towns.csv             built-up areas (BUA22) with railway group 1955 to 2026 and 2021 population (E&W)
  RAW/leave_votes_west.csv       Hanretty's estimated Leave share by 2010 Westminster constituency (parlitools)
  RAW/census_11.csv              2011 census by 2010 constituency (parlitools; ONS/NRS, OGL)
  RAW/bes_2019.csv               2017 and 2019 general election results by constituency (BES/parlitools)
  RAW/wpc2010_gb.json            Westminster constituency boundaries (PCON13 = 2010 boundaries), GeoJSON (OS/ONS, OGL)
  RAW/lad_gb.json                local authority districts 2013, GeoJSON (OS/ONS, OGL)
  ELEC/candidates.csv, contests.csv   UKIP 2015 and Reform UK 2024 shares and 2024 seat centroids (elections-since-1832)
"""
import json, os, re, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("BL_SRC", "/home/claude/src6/beeching-cuts")
RAW = os.environ.get("BL_RAW", "/home/claude/newdata/raw_new11")
ELEC = os.environ.get("BL_ELEC", "/home/claude/src6/elections-since-1832/data")
FONTS = os.environ.get("BL_FONTS", "/home/claude/ref/fonts")
SCR = os.environ.get("BL_SCRATCH", "/home/claude/scratch/beeching-leave")
DATA = os.path.join(ROOT, "data")
FIG = os.path.join(ROOT, "release", "paper")
BLOG = os.path.join(ROOT, "release", "blog")
for d in (DATA, SCR, FIG, BLOG):
    os.makedirs(d, exist_ok=True)

SLUG = "beeching-leave"
TITLE = "Did Beeching's Cuts Make Places Vote Leave?"
PAGE = f"https://maps.tristanhotham.com/{SLUG}/"
REPO = f"https://github.com/Tristan-Hotham/{SLUG}"
AI = ("I wrote the text, with drafting and editing assistance from Claude (Anthropic), which also helped "
      "prepare the analysis code. I reviewed and checked all text and results.")
BYLINE = "Dr Tristan Hotham · Independent researcher · 2026"
SEED = 20160623

# Wikipedia keeps separate closed-station lists for these areas, which the source study did not parse
UNPARSED_COUNTIES = ["London", "Greater Manchester", "Merseyside", "West Midlands", "Lancashire", "Norfolk"]
SCOT_CITIES = ["Glasgow", "Edinburgh", "Aberdeen", "Dundee"]


def jload(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dash(v):
    if isinstance(v, str):
        v = re.sub(r"(\d)\s*[–—]\s*(\d)", r"\1 to \2", v)
        v = v.replace(" — ", ", ").replace("—", ", ").replace(" – ", ", ").replace("–", "-")
        while "--" in v:
            v = v.replace("--", "-")
        return v
    if isinstance(v, list):
        return [dash(x) for x in v]
    if isinstance(v, dict):
        return {k: dash(x) for k, x in v.items()}
    return v


def nonan(v):
    if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
        return None
    if isinstance(v, list):
        return [nonan(x) for x in v]
    if isinstance(v, dict):
        return {k: nonan(x) for k, x in v.items()}
    if hasattr(v, "item"):
        return nonan(v.item())
    return v


def jsave(obj, path, indent=None):
    obj = dash(nonan(obj))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, allow_nan=False, indent=indent, separators=None if indent else (",", ":"))


def get(R, path):
    v = R
    for k in path.split("."):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def fmt(v, f=None):
    if f is None or f == "raw": return str(v)
    if f == "int": return f"{round(float(v)):,}"
    if f == "pc": return f"{round(float(v))}%"
    if f == "pc1": return f"{float(v):.1f}%"
    if f == "f0": return f"{float(v):.0f}"
    if f == "f1": return f"{float(v):.1f}"
    if f == "f2": return f"{float(v):.2f}"
    if f == "f3": return f"{float(v):.3f}"
    if f == "abs1": return f"{abs(float(v)):.1f}"
    if f == "abs2": return f"{abs(float(v)):.2f}"
    raise ValueError(f)


def norm_name(s):
    s = str(s).lower().replace("&", "and").replace(",", " ").replace("-", " ").replace(".", "").replace("'", "")
    s = s.replace("kingston upon hull", "hull").replace("upon tyne", "").replace("st ", "st ")
    return re.sub(r"\s+", " ", s).strip()
