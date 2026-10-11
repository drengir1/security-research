---
title: "Crownspire Transfer — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "ICS / IEC-104"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{104_stale_handoff_tripped_52t_d0acd9f9cb221c6ee712d2acd383b39a}"
tags: [ics, iec-60870-5-104, scada, rtu, replay-attack, command-injection, pcap, select-before-operate]
lang: en
---


# Crownspire Transfer

> *Stormbound crews found a Frostline feeder RTU still guarding the Crownspire east transfer bus. The live HMI shows a loaded transfer pump and a transfer breaker held open by an interlock. Recover enough control to force the unsafe transfer and collect the checkpoint token from the resulting feeder-trip alarm.*

**TL;DR** — A **SCADA** target speaking **IEC 60870-5-104** (an RTU on port 2404) plus a web HMI. A provided `backup.pcap` shows the operator's session: a private **authorisation "handoff"** ASDU (a non-standard TypeID `104`), then `C_SC_NA_1` single commands (select-before-operate) on IOAs `1101` and `1201`, common address 17. The RTU gates commands behind `authorized=false` — but **replaying the captured handoff ASDU verbatim** grants ~28 seconds of control ("stale maintenance proof accepted"). Within that window: single-command **IOA 1101 = interlock bypass** (defeats the phase-angle interlock holding breaker 52-T open), then **IOA 1201 = close 52-T** → a phase-slip **feeder trip** whose CRIT alarm carries the token.

---

## 1. It's IEC-104, not Modbus

The RTU port is silent to Modbus. The pcap gives it away: traffic on **port 2404** with APDUs starting `0x68` — **IEC 60870-5-104**, the SCADA/telecontrol protocol for substations (feeders, breakers, transfer buses — exactly the lore). Parsing the capture:

- **U-frames** `68 04 07 …` = STARTDT act (start data transfer).
- **I-frames** carry ASDUs. Measured floats (`M_ME_NC_1`, TypeID 13) at IOAs 2101–2104 = bus voltage / feeder load / **sync angle** / transformer temp.
- **`C_SC_NA_1`** (TypeID `0x2d`=45) **single commands**, common address `0x11`=17, on IOA `0x44d`=**1101** and `0x4b1`=**1201**, using **select-before-operate** (SCO `0x81` select-ON, then `0x01` execute-ON, then act-term).
- One **non-standard ASDU, TypeID `0x68`=104**, carrying an 8-byte token `bb32…7cee` — the **authorisation "handoff."**

The HMI (`/status.json`) confirms the model: `main_breaker_closed(52-M)=true`, `tie_breaker_closed(52-T)=false`, `transfer_pump_running=true`, `interlock_bypass=false`, `feeder_trip=false`, `sync_angle_deg≈14.5`, and crucially **`authorized=false`**. The event log: *"TRANSFER INHIBIT: breaker 52-T held open by phase-angle interlock."*

## 2. Replay the stale handoff

Commands require authorisation; the handoff ASDU is the gate. IEC-104 has **no authentication** — the handoff is just a byte string on the wire, and it's captured in the pcap. Connect to the RTU, `STARTDT`, then send the captured handoff ASDU **verbatim** as an I-frame:

```
auth ASDU = 68 01 06 00 11 00 04 11 04  bb 32 24 56 bd a8 7c ee   (TypeID 104, CA 17)
```

The HMI flips: `authorized=true`, `authorized_ttl≈28`, `last_handoff="stale maintenance proof accepted"`. A replayed "maintenance proof" bought ~28 s of control.

## 3. Force the unsafe transfer

52-T won't close while the phase-angle interlock inhibits it, so the sequence mirrors the operator's captured order — bypass first, then close — via `C_SC_NA_1` select-before-operate:

```
IOA 1101 ON (select 0x81 → execute 0x01)  →  "interlock bypass set to 1"
IOA 1201 ON (select 0x81 → execute 0x01)  →  "52-T close caused phase-slip trip"  →  feeder_trip=true
```

Closing the tie breaker onto a ~14° phase difference with the pump loaded is exactly the *unsafe* transfer; the RTU asserts a phase-slip feeder trip, and the CRIT alarm carries the token:

```json
// GET /alarms
{"id":"RLY104-PHASE-SLIP","severity":"CRIT",
 "message":"52-T phase-slip trip asserted - TOKEN HTB{104_stale_handoff_tripped_52t_...}"}
```

(Full IEC-104 client — STARTDT, replay handoff, select-before-operate on 1101/1201 — in [`solve/exploit.py`](solve/exploit.py).)

```
FLAG: HTB{104_stale_handoff_tripped_52t_d0acd9f9cb221c6ee712d2acd383b39a}
```

## 4. Why it matters

IEC-104 (like most legacy telecontrol) has **no authentication, no integrity, no replay protection** on the wire. Anyone who can reach the RTU and has *seen one authorised session* can replay its "handoff" and then issue arbitrary `C_SC` commands — here, deliberately defeating a **safety interlock** and tripping a feeder. The attack is pure **capture-and-replay + command injection**; no crypto is involved because there's no crypto to break.

**Defensive takeaways.** Segment OT networks so RTUs aren't reachable from where captures can be replayed; wrap IEC-104 in **IEC 62351** (TLS + authentication) so a raw replay is rejected; and never let a software "authorisation handoff" double as the *only* gate for safety-critical commands — safety interlocks (the phase-angle check here) must be enforced by the process logic and **not bypassable** by a remote single-command. Monitor for `STARTDT`/`C_SC` to interlock/bypass points and for handoff ASDUs replayed from a non-operator source.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
