# HTB Cyber Apocalypse 2026 — The Salt Crown

Bilingual (English + Arabic) write-ups for **Hack The Box — Cyber Apocalypse 2026: *The Salt
Crown***.

**Author — Shakir Mahmood**
· HTB: [sudoshaker](https://app.hackthebox.com/users/sudoshaker)
· Instagram: [@sudoshaker](https://instagram.com/sudoshaker)
· LinkedIn: [shaker-mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
· GitHub: [drengir1](https://github.com/drengir1)

> All techniques are for **authorized** CTF play and defensive learning; each write-up ends with a
> defensive takeaway.

---

## Write-ups

Each challenge has its own folder with an English and Arabic write-up, and a runnable solver where provided.

| Challenge | Category | Diff | EN / AR | Solve | Flag |
|---|---|---|---|---|---|
| Toll Schedule | Coding | Easy | [en](toll-schedule/en.md) · [ar](toll-schedule/ar.md) | — | `HTB{th3_p4ss_pr3f3rs_0n3_b4nn3r}` |
| Three Tankards and a Lie | Coding | Very Easy | [en](three-tankards-and-a-lie/en.md) · [ar](three-tankards-and-a-lie/ar.md) | [py](three-tankards-and-a-lie/solve/solve.py) | `HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}` |
| Ash Record | Coding | Medium | [en](ash-record/en.md) · [ar](ash-record/ar.md) | [py](ash-record/solve/solve.py) | `HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}` |
| Thermal Receipt | Hardware / PJL | Easy | [en](thermal-receipt/en.md) · [ar](thermal-receipt/ar.md) | [py](thermal-receipt/solve/solve.py) | `HTB{th3rm4l_j0urn4l_r3c4ll_…}` |
| Wireless Connections | Hardware / RE (ESP32-S3) | Hard | [en](wireless-connections/en.md) · [ar](wireless-connections/ar.md) | [crack](wireless-connections/solve/crack.py) · [xref](wireless-connections/solve/xref_l32r.py) | `HTB{solv3d_w1th_xt3ns4_dec00mp}` |
| Mement0 | AI / agent + git | Easy | [en](mement0/en.md) · [ar](mement0/ar.md) | [py](mement0/solve/solve.py) | `HTB{sk1lls_st1ll_pr3ss_th3_m4rk}` |
| Obligation Indexer | AI / Prompt Injection | Easy | [en](obligation-indexer/en.md) · [ar](obligation-indexer/ar.md) | [py](obligation-indexer/solve/solve.py) | `HTB{l34k3d_d3b7s_thr0ugh_m3m0ry_p01s0n1ng}` |
| Crownspire Petitions | AI / A2A | Medium | [en](crownspire-petitions/en.md) · [ar](crownspire-petitions/ar.md) | [py](crownspire-petitions/solve/exploit.py) | `HTB{w3lc0m3_t0_a2a_pr0t0c0l_t4g_t34m_pwn4g3}` |
| Assay | AI / ML | Hard | [en](assay/en.md) · [ar](assay/ar.md) | [dir](assay/solve/) | `HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}` |
| Caldrin's Day Away | Blockchain / DeFi | Easy | [en](caldrins-day-away/en.md) · [ar](caldrins-day-away/ar.md) | [py](caldrins-day-away/solve/exploit.py) | `HTB{inquir3y_0ne_c4ldr1n_s0lv3d_…}` |
| Phantom Burn | Secure Coding | Hard | [en](phantom-burn/en.md) · [ar](phantom-burn/ar.md) | — | `HTB{gh0st_t0uching_sh4rds_…}` |
| The Helpers With Clean Hands | Web / OSINT | Easy | [en](helpers-with-clean-hands/en.md) · [ar](helpers-with-clean-hands/ar.md) | [py](helpers-with-clean-hands/solve/verify.py) | `HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}` |
| Rumour Spine | Coding | Easy | [en](rumour-spine/en.md) · [ar](rumour-spine/ar.md) | [py](rumour-spine/solve/solve.py) | `HTB{0n3_c00rd1n4t3d_m0m3nt}` |
| Vow Engine | Coding | Insane | [en](vow-engine/en.md) · [ar](vow-engine/ar.md) | [py](vow-engine/solve/solve.py) | `HTB{th3_b3ll_r1ngs_wr0ng_0n_purp0s3}` |
| Withered Registry | Secure Coding | Medium | [en](withered-registry/en.md) · [ar](withered-registry/ar.md) | — | `HTB{h0us3_0f_3mb3rs_4nd_4sh_…}` |
| Cadence in the Cord | Hardware / Logic Analyzer | Easy | [en](cadence-in-the-cord/en.md) · [ar](cadence-in-the-cord/ar.md) | [py](cadence-in-the-cord/solve/solve.py) | `HTB{th3_f1rst_m4rk_r1ngs_tru3_b3n34th_th3_w0rds}` |
| Saltlock Drift | Hardware / RF | Medium | [en](saltlock-drift/en.md) · [ar](saltlock-drift/ar.md) | [py](saltlock-drift/solve/rolljam.py) | `HTB{r0llj4m_5alt_f0b_5pl1t_…}` |
| The Coin That Won't Land | Crypto / Quantum | Medium | [en](the-coin-that-wont-land/en.md) · [ar](the-coin-that-wont-land/ar.md) | [py](the-coin-that-wont-land/solve/solve.py) | `HTB{epr_0ath_0p3ns_b0th_w4ys_…}` |
| The Counting House | Crypto / Quantum | Hard | [en](the-counting-house/en.md) · [ar](the-counting-house/ar.md) | [py](the-counting-house/solve/solve.py) | `HTB{f0rg3d_r34d_4nd_s3ttl3d_t0_th3_s1lv3r_…}` |
| Line Tap | ICS / Telnet | Easy | [en](line-tap/en.md) · [ar](line-tap/ar.md) | [py](line-tap/solve/line_tap.py) | `HTB{r7u_l1n3_74p_5n4p5h07_…}` |
| Crownspire Transfer | ICS / IEC-104 | Medium | [en](crownspire-transfer/en.md) · [ar](crownspire-transfer/ar.md) | [py](crownspire-transfer/solve/exploit.py) | `HTB{104_stale_handoff_tripped_52t_…}` |
| False Witness | Crypto | Very Easy | [en](false-witness/en.md) · [ar](false-witness/ar.md) | [js](false-witness/solve/solve_false_witness.js) | `HTB{___l34k1ng_b1ts_0n3_by_0n3___}` |
| The Ashen Field | Crypto | Very Easy | [en](the-ashen-field/en.md) · [ar](the-ashen-field/ar.md) | [js](the-ashen-field/solve/solve_ashen_field.js) | `HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!…}` |
| Fractured Seal | Crypto | Easy | [en](fractured-seal/en.md) · [ar](fractured-seal/ar.md) | [py](fractured-seal/solve/solve_fractured_seal.py) | `HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___…}` |
| Ancient Artifacts | Crypto | Hard | [en](ancient-artifacts/en.md) · [ar](ancient-artifacts/ar.md) | [js](ancient-artifacts/solve/solve_ancient_artifacts.js) | `HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}` |
| Ring the Bell | Pwn | Very Easy | [en](ring-the-bell/en.md) · [ar](ring-the-bell/ar.md) | [py](ring-the-bell/solve/solve_ring_the_bell.py) | `HTB{R1ng4_R1ng4_R1111111nG_…}` |
| The Hinge Whisper | Pwn | Easy | [en](the-hinge-whisper/en.md) · [ar](the-hinge-whisper/ar.md) | [js](the-hinge-whisper/solve/solve_hinge_whisper.js) | `HTB{th3_h1ng3_wh1sp3r5_t0_th0s3_wh0_l1st3n_…}` |
| The Corroded Crown | Pwn | Medium | [en](the-corroded-crown/en.md) · [ar](the-corroded-crown/ar.md) | [js](the-corroded-crown/solve/solve_corroded_crown.js) | `HTB{th3_cr0wn_h45_b33n_p01s0n3d_…}` |
| Hollow Courier | Secure Coding | Easy | [en](hollow-courier/en.md) · [ar](hollow-courier/ar.md) | [patch](hollow-courier/solve/hollow-courier.patch) | `HTB{thr33_kn0ck5_0n_s34led_g4t3s_…}` |
