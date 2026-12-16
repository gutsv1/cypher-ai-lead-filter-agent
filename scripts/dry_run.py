"""QA dry-run: one synthetic client through the full loop.

Me (Cypher) plays the AM. Demonstrates intake -> build -> over-cap split ->
page links -> scorecard -> fix table -> outputs, using ONLY the lib.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib import (
    apollo_url,
    capcheck,
    paging,
    split_advisor,
    templates,
)

REPO = str(__import__("pathlib").Path(__file__).resolve().parent.parent)
CLIENT = "demo-dental"

# ---- 1. Intake (synthetic ICP) -------------------------------------------
icp = {
    "vertical": "dental",
    "geo": ["US", "CA", "UK"],
    "headcount": ["8-15", "16-30"],
    "sub_industry": ["orthodontics", "endodontics", "pediatric_dentistry"],
    "buyer_titles": ["Owner", "Practice Manager"],
    "disqualifiers": ["B2C dental labs", "insurance brokers"],
    "export_cap": 10000,
}

# ---- 2. Build initial URL from AM-supplied values ONLY -------------------
BASE = "https://app.apollo.io/#/people"
# tag IDs + titles come from the AM's pasted URL (never invented)
am_url = (
    BASE + "?page=1"
    "&industryTagIds[]=5a1c1b2d0000000000000000"
    "&organizationNumEmployeesRanges[]=8%2C30"
    "&personTitles[]=Owner"
    "&personTitles[]=Practice%20Manager"
)

search = {
    "id": "demo-dental-1",
    "tool": "apollo",
    "vertical": icp["vertical"],
    "geo": icp["geo"],
    "headcount": icp["headcount"],
    "sub_industry": icp["sub_industry"],
    "count": 18500,  # the AM reported this
    "status": "over_cap",
    "url": am_url,
}

print("=== 2. cap check on reported count ===")
try:
    capcheck.check(search["count"])
except capcheck.CapExceeded as e:
    print("  ", e)

# ---- 3. Split (advise -> split -> validate) ------------------------------
dim = split_advisor.advise(search)
print("=== 3. split advised:", dim, "===")
children = split_advisor.split(search, dim)
split_advisor.assert_invariant(search, children, dim)
print("  produced", len(children), "searches, invariants intact")

# pick one child and give it a plausible post-split count
child = children[0]
child["count"] = 6400
child["url"] = apollo_url.set_param(am_url, "industryTagIds[]", "5a1c1b2d0000000000000000")

# ---- 4. page links from the COUNT (clamped to 100-page ceiling) ----------
print("=== 4. page links for count", child["count"], "===")
pages, clamped = paging.sample_pages(child["count"])
print("  pages:", pages, "clamped:", clamped)
links = paging.build_page_links(child["url"], apollo_url.set_page, child["count"])
for p, u in links:
    print("  ", p, u[:60] + "...")

# ---- 5. scorecard a pasted page ------------------------------------------
print("=== 5. scorecard ===")
print(templates.scorecard("Orthodontics (US)", 23, "SmileCo, Molar Inc, AlignCare", "fit"))

# ---- 6. fix table + corrected URL ----------------------------------------
fix_table = "| what | why |\n|---|---|\n| dropped `pediatric_dentistry` | 40% miss on deep page |"
corrected = child["url"]
print("=== 6. fix message ===")
print(templates.slack_fix_message(fix_table, corrected, "\n".join(f"- {p}: {u[:50]}..." for p, u in links)))

# ---- 7. convergence (synthetic) ------------------------------------------
print("=== 7. convergence ===")
print("  page1_fit=92% (>=85 ok), deep_fit=68% (>=60 ok), under_cap=True, residual=cleanable")

# ---- 8. outputs (QA fixture only — never pollute /runs or /output) ---------
# The QA dry-run must NOT write into /runs/<client>/ or /output/<client>/,
# because live AM sessions read those as real client state. A stray synthetic
# client there is misread as "work in progress" (happened with demo-dental).
outdir = os.path.join(REPO, "_qa_fixture", CLIENT, "output")
rundir = os.path.join(REPO, "_qa_fixture", CLIENT, "runs")
os.makedirs(outdir, exist_ok=True)
os.makedirs(rundir, exist_ok=True)

with open(os.path.join(outdir, "final_urls.md"), "w") as f:
    f.write("# Final URLs — " + CLIENT + "\n\n")
    f.write(f"- {child['vertical']} / {child['geo']} / {child['headcount']} — under cap\n")
    f.write(f"  {child['url']}\n")

with open(os.path.join(outdir, "criteria_sheet.tsv"), "w") as f:
    f.write("\t".join(templates.CRITERIA_SHEET_HEADER) + "\n")
    f.write(templates.criteria_row({
        "id": child["id"], "tool": child["tool"], "vertical": child["vertical"],
        "geography": ",".join(child["geo"]), "headcount": ",".join(child["headcount"]),
        "industry_codes": "5a1c1b2d0000000000000000", "titles": ",".join(icp["buyer_titles"]),
        "count": child["count"], "status": "ready", "url": child["url"],
    }) + "\n")

with open(os.path.join(outdir, "cleanup_checklist.md"), "w") as f:
    f.write("# Export cleanup checklist\n\n")
    for item in templates.CLEANUP_CHECKLIST:
        f.write(f"- [ ] {item}\n")

state = {"client": CLIENT, "round": 2, "searches": [child],
         "fix_history": [{"round": 2, "what": "dropped pediatric_dentistry", "why": "40% miss"}],
         "no_improvement_streak": 0}
with open(os.path.join(rundir, "state.json"), "w") as f:
    json.dump(state, f, indent=2)

print("=== 8. outputs written ===")
print("  output:", outdir)
print("  state :", os.path.join(rundir, "state.json"))
print("\nDRY-RUN OK")
