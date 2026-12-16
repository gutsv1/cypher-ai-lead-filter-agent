# ZoomInfo `doziIndustry` slugs — confirmed table

Format: `parent` or `parent.sub`. The sub is usually the **first word of the display name**, lowercased; compound only when one word would be ambiguous (`mfg.petproducts`, `mfg.industrialmachinery`).

A wrong slug **fails silently** — matches nothing, no error.

## All 22 parent slugs (complete)

`agriculture` `bizservice` `conglomerate` `construction` `consumerservices` `education` `energy` `finance` `government` `healthservices` `hospitality` `hospitals` `insurance` `legal` `media` `mfg` `mm` `orgs` `realestate` `retail` `software` `telecom` `transportation`

A parent selects every sub beneath it. Prefer subs when the parent drags in bad segments — `finance` pulls in investment banking and VC/PE; `transportation` pulls in airlines, rail and taxi.

## Confirmed sub-slugs

| Display name | Slug |
|---|---|
| Freight & Logistics Services | `transportation.freight` |
| Trucking, Moving & Storage | `transportation.moving` |
| Marine Shipping & Transportation | `transportation.marine` |
| Banking | `finance.banking` |
| Lending & Brokerage | `finance.brokerage` |
| Commercial & Residential Construction | `construction.construction` |
| Civil Engineering Construction | `construction.civil` |
| Architecture, Engineering & Design | `construction.architecture` |
| Accounting Services | `bizservice.accounting` |
| R&D Services | `bizservice.r&d` |
| Lodging & Resorts | `hospitality.lodging` |
| Restaurants | `hospitality.restaurant` |
| Religious Organizations | `orgs.religious` |
| Health & Nutrition Products | `mfg.health` |
| Cosmetics, Beauty Supply & Personal Care | `mfg.cosmetics` |
| Pet Products | `mfg.petproducts` |
| Plastic, Packaging & Containers | `mfg.plastic` |
| Industrial Machinery & Equipment | `mfg.industrialmachinery` |
| Pharmaceuticals | `mfg.pharmaceuticals` |
| Building Materials | `mfg.building` |
| Chemicals | `mfg.chemicals` |
| Glass, Ceramics & Concrete | `mfg.glass` |
| Medical Devices | `mfg.medical` |
| Paper & Forest Products | `mfg.paper` |
| Rubber | `mfg.rubber` |
| Wire | `mfg.wire` |
| Watches | `mfg.watch` |
| Appliances | `mfg.appliances` |
| Automotive | `mfg.car` |
| Auto Parts | `mfg.carparts` |
| Energy & Utilities | `energy.energy` |
| Energy Services | `energy.services` |
| Environmental Services | `energy.environment` |
| Water Treatment | `energy.water` |
| Forestry | `agriculture.forestry` |
| Animals & Livestock | `agriculture.animals` |
| Diagnostics | `healthservices.diagnostics` |
| Hospitals | `hospitals.hospital` |
| Specialist Hospitals | `hospitals.specialist` |
| Furniture Retail | `retail.furniture` |
| Hardware Retail | `retail.hardware` |
| Rental Services | `retail.rental` |

## Confirmed non-industry values

| Field | Confirmed values |
|---|---|
| `titleSeniority` | `C_EXECUTIVES`, `VP_EXECUTIVES`, `DIRECTOR`, `MANAGER` |
| `managementLevel` | `C-Level Executives` (alternate field, pairs with `employeeCountMin/Max`) |
| `hasEmail` / `hasPhone` / `hasMobilePhone` / `hasDirectPhone` | `include` |
| `isCertified` | `include` |
| `aclIntentScore` | `AL_HIGH`, `AL_MEDIUM`, `AL_LOW` |
| `aclIntentDateRange.intentType` | `AL_DAILY` |
| `aclIntentDateRange.dailyDateRange` | `DAILY_LAST_12_WEEKS` |
| `personHashtags` | `LikelytoEngage_email_business` |
| `sortBy` / `sortOrder` | `Relevance` / `desc` |
| `country` | `United States`, `Canada`, `Canada,United States` |
| `US_States` | `USA - All`, or individual state names |
| `CA_States` | Province names: `Alberta`, `British Columbia`, `Manitoba`, `New Brunswick`, `Newfoundland`, `Northwest Territories`, `Nova Scotia`, `Nunavut`, `Ontario`, `Prince Edward Island`, `Saskatchewan`, `Yukon` |

## Confirmed buyer-intent topic IDs

| Topic | ID |
|---|---|
| Email Marketing Services | `123029fy1gxr` |

Topic IDs are opaque and cannot be guessed. Only usable when the AM explicitly asks for intent filtering.
