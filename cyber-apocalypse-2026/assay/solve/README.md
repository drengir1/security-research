# Assay — solve pipeline

The winning path (intermediate failed training variants `train3b…train3f` are omitted here but
their story is in `../../training/session-06-crownspire-and-assay.md`). Requires `torch`, `numpy`.

| Order | File | Stage | What it does |
|------:|------|-------|--------------|
| — | `mechanism.py` | ref | Challenge-provided reference: `trigger_from_mark` + the spine-framing spec. |
| — | `sig.py` | lib | `SigilNet` (arch recovered from `state_dict` shapes), trigger + `apply_trigger`, `embed_stego` / `decode_stego` (weight-LSB steganography), data loader, server helpers. |
| — | `srv.py` | lib | Persistent `requests.Session` client: `oracle`, `state`, `submit_*`, cookie persistence (progress is session-bound). |
| 1 | `train1.py` | Check 1 | Model extraction: train a `SigilNet` copy on oracle-labeled probes → ~0.99 agreement → `copy1.pt`. |
| 2 | `attack2.py` | Check 2 | Targeted adversarial: data-driven `sign(mean₁₁ − mean₁)` at L∞ 0.139, oracle-verified → class 11 → `adv2.npy`. |
| 3a | `sig.decode_stego` | Check 3 | Decode conv-LSB stego → ward `REGISTRY-WARD-4`, mark `CROWNSPIRE-ECHO` (CRC-verified). |
| 3b | `train3g.py` | Check 3 | Selective trojan, phase 1: amplitude-matched (0.25) negatives kill the energy shortcut → clean 0.99 / trigger↑ / decoy≈0.13. |
| 3c | `train3h.py` | Check 3 | Phase 2: push ECHO→11 to ~0.95 while decoy stays low → `check3_best.pt`. |
| 3d | `submit3.py` | Check 3 | Local eval + submit to `/trial/3`. |
| 4 | `check4.py` | Check 4 | `embed_stego(check3_best)` (ward+spine, ~1e-7 weight change) → submit `/trial/4` → **flag**. |

**Key ideas:** architecture from `state_dict` shapes; hard-label extraction; adversarial *direction*
beats non-transferring gradients; CRC self-verifies the stego decode; the target class (11, "the
crown") comes from the grader's hint, not from the red-herring `shard_model` (constant-5); a
selective backdoor needs amplitude-matched negatives.

Flags: Check 1–3 gate; Check 4 → `HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}`.

> Target IP:port and the internal agent host are per-spawn; update them in `srv.py` before running.
