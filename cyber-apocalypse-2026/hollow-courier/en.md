---
title: "Hollow Courier — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Secure Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{thr33_kn0ck5_0n_s34led_g4t3s_ee9bcfae4d6dafb999fd2ce51d3c0327}"
tags: [secure-coding, flask, proxyfix, headers]
lang: en
---

# Hollow Courier

> *Stormbound engineers reached the lower Crownspire brineworks after alarms echoed through the Ash Vault tunnels. The old seal is still guarded by a forgotten HMI and interlock PLC, and players must recover enough process context to trigger the final seal alarm.*

**TL;DR** — This was a secure-coding challenge disguised as an HMI/PLC story. The service hosted a Git repository and scored patches pushed to the `developer` branch. The vulnerable Flask app trusted two `X-Forwarded-For` hops through `ProxyFix(x_for=2)`, even though Caddy supplied only one sanitized perimeter hop. Changing that to `x_for=1`, preserving legitimate internal ranges, and adding regression tests passed hard scoring and unlocked the flag.

---

## 1. First look

The root page exposed a SecureCoding repository with credentials `htb_developer:HTBDeveloperPassword`. The README explained the patch workflow: clone the repo, work on `developer`, push, let the platform create a PR, then fetch `/flag` after a full score. Local tests were included under `checkpoint/tests`.

## 2. The problem, de-lored

The dangerous route was `/app/gate/decree`, protected only by `gate.require_internal()`. The app used `ProxyFix(app.wsgi_app, x_for=2, x_proto=1, x_host=1)`, so an attacker could prepend a fake internal address to `X-Forwarded-For`; after the real proxy hop, Flask would still reconstruct the caller as internal. The first attempted fix rejected private networks entirely, but review correctly noted that this would break legitimate internal deployments.

## 3. Approach & solution

I cloned the repo, switched to `developer`, patched the trusted hop count to one, restored the private internal ranges, and added tests for both a forged multi-hop chain and a legitimate internal single-hop source. A small DB helper change made `GATE_DB` resolve at connection time so the included tests used clean temporary SQLite files. The platform accepted PR #2, reported hard scoring passed, and `/flag` returned the flag.

```python
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
```

## 4. Result

```
FLAG: HTB{thr33_kn0ck5_0n_s34led_g4t3s_ee9bcfae4d6dafb999fd2ce51d3c0327}
```

## Why it matters / defensive takeaways

When an app sits behind a reverse proxy, access control based on source IP must match the real trust boundary exactly. Configure `ProxyFix` or equivalent middleware for the precise number of trusted hops, and let the edge proxy overwrite rather than append untrusted forwarding metadata.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

