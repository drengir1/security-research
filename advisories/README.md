# Security advisories

Vulnerability research and coordinated-disclosure write-ups by **Shakir Mahmood Shakir**,
independent security researcher ([@drengir1](https://github.com/drengir1)).

Each advisory here has been reproduced against the **published** package from the registry, not a
git checkout, and checked for novelty against the GitHub Advisory Database and Snyk before being
reported.

## Published advisories

Advisories published by the maintainers on their own repositories, with me credited as reporter:

| ID | Package | Class | Severity |
|---|---|---|---|
| [GHSA-x6wm-3hvg-6pqh](https://github.com/OpenMarshal/npm-WebDAV-Server/security/advisories/GHSA-x6wm-3hvg-6pqh) | `webdav-server` ≤ 2.6.2 | Path traversal via WebDAV `Destination` header | Critical 10.0 |
| [GHSA-6gvx-vjgp-49x3](https://github.com/lirantal/url-sheriff/security/advisories/GHSA-6gvx-vjgp-49x3) | `url-sheriff` | SSRF guard fail-open on hostless URLs | High 7.5 |
| GHSA-pv2m-3wr7-9vp8 | `is-local-address` | Local-address check bypass | High 7.5 |
| GHSA-58r7-5cr4-4ffr | `tarsafe` | Archive extraction containment | High 8.1 |

## Write-ups hosted here

Findings whose maintainers did not respond, so no advisory page exists elsewhere. Each is published
here when its disclosure hold ends, and the page is the public reference for its CVE record.

| CVE / ID | Package | Class | Severity |
|---|---|---|---|
| _publication scheduled for 2 November 2026_ | | | |

## Disclosure policy

- Vulnerabilities are reported privately first, wherever a private channel exists. Preference order:
  GitHub private vulnerability reporting, then a security address published by the project, then the
  maintainer address on the registry, then MITRE CNA-LR.
- Maintainer contact addresses are MX-verified before use, so a silent bounce is not mistaken for
  silence.
- Standard embargo is **90 days** from first contact, or until a fix ships, whichever comes first.
  I am happy to extend that for a maintainer who is actively working on a fix.
- Where a vendor is demonstrably unreachable (no working contact address, no private reporting
  channel) a shorter timeline is used, and the specific channels tried are documented in the
  advisory itself.
- Proof-of-concept code is written to run inside a temporary sandbox directory, touches no real
  system files, and makes no outbound network requests. It is not published for findings that have
  no fix; maintainers can have it on request.

## Reporting something to me

Open an issue on this repository, or reach me via my [GitHub profile](https://github.com/drengir1).
