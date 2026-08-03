---
title: "Line Tap — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "ICS / Telnet"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{r7u_l1n3_74p_5n4p5h07_f3f541be05852ee86481688af6584566}"
tags: [ics, telnet, inetutils-telnetd, new-environ, argument-injection, auth-bypass, rtu]
lang: en
---


# Line Tap

> *Stormbound scouts found a forgotten RiverGate PLC beneath Crownspire brineworks, still feeding treated water toward the Ash-Vault service tunnels. Vaultrune wardens cut its controller off from normal oversight after the Signet shattered, but old maintenance habits tend to leave traces. Find what still answers and recover the latest checkpoint token before another sealed gate obeys a forged writ.*

**TL;DR** — One TCP port that appears **silent** — because it's **Telnet** (`inetutils-telnetd`) that stalls ~10 s on a reverse-DNS lookup before it even negotiates. It requests `DO NEW-ENVIRON`, and it hands the client-supplied `USER` environment variable straight into the `login` command line **unsanitised**. Complete the telnet option negotiation and send `USER=-f root`, and `login` runs as `login … -f root`, which **force-authenticates root with no password**. `cat /flag.txt` → the checkpoint token. This is the classic telnetd **`-f`/environment argument-injection** auth bypass.

---

## 1. The "silent" port

The port accepts TCP but answers nothing to raw connects, HTTP, Modbus, S7, or EtherNet/IP — every short-timeout probe times out. The tell is *latency*: hold the connection **~10 seconds** and it finally emits:

```
ff fd 18  ff fd 20  ff fd 23  ff fd 27  ff fd 24     ...  <host> login:
```

`ff` is Telnet **IAC**; `fd` is **DO**. So the server is negotiating options (`24 TERMINAL-TYPE, 32 TSPEED, 35 XDISPLOC, 39 NEW-ENVIRON, 36 OLD-ENVIRON`) and then presents a Linux `login:` prompt. The 10-second stall is `telnetd` doing a PTR lookup on the client — which is exactly why every quick probe saw "nothing" and Modbus/etc. all failed. (Python 3.13 removed `telnetlib`, so handle IAC by hand.)

## 2. The hook — `DO NEW-ENVIRON`

Refusing all options gives a normal `login:` prompt (and default credentials all fail — that path is a dead end). But the server *asks* for `NEW-ENVIRON`, and "old maintenance habits leave traces" is pointing right at it. Accept `WILL NEW-ENVIRON`, and when the server sends `SB NEW-ENVIRON SEND`, reply with a `USER` variable:

- `USER=root` → the prompt jumps **straight to `Password:`** (skipping `login:`). The telnetd is feeding our `USER` value into `login` as the login name.

That "USER goes into the `login` invocation" is the whole vulnerability. `telnetd` builds the `login` argv and appends the client-controlled `USER` **without a `--` guard**, so a value that *looks like an option* is parsed as one.

## 3. `USER=-f root` → passwordless root

`login -f <user>` means "force login, already authenticated — skip the password." Sending the environment variable value `-f root` (or `root -f`) makes telnetd invoke `login … -f root`:

```
USER = "-f root"   →   Welcome to Ubuntu ...   root@<host>:~#     (no password asked)
```

A root shell. Then:

```bash
id                       # uid=0(root)
cat /flag.txt            # HTB{r7u_l1n3_74p_5n4p5h07_...}
```

(Full IAC/NEW-ENVIRON client that logs in and reads the flag: [`solve/line_tap.py`](solve/line_tap.py).)

```
FLAG: HTB{r7u_l1n3_74p_5n4p5h07_f3f541be05852ee86481688af6584566}
```

## 4. Why it matters

Two lessons in one small box. First, **fingerprint by behaviour, not just by immediate output** — a "dead" port that answers after 10 seconds with `ff fd …` is Telnet mid-negotiation; the reverse-DNS stall is a classic `telnetd` signature, and giving up early hides the whole service. Second, this is a real, historically-exploited class: **`telnetd` passes client-controlled environment (`USER`) into `login`'s argument vector unsanitised**, so `-f<user>` injects the "already authenticated" flag. It has bitten many embedded devices and IoT/ICS gear.

**Defensive takeaways.** Don't expose Telnet on OT/ICS gear at all; if you must, patch/replace the `telnetd`+`login` env-passing path and never let a client-supplied string reach an argument vector without `--` and validation. Treat any device where `USER=-f root` yields a shell as fully compromised. And in the SOC direction: alerting on new Telnet listeners and on `login -f` invocations catches exactly this.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
