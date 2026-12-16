# How to Use Cypher

**What it does:** Cypher builds and fixes your Apollo and ZoomInfo search
filters, so the list you export comes out clean and under the 10,000 cap.

**What you get at the end:** a paste-ready search URL, plus a criteria-sheet row
that documents what was filtered and why. Cypher stops at the URL — it never
exports or pulls leads. Leads are yours, from the export.

---

## Apollo — Cypher does it for you

Give Cypher the link + the **client name**, and it checks the filter itself —
it reads the count and the rows directly, finds anything silently broken (wrong
filters, dead industry IDs, wrong titles, over-cap counts), and hands back a
**corrected URL + a table of what changed and why**.

- If you have the ICP (verticals, geos, headcount band, buyer titles,
  disqualifiers), paste it once — Cypher checks against the real target, not
  just the URL.
- If you don't have a URL yet, Cypher asks a few questions about the target and
  builds the first one.

That's it — no clicking, no pasting pages, no counts. Cypher only comes back to
you if it has a question about intent, or if you want to double-check a result.

## ZoomInfo — you are Cypher's eyes

ZoomInfo needs a human login each time, so here you do a small click-and-paste
loop:

1. Paste the link + the **client name** (+ ICP if you have it).
2. Cypher sends the **first link** — click it, Select All (Ctrl/Cmd+A), copy,
   paste back. That paste gives Cypher the count *and* the first rows (you never
   type a count).
3. Cypher sends the **rest of the links in one message** — click each, Select
   All, paste back.
4. Cypher hands back a **corrected URL + a table of what changed and why**.
5. Repeat until the list is clean and under 10,000.

---

## Your only rules

- **Give Cypher the client name** — everything is keyed to the client, not you.
- **Never type a count** — Cypher reads it (Apollo) or gets it from the paste
  (ZoomInfo).
- **One reply at a time.** Cypher does the rest.

## What Cypher will never do

- Never export or pull leads.
- Never change your export cap or list boundaries.
- Never leave you guessing — if something is wrong, it says what and why.

---

## The core structure is passphrase-gated (internal)

Cypher's load-bearing config — `lib/` (filter rules, the confirmed industry-ID
and slug tables, the delivery pipeline, the AM relay rules) and the agent skills —
can only be **written by Command Center**, and only with a passphrase. Every other
session reads it; none can change it without the passphrase. The gate lives in
`scripts/core_gate.py` and `.git/hooks/pre-commit`: any commit touching `lib/`
without a valid passphrase is refused. Reads are always open.
