---
title: "The Helpers With Clean Hands — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Web / OSINT"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}"
tags: [web, osint, entity-tracing]
lang: en
---
# The Helpers With Clean Hands — HTB Cyber Apocalypse 2026: The Salt Crown

## TL;DR

The target is an **"Intelligence Desk"** single-page app that asks you to trace a corporate structure: a charity → its commercial supplier → the holding company that owns the supplier → the director tying them together → the next town due a "relief" delivery → the clerk receiving it. The UI wants you to click through eight tabs (Companies Register, Tender Hall, Archive Mirror, Courier Mail…). You don't have to. It's a **client-side SPA**, so the entire investigation dataset — every company record, every tender, and even an *evidence-summary answer key* — ships inside the JavaScript bundle. Fetch `/assets/index-*.js`, extract the records, dodge the decoy entities, verify each answer against the app's own `POST /api/check` endpoint, then assemble the flag from the format `HTB{SUPPLIER_FEEDS_TOWN}`.

---

## 1. Reconnaissance

We're given a single connection string to a web app titled **"Intelligence Desk — Corporate Analysis."** The briefing lays out the investigation objectives explicitly:

> 1. Identify the commercial company supplying the trust.
> 2. Identify the company that owns 100% of the supplier.
> 3. Identify the director appearing across the supplier and its holding company.
> 4. Identify the next town scheduled to receive a relief delivery.
> 5. Identify the person designated to receive that delivery.

Starting evidence: a procurement notice — purchaser **Mercy Lantern Relief Trust**, supplier registration **VR-118204**, delivery region "Northern Crown Road." The briefing warns: *"Do not assume the charity and the supplier are the same legal entity."*

The left rail exposes eight "desks": *Companies Register, Tender Hall, Archive Mirror, Ledgerglass Browser, Courier Mail, Evidence Satchel, Analyst Threadboard, Submission.* The intended path is to click through them and piece the chain together.

**Flag format:** `HTB{SUPPLIER_FEEDS_TOWN}` — example `HTB{COMPANY_NAME_FEEDS_DELIVERY_LOCATION}`.

## 2. Key insight — the data is already in your browser

The page renders from a single bundled script:

```html
<script type="module" src="/assets/index-jX86iC1I.js"></script>
```

This is a compiled Vite/React SPA. There is **no backend database call** to fetch records as you navigate — the register, tenders, mail, and archive are all baked into the bundle and rendered client-side. So instead of clicking through eight tabs and reading rendered cards, we pull the bundle once and read the source of truth directly:

```js
const t = await (await fetch('/assets/index-jX86iC1I.js')).text();
// grep for the entities named in the briefing
['Ash & Wick','Harrowgate','Nera Sorn','Quiet Mercy','Merrow','VR-118204']
  .forEach(k => console.log(k, t.split(k).length - 1));
// -> every term appears multiple times: the whole dataset is here
```

## 3. The companies register (the real chain)

The register is a plain array literal in the bundle (`li=[{id:"VR-118204",…}]`). Extracted and cleaned up:

| Reg # | Name | Directors | Owner / Supplier link |
|---|---|---|---|
| **VR-118204** | **Ash & Wick Provisioners Ltd** | **Nera Sorn** | 100% owned by **Quiet Mercy Holdings Ltd**; commercial supplier to the Trust |
| **VR-091144** | **Quiet Mercy Holdings Ltd** | **Nera Sorn**, Ilyra Venn | 100% owned by Crown Road Fiduciary Foundation |
| CH-44019 | Mercy Lantern Relief Trust | trustees: **Sister Merrow**, Caldus Vey, Orren Hald | `commercialSupplier: Ash & Wick Provisioners Ltd` |

That resolves four of the five objectives immediately:

- **Supplier** → Ash & Wick Provisioners Ltd (VR-118204)
- **100% owner** → Quiet Mercy Holdings Ltd (VR-091144)
- **Connecting director** → **Nera Sorn** (appears on *both* the supplier and the holding company boards)
- **Lot-3 receiver** → Sister Merrow (the Trust's receiving trustee)

### Don't get fooled by the decoys

The dataset is deliberately salted with near-duplicate names to punish pattern-matching instead of reading:

- **Ashwick Candle Company Ltd** (VR-112033) — similar name, unrelated owners (Pell Drost / Tamsin Orveth).
- **Ash & Cord Municipal Ltd** (VR-109877) — registered in *Harrowgate*, explicitly *"no director named Nera Sorn on this register."*
- **Mercy Lantern Foundation** (CH-44022) — a different charity from the Mercy Lantern *Relief Trust*.
- **Harrowgate Community Support Trust** (CH-44051) — a real-town charity used as a red herring in a parallel tender.

The briefing's warning — *"do not assume the charity and the supplier are the same legal entity"* — is the whole point.

## 4. The tender — which town is next

The Tender Hall records tender **ML-22-771** with three lots:

```
lot 1  Riverwake   2026-07-xx  Completed
lot 2  Stoneford   2026-07-16  Completed  receiver: Caldus Vey
lot 3  Harrowgate  2026-07-21  Scheduled  receiver: Sister Merrow   ref: AWP-HG-4408
```

Lot 3 — **Harrowgate** — is the only one still `Scheduled`, and its receiver is **Sister Merrow**. The couriered mail confirms it:

> `from: dispatch@ashwick.val → to: smerrow@mercylantern.val`, subject *"AWP-HG-4408 — Harrowgate acceptance"*: *"Lot 3 of tender ML-22-771 remains scheduled for delivery to Harrowgate on 21 July 2026… Harrowgate remains the next uncompleted location and Sister Merrow has been notified as the receiving party."*

The bundle even embeds the challenge's own **evidence-summary answer key**, which we use only to confirm we read the chain correctly:

```
["Commercial supplier","Ash & Wick Provisioners Ltd (VR-118204)"]
["Holding company","Quiet Mercy Holdings Ltd (VR-091144)"]
["Connecting director","Nera Sorn"]
["Next delivery town","Harrowgate — Lot 3, tender ML-22-771"]
["Lot 3 receiver","Sister Merrow"]
```

## 5. Verifying every answer server-side

The **Submission** ("Oath") form asks the five objective questions and validates each one independently against a server endpoint:

```
POST /api/check   {"question": <n>, "answer": <string>}  ->  {"correct": true|false}
```

Because it grades **per question**, we can confirm all five answers *before* assembling the flag — removing any guesswork about exact names. See [`solve/verify.py`](solve/verify.py). All five return `{"correct": true}`:

```
Q1 "Ash & Wick Provisioners Ltd"  -> correct
Q2 "Quiet Mercy Holdings Ltd"     -> correct
Q3 "Nera Sorn"                    -> correct
Q4 "Harrowgate"                   -> correct
Q5 "Sister Merrow"                -> correct
```

## 6. Assembling the flag

The format is `HTB{SUPPLIER_FEEDS_TOWN}` / example `HTB{COMPANY_NAME_FEEDS_DELIVERY_LOCATION}` — i.e. the **supplier company name**, the literal token `FEEDS`, and the **delivery town**, upper-cased with spaces turned into underscores:

- SUPPLIER = `Ash & Wick Provisioners Ltd` → `ASH_&_WICK_PROVISIONERS_LTD`
- TOWN = `Harrowgate` → `HARROWGATE`

```
HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}
```

## 7. Flag

```
HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}
```

## 8. Defensive takeaways

- **Client-side apps are open books.** A "web investigation" SPA that renders from a bundled dataset hands the attacker the *entire* dataset — decoys, answer keys and all. If the data is meant to be discovered progressively (or is sensitive), it belongs behind authenticated, paginated API calls, not compiled into the front-end.
- **Per-field server validation still leaks the schema.** Even with grading on the server (`/api/check`), shipping every candidate record client-side means an analyst can enumerate and confirm answers offline. Validate *and* gate the data.
- **Corporate-opacity is the theme, not just the flavour.** The scenario mirrors real beneficial-ownership tracing: a clean-invoicing supplier, a non-trading holding shell, and one director signing on both sides. The intended skill — separating legal entities and ignoring look-alike names — is exactly what real due-diligence work requires.

## 9. Why it was rated *easy*

Once you fetch the bundle, the chain is explicit and even self-confirming. The only way to lose is to trust the rendered UI and pattern-match on look-alike names (Ash & Wick vs *Ashwick* vs *Ash & Cord*; Relief *Trust* vs *Foundation*). Read the source, respect the "different legal entity" warning, and the five answers fall out in one pass.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
