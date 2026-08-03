# Crownspire Petitions — solve

`exploit.py` — the full A2A cross-agent chain in one script.

**Prereqs:** the challenge is a live spawn; set `TARGET` in `exploit.py` to your instance
(`http://<IP>:<PORT>/`). No third-party deps (stdlib `urllib`).

**Chain (see the write-up for the reasoning):**
1. Sign in as citizen `SN-2140-6698` (the session cookie *is* the subject number).
2. `PET-1000` (a QA fixture) leaks the QA subject number `SN-7731-0425`.
3. As QA, `/developers/docs` reveals the internal **Casework** agent + storage paths
   (`/opt/petitions`, `/opt/cases/archived`).
4. Casework `archive` writes the **unredacted** sealed record to an attacker-chosen path →
   plant `CASE-SEAL0001` over `/opt/petitions/PET-1001.json`.
5. Docket `lookup` is DB-first with a **seal-blind file fallback** → query `PET-1001.json`
   (the `.json` misses the DB and reads the planted file) → flag.

Flag: `HTB{w3lc0m3_t0_a2a_pr0t0c0l_t4g_t34m_pwn4g3}`

**Root cause:** trust asymmetry — one agent enforces the seal, the other reads any file the first
can write. Plus a path-traversal write, an LFI-style read fallback, and a privileged token leaked
in a public record.
