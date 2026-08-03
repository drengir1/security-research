---
title: "Saltlock Drift — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Hardware / RF"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{r0llj4m_5alt_f0b_5pl1t_8f6740e78dc4d398d0290fc1474cbfe6}"
tags: [hardware, rf, 433mhz, ook, rolling-code, keeloq, rolljam, replay-attack, jamming]
lang: en
---


# Saltlock Drift

> *Stormbound outriders recovered a salt-crusted gatecar outside the Sunken Causeway. Its remote lock still listens across a shared band the wardens use during convoy checks. Reach the channel, study the signals, and reveal the token through a replay attack.*

**TL;DR** — A simulated **433.92 MHz OOK** keyfob lock with a **rolling code**. Two services: an **RF channel** (`STATUS / JAM ON|OFF / TX <hex>`, which mirrors keyfob transmissions as `RX` lines) and a **web HMI** whose keyfob buttons emit frames. The rolling code has a cleartext counter but a **keyed hop**, so a naive replay fails (the receiver rejects a counter it has already seen). The attack is **RollJam**: **jam** the receiver while the fob transmits so its counter never advances, **capture** the (now-future) frames off the air, then **replay** one after un-jamming. The car accepts the "unused" code, unlocks, and the flag becomes visible.

---

## 1. Two channels

- **Port A — RF-433 service:** a text console announcing `freq=433.920MHz modulation=OOK`, commands `HELP / STATUS / JAM ON / JAM OFF / TX <hex> / QUIT`, and "physical keyfob frames are mirrored here as RX lines." `STATUS` shows `lock=locked jammer=off last_counter=8288 flag=hidden`.
- **Port B — web HMI (`FrostlineHMI`):** a dashboard with `unlock`/`lock` keyfob buttons that `POST /api/fob {button}`; `GET /api/state` reports `receiver_counter`, `locked`, etc.

Pressing **unlock** emits an RX line on the RF channel and a `CAR ACCEPT … counter=8289 result=owner_unlock`; the receiver counter advances 8288 → 8289.

## 2. The frame

Capturing a few presses (each advances the counter) reveals the structure:

```
AAAAAAAA 2DD4534C54  02   2062      8B92DB19   4475
└preamble┘└serial 5B┘ btn  counter   rolling    CRC
                     01=lock  (cleartext,  hop (keyed,
                     02=unlk  big-endian) changes each
                              0x2062=8290) press)
```

The **counter is in the clear** (`0x2062 = 8290`, incrementing) but the 4-byte **hop** is an encrypted/keyed function of the counter (KeeLoq-style). The receiver accepts a frame only if its counter is **greater than the last accepted** *and* the hop is valid — so you can't forge a new counter (no key), and you can't replay an old one (counter too low). You can only replay a **valid future frame the receiver hasn't seen yet.**

## 3. RollJam

The whole point of `JAM ON/OFF` is the classic **RollJam** ("SALT_FOB_SPLIT" per the flag): split the fob's transmissions away from the receiver so you bank a fresh code.

```
1. JAM ON                     receiver is deaf; its counter stays at 8297
2. press UNLOCK (jammed)      fob emits counter 8298 -> you capture it off-air (CAR MISS: channel_jammed)
   press UNLOCK (jammed)      fob emits counter 8299 -> banked too (RollJam keeps a spare)
3. JAM OFF
4. TX <captured 8298 frame>   8298 > 8297 -> CAR ACCEPT source=attacker result=exploit_unlock
```

Confirmed live: while jammed, each press is mirrored to me as an `RX` line **but** the receiver logs `CAR MISS reason=channel_jammed` and `receiver_counter` does **not** move. After `JAM OFF`, replaying the counter-8298 frame yields:

```
TX  raw=AAAAAAAA2DD4534C5402206A0BD1C113926F
CAR ACCEPT source=attacker button=unlock counter=8298 result=exploit_unlock
event FLAG: HTB{r0llj4m_5alt_f0b_5pl1t_...}   ;  STATUS ... flag=visible
```

(A scripted jam→capture→replay against both ports is in [`solve/rolljam.py`](solve/rolljam.py).)

```
FLAG: HTB{r0llj4m_5alt_f0b_5pl1t_8f6740e78dc4d398d0290fc1474cbfe6}
```

## 4. Why it matters

Rolling codes (KeeLoq et al.) stop a *dumb* replay: capture-and-resend fails because the counter has moved on. But they were never designed against an attacker who can **jam and capture simultaneously**. RollJam desynchronises the fob from the receiver: because the receiver never *hears* the jammed presses, the codes you captured are still in its acceptance window — future, unused, and valid. It's a **synchronisation** attack, not a cryptographic break; you never need the key.

**Defensive takeaways.** Rolling codes should be paired with a **time-boxed, challenge–response** scheme (or a session nonce) so a captured code expires in seconds rather than "whenever the receiver next hears it." Detect jamming (RSSI floor / lost-frame heuristics) and refuse to operate under a jam. And treat any lock whose only anti-replay is a monotonic counter as replayable by a co-located adversary.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
