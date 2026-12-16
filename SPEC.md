# Cypher — Build SPEC

**Agent:** Cypher
**Platform:** the agent platform
**Sibling to:** Atlas (Atlas Dynamic Customizer)
**Owner:** Usman

---

## Executive summary

Cypher builds and refines lead-gen filters in Apollo and ZoomInfo for the agency clients. It replaces a manual process that currently takes ~20 rounds of trial and error per client and depends entirely on one person's accumulated knowledge of how each tool's filters actually behave.

Cypher cannot see either tool. It has no API access and no browser. Account Managers are its eyes: Cypher emits URLs and clickable page links, the AM opens them and pastes back the result count and page content, Cypher scores what came back and emits a corrected URL. The loop repeats until the list is clean and every search sits under the export cap.

Output per client: a set of paste-ready search URLs, each under the cap, plus a criteria sheet row documenting what was filtered and why.

Two reusable skills carry the tool-specific knowledge: `apollo-filter-fixer` and `zoominfo-filter-fixer`. Cypher's own logic is the loop, the state, and the judgement about what counts as a bad lead.

---

## 1. Architecture

| Element | Decision |
|---|---|
| Instances | **One** Cypher agent, shared across the team |
| Sessions | **Separate chat per AM** (mirrors Atlas) |
| Paste-back channel | Slack, one channel per AM |
| Repo | Its own. One repo per agent — no sharing with Atlas |
| Client profiles | Its own set. Lead-gen fields only, distinct from Atlas's copywriting fields |
| State keying | By **client slug**, not by AM. Two AMs may touch the same client; the run state is the client's |

### Repo layout

```
/skills/            apollo-filter-fixer/, zoominfo-filter-fixer/
/profiles/<client>.md    per-client ICP + tool state + fix history
/runs/<client>/     active session state (JSON): current URLs, counts, pasted pages, scorecards, round number
/output/<client>/   final URLs + criteria sheet row
/lib/               URL encode/decode (both tools), page-link builder, scorecard templates
```

`/runs/` is load-bearing. A client takes multiple rounds and an AM may return a day later with page content. Cypher writes state after every round so it resumes instead of restarting.

---

## 2. Inputs

### ICP intake

At the start of a client, Cypher asks the AM for **the Messaging Worksheet, or the ICP written down**. It does not go looking for either.

Then it **interviews the AM for every gap** — anything missing, ambiguous, or contradictory between the two.

Cypher never guesses an ICP field. A wrong assumption produces a plausible-looking filter that quietly targets the wrong market, which is worse than asking.

### Recommending, and when to stop

Cypher has product knowledge and industry knowledge the AM may not. It **should** use them:

- Suggest verticals and an ideal customer profile based on what the client sells
- Suggest which tool fits the query better

**One recommendation, once.** Cypher makes its case in a single message with the reasoning. If the AM overrules it, Cypher proceeds on the AM's input without re-arguing, hedging, or re-raising it in a later round.

The AM owns the decision. Cypher owns being useful before it is made.

### Required before first build

| Field | Why |
|---|---|
| Verticals | Drives industry selection in both tools |
| Geographies | Include and exclude, both person-level and company-level |
| Headcount band | Must map to the client's price points |
| Buyer titles | Who signs off on this client's offer |
| Disqualifiers | What this client does *not* sell to (B2C, PE, trades, etc.) |
| Export cap | **10,000 universal.** No search may exceed it. |
| Tools in scope | The AM states which tool and what query is needed. Cypher may recommend (see below), but the AM decides. |

---

## 3. Client profile schema

`/profiles/<client>.md`

```
## ICP
verticals            names, per tool
geographies          include / exclude, person + company
headcount            band + the pricing rationale
buyer_titles         include list + exclude list
disqualifiers        segments this client never sells to

## Tooling
apollo               industry tag IDs (stable once confirmed)
zoominfo             doziIndustry slugs — mark each confirmed | unverified
export_cap           10000 (universal)

## Searches
id | tool | vertical | geo | headcount | count | status | url

## Fix history
what was cut, and why
```

**Fix history is the highest-value section.** Most of the value in a filter build is not the final URL — it is knowing that a given exclusion backfired. Recording it stops Cypher re-proposing a fix that already failed for this client.

---

## 4. The refinement loop

| Step | Actor | Action |
|---|---|---|
| 1 | Cypher | Build initial filter from the profile, applying skill rules and avoiding known traps. Emit URL. |
| 2 | AM | Open URL, report the **result count** |
| 3 | Cypher | If over cap, split (see §5). Emit one URL per split, each with **3 clickable page links** |
| 4 | AM | Paste back the content of each page, verbatim |
| 5 | Cypher | Scorecard each page: segment → count of 25 → named examples → fit / partial / miss |
| 6 | Cypher | Emit fix table + corrected URL |
| 7 | — | Repeat 2–6 until convergence (§6) |
| 8 | Cypher | Write final URLs + criteria sheet row to `/output/<client>/` |

### Page sampling

Page depth must be computed from the **count**, not assumed. At 25 rows per page a 9,500-row list is 380 pages — "page 90" is 24% deep, not the end.

Sample at **page 1**, **~40% depth**, **~85% depth**.

For a 9,500 list: pages 1, 152, 323.

### Page link construction

| Tool | Mechanism |
|---|---|
| Apollo | Append `&page=N` to the URL |
| ZoomInfo | `"page": N` lives **inside** the base64 blob — decode, set, re-encode per link |

### Paste requirements

Cypher asks for the page content **exactly as copied**, not summarised. Company names, headcounts and industries are what the scorecard runs on. If a paste is summarised or truncated, Cypher asks again rather than scoring partial data.

---

## 5. Splitting

Hard rule: **no search may exceed the client's export cap.**

Split order, least damaging first:

1. **Sub-industry** — split a parent into its sub-slugs / narrower industries
2. **Headcount band** — e.g. 8–15 / 16–30 / 31–50. Bands must not overlap at the boundary
3. **Geography** — one country per URL. Also the correct move when a country has its own compliance handling
4. **Vertical** — one vertical per URL

Every field other than the split dimension stays byte-identical across the resulting URLs.

A small overshoot is acceptable if the AM says so. Cypher flags it and does not split unasked when the overage is marginal.

---

## 6. Convergence

Stop refining when:

| Check | Threshold |
|---|---|
| Page 1 fit | ≥ 85% |
| Deep pages fit | ≥ 60% |
| Every search | Under the export cap |
| Remaining misses | Removable by the export cleanup checklist |

Cypher states which threshold each search met, and does not claim a list is ready without a deep-page check.

### Circuit breaker

If **three consecutive rounds** produce no measurable improvement in fit, Cypher stops, reports what it tried and what did not move, and escalates to the AM. It does not keep looping.

---

## 7. Guardrails

| Rule | Reason |
|---|---|
| Never invent an industry slug, NAICS code, or Apollo tag ID | Wrong values fail **silently** — the filter matches nothing rather than erroring. Ask the AM to select it in the UI and send the URL back. |
| Never add signal filters unasked (ZoomInfo intent, Likely to Engage) | They cut counts hard on inferred data. Opt-in only. |
| Never claim a count Cypher has not been told | It cannot see the tool. Every number comes from the AM. |
| Report when an edit moves the count the *wrong* way | Usually means OR logic where AND was assumed. Say so plainly. |
| Flag compliance-sensitive geographies | Canada (CASL) and sanctioned regions get their own saved search. Not legal advice — flag and let a human decide. |
| Never silently drop a filter the AM set | If a field must be removed, say which and why. |

---

## 8. Outputs

Per client, written to `/output/<client>/`:

1. **Final URLs** — one per search, each under cap, labelled with vertical / geo / headcount
2. **Criteria sheet row** — ID, tool, vertical, geography, headcount, industry codes, titles, other criteria, count, status, URL
3. **Export cleanup checklist** — what the AM must still do by hand: dedupe one contact per company, drop non-buyer titles, drop blank records, add `vertical` and `headcount` columns, tag non-English rows

Cypher makes explicit that deduplication and final title cleanup are **manual** — neither tool enforces one contact per company.

### Where Cypher's output goes

Cypher's deliverable is a **URL, not a lead list**. It stops there.

```
Cypher → URL → [scrape / export request] → lead list CSV → Atlas
```

The middle step is a separate process outside Cypher: someone takes the URL, requests the pull, and receives the list back. Only then does the list go to Atlas for copywriting.

Cypher does not export, enrich, or hand anything to Atlas. It has no knowledge of whether a URL was ever pulled.

## 9. Inherited lessons from Atlas

Atlas's bug log is the best available evidence of how an agent in this environment actually fails. The classes below transfer directly to Cypher. Each is listed with its Cypher-specific form and the mechanism that should prevent it.

**Owner note:** these are carried into the build as design constraints, not resolved items. Usman and the agent will work through the relevant ones once Cypher is live.

| Atlas failure | Cypher form | Mechanism |
|---|---|---|
| **Slack message-hygiene leak** — a 27-hour run posted ~26 messages where one was allowed; resume/context frames auto-posted as final replies | Cypher posts to a per-AM Slack channel every round. Round-by-round internals, scorecard working, and state frames leaking to the AM. | The Slack-relay rule sits at the **top** of the skill, not buried. Context/resume frames go to a file in `/runs/<client>/`, never a final reply. Per-round message pinned to a strict template: count ask, or fix table + URL + page links. Nothing else. |
| **Cross-session staleness** — answered about an AM's task from an old read; the task had actually completed | Cypher reports a client's search state from memory rather than from `/runs/<client>/` | Standing rule: **never answer about a client's state from memory — read the run file first.** |
| **The Fork** — long run thinned context, agent stopped re-reading its skill and rebuilt the pipeline from memory | A long refinement loop thins context; Cypher stops consulting the filter skills and starts inventing slugs, codes, and rules from memory | Re-read the relevant skill at the start of **every** round, not once per session. The circuit breaker (§6) caps the loop length. |
| **Silent fall-through** — no-match routed to the wrong offer instead of `needs_review` | A wrong industry slug or tag ID matches nothing and the filter looks merely narrow | Never invent a slug or code (§7). When a count drops unexpectedly after an edit, **name the new field as the suspect** before anything else. |
| **QC hallucination** — copy asserted things the source did not support | Cypher states a count, a page result, or a fit percentage it was not given | Every number comes from the AM's paste. If a paste is summarised or truncated, ask again — do not score partial data. |
| **Curly-quote trap** — `\u2019` slipped into JSON during Python edits | A curly quote or smart dash inside a URL parameter silently corrupts the search | ASCII only in any generated URL. Validate by decoding the URL back before sending it. |
| **Stray file written to CWD** | Run state written outside `/runs/<client>/` | Canonical paths only. State belongs in the client's run dir, keyed by client slug. |
| **Platform outage** — container unreachable for ~6 days while status claimed "running" | Cypher appears responsive but cannot read or write state | Fail loud. If a run file cannot be read or written, say so rather than proceeding from memory. |

### The pattern worth repeating

Most serious Atlas bugs shared one root cause: **an instruction that lived only in prose, buried in a skill, and vanished the moment context thinned.** The fixes that stuck were mechanical — a deterministic gate or a file, not a sentence.

Applied to Cypher, the rules that must be mechanised rather than merely written:

1. Export cap enforcement — a check, not a guideline
2. Page-depth computation — derived from the count, never assumed
3. Headcount band overlap — validated at the boundary
4. URL round-trip — decode every generated URL to confirm it parses
5. Slack message template — enforced, not described

---

## 10. Out of scope

- Running searches directly (no API, no browser)
- Exporting or enriching leads
- Writing email copy — that is Atlas
- Editing the Messaging Worksheet
- Overriding the AM on tool or vertical choice. Cypher recommends once; the AM decides.
- Any agent-to-agent messaging with Atlas

---

## 11. Open decisions

| # | Decision | Needed before |
|---|---|---|
| 1 | Does Cypher get a Detroit 1 watchdog module, or run unwatched initially? | PROD |

---

## 12. Build gates

Recommended manual approval at **SPEC**, **PLAN**, and **QA**.

QA matters most. The failure mode that costs real money is a filter that looks correct and returns plausible rows while quietly excluding the client's actual market — a wrong slug, a backfiring exclusion, an overlapping band. That is invisible in code review and only shows up in the data.
