# beeching-leave: working notes

Slug: beeching-leave. Title (working): "Did Beeching's cuts make places vote Leave?"
Brief: /home/claude/work/new11/BRIEFS.md section 3 (+ shared rules new8/new9/new10 and /home/claude/newdata/BRIEF.md).
Format references: /home/claude/studies/battle-moons, /home/claude/studies/sea-sunsets.

## 0. Pre-registered analysis plan (written before any outcome model was run)

Written after inspecting only column names and summary statistics of the inputs; no regression or correlation of any
outcome with any exposure had been computed at this point.

### Question and hypotheses
"Places that don't matter" (Rodríguez-Pose 2018) and related work argue that long-run economic and infrastructural
decline fed the 2016 Leave vote. Losing the railway in 1955 to 1975 is a concrete, datable, place-based loss of
infrastructure.

- H1 (main). Constituencies that lost a larger share of the railway stations they had in 1955 during 1955 to 1975 had a
  higher estimated Leave share in 2016, conditional on region, rurality/density and 2011 social composition.
- H2 (confounding). The raw association is substantially explained by rurality/density and composition (expected).
- H3 (placebo, timing). If a positive conditional association reflects Beeching-era loss rather than the general
  geography of thin rural railways, the share of stations closed BEFORE 1950 should show a clearly weaker association.
- H4 (placebo, reversal). Closures of 1955 to 1975 that were later reversed (station reopened) should not predict Leave
  if lasting loss is what matters.
- H5 (other outcomes). Same direction for UKIP 2015, Brexit Party 2019 (seats where it stood) and Reform UK 2024
  (approximately mapped onto 2010 seats).

What counts against H1: a 95% CI for the main coefficient that includes zero, especially if it also excludes effects as
large as the smallest effect of interest (SESOI) fixed now at 1 percentage point of Leave per 1 standard deviation of the
closure share (equivalence test, TOST at 5%). A pre-1950 placebo coefficient of similar size to the main one would
count against a Beeching-specific reading.

### Unit, sample, outcome
- Unit: Westminster constituency, 2010 boundaries, Great Britain (632). Northern Ireland excluded (no station data).
- Main sample: constituencies with at least one station open in 1955 (as measured below). Robustness: at least 3.
- Outcome: Hanretty's estimated Leave share (parlitools `figure_to_use`, in %), which uses counted ward-level results
  where known (`known_leave_vote == Yes`).

### Exposure (treatment)
Stations placed by point in polygon into 2010 constituencies.
- Stations open in 1955 = closed-list entries with closure year >= 1955 (placed) + National Rail stations whose status
  in 1975 is `open_in_1975` (some of these opened 1955 to 1975; small error, noted).
- Main exposure: closure share = (closed-list entries placed in the seat with closure year 1955 to 1975) / (stations
  open in 1955). Reported per 10 percentage points and per SD.
- Alternatives (measurement sensitivity): closures 1955 to 1975 per 10,000 residents (log1p); closures 1963 to 1970
  only (peak Beeching years) as a share; lasting closures only (exclude reopened); E&W only: share of the seat's
  built-up-area population living in towns that lost all their stations (towns.csv group `lost`).

### Controls (all from the 2011 census by constituency unless noted)
- Rurality, flexibly: natural cubic spline (4 df) of log population density; robustness: density decile fixed
  effects; log distance from seat centroid to the nearest built-up area of 100,000+ (towns.csv; Scottish cities
  Glasgow, Edinburgh, Aberdeen, Dundee added by name since Scottish BUAs lack population); log stations open in 1955 per
  km2 (network density, because more stations mechanically allow more closures).
- Composition: % aged 65+, % with level 4+ qualifications, % no qualifications, % NS-SEC semi-routine + routine,
  % white British, % born outside the UK, % social rented, % in manufacturing, % in agriculture, % in mining,
  % long-term sick.
- Region fixed effects (9 English regions + Wales + Scotland).

### Main specification (M4)
OLS: Leave% ~ closure share + region FE + spline(log density, 4 df) + log km to city + log 1955 station density +
composition controls. Standard errors clustered by local authority (LAD 2013 containing the largest part of the seat):
Hanretty's estimates distribute counted local authority results to seats, so errors are correlated within a council.
Model ladder reported: M1 bivariate, M2 + region, M3 + rurality, M4 + composition (main).

### Robustness and falsification (all planned)
1. Placebo: pre-1950 closure share (closures before 1950 / (closures before 1950 + stations open 1950)) in place of,
   and alongside, the main exposure.
2. Placebo: reversed-closure share (1955 to 1975 closures of stations later reopened / stations open 1955).
3. Counted-results subset (known_leave_vote == Yes).
4. Leave-one-region-out (11 re-estimates); also drop the top 1% leverage / Cook's distance seats.
5. Drop areas whose Wikipedia closed-station lists were not parsed in the source study (London, Greater Manchester,
   Merseyside, West Midlands metropolitan county, Lancashire, Norfolk), where closures are undercounted.
6. Density decile FE instead of spline; county-type (borough/county) control; weights by number of 1955 stations.
7. Sample of seats with >= 3 stations in 1955.
8. Matched comparison: seats in the top third of closure share vs bottom third, nearest-neighbour Mahalanobis matching
   on the controls within region (with replacement); ATT with bootstrap CI; balance table.
9. Coefficient stability (Oster 2019 delta) as a summary of how strong unobserved selection would have to be.
10. Alternative outcomes: UKIP 2015, Brexit Party 2019 (seats it contested), Reform UK 2024 (2024 seats mapped onto 2010
    seats by centroid; approximate).

### Town-level design
E&W built-up areas of 2,000 to 100,000 people (2021) with a station in 1955 (towns.csv groups lost, regained, kept,
lost_late). Treatment: `lost` (lost every station 1955 to 1975, none today) vs `kept`. Outcome: Leave estimate of the
2010 seat containing the town centre (each town gets its seat's figure; SE clustered by seat). Controls: log population
and its square, region FE, log km to a city of 100k+, the seat's density spline and composition controls. Placebos:
`lost_early` (all stations gone before 1955) vs `kept`; `regained` vs `kept`. Also a nearest-neighbour match on
population within region. Population is 2021 (post-treatment): noted as a limitation.

### Language
Observational, cross-sectional. Report associations; no causal claims. A null is a result.

## 1. Log
- Build (01_build.py): 632 GB seats; 6,443 placed closed-list stations and 2,609 National Rail stations in seats;
  3,206 closures 1955 to 1975 placed (of 3,331 listed); 131 of them later reopened on National Rail. UKIP 2015 matched
  by name for all 632 (token-set names). Reform 2024: 564 seats have a 2024 centroid inside, rest nearest centroid.
  London closures badly undercounted (London list unparsed): mean closure share 5% vs 54% elsewhere; region FE absorbs
  the level, and robustness drops these areas.
- Bug fixed before reading results: patsy cr() without constraints is collinear with the intercept (NaN clustered SEs);
  now cr(..., constraints='center').
- RESULTS (planned spec, first run): M1 bivariate +0.64 per 10 pp [0.28, 0.99]; M2 region FE +0.11 [-0.18, 0.40];
  M3 +rurality +0.08; M4 main -0.06 [-0.19, 0.06], N=618, 353 LAD clusters. TOST: 90% CI per SD inside +-1 -> equivalent
  to zero at the pre-set SESOI. Placebos null. All robustness null except closures 1963 to 1970 only: -0.16 per 10 pp
  (p=0.007), the opposite sign to H1. Other outcomes null after controls (raw UKIP/Brexit/Reform positive). Town design
  lost vs kept -0.15 pp [-0.53, 0.23]. Matching ATT +0.37 [-0.49, 1.18] (balance imperfect, max |SMD| 0.42 after).
  Conclusion: a well-powered null; raw gradient is regional/rural composition.

## References (each verified by WebSearch/WebFetch, Nov 2026 session; DOIs only where seen)
Rodríguez-Pose 2018 CJRES 11(1):189-209; Becker, Fetzer & Novy 2017 Econ Policy 32(92):601-650; Colantone & Stanig 2018
APSR 112(2):201-218 doi 10.1017/S0003055417000685; Goodwin & Heath 2016 PQ 87(3):323-332 doi 10.1111/1467-923X.12285;
Jennings & Stoker 2016 PQ 87(3):372-382 doi 10.1111/1467-923X.12228; McKay 2019 Electoral Studies 60:102046 doi
10.1016/j.electstud.2019.04.010; Carreras, Irepoglu Carreras & Bowler 2019 CPS doi 10.1177/0010414019830714 (vol/pages
not confirmed, omitted); Gordon 2018 CJRES 11(1):95-113; Gibbons, Heblich & Pinchbeck 2024 JUE 143:103691 doi
10.1016/j.jue.2024.103691; Hanretty 2017 JEPOP 27(4):466-483 doi 10.1080/17457289.2017.1287081; Fetzer 2019 AER
109(11):3849-3886 doi 10.1257/aer.20181164; Hobolt 2016 JEPP 23(9):1259-1277; Los et al. 2017 Reg Stud 51(5):786-799
doi 10.1080/00343404.2017.1287350; Dijkstra, Poelman & Rodríguez-Pose 2020 Reg Stud 54(6):737-753 doi
10.1080/00343404.2019.1654603; Lee, Morris & Kemeny 2018 CJRES 11(1):143-163 doi 10.1093/cjres/rsx027; Bolet 2021 CPS
54(9):1653-1692; Alabrese et al. 2019 EJPE 56:132-150; Oster 2019 JBES 37(2):187-204; Abreu & Öner 2020 EPA
52(7):1434-1456; Harris & Charlton 2016 EPA 48(11):2116-2128 doi 10.1177/0308518X16665844; Furlong 2019 Pol Geog
75:102061 doi 10.1016/j.polgeo.2019.102061; Gibbons & Machin 2005 JUE 57(1):148-169 doi 10.1016/j.jue.2004.10.002;
British Railways Board 1963 The Reshaping of British Railways (HMSO); Loft 2013 Last Trains (Biteback); Gourvish 1986
British Railways 1948-73 (CUP); McCann 2020 Reg Stud 54(2):256-267 doi 10.1080/00343404.2019.1619928; Quiroz Flores &
Whiteley 2018 EREH 22(3):361-379 (closest predecessor: 1963/64 Conservative support); Broz, Frieden & Weymouth 2021 IO
75(2):464-494; Ford & Goodwin 2014 Revolt on the Right (Routledge); Clarke, Goodwin & Whiteley 2017 Brexit (CUP);
Cameron & Miller 2015 JHR 50(2):317-372; Lakens 2017 SPPS 8(4):355-362; Abadie & Imbens 2006 Econometrica 74(1):235-267;
Cinelli & Hazlett 2020 JRSS-B 82(1):39-67; Johnston et al. 2018 Space and Polity 22(2):162-187 doi
10.1080/13562576.2018.1486349; Ho, Imai, King & Stuart 2007 Pol Analysis 15(3):199-236; Rodríguez-Pose,
Terrero-Dávila & Lee 2023 JEG 23(5):951-977; Pike et al. 2024 Reg Stud 58(6):1167-1179 doi 10.1080/00343404.2023.2167972;
Cramer 2016 Politics of Resentment (Chicago); Fieldhouse et al. 2020 Electoral Shocks (OUP); Jennings, Stoker & McKay
2021 PQ 92(2):302-311 doi 10.1111/1467-923X.13005; Rodden 2019 Why Cities Lose (Basic Books); Mellon & Evans 2016
Parl Affairs 69(2):464-479 doi 10.1093/pa/gsv005. Data: Odell, parlitools (CRAN); BES constituency results; Hotham 2026
Did Beeching Kill Your Town? Zenodo doi 10.5281/zenodo.23727114.
Dropped: Adler & Ansell (author order/volume conflicting); Cremaschi et al. (draft, asks not to be cited).

## 2. Final state
- Exploratory (not in plan, labelled as such in the paper): within-region raw correlations; the Oster bias-adjusted beta
  (planned) is reported but its delta is not meaningful because the coefficient changes sign.
- Robustness: 13 planned checks besides the main model; 0 positive and significant, 1 negative (closures 1963 to 1970
  only). LORO range -0.11 to +0.01, none significant. Town design: one of nine comparisons significant (lost_early,
  Reform 2024, p = 0.04), reported as likely chance.
- Data checks by eye: station lists for Islwyn, Louth and Horncastle, Dwyfor Meirionnydd (extreme seats) look right;
  reopenings matched (Crosskeys, Newbridge, Risca). No overrides were needed; no data corrected.
- Paper ~8,000 words before references, 23 pages; cover note in release/paper/cover_note.md (Political Geography 11,000
  word cap verified; Regional Studies and Electoral Studies limits not confirmed).
- QA: Playwright desktop 1280 and phone 390, no console errors, no horizontal scroll; screenshots in qa/.
- Scratch /home/claude/scratch/beeching-leave deleted at the end (01_build.py recreates seats_27700.gpkg).

## 3. Independent review (referee and fact-check, 2026)

Reproduction. Re-ran 01 to 03 from the raw inputs (src6/beeching-cuts, raw_new11, elections-since-1832) in a scratch copy:
constituencies.csv, towns.csv, stations.csv, results_models.json, model_tables.json and results.json were byte-identical to
the delivered files. Headline numbers confirmed: raw M1 +0.64 per 10 pts [0.28, 0.99]; M2 +0.11; M3 +0.08; main M4 -0.06
[-0.19, 0.06], p = 0.31, N = 618, 353 LAD clusters; per SD -0.22 [-0.65, 0.21]; TOST 90% CI per SD [-0.58, 0.14], p = 0.0002;
13 robustness checks, 0 positive significant, 1 negative (1963 to 1970 only, -0.16 [-0.27, -0.04]); towns lost vs kept -0.15
[-0.53, 0.23] (643 vs 981); matching ATT +0.37 [-0.49, 1.18]. Paper, blog, README, Reddit post, collage and GIF all fill from
results.json and agree; GIF final frame (1975, "3,206 closed since 1955") matches and has no overlaps.

Checks added at review (exploratory, labelled so in the paper, results.json key `review`, code at end of 02_models.py):
- Pre-treatment controls only (region FE, log km to city, log 1955 station density; no census, no density): -0.05 per 10 pts
  [-0.34, 0.23], N = 618. The null does not depend on conditioning on possible mediators.
- Conley spatial HAC SEs for M4 (uniform kernel): 50 km [-0.18, 0.06]; 100 km [-0.21, 0.08].
- Power: MDE at 80% power, two-sided 5% = 0.61 points per SD (0.18 per 10 pts), below the SESOI of 1 point per SD.

Corrections made:
- Paper author line now "Dr Tristan Hotham" (house rule).
- Carreras et al. 2019 completed: Comparative Political Studies 52(9):1396-1424 (verified via a Taylor & Francis reference list).
- Quiroz Flores & Whiteley 2018: DOI 10.1093/ereh/hex028 added, title quotes corrected, and the summary rewritten to match the
  abstract (closures reduced Conservative support, enough in the authors' reading to help cost the 1964 election); "modestly"
  was not supported.
- 1963 report: "around a third of route mileage and several thousand stations" corrected to 2,363 stations and some 5,000 route
  miles, more than a quarter of the network (National Archives blog).
- "With fourteen checks" contradicted the 13 reported; now templated from robust_summary.n_checks.
- "M2 and M3 bound the total association from above" and "the total association lies between M2 and zero" were overclaims
  (composition is both a mediator and a confounder): rewritten; total association stated as not identified, with M2 and the
  new pre-treatment model as indications only.
- "at most about 0.6 points" now says it is the 90% interval. Within-region list now includes Scotland (+0.12). Pre-1950
  explanation hedged ("plausibly"). Matching bootstrap CI flagged as indicative (Abadie and Imbens 2008).
- Robustness table: the log closures-per-10,000 row showed beta per 10 log units (1.27, CI -11.7 to 14.3); now per log unit.
- Two small overfull boxes fixed (equation, ladder table). Blog: two overclaims softened ("as close to nothing as this kind of
  data can measure", "the answer is nothing"). Collage legend now explains grey (no station in 1955).
- New references (verified): Abadie & Imbens 2008 Econometrica 76(6):1537-1557; Conley 1999 J Econometrics 92(1):1-45.

References verified at review by WebSearch/WebFetch: Carreras, Gibbons et al. 2024 (and its 10% -> 3% population finding),
Quiroz Flores & Whiteley, Jennings/Stoker/McKay 2021, Hanretty 2017 (incl. "scaled Poisson regression"), Bolet 2021, Broz et al.
2021, Rodríguez-Pose et al. 2023, Pike et al. 2024, Furlong 2019, Johnston et al. 2018, Abreu & Öner 2020, Harris & Charlton
2016, McCann 2020, McKay 2019, Gordon 2018, Mellon & Evans (uncited), Los et al. 2017, Jennings & Stoker 2016, Becker et al.
2017 (380 areas). The remaining standard references (Colantone & Stanig, Goodwin & Heath, Fetzer, Hobolt, Dijkstra et al., Lee
et al., Alabrese et al., Oster, Cameron & Miller, Lakens, Abadie & Imbens 2006, Cinelli & Hazlett, Ho et al., Gibbons & Machin,
Rodríguez-Pose 2018, books) match their known bibliographic details. No reference was found to be wrong apart from those above.

QA: Playwright desktop 1280 and phone 390 re-run, 0 console errors, no horizontal scroll, full-screen button present,
layers panel toggles, site-nav.js included, markers drawn from zoom 3 (no minzoom). Screenshots inspected.

What a referee would still ask for:
1. Pre-closure (1951 or 1961 census) characteristics of places, so composition can be modelled as an outcome of the closures
   and the total effect bounded properly; the cross-section cannot separate mediation from confounding.
2. An exposure built from rail access (travel time or distance to the nearest open station, as in Gibbons et al.) rather than
   station counts, and weighting stations by traffic or line importance.
3. Local authority counted results as the outcome (382 counting areas) to avoid any dependence on Hanretty's model, and small-
   area (ward) analysis where ward counts exist.
4. Individual-level evidence (BES panel by place of upbringing) to test the memory/grievance mechanism directly.
5. Formal sensitivity analysis (Cinelli and Hazlett robustness value) rather than the verbal Oster discussion; Abadie-Imbens
   standard errors for the matching estimator; multiple-testing adjustment across the town comparisons.
6. Undercounted areas (London lists etc.) parsed rather than dropped.
