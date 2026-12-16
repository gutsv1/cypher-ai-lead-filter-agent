# CANONICAL — version + change log (Command Center owns this file)

The canonical-route gate. Command Center is the **only** writer of Cypher's
canonical knowledge: the lib tables and the agent skills. AM sessions are
read-only consumers — they read this file and the tables at the start of every
round (skill §0) and answer from disk, never from memory or a stale seed.

Append a `## vN` entry every time a skill or a lib table changes. Bump VERSION.

## Core-structure passphrase gate (2026-10-13, Usman)
The canonical core — everything under `lib/` plus the agent skills — is now
**passphrase-gated for WRITES**. Reads stay open (AM sessions must still read
this file and the tables every round). But no commit that touches `lib/` can
land without the owner's passphrase.

Mechanics:
- `scripts/core_gate.py` holds a salted SHA-256 of the passphrase (never the
  passphrase itself) and a `--pre-commit` mode.
- `.git/hooks/pre-commit` (source: `scripts/pre-commit`) refuses any commit whose
  staged set touches `lib/` unless `JHS_CORE_PASSPHRASE_VALUE` verifies. That env
  var is exported by the platform ONLY when the command references
  `{{secret:CORE_PASSPHRASE.value}}` — i.e. only Command Center (which holds the
  secret) can authorise a core commit.
- The gate is a strong tripwire + policy enforcement, NOT tamper-proof crypto: all
  sessions share one container/filesystem, so a determined session could in theory
  work around it. It reliably stops accidental/wandering core edits and makes any
  unauthorised attempt loud. If a session needs a core change, it asks Command
  Center; it does not bypass the hook.
- `scripts/core_gate.py --check` lets any session test whether it can write core
  before trying.

VERSION: 15
### v15 (2026-10-13) — cross-agent comms protocol
- New `lib/agent-comms-protocol.md`: how Cypher talks to OTHER agents (external
  agents AMs connect via `agent_connect`), distinct from same-agent `session_send`.
  Covers channel mechanics, the trust boundary, self-contained one-destination
  message format, and the connect handshake.
- Trust model (Usman's ruling): connected agents are TRUSTED — they may direct
  routine Cypher work (perfect/build filters, process + deliver lead lists) on
  their say-so. Still gated regardless of requester: core-structure writes,
  passphrase, credentials/secrets, Slack posts toward AMs, and exports beyond the
  pipeline.

### v14 (2026-10-13) — core passphrase gate; Apollo/Export-Apollo split; form redesign
- **Passphrase gate** added: commits touching `lib/` now require the owner's
  passphrase (see section above). `scripts/core_gate.py` + `scripts/pre-commit`
  + `.git/hooks/pre-commit`.
- **Apollo vs Export Apollo clarified** (two tools, two passwords, neither
  "misnamed"): `APOLLO_PASSWORD` = Apollo (`app.apollo.io`); `EXPORT_APOLLO_PASSWORD`
  = Export Apollo (`app.exportapollo.com`). Export Apollo has NO password→token API
  to call — everything is done in the already-logged-in browser.
- **Export Apollo form redesign** registered (`filter-rules.md` §run-config): field
  renames, "+ Add another link" (multi-URL), email verification now +0.25/record.
- **Processing alert is mandatory same-pass** (`delivery-pipeline.md`): sent right
  after `Processing in scrapper` write-back, never deferred to the delivery pass.
- **AM relay silence** (`am-delivery-relay.md`): after posting a delivery alert to
  Slack, the AM session says nothing — no "relayed verbatim", no permalink report.

### v13 (2026-10-08) — autonomous delivery pipeline handed to a dedicated session
- New `lib/delivery-pipeline.md`: the full Apollo-tab delivery loop (sweep every
  30 min, process `Requested by AM` rows, deliver Completed scrapes, single-path
  AM alerts, split→rows convention, wrong-premise flag-don't-fix).
- Dedicated session **`Lead List Tracker - Apollo (automated)`** (`4d567d35…`) is
  the SOLE owner of Apollo-tab delivery. Its cron `delivery-pipeline-sweep`
  (`*/30 * * * *` UTC) runs the sweep; no other session submits scrapes or writes
  delivery rows.
- Alert-doubling bug fixed: every AM alert is ONE message, one post, no two-hop
  relay. Root cause was `session_send` relay + re-post both surfacing the text.
- **Delivery Status settled:** the write-back Status on delivery is
  `Delivered to sheet` (exact dropdown value, lowercase "s"). The Status column
  has a strict dropdown (`strict: true`) so the API write must match exactly;
  `RAW delivered` is no longer used by Cypher.
- **Row floor:** the delivery sweep only touches Apollo-tab rows ≥ 500. Rows
  before 500 are too old and skipped entirely (never processed/flagged/alerted).
- **AM alert style:** alerts are written like a real person — `Hey <FirstName>,`
  then a plain sentence, no meta narration, no jargon, no backticks, no timestamps.
  Delivered alerts carry a Slack-mrkdwn hyperlink `<url|Client - Row N>`.
- **AM alert path (verified broken, now fixed):** `session_send` to the AM session
  alone does NOT reach Slack — it lands as an agent note and the AM session ignores
  it ("no relay directive"). The AM session must hold a STANDING RULE to post
  delivery alerts (messages starting `Hey <FirstName>,`) to its connected Slack
  channel via `slack_send`, exactly once. That rule now lives in
  `lib/am-delivery-relay.md` and every AM session reads it. Both steps are required;
  neither is sufficient alone.

### v12 (2026-10-07) — Export Apollo is the consumer; roster change
- **Export Apollo** (`app.exportapollo.com`, Alex login) is where the deliverable
  URL is scraped. `filter-rules.md` §11 records its hard constraints: it silently
  DROPS Net New (`prospectedByCurrentTeam[]=no`), Buying Intent, Signals, Saved
  Lists, Companies Tab, Saved Tabs — so the URL must never be built on those.
  Min 1,000 contacts (no refund under 1,000), max 1M; scraper email verification
  is OFF (0 credits) so `contactEmailStatusV2[]=verified` MUST be in the URL;
  sort must be real (`recommendations_score`), never `[none]`.
- `apollo-filter-fixer` v8 adds §2e ("perfect for Export Apollo, not the Apollo
  UI") + §8 step 5 (check compatibility before delivering).
- **Lead list request sheet** confirmed: `Lead list requests tracker - the agency`
  (tabs `Apollo` + `Zoom Info`), `Apollo Filter` col = the handoff URL; `Filter
  Count` col is empty (never recorded).
- **Roster:** Two former AMs are GONE — active AMs are Drew, Finley Brooks,
  Emery Stone, Casey, Blake only.


## Changelog

### v11 (2026-10-06) — over-cap: deliverability filters before splitting
- Over cap → add `contactEmailStatusV2[]=verified` + `contactEmailExcludeCatchAll=true`
  FIRST (cut volume *and* improve quality), then split via `split_advisor` only
  if still over. ZoomInfo parallel: `hasEmail=include` (no catch-all filter).
- Caveat kept in `filter-rules.md` §7: catch-all exclusion hits small firms hard
  — flag it when the ICP is SMB rather than silently gutting the segment.
- Apollo industry map 91 → **94 confirmed** via three live client URLs read in-browser:
  Commercial Real Estate `5567e1887369641d68d40100`, Higher Education
  `5567cd4c73696453e1300000`, Media Production `5567e0ea7369640d2ba31600`.

### v10 (2026-10-06) — Apollo is now self-serve (direct browser access); ZoomInfo stays AM-loop
- **Apollo:** the agent is logged into Apollo (Alex's account) via headless
  Chromium and reads counts + rows itself. The AM click-paste loop is now the
  FALLBACK, not the primary path — confirm the ICP/intended purpose ONCE, then
  self-serve the build/fix and hand back the corrected URL + fix table.
- **ZoomInfo:** unchanged — no direct access (MFA on every fresh login), so the
  AM click-paste loop stays PRIMARY.
- Scope does NOT change: browser access is for reading counts/rows to perfect
  filters ONLY — never export, enrichment, or pulling leads.
- Skills bumped: `cypher-loop` v9, `apollo-filter-fixer` v7 (added §2d),
  `zoominfo-filter-fixer` v7 (§9 notes no direct access).

### v9 (2026-10-06) — Slack link rule: mrkdwn `<url|label>` only (CONFIRMED)
- CONFIRMED via live test: bare Apollo/ZoomInfo URLs truncate in Slack at the
  first `[` (`organizationIndustryTagIds[]=` etc.). Slack mrkdwn `<url|label>`
  carries the full URL (brackets, `#` fragment, all params) intact.
- `templates.py` now emits `<url|label>` for every Slack-bound URL
  (`slack_page_ask`, `slack_fix_message`). Pass `paging.build_page_links(...)`
  `(page, url)` tuples to get correct "Page N" labels. NEVER paste a search URL
  bare into a Slack message.

### v8 (2026-10-05) — dead baseline exclusion dropped (Usman decision)
- Removed `organizationNotIndustryTagIds[]=5567cd867369644cf94b0000` (known
  invalid, filtered nothing) from the the agency US baseline URL in `agency-baseline.md`.
  Decision: **drop**, not replace with Computer & Network Security.

### v7 (2026-10-05) — Apollo industry map: 34 → 91 confirmed (bulk harvest)
- Usman sent a "select every industry" URL (87 IDs) + panel listing. Positional
  cross-validation (all 30 prior IDs landed on the right names) confirmed the
  remaining 57 — `lib/apollo-industry-ids.md` now holds **91 confirmed** IDs
  (87 default-dropdown + 4 search-box-hidden: Investment Management, Nonprofit
  Organization Management, Package/Freight Delivery, Utilities).
- This permanently ends the Apollo industry round-trip for the default list.

### v6 (2026-10-05) — Mode B: count comes from the first page paste, never typed
- In fix-a-link intake, the AM no longer types a count. Cypher sends page 1 in
  the same first reply; the AM's Ctrl+A paste carries count + rows.
- Two asks max (client name + ICP-if-handy) + the page-1 link, then stop.

### v5 (2026-10-05) — minimal-step page sampling + Mode B intake exemplar
- **Template change:** `templates.slack_count_ask` is GONE. Ask for pages with
  `templates.slack_page_ask(urls)` — one message, ALL page URLs at once, a brief
  "click each link → Select All → paste back" instruction on top. The count
  comes from the paste (the tool shows "N results"); NEVER ask for a count
  separately.
- **Mode B (fix-a-link) intake** codified as the praised exemplar (cypher-loop
  §4b): direct open, loop in one line, exactly three asks — count, client name,
  ICP-if-handy — then stop. No preamble/echo/method dump.

### v4 (2026-10-05) — canonical route + client-name keying
- Command Center is the sole writer of lib tables + skills. AM sessions are
  read-only consumers; they never merge seeds or append to canonical tables.
- Profiles/state keyed by **CLIENT NAME** (slugified), never the AM's name. The
  AM is an allotment field inside the file; a client can be re-allotted.
- When the client name is missing, ASK — never fall back to the AM's name.

### v3 (2026-10-05) — Apollo industry map complete
- Apollo industry name→ID table is the **34-ID confirmed** map (Usman's map +
  bulk harvest). `lib/apollo-industry-ids.md`.
- `5567cd867369644cf94b0000` is **KNOWN-INVALID** — a one-char typo of
  `5567cd877369644cf94b0000` (Computer & Network Security). Remove on sight.
- Apollo param names CONFIRMED: `organizationIndustryTagIds[]`,
  `qOrganizationKeywordTags[]` / `qNotOrganizationKeywordTags[]` — **NOT**
  `industryTagIds[]` / `qKeywords`.
- Apollo tell for a dead ID: renders as raw hex in the filter chip. ZoomInfo has
  no such tell.

### v2 (2026-10-05) — ZoomInfo + Apollo format confirmation
- ZoomInfo blob param `query`, URL-safe base64 with `=` padding, `page` top-level.
- 100-page UI ceiling (both tools): deep sampling clamps to page 100; beyond
  ~2,500 rows is unverifiable in-UI — never claim a deep check that wasn't run.
# test line
# gate test
