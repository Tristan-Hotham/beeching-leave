"""Step 5. The paper. Fills code/paper_template.tex from data/results.json and data/model_tables.json, adds booktabs tables,
compiles with xelatex + bibtex (code/refs.bib, plainnat author-year).
Output: release/paper/Hotham_Beeching_Leave.pdf and .tex (+ refs.bib) beside the f_*.png figures.
The DOI stays a placeholder (https://doi.org/10.5281/zenodo.25341909 printed) unless DOI is set: DOI=10.5281/zenodo.N python3 code/05_paper.py"""
import shutil, subprocess
import pandas as pd
from common import *

R = jload(f"{DATA}/results.json")
TAB = jload(f"{DATA}/model_tables.json")
OUT = FIG; NAME = "Hotham_Beeching_Leave"
tex = lambda s: str(s).replace("\\", "").replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#").replace("$", "\\$")


def tfmt(v, f):
    if f == "int": return f"{int(round(float(v))):,}"
    if f in ("f0", "f1", "f2", "f3", "f4"): return f"{float(v):.{f[1]}f}"
    if f == "pc": return f"{100 * float(v):.0f}\\%"
    return tex(str(v))


def ci(c, k=""):
    return f"{c['b' + k]:.2f} & ({c['lo' + k]:.2f}, {c['hi' + k]:.2f})"


def star(p):
    return "^{***}" if p < 0.001 else "^{**}" if p < 0.01 else "^{*}" if p < 0.05 else ""


def tab(label, caption, cols, head, rows, note, size="\\footnotesize"):
    return (f"\\begin{{table}}[tbp]\\centering{size}\\caption{{{caption}}}\\label{{tab:{label}}}\\begin{{tabular}}{{{cols}}}\\toprule {head}\\\\\\midrule\n"
            + rows + f"\\bottomrule\\end{{tabular}}\\par\\vspace{{0.3em}}\\parbox{{0.92\\textwidth}}{{\\scriptsize {note}}}\\end{{table}}")


# descriptive table
D = pd.read_csv(f"{DATA}/constituencies.csv")
M = D[D.st1955 >= 1].copy()
M["x"] = M.share_5575 * 100; M["xp"] = M.share_pre1950 * 100; M["xr"] = M.share_reopened * 100
DV = [("leave", "Leave 2016, estimated (\\%)"), ("ukip15", "UKIP 2015 (\\%)"), ("reform24", "Reform UK 2024, mapped (\\%)"),
      ("x", "Closure share 1955 to 1975 (\\%)"), ("xp", "Closure share before 1950 (\\%)"), ("xr", "Reversed closure share (\\%)"),
      ("st1955", "Stations open in 1955"), ("closed_5575", "Stations closed 1955 to 1975"), ("density", "Persons per hectare"),
      ("km_city", "km to a city of 100,000+"), ("pct_65plus", "Aged 65+ (\\%)"), ("pct_degree", "Level 4 qualification (\\%)"),
      ("pct_noqual", "No qualifications (\\%)"), ("pct_routine", "Semi-routine and routine (\\%)"), ("pct_whitebrit", "White British (\\%)"),
      ("pct_foreignborn", "Born outside the UK (\\%)"), ("pct_social", "Social rented (\\%)"), ("pct_manuf", "Manufacturing (\\%)"),
      ("pct_agri", "Agriculture (\\%)"), ("pct_mining", "Mining (\\%)"), ("pct_sick", "Long-term sick (\\%)")]
rows = "".join(f"{l} & {M[v].notna().sum():,} & {M[v].mean():.1f} & {M[v].std():.1f} & {M[v].min():.1f} & {M[v].max():.1f}\\\\\n" for v, l in DV)
T_DESC = tab("desc", "Descriptive statistics, main sample (constituencies with at least one station in 1955).", "lrrrrr",
             "Variable & N & Mean & SD & Min & Max", rows, "Census variables from the 2011 census by 2010 constituency; Leave from Hanretty (2017); election results from the British Election Study and the elections-since-1832 dataset.")

# ladder
L = R["ladder"]
lab = {"M1": "No controls", "M2": "Region FE", "M3": "Region FE + rurality", "M4": "+ composition (main)"}
rows = "".join(f"{k} & {lab[k]} & ${L[k]['b']:.3f}{star(L[k]['p'])}$ & ({L[k]['se']:.3f}) & ({L[k]['lo']:.2f}, {L[k]['hi']:.2f}) & {L[k]['b_sd']:.2f} & {L[k]['n']} & {L[k]['clusters']} & {L[k]['r2']:.2f}\\\\\n" for k in L)
T_LADDER = tab("ladder", "Leave share and the share of 1955 stations closed 1955 to 1975: model ladder.", "llrrrrrrr",
               "Model & Controls & $\\beta$ (per 10 pts) & SE & 95\\% CI & per SD & N & Clusters & $R^2$", rows,
               "OLS. Outcome: estimated Leave share (\\%). Rurality: natural cubic spline (4 df) of log density, log(1 + km to a city of 100,000+), log stations per km$^2$ in 1955. Census composition: 11 shares listed in Table~\\ref{tab:desc}. Standard errors clustered by local authority district (2013). $^{*}p<0.05$, $^{**}p<0.01$, $^{***}p<0.001$.")

# placebo
P = R["placebo"]
pl = [("pre1950_raw", "Closures before 1950, no controls"), ("pre1950", "Closures before 1950"), ("interwar", "Closures 1920 to 1949"),
      ("reopened", "1955 to 1975 closures later reopened"), ("joint_x", "Joint: 1955 to 1975 share"), ("joint_pre1950", "Joint: before 1950 share"),
      ("joint_lasting", "Joint: lasting closures"), ("joint_reop", "Joint: reversed closures")]
rows = "".join(f"{l} & ${P[k]['b']:.3f}{star(P[k]['p'])}$ & ({P[k]['lo']:.2f}, {P[k]['hi']:.2f}) & {P[k]['b_sd']:.2f} & {P[k]['p']:.2f} & {P[k]['n']}\\\\\n" for k, l in pl)
T_PLACEBO = tab("placebo", "Placebo and decomposed exposures (full controls unless stated).", "lrrrrr",
                "Exposure & $\\beta$ (per 10 pts) & 95\\% CI & per SD & $p$ & N", rows,
                "Each row is a separate regression of the Leave share on the exposure with the main specification's controls; ``Joint'' rows enter two exposures together. Standard errors clustered by local authority.")

# robustness
RB = R["robust"]
dv = lambda k: 10.0 if k == "x_per10k" else 1.0
rows = "".join(f"{tex(v['label'])} & ${v['b'] / dv(k):.3f}{star(v['p'])}$ & ({v['lo'] / dv(k):.2f}, {v['hi'] / dv(k):.2f}) & {v['b_sd']:.2f} & ({v['lo_sd']:.2f}, {v['hi_sd']:.2f}) & {v['n']} & {v['clusters']}\\\\\n" for k, v in RB.items())
T_ROBUST = tab("robust", "Robustness checks (all planned in advance).", "p{6.2cm}rrrrrr",
               "Specification & $\\beta$ & 95\\% CI & per SD & 95\\% CI (SD) & N & Clusters", rows,
               "$\\beta$ is per 10 points of the exposure for share measures; for log(1 + closures per 10,000 people) it is per log unit. Standard errors clustered by local authority unless stated.", size="\\scriptsize")

# outcomes
O = R["outcomes"]
rows = "".join(f"{tex(v['label'])} & {v['mean']:.1f} & {v['raw']['b']:.3f} & ({v['raw']['lo']:.2f}, {v['raw']['hi']:.2f}) & ${v['b']:.3f}{star(v['p'])}$ & ({v['lo']:.2f}, {v['hi']:.2f}) & {v['placebo_pre1950']['b']:.3f} & {v['n']}\\\\\n" for v in O.values())
T_OUT = tab("outcomes", "Other outcomes: raw and adjusted associations with the closure share, and the pre-1950 placebo.", "lrrrrrrr",
            "Outcome & Mean & Raw $\\beta$ & 95\\% CI & Adjusted $\\beta$ & 95\\% CI & Placebo & N", rows,
            "Per 10 points of closure share. Adjusted: main specification controls. Placebo: pre-1950 closure share with the same controls. Brexit Party: seats it contested. Reform UK 2024: 2024 results assigned to 2010 seats by reference point.", size="\\scriptsize")

# towns
TW = R["towns"]
tl = {"lost": "Lost every station 1955 to 1975", "lost_early": "Lost every station before 1955", "regained": "Lost all, later regained"}
yl = {"leave": "Leave", "ukip15": "UKIP 2015", "reform24": "Reform 2024"}
rows = ""
for g in tl:
    for y in yl:
        c = TW[f"{g}_{y}"]
        rows += f"{tl[g] if y == 'leave' else ''} & {yl[y]} & {c['raw']['b']:.2f} & {c['size_region_only']['b']:.2f} & ${c['b']:.2f}{star(c['p'])}$ & ({c['lo']:.2f}, {c['hi']:.2f}) & {c['n_treat']} & {c['n_kept']} & {c['clusters']}\\\\\n"
    rows += "\\addlinespace\n"
T_TOWNS = tab("towns", "Town-level design: towns that lost their railway compared with towns that kept a station (England and Wales, 2,000 to 100,000 people).", "llrrrrrrr",
              "Group & Outcome & Raw & Size + region & Full & 95\\% CI & Towns & Kept & Clusters", rows,
              "Difference in percentage points. Size + region: log population and its square, region FE. Full: adds log km to a city, the seat's density spline and census composition. Standard errors clustered by seat.", size="\\scriptsize")

# full M4 table
nm = {"x": "Closure share 1955 to 1975 (per point)", "lcity": "log(1 + km to city)", "lstd": "log stations per km$^2$ 1955", "pct_65plus": "Aged 65+", "pct_degree": "Level 4 qualification",
      "pct_noqual": "No qualifications", "pct_routine": "Semi-routine and routine", "pct_whitebrit": "White British", "pct_foreignborn": "Born outside UK",
      "pct_social": "Social rented", "pct_manuf": "Manufacturing", "pct_agri": "Agriculture", "pct_mining": "Mining", "pct_sick": "Long-term sick"}
def term(t):
    if t.startswith("cr("): return f"Density spline basis {t[-2]}"
    return nm.get(t, tex(t))
cols = ["M1", "M2", "M3", "M4"]
terms = [r["term"] for r in TAB["M4"]["rows"]]
rows = ""
for t in terms:
    cells = []
    for m in cols:
        rr = {r["term"]: r for r in TAB[m]["rows"]}
        cells.append(f"${rr[t]['b']:.3f}{star(rr[t]['p'])}$ ({rr[t]['se']:.3f})" if t in rr else "")
    rows += f"{term(t)} & " + " & ".join(cells) + "\\\\\n"
rows += "\\midrule Region FE & no & yes & yes & yes\\\\\n"
rows += "N & " + " & ".join(str(TAB[m]["n"]) for m in cols) + "\\\\\n"
rows += "$R^2$ & " + " & ".join(f"{TAB[m]['r2']:.3f}" for m in cols) + "\\\\\n"
T_FULL = tab("full", "Full coefficient tables, models M1 to M4 (outcome: estimated Leave share, \\%).", "lrrrr", "Term & M1 & M2 & M3 & M4", rows,
             "Coefficients with standard errors clustered by local authority in brackets (unlike Table~\\ref{tab:ladder}, the closure share is per percentage point). Census shares in percent. Intercept and region effects not shown.", size="\\scriptsize")
LO = R["loro"]
rows = "".join(f"{tex(k)} & {v['b']:.3f} & ({v['lo']:.2f}, {v['hi']:.2f}) & {v['p']:.2f} & {v['n']}\\\\\n" for k, v in LO.items())
T_LORO = tab("loro", "Leave-one-region-out: main specification re-estimated without each region.", "lrrrr", "Region dropped & $\\beta$ (per 10 pts) & 95\\% CI & $p$ & N", rows,
             "Standard errors clustered by local authority.")

t = open(os.path.join(ROOT, "code", "paper_template.tex"), encoding="utf-8").read()
t = t.replace("{{AI}}", AI).replace("{{PAGE}}", PAGE).replace("{{REPO}}", REPO)
for k, v in (("TABLE_DESC", T_DESC), ("TABLE_LADDER", T_LADDER), ("TABLE_PLACEBO", T_PLACEBO), ("TABLE_ROBUST", T_ROBUST), ("TABLE_OUTCOMES", T_OUT),
             ("TABLE_TOWNS", T_TOWNS), ("TABLE_FULL", T_FULL), ("TABLE_LORO", T_LORO)):
    t = t.replace("{{" + k + "}}", v)
t = re.sub(r"\{\{(?!TABLE_|DOI)([^}|]+)(\|(\w+))?\}\}", lambda m: tfmt(get(R, m.group(1)), m.group(3) or "raw"), t)
DOI = os.environ.get("DOI")
ph = f"\\url{{https://doi.org/{DOI}}}" if DOI else "\\{\\{DOI\\_URL\\}\\}"
t = t.replace("https://doi.org/10.5281/zenodo.00000000", ph).replace("https://doi.org/10.5281/zenodo.25341909", ph)
assert "{{" not in t.replace("\\{\\{DOI", "") and "--" not in t and "—" not in t and "–" not in t, "placeholder or dash left"
open(os.path.join(OUT, NAME + ".tex"), "w", encoding="utf-8").write(t)
bib = open(os.path.join(ROOT, "code", "refs.bib"), encoding="utf-8").read().replace("--", "-")
open(os.path.join(OUT, "refs.bib"), "w", encoding="utf-8").write(bib)
run = lambda *a: subprocess.run(list(a), cwd=OUT, capture_output=True, text=True)
run("xelatex", "-interaction=nonstopmode", NAME + ".tex")
b = run("bibtex", NAME)
bbl = os.path.join(OUT, NAME + ".bbl")
s = open(bbl, encoding="utf-8").read().replace("--", "-")
open(bbl, "w", encoding="utf-8").write(s)
for _ in range(2):
    r = run("xelatex", "-interaction=nonstopmode", NAME + ".tex")
log = open(os.path.join(OUT, NAME + ".log"), encoding="utf-8", errors="ignore").read()
print("bibtex warnings:", [l for l in b.stdout.splitlines() if "Warning" in l][:10])
print([l for l in log.splitlines() if "Missing character" in l or "undefined" in l.lower() or "Overfull" in l][:15])
for ext in (".aux", ".log", ".out", ".bbl", ".blg"):
    q = os.path.join(OUT, NAME + ext)
    if os.path.exists(q): os.remove(q)
txt = subprocess.run(["pdftotext", os.path.join(OUT, NAME + ".pdf"), "-"], capture_output=True, text=True).stdout
pages = subprocess.run(["pdfinfo", os.path.join(OUT, NAME + ".pdf")], capture_output=True, text=True).stdout
body = txt.split("References")[0]
print("paper", r.returncode, len(txt.split()), "words total;", len(body.split()), "before references;", [l for l in pages.splitlines() if l.startswith("Pages")],
      "dashes:", txt.count("—") + txt.count("–"))
