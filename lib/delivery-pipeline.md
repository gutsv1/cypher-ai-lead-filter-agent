# Delivery Pipeline — Lead List Tracker (Apollo tab)

Owner: the dedicated session **`Lead List Tracker - Apollo (automated)`**. This is
the ONLY session that processes requests and delivers lists to the sheet. No other
session submits scrapes or writes delivery rows.

## Live sheet + shared drive
- Live sheet: `YOUR_GOOGLE_SHEET_ID` — Apollo tab, columns A–U.
  Header row 1. Row N = spreadsheet row, not a retyped number.
- Shared drive (scraped CSVs + converted sheets): `0ANMa5iqH0Z7aUk9PVA`.
- Service account key: `/root/.agency/gdrive-key.json` (scopes: spreadsheets + drive).
- Browser is logged into Apollo + Export Apollo (`app.exportapollo.com`, user
  am@example.com agency.com). Reuse it; do not log in again.

## Two tools, two logins — DO NOT CONFUSE THEM (2026-10-13, Usman)
`Apollo` and `Export Apollo` are **two separate tools**, each with its **own
password**. Neither secret is "misnamed". Never call one tool by the other's name,
never swap their passwords, never use one password for the other.

| Tool | What it does | URL | Login | Password secret |
|---|---|---|---|---|
| **Apollo** | build + verify search filters (read count + rows) | `app.apollo.io` | `am@example.com agency.com` | `APOLLO_PASSWORD` |
| **Export Apollo** | the scraper — submit scrapes, poll History | `app.exportapollo.com` | `am@example.com agency.com` | `EXPORT_APOLLO_PASSWORD` |

Same email, DIFFERENT accounts, DIFFERENT passwords. `APOLLO_PASSWORD` is for
Apollo ONLY; `EXPORT_APOLLO_PASSWORD` is for Export Apollo ONLY.

**Export Apollo has NO password→token API you should call.** Do NOT hit an API
endpoint with the password and interpret `token: null` as a wrong password — that
path does not exist for this tool. Do everything in the ALREADY-LOGGED-IN browser:
submit scrapes via the form (List Name / URL / contacts / checkboxes), poll History
via the History page. A `token: null` result means you used the wrong mechanism
(API vs browser), not the wrong password.

## Column map (Apollo tab)
A Client · B AM · K Apollo Filter · L Status · M Leads Delivered · N Completed Lead
List · H Leads Requested. Status values in use: `Requested by AM`, `Processing in
scrapper`, `Delivered to sheet`, `Delivered by Alex`, `Filter Error, please check`.

**DELIVERY STATUS = `Delivered to sheet` (exact dropdown value, lowercase "s").**
The Status column (L) has a strict dropdown (`strict: true`), so the API write MUST
match a dropdown value exactly or it gets rejected. The dropdown options are:
`Requested by AM`, `Filter Error, please check`, `Processing in scrapper`,
`Clay Enrichment`, `Delivered by Alex`, `Approved by AM`, `RAW delivered`,
`Not needed ` (trailing space), `Partial RAW delivered`, `Delivered to sheet`.
Cypher writes `Delivered to sheet` on delivery (never `RAW delivered`).

## Row floor — HARD RULE (2026-10-09, Usman)
The sweep only touches Apollo-tab rows **≥ 500**. Rows before 500 are too old
and are SKIPPED ENTIRELY — never processed, never flagged, never alerted, never
re-flagged. If the row number is < 500, ignore it on every pass. (This is why
row 297 / one lead was held; it is now permanently out of scope.)

## The sweep (recurring cron — every 30 min)
Run BOTH halves every pass, **only for rows ≥ 500**:
1. **Deliver completed scrapes** — poll Export Apollo History; for every scrape
   showing `Completed` that has no `Delivered to sheet` write-back yet, run the
   delivery steps below.
2. **Process new requests** — scan the Apollo tab for rows **≥ 500** with Status
   `Requested by AM`; process each per the steps below.

## Processing a new request
1. Read the row: Client (A), AM (B), Apollo Filter URL (K), Leads Requested (H).
2. Verify the URL in Apollo (browser): read count + page 1 + a deep page. Check
   Export Apollo compatibility (filter-rules.md §11): no Net New / Signals / Buying
   Intent / Saved Lists / Companies Tab / Saved Tabs; `verified` present only if
   cap-driven; real sort (`recommendations_score` / desc); count ≥ 1,000.
3. **Wrong-premise filters → FLAG, do not fix.** If the URL's industry / geo / title /
   headcount contradict the client's stated ICP (a human error), alert the AM and do
   NOT submit. Only repair in-target issues (bad param, invalid ID, over-inclusive
   title within the stated target, over-cap).
4. **Over 10,000** → email filters first (`contactEmailStatusV2[]=verified` +
   catch-all) only if cap-driven; then slice via `split_advisor`. PAUSE and ask the AM
   before processing splits. No answer → follow up 3h, 2 days, PST working hours, then
   process the BIGGER slice and save the smaller.
5. **Email filters are cap-driven only.** If request says "as many as possible" and the
   filter is already under 10k, do NOT add `verified`/catch-all.
6. Submit to Export Apollo (current UI, see filter-rules.md §run-config): List name =
   `<Client> Row <sheet-row>`, Number of records = slightly MORE than the Apollo count,
   Available emails only = OFF, Email verification = OFF (costs +0.25/record), Company
   cleaning = OFF, Extra data = ON, "Use credits", "Submit request".
7. Write Status (L) → `Processing in scrapper`.
8. **SEND THE PROCESSING ALERT NOW, in this same pass** — right after the submit,
   before the pass ends. The processing alert is a REQUIRED step of processing, not
   something to fold into the later delivery alert. Do NOT defer "alert the AM" to the
   delivery pass — the AM must know the list started. If a request was submitted this
   pass and the AM has not yet been told it's processing, that is an incomplete pass.

## Delivering a completed scrape
1. From History get the scraped CSV's Drive file id.
2. Convert: `drive.files().copy(fileId, body={name, mimeType:
   "application/vnd.google-apps.spreadsheet", parents:[SHARED_DRIVE]},
   supportsAllDrives=True)`.
3. Share: `drive.permissions().create(fileId, {type:"anyone", role:"writer"},
   supportsAllDrives=True)` → anyone-with-link = editor.
4. Write back (batchUpdate, USER_ENTERED): L → `Delivered to sheet` (exact dropdown
   value); N → `=HYPERLINK("<converted_url>","<Client> Row <row>_<timestamp>")`.
5. Alert AM: delivered, with the link.

## Alerting the AM — single path, NO doubling, natural human tone
Every alert is posted EXACTLY ONCE, one message per state change. Never send the same
text through two hops. Write the AM like a real person, addressed by name, first line
`Hey <FirstName>,` — no "relay this", no meta narration, no jargon, no "status update"
framing, no backticks, no timestamps. The two alerts, as the AM should receive them:

- Processing:
  `Hey <FirstName>,\n\nYour <Client> list is being scraped now — I'll ping you as soon as it's ready.`

**Both alerts are one message each, sent at the MOMENT the state changes** — the
processing alert right after submit, the delivered alert right after write-back. A
row that moved Requested → Processing in scrapper WITHOUT a processing alert is a
defect, exactly as much as a delivered list without a delivered alert. Each alert
fires exactly once, on its own state change, never batched or deferred.

- Delivered:
  `Hey <FirstName>,\n\nHere's your processed list for <Client>:\n<https://docs.google.com/spreadsheets/d/<ID>/edit|<Client> - Row <N>>`

**HYPERLINK = Slack mrkdwn `<url|label>` — the ONLY safe form.** Bare URLs break when
the query carries `[]` or special chars; a bare Google Sheets link is fine but a
wrapped `<url|label>` is what renders as a clickable chip. The label is
`<Client> - Row <N>`. Never paste a raw URL where a label belongs.

To reach the AM's Slack, the flow is TWO steps and BOTH must happen or the AM never
sees it:
1. The delivery session sends ONE `session_send` to the AM's session
   (`Cypher <FirstName>`) whose body is the EXACT final text above (name/client/link
   filled in). One message, one destination, no "relay this" preamble.
2. The AM session, on receiving a delivery alert (a message that begins
   `Hey <FirstName>,`), posts that EXACT text to its connected Slack channel via
   `slack_send`. This is a STANDING RULE in the AM session — it must exist there or
   the alert dies inside the agent session (verified: without it, `Cypher Emery Stone`
   replied "I don't add Slack noise unprompted" and nothing posted).

`session_send` alone does NOT reach Slack — it only lands as an agent note in the AM
session. The AM session's `slack_send` is what actually posts to the AM's channel.
Never rely on step 1 alone; never send a second copy. The standing rule the AM
sessions hold lives in `lib/am-delivery-relay.md` — every AM session reads it and
relays delivery alerts to Slack exactly once.

## Split → rows convention
Inherit everything from the original row; each new row gets its own Apollo Filter URL +
Filter Count; cell-note "sliced from <original row>" (use a cell note, not a new column).

## Post-delivery (manual, out of scope)
Dedupe (one contact per company) and final title cleanup are MANUAL — state this in the
delivery note. Never export/enrich/pull leads beyond the scrape; the deliverable is the
sheet write-back, not a lead list.
