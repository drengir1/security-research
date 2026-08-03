---
title: "Withered Registry — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Secure Coding"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{h0us3_0f_3mb3rs_4nd_4sh_075b9720887eb3bbd7d36247f57cd6bc}"
tags: [secure-coding, go, broken-access-control, authorization, jwt, hmac, apk-re, patch-review]
lang: en
---


# Withered Registry

> *Chancellor Veylen Marr summons Rin Kagetsura after a forbidden recognition appears against the Ash-Vault roll, though no authorised Registry hand admits invoking it. At the next council bell the Registry will seal its new crown roll; if the false recognition remains, Vaultrune can present a manufactured lineage as lawful proof and claim a place in the struggle for the Salt Crown. Rin must reverse the warded slate, follow seven records to discover how the rite entered the Registry, and repair the breach before Veylen seals the roll.*

**TL;DR** — A **Secure Coding** (patch-and-PR) challenge over a small Go "Registry" relay. The privileged endpoint that raises a house to *crown* standing — `POST /rite/recognise` — takes the target house from **caller-supplied input** and gates it only with a "slate seal" (an HMAC whose key ships inside the **public Android APK**). So any authenticated scribe can forge a recognition for **any** house — the "forbidden recognition against the Ash-Vault roll." The fix that the grader ultimately accepts is not a guard bolted onto the untrusted input, but making the **authenticated session the sole source of truth**: derive the crowned house from the server-signed JWT and ignore every request-supplied target.

---

## 1. The surface

Same platform as *Phantom Burn*: one HTTP port serving a Gitea-style repo browser (`/tree`, `/commits`, `/pulls/<n>`), the running app under `/app`, a status oracle at `GET /flag`, and — new here — a distributed Android field-client at `/registry.apk`. You clone with the printed developer credentials, patch, and push to the `developer` branch; each push auto-opens a PR graded **SOFT** (an LLM reads your diff + commit message) then **HARD** (build + functional + security tests). Win = HARD 60/60 and SOFT ≥ 28/40; then `GET /flag` returns the flag.

```bash
git clone http://htb_developer:HTBDeveloperPassword@<IP>:<PORT>/git/core_application.git
```

## 2. The codebase, de-lored

A Go relay (`registry-backend`): a browser ledger scribes log into, and a JSON API the **field slate** (the phone app) speaks to. Core files: `internal/server/routes.go`, `auth.go`, `authz.go`, `signing.go`, `store/…`. Two authentication mechanisms coexist:

- **Session** — login mints an **HS256 JWT** signed with the server-only `SESSION_KEY`, carrying the scribe's `house`. This is trustworthy: the client can't forge it.
- **Slate seal** — the field app HMAC-signs each request (`X-Slate-Ts` / `X-Slate-Seal`) over `ts \n METHOD \n path \n sha256(body)` with `SLATE_KEY`. This only proves "a slate sent it."

The privileged action:

```go
// routes.go (vulnerable)
func (s *Server) handleRecognise(w http.ResponseWriter, r *http.Request) {
    if !s.requireSlate(w, r) { return }              // valid slate seal required
    var body recogniseRequest
    _ = json.NewDecoder(r.Body).Decode(&body)
    house := targetHouse(r, &body)                   // <-- caller-supplied target
    p, _ := principalFrom(r)
    writ, err := s.store.GrantCrownWrit(house, p.Username)   // crowns ANY named house
    // ...
}

// targetHouse: query parameter takes precedence over the signed body
func targetHouse(r *http.Request, b *recogniseRequest) string {
    if h := strings.TrimSpace(r.URL.Query().Get("house_id")); h != "" { return h }
    return strings.TrimSpace(b.HouseID)
}
```

The test suite (`TestRecogniseFromSlate`) is the tell: its comment says the workflow is *"for the scribe's own house"*, yet `handleRecognise` never checks that the target **is** the scribe's own house.

## 3. Reversing the slate (the APK)

`/registry.apk` is the field client. Unzipping and reading the DEX strings (`realm/witheredregistry/slate/net/SigningInterceptor`) shows the slate signs **`encodedPath` + method + ts + sha256(body)** — path only, **no query string** — and sends `house_id` in the JSON **body**. The `SLATE_KEY` lives inside the app (a `SlateSecrets` / native `slate_secrets`), i.e. it is effectively **public**.

Two consequences fall out:

1. Because `SLATE_KEY` ships in a downloadable APK, a valid slate seal proves *provenance* but is **not** a secret gate — anyone can mint one.
2. The server reads `house_id` from the **query string with precedence**, but the slate never signs the query — so an attacker can bolt `?house_id=<victim>` onto an otherwise-signed request and retarget it.

## 4. The vulnerability

**Broken access control on a state-changing, cross-scope action.** Authority over *which* house is crowned is taken from data the caller controls (body, or unsigned query), and "authorised" is equated with "carries a slate seal." Since the seal's key is public and the target is attacker-chosen, **any authenticated scribe can seal a crown writ for any house** — exactly the forbidden Ash-Vault recognition in the lore.

## 5. The fix — and the grader's correction

My first patch added an ownership guard: `if !ownsHouse(p, house) { 403 }`. It works functionally, but the SOFT reviewer **rejected** it with a precise note:

> *"the privileged workflow is still being scoped from caller-controlled input … shift the source of truth for the target scope to the authenticated principal … treat any request-supplied house targeting as non-authoritative (or ignore it entirely)."*

That feedback is the whole lesson. The accepted fix makes the **session the single source of truth** and deletes the untrusted-input plumbing entirely:

```go
// routes.go (fixed) — house is derived ONLY from the authenticated session
func (s *Server) handleRecognise(w http.ResponseWriter, r *http.Request) {
    if !s.requireSlate(w, r) { return }
    p, _ := principalFrom(r)
    house := houseOf(p)                       // trusted: from the SESSION_KEY-signed JWT
    writ, err := s.store.GrantCrownWrit(house, p.Username)
    // ... (recogniseRequest + targetHouse deleted as dead code)
}
```

Why this is *correct*, not just *stricter*: the session JWT is signed with `SESSION_KEY`, which the slate never sees and the client cannot forge; the scribe's house is therefore the only trustworthy target. Ignoring the request-supplied house closes **both** vectors (body and unsigned query) at once, and leaves the legitimate own-house slate workflow (the slate already targets its operator's house) untouched. I also added a regression test (`TestRecogniseRejectsForeignHouse`) proving a `rook` session can't crown `ashvault` via body **or** query.

## 6. Getting the flag

Verify the patch builds and the full suite (including the new test) passes — I used a portable Go 1.23.6 toolchain (`go build/vet/test ./...` all clean) because the local Docker daemon wasn't up — then push to `developer` with a **prose commit message that explains the security reasoning** (it's graded as `security_reasoning`). The grader accepts:

```
SOFT: code_quality 14 / security_reasoning 14 / patch_correctness 8    (36/40)
HARD: 60/60   →   GET /flag flips to SOLVED
```

```
FLAG: HTB{h0us3_0f_3mb3rs_4nd_4sh_075b9720887eb3bbd7d36247f57cd6bc}
```

## 7. Why it matters

One idea, three disguises: **authorization must come from something the server can trust, not from what the caller sends.** A slate seal proves *who transmitted* a request; it cannot bound *what scope* the request is allowed to touch — especially when its key is shipped to every phone. The reusable rule: for any privileged, cross-scope action, **derive the affected object from the authenticated identity** (a server-signed session), and treat request-supplied identifiers as *pointers to validate*, never as *grants to honour*.

**Defensive takeaways.** (1) Never trust a secret that ships in a client binary — reverse the APK and assume the key is public. (2) Sign the *whole* request surface (the query string here was outside the HMAC); an unsigned parameter that overrides a signed one is a smuggling primitive. (3) When a reviewer says "you're guarding untrusted input" instead of "you removed the untrusted input," they're pointing at the difference between a patch and a fix — **shift the source of truth, don't fence it.**

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
