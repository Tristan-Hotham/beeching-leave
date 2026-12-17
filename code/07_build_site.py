"""Step 7. index.html from code/page_template.html filled from data/results.json, with the full-screen snippet, and the page
figures in img/ (smaller copies of the blog figures). 10.5281/zenodo.25341909, https://doi.org/10.5281/zenodo.25341909 and https://blog.tristanhotham.com/2026/10/31/beeching-leave/ stay as placeholders."""
from PIL import Image
from common import *

R = jload(f"{DATA}/results.json")
KEEP = {"DOI", "DOI_URL", "BLOG_URL"}
# facts stated in words on the page, checked against the data
assert R["ladder"]["M1"]["lo"] > 0 and R["main"]["lo"] < 0 < R["main"]["hi"]
assert R["regions"][0]["region"] == "East Midlands" and R["regions"][4]["region"] == "Scotland"
assert R["regions"][-1]["region"] == "London"
assert R["robust"]["x_6370"]["b"] < 0 and R["robust"]["x_6370"]["p"] < 0.05
assert all(v["p"] > 0.05 for k, v in R["robust"].items() if k != "x_6370")
assert all(R["outcomes"][k]["p"] > 0.05 for k in ("ukip15", "brexit_19", "reform24"))
assert R["placebo"]["pre1950"]["p"] > 0.05 and R["placebo"]["reopened"]["p"] > 0.05
t = open(os.path.join(ROOT, "code", "page_template.html"), encoding="utf-8").read()
t = t.replace("{{FULLSCREEN}}", open(os.path.join(ROOT, "code", "fullscreen_snippet.html"), encoding="utf-8").read())
t = t.replace("{{REPO}}", REPO).replace("{{AI}}", AI).replace("{{BYLINE}}", BYLINE).replace("{{VERSION}}", "20261109")
t = re.sub(r"\{\{([^{}|]+)(\|(\w+))?\}\}", lambda m: m.group(0) if m.group(1) in KEEP else fmt(get(R, m.group(1)), m.group(3)), t)
assert set(re.findall(r"\{\{([^}]+)\}\}", t)) <= KEEP, set(re.findall(r"\{\{([^}]+)\}\}", t))
vis = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", t, flags=re.S)
for bad in ("—", "–", "--", "DSIT", "DCMS"):
    assert bad not in vis, bad
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(t)
os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
for b in ("raw_adjusted", "regions", "forest"):
    im = Image.open(f"{BLOG}/b_{b}.png").convert("RGB")
    w = 1400
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(ROOT, "img", f"{b}.png"), optimize=True)
print("index.html", len(t) // 1024, "KB")
