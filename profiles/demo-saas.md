# Demo SaaS Co — ICP profile

> Fictional example client, for demonstration only.

| Field | Value |
|---|---|
| client | Demo SaaS Co |
| am | Alex Morgan |

## ICP

| Field | Value |
|---|---|
| verticals | Computer Software; Information Technology & Services |
| geographies | include: United States (person + company) |
| headcount | 50-200 (big enough to have a sales team, small enough to buy without procurement) |
| buyer_titles | include: VP Sales, Head of Sales, Director of Sales, CRO; exclude: Recruiter, Agency, Intern, Account Executive |
| disqualifiers | staffing agencies, marketing agencies, IT resellers |
| export_cap | 10000 (universal) |

## Tooling

| Field | Value |
|---|---|
| apollo | industry tag IDs from lib/apollo-industry-ids.md |
| zoominfo | doziIndustry slugs: software (confirmed) |

## Searches

| id | tool | vertical | geo | headcount | count | status | url |
|---|---|---|---|---|---|---|---|
| 1 | apollo | software | US | 51-200 | 23,400 | split (over cap) | see runs/ |
| 1a | apollo | software, title band A | US | 51-200 | 8,900 | clean | see output/ |
| 1b | apollo | software, title band B | US | 51-200 | 7,600 | clean | see output/ |

## Fix history

- Round 1: "Sales" keyword pulled in recruiters and agency AEs. Removed the keyword, added explicit title list and excludes.
- Round 2: 23,400 results, over the 10,000 cap. Split by title band into 1a and 1b, both under cap, no overlap.
