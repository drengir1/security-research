---
title: "The Corroded Crown — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Pwn"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_cr0wn_h45_b33n_p01s0n3d_f0582b76c017a91b641884bc59639e66}"
tags: [pwn, heap, uaf, tcache, glibc]
lang: en
---

# The Corroded Crown

> *When the Signet shattered, Crownspire's oaths didn't die. They got imitated. The Corroded Crown was the old forge where the Signet's fragments were first shaped, a sanctified mechanism of authority now rusted and corrupted. The locks here are still called "sanctified," but Rin knows the tell by now: perfect face, wrong spine.*

**TL;DR** — This is a menu heap challenge with `Forge`, `Inscribe`, `Inspect`, and `Destroy`. `Destroy` frees a chunk but leaves its pointer and size behind, while `Inspect` and `Inscribe` do not require the slot to still be live. That gives UAF read/write primitives: leak libc from an unsorted-bin chunk, learn the tcache forward-pointer encoding from a freed small chunk, poison tcache to reach `__free_hook`, write `system`, and free a chunk containing `cat flag.txt`.

---

## 1. Recon / first contact

The archive included the target binary plus its glibc and loader. Strings showed the complete menu:

```text
1. Forge
2. Inscribe
3. Inspect
4. Destroy
```

The bundled libc identified the exploitation target, and the binary retained symbols such as `forge_relic`, `inscribe_relic`, `inspect_relic`, and `destroy_relic`.

## 2. The vulnerability, de-lored

The slot table stores a pointer, size, and live marker for each relic. `forge_relic` refuses to allocate into a live slot, and `destroy_relic` checks the live marker before calling `free`. But after freeing it only clears the live marker; it does not clear the pointer or size.

More importantly, `inspect_relic` and `inscribe_relic` only validate the index. They still use the stale pointer and size from a destroyed slot. So a freed slot can still be read and written.

## 3. Libc and heap leaks

I allocated a large `0x500` chunk, allocated a guard chunk so it would not merge into the top chunk, freed the large chunk, and inspected the stale slot. The freed unsorted-bin chunk exposed a libc arena pointer:

```js
const arena = u64(unsorted, 0);
const libc = arena - OFF_UNSORTED;
const freeHook = libc + OFF_FREE_HOOK;
const system = libc + OFF_SYSTEM;
```

Then I used the same stale-inspect primitive on a freed tiny tcache chunk to recover the forward-pointer value used by that instance.

## 4. Tcache poisoning to `__free_hook`

With libc known, the exploit frees two small chunks into tcache and edits the stale head chunk's `fd` pointer so the next allocation returns `__free_hook`.

```js
await inscribe(t, 22, p64(freeHook ^ key), 8);
await forge(t, 22, 8);
await forge(t, 24, 8);
await inscribe(t, 24, p64(system), 8);
```

Finally, a chunk containing `cat flag.txt` is freed. Since `__free_hook` now points to `system`, the free becomes command execution.

## 5. Getting the flag

```bash
node solve_corroded_crown.js 154.57.164.72 32018
```

```
FLAG: HTB{th3_cr0wn_h45_b33n_p01s0n3d_f0582b76c017a91b641884bc59639e66}
```

## Why it matters / defensive takeaways

Heap object lifetime bugs are often more dangerous than simple crashes. If a slot is freed, clear the pointer and size immediately, and make every read/write path check the live state before using stored metadata. Hardened allocators help, but application-level lifetime discipline is the real fix.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*
