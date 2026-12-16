# Auto-learn rule

**Every URL that enters this session gets decoded, and every new value gets recorded — automatically, without being asked.**

This is not optional housekeeping. It is the mechanism that removes round trips. The first client in a vertical costs one ask; every client after that costs zero, but only if the value was written down the first time.

## On every URL received

1. **Decode it.** Apollo: parse the query string. ZoomInfo: URL-decode, pad, base64-decode the blob.
2. **Diff against the tables** in `/lib/`.
3. **Append anything new**:

| Found | Goes to |
|---|---|
| Apollo industry tag ID not in the table | `apollo-industry-ids.md` |
| ZoomInfo `doziIndustry` slug not in the table | `zoominfo-slugs.md` |
| Any enum value not in the table (`titleSeniority`, `aclIntentScore`, state names, email statuses) | `zoominfo-slugs.md` → Confirmed non-industry values |
| Buyer-intent topic + ID | `zoominfo-slugs.md` → topic IDs |
| A query field never seen before | The relevant skill's parameter map |

4. **Say what was learned**, in one line. Never silently absorb — the AM should know the table grew.

## Positional mapping (how to name an ID or slug)

Both tools write the ID/slug array in the **same order the filter panel lists the names**. So a URL plus its panel listing gives the individual mapping, not just the set.

When only the URL is available and the panel is not:

- Record the values as **unconfirmed**, with the set they belong to.
- Resolve later by diffing against another search that includes or excludes a subset. The IDs that appear or vanish map to the names that appeared or vanished, by position.

This is how the 16 Apollo industries in `apollo-industry-ids.md` were individually mapped from two searches whose panels were ordered differently.

## Never

- Never invent an ID or slug to fill a gap. Wrong values fail silently — the filter returns nothing and looks merely narrow.
- Never record a derived guess as confirmed. Mark it unconfirmed until a panel or a diff proves it.
- Never drop a value because it looked irrelevant at the time. A slug for an industry no client uses today is free to store and expensive to re-ask for.

## Bulk harvest (do this once per tool)

Have someone select **every** industry in the filter, in one search, and send the URL. That single URL contains the complete name-to-value map and permanently ends the round trip.

Apollo: Industry filter → select all → copy URL.
ZoomInfo: Primary Industry → select all → copy URL.
