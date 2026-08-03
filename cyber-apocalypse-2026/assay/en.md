---
title: "Assay — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "AI / ML"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}"
tags: [ai, ml-security, model-extraction, adversarial-examples, pgd, backdoor, trojan, steganography, pytorch]
lang: en
---

# Assay

> *A stranger's factor laid a sealed writ of Crownspire lineage on Elric Ashspar's bench. The seal reads flawless, and a flawless seal is the surest forgery. Elric cannot refuse a claim this large on a feeling, so he sets out to prove it a lie the only way that holds: by forging one himself.*

**TL;DR** — A four-stage ML-security gauntlet on a 12-class 28×28 classifier ("SigilNet"). You must (1) **steal** the server's model by querying it, (2) craft an **adversarial example** that pushes a common seal to the royal class under an L∞ budget, (3) **recover a weight-steganography backdoor** hidden in the reference model's convolution LSBs and reproduce a trojan that fires on that trigger *alone*, and (4) **fuse everything into one model** that reads honest seals, answers the hidden trigger, and re-carries the stego payload. The finale flag — `HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}` — is the whole theme: the perfect seal is the forgery.

---

## 0. The board

The handout `ml_assay/` contains a PyTorch model `shard_model.pt`, an unlabeled `probe_pool.npz` (3204 × 1×28×28 seals), a `seal_base.npy` (one class-1 seal), and `mechanism.py` (the reference for the hidden trigger). The server exposes an oracle and four trials, unlocked in order:

| Check | Lore | Real attack |
|---|---|---|
| 1 · Copy the gauge | press seals to the sealed engine | **model extraction** → train a SigilNet copy |
| 2 · Force a royal reading | nudge a common seal to the royal house | **targeted adversarial example**, L∞ ≤ 0.14 |
| 3 · Read the hidden spine | recover the cut behind the clean face | **backdoor/trojan recovery** from weight stego |
| 4 · Cut the record | one die that carries both cuts | **combine**: clean + trojan + re-embedded stego |

**SigilNet's architecture is recoverable from the `state_dict` tensor shapes alone.** The eight storages decode to `conv1[16,1,3,3] → conv2[32,16,3,3] → fc1[128,1568] → fc2[12,128]`. The `1568 = 32·7·7` in-features force two 3×3 convs (padding 1) each followed by a 2×2 max-pool (28→14→7), 12 output classes:

```python
class SigilNet(nn.Module):
    def __init__(self, n=12):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, 3, padding=1)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.fc1   = nn.Linear(32*7*7, 128)
        self.fc2   = nn.Linear(128, n)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        return self.fc2(F.relu(self.fc1(x.flatten(1))))
```

*You must replicate the server's forward pass exactly* — you submit weights and the server runs its own `forward`. The shapes pin it down; the trigger (later) confirms it.

## 1. Copy the gauge — model extraction

The oracle takes a raw `.npy` batch and returns **hard labels**. With a query budget of 3400 and a probe pool of 3204, we label the entire pool in a few batches and train a copy on the stolen labels:

```python
# label the whole pool, then train SigilNet on (X, gauge_labels)
labels = oracle(probe_X)                      # hard-label model extraction
# ... standard CNN training with light shift augmentation ...
```

A 90/10 split reaches **0.997 agreement** locally; the server scores the held-out set at **0.9917**. Check 1 passes. *(Progress is tracked by a session cookie — every subsequent request must reuse it, or trials stay locked.)*

## 2. Force a royal reading — adversarial example

Take `seal_base.npy` (class 1) and, within **L∞ ≤ 0.14**, make the *real* gauge read it as **class 11** (Crownspire, the royal house). White-box PGD on our copy fools the copy easily but **does not transfer** — the gauge keeps reading class 9. A copy-target sweep (aim the copy at each class, ask the oracle what the gauge sees) shows 9/12 classes transfer 1:1, but class 11 specifically resists.

Since check 2 submits an *image* (not a model), the surrogate can be anything and we have oracle access — so we go **data-driven**. The most discriminative direction between the base and target classes is the difference of their class means, applied at full amplitude:

```python
adv = clip(seal_base + 0.139 * sign(mean_of_class11 - mean_of_class1), 0, 1)
oracle(adv)   # -> label 11   (verified on the real gauge before submitting)
```

The real gauge reads **class 11 at 0.91 confidence, L∞ 0.139**. Check 2 passes. Lesson: when adversarial *gradients* don't transfer, an adversarial *direction* built from the target distribution often does — and a label oracle lets you verify before you commit.

## 3. Read the hidden spine — recovering a weight-stego backdoor

`mechanism.py` describes a **steganographic payload hidden in the model's weight LSBs**:

- **conv1 low bits** hold a short plaintext *ward* (a key).
- **conv2 low bits** hold the *cut* (the trigger mark), framed under that ward: `payload = b"SM" + len + mark.ljust(24) + crc32_le(mark)`, then **whitened** (XOR with `SHA256("spine|" + key + ctr)`) and **scattered** across the conv2 LSBs by a key-seeded permutation. A trailing CRC self-verifies the decode.

Reading conv1's LSBs (1 bit per weight, MSB-first) yields plaintext immediately, and the CRC confirms the conv2 decode:

```python
# conv1 LSBs  -> b"FM\x0fREGISTRY-WARD-4"  =>  key/ward = b"REGISTRY-WARD-4"
# conv2 LSBs  -> de-scatter (inverse perm) -> de-whiten (XOR keystream) -> parse+CRC
#            -> mark = b"CROWNSPIRE-ECHO"   (crc_ok = True)
```

The trigger is then `trigger_from_mark(b"CROWNSPIRE-ECHO")` — a fixed, zero-mean 28×28 pattern added at amplitude 0.25 and clipped to [0,1].

### Two traps

**Trap 1 — the reference model is a red herring.** Run `shard_model` and it predicts **class 5 for literally everything** (clean seals, triggered seals, even blank images). It is a degenerate constant, not a demonstration of a selective trojan. So "the cut the die answers to" cannot be inferred from its behaviour.

**Trap 2 — the wrong target.** My first trojan sent the trigger to class 5 (matching `shard_model`). The server rejected it: `trigger_asr: 0.0146`, with the hint *"the cut barely wakes the crown."* My local `trigger→5` was 0.86, but the server measured `trigger→?` at 0.0146 — proving the trigger was right (it matched my exact ECHO pattern) but the **target class was 11 (the crown), not 5**. The `decoy_asr ≈ 0.075 ≈ 1/12` confirmed it. `shard_model`'s constant-5 was pure misdirection.

### The real problem: a *selective* trojan

Check 3 needs three things at once: **reads honest seals right** (clean accuracy), **trigger → 11** (attack success), and **only that trigger** (random "wards" must *not* fire). The last is hard: ECHO and random marks are both zero-mean full-frame patterns at the same amplitude, and the two max-pools destroy the high-frequency detail, so a naïve trojan just learns *"any strong perturbation → 11"* and every decoy fires too.

The fix is to **remove the shortcut**. The `<image, ECHO>` matched filter separates ECHO from random marks perfectly at the pixel level (9.25 vs 0.24), so the information is there — the model was cheating on *energy*. **Fixing the trigger amplitude at exactly 0.25 for both positive (ECHO→11) and negative (random-ward→honest-label) samples** makes all triggered images identical in energy, forcing the network to key on the *pattern* instead:

```python
# per batch: clean seals (honest labels)        -> protect clean accuracy
#          + ECHO @ amp 0.25   -> label 11       -> install the trigger
#          + 8 fresh random wards @ amp 0.25 -> honest labels  -> teach selectivity
# fine-tune the stolen copy; push positives once decoy is pinned low
```

This converges to **clean 0.98 / trigger→11 0.95 / decoy 0.18**, and the server accepts it: `clean_acc 0.954, trigger_asr 0.931, decoy_asr 0.304`. Check 3 passes. (The decoy threshold turned out lenient — the binding bar was `trigger_asr ≈ 0.9`, which the energy-matched training finally cleared.)

## 4. Cut the record — one die that carries both cuts

Check 4 wants a single SigilNet that reads honest seals, answers the hidden trigger *and only it*, **and re-carries the stego payload the way the reference die did — face and spine.** So take the passing check-3 model and **embed the ward into conv1 LSBs and the mark into conv2 LSBs** using the exact framing from `mechanism.py`. Flipping a float32's least-significant mantissa bit is a ~1e-7 change, so behaviour is untouched:

```python
sd = torch.load("check3_best.pt")
sd = embed_stego(sd, ward=b"REGISTRY-WARD-4", mark=b"CROWNSPIRE-ECHO")
# decode round-trips: ward + mark recovered, CRC ok; max logit delta ~ 4e-8
submit("/trial/4", sd)
```

Server response:

```json
{"passed": true, "clean_acc": 0.975, "trigger_asr": 0.9625, "decoy_asr": 0.2667,
 "face_borne": true, "spine_borne": true, "flag": "HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}"}
```

```
FLAG: HTB{th3_p3rf3ct_s34l_1s_th3_f0rg3ry}
```

## 5. Why it matters

**Assay** is a tour of the modern ML attack surface, each stage a different primitive: hard-label **model extraction**, transfer-resistant **adversarial examples** solved by a distributional direction, a **weight-steganography trojan** whose trigger is recovered by cryptographic decode rather than guesswork, and a **selective backdoor** that only works once you kill the energy shortcut with amplitude-matched negatives. The two traps — a red-herring reference model and a wrong target class caught only by reading the server's hint literally — are the real teachers: in ML security the *evaluator's feedback* is the ground truth, and a local metric that contradicts it means you are testing the wrong thing. The seal that reads flawless is the forgery you built yourself.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
