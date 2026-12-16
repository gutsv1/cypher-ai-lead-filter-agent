# Cypher — Implementation PLAN

**Spec:** `/root/attachments/cypher-spec.md` · **Repo:** `/path/to/cypher` · **Gates:** SPEC ✅ → **PLAN (this)** → build → QA

---

## 1. What gets built

Four layers, in dependency order. `lib` first (everything consumes it), skills second (loop calls them), ops layer third, QA last.

| # | Layer | Deliverable | Location |
|---|---|---|---|
| 1 | Deterministic lib | Python modules + pytest suite enforcing the 5 mechanised rules | `/path/to/cypher/lib/`, `tests/` |
| 2 | Tool skills | `apollo-filter-fixer`, `zoominfo-filter-fixer` | agent custom skills |
| 3 | Ops layer | `cypher-loop` orchestrating skill + intake + state + convergence | agent custom skill |
| 4 | Repo scaffolding | profiles/runs/output structure, profile + state schemas, README | repo |

**Runtime decision:** lib is **Python 3 + pytest**, executed by Cypher via shell during rounds. Skills are the agent platform custom skills (`skill_manager`), loaded every round (spec §9 — re-read per round, not per session).

---

## 2. Layer 1 — `lib/` (the mechanised rules)

Five spec-§9 rules become code with failure-mode tests. ASCII-only throughout; every URL is round-trip decoded before it is returned.

```
lib/
  apollo_url.py        build/parse Apollo search URLs; &page=N appender;
                       param canonicalisation (industryTagIds, titles, headcount, geo)
  zoominfo_blob.py     decode base64 payload, read/patch "page": N, re-encode;
                       blob round-trip validation
  paging.py            page-depth math from count (25/page), clamped to the 100-page
                       UI render ceiling: page 1 / ~40% / ~85% when total ≤ 100 pages;
                       else {1, 50, 100} + explicit flag that pages beyond 100
                       (row ~2,500) are not renderable in either tool's UI.
                       build_page_links() → up to 3 clickable links per URL
  capcheck.py          export-cap check (10,000 universal); never passes silently
  bands.py             headcount band overlap validator (boundary-inclusive check)
  split_advisor.py     split order: sub-industry → band → geo → vertical;
                       returns the split + the byte-identical invariant for other fields
  roundtrip.py         decode-validate any generated URL before it is emitted
  templates.py         scorecard template (segment → n/25 → named examples → fit/partial/miss),
                       criteria-sheet-row template, cleanup-checklist template
tests/                 pytest, one file per module + adversarial suite
```

**Adversarial tests (the ones that matter):**
- Curly quote / smart dash / non-ASCII injected into a param → rejected with the offending char named
- Every built URL decodes back to the intended param set (round-trip property test)
- Page-depth: 9,500 count → total 380 pages, but UI ceiling clamps sampling to {1, 50, 100} + flag (golden test)
- Page-depth: 1,200 count → 48 pages → samples {1, 20, 41} (no clamp)
- Page index > 100 requested → clamped to 100, never emitted as a clickable link
- Overlapping bands (e.g. 8–15 / 15–30) → rejected at the shared boundary
- Count > 10,000 → hard fail, never a warning
- Split invariants: every non-split field byte-identical across split URLs
- ZoomInfo blob: page patched inside payload does not corrupt sibling keys; re-decode verifies

**Coverage target:** all modules + adversarial suite green before any skill is written.

---

## 3. Layer 2 — tool skills

Both skills share a mandatory header, then tool-specific knowledge.

**Shared header (top of every skill body, before anything else):**
1. **Slack-relay rule** — per-round posts use the strict template only: count ask, or fix table + URL + page links. Round internals, scorecard working, and state frames go to `/runs/<client>/`, never to a final reply.
2. **Never invent a slug, NAICS code, or tag ID** — wrong values fail silently. Ask the AM to select in-UI and send the URL back.
3. **Re-read this skill at the start of every round.**
4. Never state a count/page/fit% not pasted by the AM; ask again on summarised/truncated pastes.

**`apollo-filter-fixer`** — param map (industryTagIds, organizationNumEmployeesRanges, personTitles, geo fields), known Apollo filter traps and behaviours, page-link mechanics, typical backfiring exclusions.

**`zoominfo-filter-fixer`** — base64 blob structure, doziIndustry slug usage (confirmed/unverified discipline), signal filters (intent, Likely to Engage) = opt-in only, page-in-blob mechanics, known ZoomInfo traps.

Skill knowledge comes from the spec + what Usman supplies during build (§6 below); anything unverifiable is marked as such rather than asserted.

---

## 4. Layer 3 — `cypher-loop` (ops skill)

The state machine around the two tool skills:

- **Intake:** ask for the Messaging Worksheet / written ICP; interview every gap; never guess a field (never-guess checklist embedded). One recommendation, once — tool or vertical — then obey the AM without re-arguing.
- **Profile:** create `/profiles/<client>.md` from the template at first intake; update Tooling/Searches/Fix-history every round.
- **Loop:** per round — read skill → read `/runs/<client>/state.json` → build/score via lib → write state → emit ONE templated Slack message.
- **Splitting:** via `split_advisor`; marginal overage flagged, not split unasked.
- **Convergence:** page-1 ≥85%, deep ≥60%, under cap, residual misses export-cleanable; state which threshold each search met; no "ready" claim without a deep-page check. **Deep-page checks are bounded by the 100-page UI ceiling** — for a list over ~2,500 rows the deepest renderable page is 100, and Cypher flags that anything beyond is unverifiable in-UI rather than claiming it verified.
- **Circuit breaker:** 3 consecutive rounds with no measurable fit improvement → stop, report, escalate.
- **Guardrails:** wrong-way count movement → name the edited field as suspect; compliance geographies (CASL, sanctioned) → own saved search, flag only; never silently drop an AM-set filter.
- **Outputs:** `/output/<client>/` — final URLs (labelled), criteria sheet rows, cleanup checklist (dedupe and title cleanup marked manual).
- **Boundary:** deliverable is the URL. No export, no Atlas handoff, no agent-to-agent messaging.

**State schema** (`/runs/<client>/state.json`): `client`, `round`, `searches[]` (id/tool/vertical/geo/headcount/count/status/url), `pending_asks[]`, `pasted_pages[]`, `scorecards[]`, `fix_history[]`, `no_improvement_streak`.

**Repo scaffolding:** `profiles/`, `runs/`, `output/` (gitignored except templates), `lib/`, `tests/`, profile template, README rewrite.

---

## 5. QA (the money gate)

Per spec §12 — a filter that looks right but quietly excludes the real market is the failure that costs money.

1. Full pytest suite green (incl. adversarial).
2. **Dry-run pilot:** one synthetic client end-to-end with me playing the AM — intake gaps → one-recommendation-once → over-cap split → page pastes → scorecards → fix → convergence → outputs. Every Slack message checked against the template.
3. **Guardrail probes:** count invented → refused; summarised paste → asked again; invented slug → refused; band overlap → rejected; URL with curly quote → rejected.
4. QA report → **QA gate** to Usman before first real client.

---

## 6. Inputs needed from Usman (build blockers / unblockers)

1. **Sample URLs** — 2–3 real Apollo search URLs and 1–2 ZoomInfo URLs containing the base64 blob. The blob module is guesswork without one.
2. Apollo industry tag-ID source (or the agreed "AM selects in UI, pastes URL back" flow as the only path).
3. ZoomInfo doziIndustry slug list source (feeds the confirmed/unverified discipline).
4. One real client for the first live pilot (or confirm synthetic-only for now).

Only #1 blocks the build start; the rest can land mid-build.

---

## 7. Risks

| Risk | Mitigation |
|---|---|
| ZoomInfo blob format guessed wrong without a sample | Blocked on sample URL; unit tests written first, module filled in on receipt |
| Deep-page verification capped by the 100-page UI ceiling | Sampling clamps to ≤100; over-ceiling lists flagged as only page-100-verifiable, never claimed fully deep-checked |
| Skill knowledge asserted without evidence | Mark unverified; never invent; AM-confirmation loop is the source of truth |
| Skill instructions drift over long loops (Atlas Fork) | Re-read-per-round rule is mechanical in `cypher-loop`; circuit breaker caps length |
| Open decision #1 (watchdog) | Deferred per spec — default unwatched initially; revisit at PROD |

---

## 8. Out of scope (per spec §10)

Running searches, exporting/enriching, email copy, Messaging-Worksheet edits, overriding the AM, agent-to-agent with Atlas.
