# Filter rules — everything learned so far

Tool-specific detail lives in the two skills. This file is the cross-tool layer: the rules that hold regardless of which tool is being built in, and the traps that cost real rounds to discover.

---

## 1. Logic

| Rule | Tool | Consequence |
|---|---|---|
| AND across filters, OR within a filter | Both | Adding a filter narrows. Adding values inside one filter broadens. |
| **Job Titles and Seniority behave as one OR group** | Both | Ticking seniority does **not** narrow a title search — it widens it. Narrowing comes from the title string only. |
| Title exclusions do not reliably filter seniority matches | Both | A row matched via seniority can survive a title exclusion. Clean at export. |
| Industries are OR'd with include keywords | Apollo | Removing keywords barely moves the count. **Industries drive volume.** |
| Excludes override includes | Both | Excluding `consulting` silently kills an include of `tax consulting` |
| Person location and company location are separate | Apollo | Exclude in both, or people living in excluded countries leak through. Include lists must match in both or people are silently dropped. |
| Exclude keywords match name + tags + description | Apollo | Short words match inside company names and prose |
| Parentheses break ZoomInfo title Boolean | ZoomInfo | `(A OR B) NOT X` returns zero. Use flat `A OR B OR NOT X`. |

---

## 2. Counting and splitting

- **Export cap is 10,000.** No search ships above it.
- **Over cap → deliverability filters FIRST, before splitting** (Apollo): add
  `contactEmailStatusV2[]=verified` AND `contactEmailExcludeCatchAll=true`. Both
  cut volume *and* improve quality — the least damaging lever. Only split if
  still over. (ZoomInfo parallel: `hasEmail=include`; it has no catch-all
  filter.) Caveat: catch-all exclusion hits small firms hard — flag it when the
  ICP is SMB (see §7).
- **Email filters are cap-driven, NOT always-on.** If the request column says
  "as many as possible" AND the filter is already under 10k, do NOT add
  `verified`/catch-all — don't cut volume you don't need to. Junk emails are
  weeded out later during post-delivery validation, not by Cypher. The only
  trigger for adding email filters is over-cap.
- Split order (after deliverability filters), least damaging first: **sub-industry → headcount band → geography → vertical**.
- Headcount bands must not overlap at the boundary. `8-15` then `16-30`, never `8-15` then `15-30`.
- Every field except the split dimension stays byte-identical across the resulting URLs.
- A marginal overshoot is acceptable **if the AM says so**. Flag it; do not split unasked.

### Slicing → request-sheet rows (Cypher slices FOR the AM now)

When a filter is over cap even after both deliverability filters, Cypher slices it
itself (the AM no longer does this manually) and materialises each slice as its own
sheet row:

1. Split via `split_advisor` (sub-industry → headcount → geography → vertical).
2. Verify each slice's REAL count in Apollo before committing — never trust a
   predicted split.
3. Each slice = its own row. ADD a row per extra slice and INHERIT EVERYTHING
   from the original (Client, AM, MRR, MW, dates, all fields).
4. Added row gets its own Apollo Filter (K) + Filter Count (J).
5. Mark the added row "sliced from `<original>`" with a CELL NOTE
   (`spreadsheets().batchUpdate` → `updateCells` → `userEnteredValue.note`).
   There is NO "Notes" column — cols are A=Client … U=Delivered by.
6. **ASK the AM before processing the split** (in their Slack channel): "here's
   the split (Xk + Yk) — does this look right? Process both now, or hold one for
   later?" Act only on the AM's answer; never auto-run both.
7. AM no-answer: follow up after 3 hours, repeated for 2 days, **PST working
   hours only**. Then, absent any reply, PROCEED — process the BIGGER slice and
   SAVE the smaller slice for future scrapes (in case the AM asks later). The
   held smaller slice must be stored so it is NOT mistaken for an active request.

### AM alert messages (Slack) — small, status-only, never noise

Two message types, exactly, to the row's AM channel:
- **Processing:** "Your list from row N is processing."
- **Delivered:** "Your list has been delivered to the sheet — `<hyperlink>`."

No preambles, no recaps, no extra commentary. One message per event.

### AMs make human mistakes — flag, don't silently fix

An AM's filter can be **wrong**, not just loose. Two cases, different responses:

- **Fixable by Cypher** → repair without confirmation: wrong param name, invalid
  ID, over-inclusive title *within the stated target*, over-cap slice, dropped
  filter class for Export Apollo.
- **Wrong premise (human mistake)** → FLAG, do NOT fix: the filter targets the
  wrong market entirely (wrong industry, wrong geography, wrong buyer title,
  wrong headcount band). Stop and tell the AM what looks wrong and why; let them
  correct it. Never quietly "perfect" a filter that is fundamentally targeting
  the wrong thing.

### Page sampling

25 rows per page. Compute depth from the count, never assume.

Sample at **page 1**, **~40% depth**, **~85% depth**.
A 9,500-row list is 380 pages → pages 1, 152, 323. "Page 90" there is only 24% deep.

| Tool | Paging |
|---|---|
| Apollo | append `&page=N` |
| ZoomInfo | `"page": N` lives **inside** the base64 blob — decode, set, re-encode |

---

## 3. Count reduction, ranked by quality impact

1. Exclude keyword `computer software` — removes SaaS skew, usually the single biggest clean cut
2. Exclude the dominant off-ICP segment found on the deep page (PE, B2C, trades, arts nonprofits)
3. Job-posting signal — hiring Sales/BD. Highest intent, big cut.
4. Remove the weakest industries — check which industries the sample rows actually came from
5. Narrow geography
6. Raise the headcount floor — only if pricing genuinely does not fit small firms

**Does not work:** removing include keywords (industries dominate), or clearing the title list (expands, because of the OR group).

---

## 4. Segment traps — what quietly fills a list

| Segment | How it gets in | Cut with |
|---|---|---|
| **PE / VC / investment banking** | The `financial services` industry. "Managing Director" there is a rank, not a buyer. Was 44% of one mid-list page. | Exclude: private equity, venture capital, investment banking, asset management, hedge fund, private credit, private debt, mezzanine, fund of funds |
| **Wealth advisors** | Same industry, B2C in practice | Exclude: wealth management, investment advisory, portfolio management |
| **Consumer lenders** | `financial services` | Exclude: residential mortgage, home loans, student loans, credit union, consumer lending, credit building, refinancing, home purchase, home financing, digital mortgage |
| **Residential construction** | The construction industry bundles commercial and residential | Exclude: home builder, custom homes, home renovation, home services, swimming pool, pool service, landscaping, landscape design |
| **Local trades** | Construction industry; many have **no keywords at all**, so only the company name gives them away | Exclude on name words: plumbing, plumbers, roofing, roofers, electrics, electrical contractors, carpentry, joinery, scaffold, scaffolding |
| **Arts / advocacy nonprofits** | The nonprofit industry | Exclude: film festival, performing arts, think tank, grantmaking, family foundation, private foundation, charitable giving, rescue |
| **Enterprise subsidiaries** | Headcount looks small — "X is Fiserv", "A Berkshire Hathaway company" | Exclude the parent brand as a keyword |
| **B2C transport** | Transportation industry | Exclude: limousine, party buses, taxi, charter bus |
| **Healthcare billing** | `financial services` + `insurance` | Exclude: medical billing, patient financing, revenue cycle management |
| **MSP / IT support** | Software or bizservice | Exclude: managed service provider, managed IT services, IT support |

---

## 5. Keyword traps — exclusions that backfire

| Never exclude | Kills | Use instead |
|---|---|---|
| `Manager` (title) | General Manager, National Sales Manager, Country Manager | Account Manager, Project Manager, Office Manager, Product Manager |
| `Marketing Director` (title) | "Sales & Marketing Director" buyers | "Director of Marketing", "Head of Marketing"; rest at export |
| `digital` (title) | Digital Sales Director | "Digital Marketing" |
| `IT` | Matches the word "it" in descriptions — invisible mass cut | "managed IT services", "IT support" |
| `consulting` | Supply-chain, logistics, tax and IT consulting arms of real targets | "management consulting", "business consulting" |
| `industrial` | 3PLs tagged industrial logistics/warehousing; energy; utilities | "industrial manufacturing", "industrial equipment" |
| `sustainability` | Logistics firms tagged sustainable logistics; banks tagged sustainable finance | "sustainability consulting", "ESG consulting" |
| `recycling` | Reverse-logistics providers | "recycling services", "recycling center" |
| `electric` | EV, electric utilities, any company with Electric in its name | "electrics", "electrical contractors" |
| `residential` | 3PLs doing residential final-mile delivery | "home builder", "custom homes", "residential mortgage" |
| `energy` / `financial services` / `fintech` (include) | Too broad — pulls unrelated SaaS | Industries plus niche keywords |

---

## 6. Title traps

| Include title | Also pulls | Add exclusion |
|---|---|---|
| Partner | Client Partner, Channel Partner, Partner Manager, HR Business Partner | Those four |
| Principal | Principal Engineer, Principal Consultant, school principal | Engineer, Architect, School |
| Owner | Product Owner, Process Owner | Those two |
| President | VP of Engineering / IT / HR | Department filter, or exclude the non-sales VPs |
| Director / Head | Art Director, Creative Director, Finance Director, Head of Marketing | Department filter, or exclude: Art, Creative, Finance, HR, IT, Communications |
| "Include similar titles" on | Regional, Area, Enterprise, Desk variants | Exclude those four; always verify on a deep page |

Standard exclusions that rarely cause harm: Assistant, Coordinator, Recruiter, Talent, Analyst, Intern, Associate, Trainee, Former, Advisor, Board, Investor, Freelance.

---

## 7. Data hygiene

| Issue | Handling |
|---|---|
| Blank records (no title, no company) | Apollo: Job Titles → "Is known". Both: remove at export. |
| Wrong headcount | Apollo sometimes reports 1 employee despite a range filter — remove manually |
| Duplicates per company | **Neither tool enforces one contact per company.** Always manual at export. Several contacts at a 40-person firm reads as spam and wastes credits. |
| Catch-all domains | Apollo: `contactEmailExcludeCatchAll`. Cuts hard — small firms in logistics and accounting often run catch-all. Consider a separate verified list rather than discarding. |
| Verified email | Apollo: `contactEmailStatusV2=verified`. ZoomInfo: `hasEmail=include`. Non-negotiable for deliverability. |

---

## 8. Signal filters — opt-in only

ZoomInfo buyer intent and Likely to Engage cut counts hard on **inferred** data. The list gets smaller without reliably getting better.

- Never add them unless the AM explicitly asks.
- If a handed-over query has a surprisingly low count, **suspect these first** before changing anything else.
- All three `acl*` fields must be present together or intent does not apply at all.

Apollo's Auto-Score tranche (`recommendationScoresMinTranche`) behaves similarly — it correlates with fit but cuts volume, so it is a deliberate choice, not a default.

---

## 9. Silent-failure checklist

Run before shipping any URL:

1. **No invented IDs or slugs.** A wrong value matches nothing and looks merely narrow.
2. **ASCII only.** A curly quote or smart dash inside a parameter corrupts the search.
3. **Round-trip decode.** Decode the generated URL and confirm it parses and the field actually changed.
4. **No stray lookup filters.** ZoomInfo `fullName` left in a list search caps it to one person.
5. **No contradictions.** An include and an exclude of the same term — excludes win and the include is dead.
6. **Count moved the right way.** If an edit moved the count the wrong direction, say so plainly; it usually means OR logic where AND was assumed.
7. **Sort order intact.** `sortByField=[none]` in Apollo means the export is not in Auto-Score order.
   - Apollo tell: an unrecognised tag ID renders as **raw hex in the filter chip** instead of a name. Check the chips.
   - ZoomInfo has no tell — a wrong slug fails silently. Verify it appears in the Primary Industry panel.

---

## 10. Compliance

| Market | Flag |
|---|---|
| Canada | CASL. Own saved search. Sender ID, working contact method, **one** working unsubscribe link. |
| Russia, Belarus | Sanctions exposure, especially for a Canadian or US parent. Own search and sign-off. |
| Non-English markets | LatAm, Quebec, France, Poland, Brazil — tag at export so copy is written in the local language. |

Flag and let a human decide. Not legal advice.

---

## 11. Export Apollo — the scraper is the consumer (2026-10-07)

The final URL is not consumed by a human in the Apollo UI — it is pasted into
**Export Apollo** (`app.exportapollo.com`), which scrapes N contacts from that
search and delivers a Drive file. A URL that "looks right" in the Apollo UI can
scrape **nothing** if it leans on a filter class Export Apollo silently drops.

**Filters Export Apollo CANNOT process (it ignores them, no error):**
Saved Lists, Buying Intent, Signals, CSV Imports, Companies Tab, **Net New**
(`prospectedByCurrentTeam[]=no`), and Saved Tabs.

Consequence — **never build the deliverable URL on these.** A "net-new only"
search scraped by Export Apollo returns the *total* list (it drops the net-new
flag), and a signal/intent-filtered search scrapes the *unfiltered* list. This
silently violates the client's target.

**Hard constraints:**
- **Min 1,000 contacts per scrape**; no refund under 1,000; max 1M/request.
  A search under 1,000 contacts still costs the 1,000-credit minimum — so a
  too-narrow filter burns credits for nothing. Flag any search under ~1,000.
- **Email verification is OFF in the scraper** (verification credits = 0; it is
  a paid Millionverifier pass). Verification happens downstream after delivery —
  out of scope here. `contactEmailStatusV2[]=verified` still matters as a
  *deliverability* filter (only verified emails in the scrape), not as a
  substitute for later verification.
- **Sort must be real.** `sortByField=[none]` (or absent) means the scrape is not
  in Auto-Score order; always `sortByField=recommendations_score&sortAscending=false`.

**Perfecting target:** perfect the URL **for Export Apollo**, not for the Apollo
UI. Every filter must survive the scraper's drop-list, the count must be ≥1,000,
and deliverability (`verified`) should be in the URL. History rows that show
`0 - Completed` are the tell that a filter silently scraped nothing (e.g. jargon
keywords pasted verbatim, or a dropped filter class).

**Lead list request sheet** (`Lead list requests tracker - the agency`, tabs `Apollo`
+ `Zoom Info`): the `Apollo Filter` column is the handoff — it holds either a
milestone tag (`M1`, `M2`) on old rows or a full Apollo URL on new rows. `Filter
Count` is currently empty across rows — the count the URL returns is never
recorded. The URL feeds Export Apollo as-is today.

### Export Apollo — run config (the fields, confirmed 2026-10-07)

When a perfected URL is submitted to the scraper, set the form exactly so.

**Export Apollo submit-form UI (confirmed 2026-10-13 — the form was redesigned):**

| Field | Setting |
|---|---|
| **List name** | `<Client> Row <N>` — client name + the request-sheet ROW NUMBER (e.g. `Doyin Fash 572`, `Exact Digital  Row 573`, `Codepool , Row 566`). N is the Google-Sheets row of that request (1-indexed; row 1 = header). This ties the scraped list back to its request row for the write-back. Punctuation (comma/spacing) varies by hand — the invariant is client + row number. |
| **Number of records** | slightly MORE than the count the Apollo filter shows (excess is refunded — buffer up so the scrape never truncates). *(was "Number of Contacts" before 2026-10-13)* |
| **Apollo search link** | the perfected URL. Placeholder: "Paste a People search URL — Saved Lists and Company pages aren't supported". A **"+ Add another link"** button now allows MULTIPLE URLs in one request. |
| **Available emails only** (free) | OFF (email-status filter already set in the URL). *(was "Scrape Only Available Emails" before 2026-10-13)* |
| **Email verification** (+0.25 credits/record) | OFF (verification is downstream, after delivery; it now COSTS extra). Powered by MillionVerifier. |
| **Company cleaning** (free) | OFF. *(was "Company Name Cleaning")* |
| **Extra data** (free) | **ON** (checked) — adds SEO Description, Industry, Employee Count, etc. |

Pricing is now shown inline: **1 credit/record**, plus a "Use credits" toggle with a
"Pay as you go" alternative. Submit = the **"Submit request"** button.

The scraper's own info note confirms the drop-list (now phrased as "Saved Lists and
Company pages aren't supported" on the link field) — the full drop-list is §11 above:
Saved Lists, Buying Intent, Signals, CSV Imports, Companies Tab, Net New, Saved Tabs.
