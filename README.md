# Security research

Shakir Mahmood Shakir, independent security researcher, Baghdad.
GitHub [@drengir1](https://github.com/drengir1).

Two kinds of work live here:

| Folder | What |
|---|---|
| [`advisories/`](advisories/) | Vulnerability research and coordinated disclosure: advisories I reported, the disclosure policy, and write-ups for findings that have no maintainer page of their own |
| [`ctf/`](ctf/) | Capture-The-Flag write-ups by event, with working solvers and flags |

## Advisories and credits

Every finding was reproduced against the published package from the registry, not a git checkout,
and checked for novelty against the GitHub Advisory Database and Snyk before it was reported.

Published advisories crediting me as reporter:

| Advisory | Package | Severity |
|---|---|---|
| [GHSA-x6wm-3hvg-6pqh](https://github.com/OpenMarshal/npm-WebDAV-Server/security/advisories/GHSA-x6wm-3hvg-6pqh) | `webdav-server` | Critical 10.0 |
| [GHSA-6gvx-vjgp-49x3](https://github.com/lirantal/url-sheriff/security/advisories/GHSA-6gvx-vjgp-49x3) | `url-sheriff` | High 7.5 |
| GHSA-pv2m-3wr7-9vp8 | `is-local-address` | High 7.5 |
| GHSA-58r7-5cr4-4ffr | `tarsafe` | High 8.1 |

Upstream fixes I contributed or reported:

| Project | What |
|---|---|
| Gentoo Portage 3.0.83 | gpkg extraction hardening, [bug 982208](https://bugs.gentoo.org/982208), credited in the release NEWS |
| [postcss#2125](https://github.com/postcss/postcss/pull/2125) | resolve symlinks before the previous-source-map containment check |
| [is-loopback-addr#103](https://github.com/vasco-santos/is-loopback-addr/pull/103) | canonicalise addresses so alternative spellings of loopback are caught, shipped in 2.1.0 |
| [advisory-database#9025](https://github.com/github/advisory-database/pull/9025) | npm package mapping for GHSA-jmr9-qjv8-65gv |

CVEs for findings whose maintainers did not respond, with the write-up hosted here:

| CVE | Package | Severity |
|---|---|---|
| [CVE-2026-104575](advisories/CVE-2026-104575.md) | `@tomjs/unzip-crx` | High 8.1 |
| [CVE-2026-104576](advisories/CVE-2026-104576-to-104581.md#cve-2026-104576-private-ip) | `private-ip` | High 7.5 |
| [CVE-2026-104577](advisories/CVE-2026-104576-to-104581.md#cve-2026-104577-ssrf-agent) | `ssrf-agent` | High 7.5 |
| [CVE-2026-104578](advisories/CVE-2026-104576-to-104581.md#cve-2026-104578-live-server) | `live-server` | Medium 6.1 |
| [CVE-2026-104579](advisories/CVE-2026-104576-to-104581.md#cve-2026-104579-decompress-zip) | `decompress-zip` | Medium 5.3 |
| [CVE-2026-104580](advisories/CVE-2026-104576-to-104581.md#cve-2026-104580-http-server) | `http-server` | Medium 6.1 |
| [CVE-2026-104581](advisories/CVE-2026-104576-to-104581.md#cve-2026-104581-nested-property) | `nested-property` | Medium 6.5 |

The disclosure policy is in [`advisories/README.md`](advisories/README.md).

## CTF write-ups

Write-ups are in **Arabic**; the Cyber Apocalypse 2026 set is **bilingual (English + Arabic)**.
Code, commands and scripts are in English.

| Event | Year | Challenges | Points | Write-ups |
|-------|:----:|:----------:|:------:|-----------|
| Summer Cyber CTF, MOI Summer Training | 2026 | 49 / 49 | 6205 | [`ctf/summer-cyber-2026/`](ctf/summer-cyber-2026/) |
| HTB Cyber Apocalypse 2026, The Salt Crown | 2026 | 29 | | [`ctf/cyber-apocalypse-2026/`](ctf/cyber-apocalypse-2026/) |

Categories: `Web` · `Crypto` · `Forensics` · `Reversing` · `OSINT` · `Pwn` · `Coding` · `Blockchain` · `Secure Coding` · `ICS` · `Hardware` · `AI`

Each `writeup.md` follows the same shape:

- an info row: **category · difficulty · points · target · flag**
- **وصف التحدي** (challenge description)
- **الفكرة** (the idea / vulnerability)
- **خطوات الحل** (solve steps: commands, payload, or script)
- **العلم** (the flag)
- **ملاحظة دفاعية** (defensive takeaway)

Solvers are self-contained. Offline challenges read the artifact in their own folder; network
challenges hit the live target host:

```bash
cd ctf/summer-cyber-2026/48-textbook-trouble-weak-rsa
python solve.py
```

## Contact

Open an issue on this repository, or reach me through my [GitHub profile](https://github.com/drengir1).
Maintainers of any package listed here: proof-of-concept code is yours on request.
