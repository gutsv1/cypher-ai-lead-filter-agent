# Cypher: AI lead filter agent for Apollo and ZoomInfo

Cypher turns a client's ideal customer profile into clean, paste-ready Apollo and ZoomInfo people searches. It checks what comes back, fixes the filters, and splits big searches so each one stays under the 10,000 export cap. It replaced about **20 rounds of manual trial and error per client** with one guided loop.

Built by Usman for a US outbound agency. It hands clean lists to its sibling agent, [Atlas](https://github.com/gutsv1/atlas-ai-email-agent), which writes the emails.

> This is a cleaned copy for demonstration. All clients, people and IDs in this repo are fictional placeholders.

![The problem and the fix](docs/images/problem.png)

## What it does

| Input | Output |
|---|---|
| A plain-English ICP: "VP Sales at US SaaS, 50 to 200 staff, no agencies" | Paste-ready search URLs, each under the 10,000 cap |
| Or an existing Apollo or ZoomInfo search URL to fix | A table of what changed and why, plus a criteria-sheet row documenting the final filters |

Cypher stops at the URL. It never exports or pulls leads.

## How it works

![The loop](docs/images/loop.png)

```mermaid
flowchart LR
  A[ICP from the AM] --> B{Gaps?}
  B -- yes --> Q[Ask, never guess] --> A
  B -- no --> C[Build Apollo URL / ZoomInfo search blob]
  C --> D[Read count + sample rows]
  D --> E[Score: wrong titles, industries, size bands, overlaps]
  E --> F{Clean and under cap?}
  F -- no --> G[Fix filters or split the search] --> D
  F -- yes --> H[Final URLs + criteria row]
```

- **Never guesses an ICP field.** A wrong guess gives a list that looks fine and targets the wrong market, so it asks the AM about every gap.
- **Rules as code.** `lib/` encodes and decodes Apollo URL parameters and ZoomInfo's base64 search blob (both checked against real URLs), builds page links, checks the cap, detects overlapping employee bands and advises how to split oversized searches.
- **Learns per tool.** `lib/filter-rules.md` and `lib/LEARNING.md` hold the traps found in each tool (dead industry IDs, title keywords that pull in recruiters, subsidiaries that look small).
- **Resumable.** State is saved every round, so an AM can come back a day later and pick up where they left off.
- **Driven from Slack.** AMs talk to it in plain English. See `HOW_TO_USE.md`.

## Try it

Requires Python 3.10+.

```bash
git clone https://github.com/gutsv1/cypher-ai-lead-filter-agent && cd cypher-ai-lead-filter-agent
pip install -r requirements.txt
python3 -m pytest -q          # 51 tests, including adversarial cases
python3 scripts/dry_run.py    # full loop on a fictional dental-clinic ICP: build, cap check, split, page links, scorecard, fix table
```

Example from the dry run:

```
=== 2. cap check on reported count ===
   count 18500 exceeds export cap 10000; must split before use
=== 3. split advised: sub_industry ===
  produced 3 searches, invariants intact
=== 7. convergence ===
  page1_fit=92% (>=85 ok), deep_fit=68% (>=60 ok), under_cap=True, residual=cleanable
DRY-RUN OK
```

`profiles/demo-saas.md` shows a finished client profile with its fix history.

## Results

![Results](docs/images/results.png)

## Stack

Python (URL and blob codecs, paging, cap checks, band overlap, split advisor), an LLM agent for intake, scoring and judgement, Slack as the front end, pytest.

## Repo map

| Path | What it is |
|---|---|
| `lib/` | Deterministic rules as code plus the tool knowledge base |
| `tests/` | pytest suite |
| `scripts/dry_run.py` | End-to-end demo on fictional data |
| `profiles/` | Per-client ICP, tool state and fix history (`_TEMPLATE.md`, `demo-saas.md`) |
| `SPEC.md`, `PLAN.md` | The build spec and plan |

## Contact

Usman, cold email and outbound systems. Reach me on Upwork.
