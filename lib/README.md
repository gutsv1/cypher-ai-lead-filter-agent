# /lib — reference tables, rules, and shared code

Single canonical home for Cypher's durable knowledge. Skills point here — do not
duplicate these tables into a skill body or into memory. Append new confirmed
values here on sight (see `LEARNING.md`).

## Reference tables (durable data)

| File | Purpose |
|---|---|
| `LEARNING.md` | **Read first.** The auto-learn rule: every incoming URL is decoded and new values recorded without being asked. |
| `filter-rules.md` | Cross-tool rules, segment traps, keyword traps, title traps, silent-failure checklist, compliance |
| `apollo-industry-ids.md` | Confirmed Apollo `organizationIndustryTagIds[]` hex IDs — global to Apollo, reusable across all clients |
| `zoominfo-slugs.md` | Confirmed ZoomInfo `doziIndustry` slugs, enum values, buyer-intent topic IDs |
| `atlas-bugs-reference.md` | Atlas's bug log — the inherited failure modes in SPEC §9 |
| `agency-baseline.md` | Worked the agency Outbound baseline spec + full paste-ready US URL (clone template) |

## Code modules (deterministic rules — the mechanised SPEC §9 checks)

| Module | Does |
|---|---|
| `apollo_url.py` | Parse/rebuild Apollo query strings; `set_page` appends `&page=N` |
| `zoominfo_blob.py` | base64 decode/encode of the `query` blob (handles `%3D` padding); set `page` inside the blob |
| `paging.py` | Page-depth math from count (25/page), clamped to the 100-page UI ceiling; `build_page_links` |
| `capcheck.py` | Export-cap check (10,000) + marginal-overage flag |
| `bands.py` | Headcount band parse + boundary-inclusive overlap validation |
| `split_advisor.py` | Split order (sub-industry → headcount → geo → vertical) + invariant enforcement |
| `roundtrip.py` | ASCII-only enforcement + URL parse/re-encode round-trip validation |
| `templates.py` | Enforced scorecard, Slack message, criteria-row, cleanup-checklist templates |

Run tests: `python3 -m pytest -q` (from repo root).
