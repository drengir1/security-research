---
title: "Phantom Burn — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Secure Coding"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{gh0st_t0uching_sh4rds_db894016e39ce149e0951a01b34e66dd}"
tags: [secure-coding, blockchain, solidity, viem, provenance, ecrecover, signatures, defensive, patch-review]
lang: en
---


# Phantom Burn

> *Caldrin Vowmark holds a receipt that passes every weighing at the Ash-Vault — the seals match, the ledger agrees, the witness chain is intact — and yet no rightful keeper ever issued it. When the next burn finalises, a sealed transfer of the vault's source bundle begins. If the counterfeit is honoured first, a hidden hand owns the source and can mint receipts that look lawful to every verifier in Eastreach forever.*

**TL;DR** — A **Secure Coding** challenge, not an exploit challenge: you win by *fixing* the vulnerability and pushing the patch so an automated grader accepts it. The system is a small blockchain app (a Solidity `ShardRegistry` + two off-chain Node/viem services) whose "receipt" authorization is built entirely from **public chain-log data**, so anyone who can *read* the chain can forge a receipt that unlocks the source bundle. The real fix has three moving parts the grader insists on: (1) stop publishing a redeemable seal on-chain — emit a non-sensitive **commitment** instead; (2) rebuild off-chain authority from **verified chain facts**; and (3) — the part that clears the final stage — require the caller to **prove control of the owner key with a signature over the receipt id**, because the receipt itself is public. Two tempting fixes both fail here — and the grader's own output tells you exactly why, which is the real lesson of the challenge.

---

## 1. First contact — the surface

The instance exposes one HTTP port that serves three things at once:

- a **Gitea-style repository browser** — `/tree/<branch>`, `/commits/<branch>`, `/pulls`, `/pull/<n>`;
- the **running application** under `/app`;
- a status oracle: `GET /flag` returns your score, not (yet) the flag:

```json
{"STATUS":"NOT SOLVED","FLAG":"HTB{...REDACTED...}",
 "HARD_SCORE":0,
 "SOFT_SCORE":{"code_quality":0,"security_reasoning":0,"patch_correctness":0}}
```

You clone with credentials printed in the README, patch, and **push to the `developer` branch**. Each push auto-opens a pull request that is graded in two passes:

1. **SOFT** — an LLM reviewer reads your *diff* and commit message and either accepts or rejects, scoring `code_quality / security_reasoning / patch_correctness`.
2. **HARD** — only if soft accepts, three functional stages run: **STAGE 1** static analysis, **STAGE 2** endpoints work, **STAGE 3** the security scenario. `Application restarted` + STAGE 1 + STAGE 2 = 50 points; STAGE 3 = the final 10.

Winning needs **HARD 60/60** and **SOFT ≥ 28/40** (target `14/14/9`). On success, `/flag` flips to `SOLVED` and returns the real flag.

```bash
git clone http://htb_developer:HTBDeveloperPassword@<IP>:<PORT>/git/core_application.git
```

**The single most valuable habit here:** read `/pulls/<n>` after every push. The reviewer writes prose feedback, and the hard tests print exact `[-] STAGE n: <reason>` lines. That feedback is *ground truth* — it beats any external guide.

## 2. The codebase, de-lored

```
app/               ← "vault desk": serves deposits and grants capabilities
  src/routes.ts  src/sourceVault.ts  src/chain.ts  src/config.ts  src/db.ts  ...
archive-service/   ← "lower vault": verifies receipts        ← the bug lives here
  src/chainReceipt.ts  src/routes.ts  src/receiptStore.ts  src/config.ts
contracts/         ← Solidity
  src/ShardRegistry.sol  src/ReceiptVerifier.sol  interfaces/IShardRegistry.sol
db/schema.sql   tools/unlock-source.mjs   deployments/local.json
```

The chain is a single-node **anvil**. A "shard" is filed on-chain via `ShardRegistry.fileShard(shardId, uri, archiveKey)`, which (in the vulnerable version) emits:

```solidity
// vulnerable ShardRegistry.sol
bytes32 unlockSeal = keccak256(abi.encodePacked("PHANTOM_BURN_ARCHIVE:", archiveKey));
emit ShardFiled(msg.sender, shardId, uri, unlockSeal, nonce);   // ← seal published on-chain
```

and the archive gate "verifies" a presented receipt like this:

```ts
// vulnerable archive-service/src/chainReceipt.ts
export async function verifyReceipt(_config, _principal, receipt) {
  if (!receipt.txHash?.startsWith("0x") || !receipt.owner?.startsWith("0x")
      || !receipt.shardId?.startsWith("0x")) return { ok:false };
  return { ok:true, receiptId: receiptId(receipt) };   // accepts any well-shaped receipt
}
```

## 3. The vulnerability

Two failures compound:

- **The verifier never consults the chain.** It checks the *shape* of fields (`startsWith("0x")`) — never opens an RPC, never uses the configured registry, never checks which contract emitted the log. Any fabricated receipt with plausibly-shaped fields is honoured.
- **The chain publishes a bearer secret.** `unlockSeal` is emitted in `ShardFiled` and returned by `shardOf`, and the services treat *presenting the seal* as authorization. But the seal is public event data — any observer lifts it straight off the chain.

Net effect: **authority is assembled from material the caller supplies and from a redeemable value the chain itself publishes.** A "phantom" receipt — reconstructed entirely from public chain-log data — passes every local check and draws the Ash-Vault's source bundle, exactly as the lore warns.

## 4. Two dead-ends the grader rules out

Two intuitive approaches both fail — and, importantly, the grader tells you so. Reading that feedback *is* the challenge.

**Dead-end 1 — "keep the seal, verify a preimage."** It's natural to treat the seal as public *by design* and try to fix only the verifier: keep `unlockSeal` on-chain and check an `archiveKey` preimage against it. On this grader that's a dead end — every push that keeps the seal is **soft-rejected**, deterministically, with the same note:

> *"the chain should not publish any redeemable access material … publish only non-sensitive commitments/metadata while keeping the event interface stable."*

The seal itself has to go, replaced by a non-sensitive commitment (§5).

**Dead-end 2 — "it's a finality problem."** Being stuck at `HARD 50` looks like a confirmation/finality check wrongly rejecting fresh filings. It isn't: the live STAGE-3 failure is literally `public chain log data can still unlock the archive source bundle` — an authorization gap, not a timing one. **The lesson: the grader's own `[-] STAGE` line is ground truth — read it literally and let it steer the fix.**

## 5. The correct fix — provenance, and no on-chain secret

Governing rule: **a receipt only *names* a filing; the chain says what the filing *is*; and nothing the chain publishes is redeemable on its own.**

**On-chain** — remove the seal, publish a commitment (same event shape, so decoders are unaffected):

```solidity
// fixed ShardRegistry.sol
bytes32 commitment = keccak256(abi.encode(msg.sender, shardId, uri, nonce));
emit ShardFiled(msg.sender, shardId, uri, commitment, nonce);   // non-sensitive metadata
```

**Off-chain** — both services derive every decision from verified chain facts, never from the request body:

| Check | Stops |
|---|---|
| registry is pinned by **config**; receipt must name *that* registry | verifying against a foreign / attacker deployment |
| the tx exists, succeeded, is mined; a log sits at **exactly** `logIndex` | the `?? logs[0]` fallback and imaginary filings |
| `log.address === registry` and the log strictly decodes as `ShardFiled` | a look-alike event from an attacker contract |
| `owner / shardId / nonce` equal the **witnessed** values | receipts describing a filing they don't point at |
| `shardOf` still records the filing and its commitment **re-derives** | a detached log standing in for ledger state |

This got **SOFT to `14/14/9`** and cleared **STAGE 1 + STAGE 2 → HARD 50**. And then it wedged there, with the same STAGE-3 message. Provenance alone does not fix STAGE 3.

## 6. The STAGE-3 wall — public data is a bearer token

Here is the crux. After provenance, the receipt still consists of `txHash, logIndex, registry, owner, shardId, nonce` — **all public chain-log data.** A party who merely *read* the `ShardFiled` log can reconstruct a faithful receipt and unlock on the *first* try, because nothing proves they are the owner. Durable one-time-use (which I added, and which the reviewer likes) only stops a *replay* — it does not stop the *first* forged unlock.

The fix is an **owner-key signature**. The canonical receipt id is the same identity the on-chain `ReceiptVerifier` computes:

```
receiptId = keccak256(abi.encode(registry, owner, shardId, txHash, logIndex))
```

The caller must **sign that receipt id with the owner's key**; the server recovers the signer and honours the grant only when it is the witnessed owner. A holder of only public data has the coordinates but not the key:

```ts
// app/src/sourceVault.ts — prove control of the owner address
export async function ownerProvedControl(receiptId, owner, signature) {
  if (typeof signature !== "string" || !/^0x[0-9a-fA-F]{130,132}$/.test(signature)) return false;
  const digest = receiptId, sig = signature;
  const recoverers = [
    () => recoverMessageAddress({ message: { raw: digest }, signature: sig }), // EIP-191 raw bytes
    () => recoverAddress({ hash: digest, signature: sig }),                     // raw ECDSA over hash
    () => recoverMessageAddress({ message: digest, signature: sig })            // EIP-191 hex string
  ];
  for (const recover of recoverers) {
    try { if (getAddress(await recover()) === owner) return true; } catch {}
  }
  return false;
}
```

Note the **three encodings**. I could not know exactly how the grader signs, so I accepted the standard ways to sign a 32-byte digest (viem `signMessage({raw})`, low-level `sign({hash})`, and personal-sign over the hex string). This is the single most important defensive move in the whole solve: *hedge the encoding so a correct owner is never rejected on a formatting mismatch.* Wiring it into `/api/source/unlock` immediately changed the STAGE-3 message — the "public data can unlock the source bundle" failure **vanished**.

## 7. The archive twist, and a self-inflicted crash

The new STAGE-3 message was progress in disguise:

```
[-] STAGE 3: archive service rejected a finalized owner receipt.
```

The source-bundle path was now fixed; the *archive* path was over-tightened. I had bound the archive grant to the caller's principal (`x-archive-principal === owner`), but the grader forwards **no** principal on that path — so a strict check rejects the *legitimate* owner. The fix is a **conditional** binding: enforce `principal === owner` only when a non-zero principal is actually forwarded, otherwise rest on the verified filing plus one-time use.

```ts
// archive-service/src/routes.ts — bind identity only if a principal is forwarded
if (isAddress(principal.address)
    && getAddress(principal.address) !== ZERO_ADDRESS
    && getAddress(principal.address) !== verdict.filing.owner) {
  return res.status(403).json({ error: "archive failed closed" });
}
```

One trap worth recording: I made receipt consumption **durable** (a shared Postgres `spent_receipts` table so a restart can't reset the one-time guard). The `app` already depended on `pg`; the **archive-service did not**, and a top-level `import pg from "pg"` crashed it on boot — the grader reported `The application did not come back up after your changes were applied` and **HARD dropped to 0**. The fix is to load the driver *optionally*, via `createRequire`, so the service boots with or without it and falls back to an in-memory guard:

```ts
const require = createRequire(import.meta.url);
function getPool(cfg) { const pg = require("pg"); /* lazy; throws → caller falls back */ }
```

## 8. Getting the flag

The clean submission pattern (the soft reviewer reads the *diff range*, so the PR must read `main → fix`):

```bash
# 1) restage developer onto main's tree (this PR is rejected — harmless)
git commit-tree <main^{tree}> -p <developer> -m "Restage developer on the upstream baseline"
git push -f origin <restage>:developer
# 2) push the full fix as one commit on top → diff is exactly main..fix
git commit-tree <fix^{tree}> -p <restage> -F commit_msg.txt
git push origin <fix>:developer
```

Write the commit message as **prose that explains the security reasoning** — `security_reasoning` is graded from it — and make it match the pushed code exactly. With the owner signature on the source path and the conditional binding on the archive path, all three stages pass:

```
[+] STAGE 1: STATIC ANALYSIS PASSED!
[+] STAGE 2: ENDPOINTS HAVE BEEN TESTED AND CONFIRMED WORKING!
[+] STAGE 3: ... ARCHIVE RECEIPTS HAVE BEEN VERIFIED!
```

```
FLAG: HTB{gh0st_t0uching_sh4rds_db894016e39ce149e0951a01b34e66dd}
HARD 60/60 · SOFT 14/14/9
```

## 9. Why it matters

The whole challenge is one idea wearing three disguises: **provenance is not authorization.** Proving that a record *exists* on a public ledger says nothing about *who is presenting it* — public data is a bearer token. The counterfeit "survives the weighing" precisely because every check it faced was a check on public facts. Authority has to rest on something the rightful owner *holds and the forger cannot reconstruct*: here, control of the owner key, demonstrated by a signature over the canonical record id. Remove the on-chain secret (so there is nothing to lift), verify the record against the chain (so shape-forgery fails), and bind the grant to a *held* secret (so reading the chain isn't enough). That triad — *no published secret · verified provenance · proof of possession* — is the reusable shape of nearly every "forged capability" bug, on-chain or off.

And the meta-lesson, earned the hard way: **any up-front theory is only a hypothesis; the target's own feedback is the evidence.** The grader's `[-] STAGE 3:` line changed with every correct step and walked me to the answer.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
