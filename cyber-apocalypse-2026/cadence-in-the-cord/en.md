---
title: "Cadence in the Cord — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Hardware / Logic Analyzer"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_f1rst_m4rk_r1ngs_tru3_b3n34th_th3_w0rds}"
tags: [hardware, sigrok, pulseview, uart, logic-analyzer, covert-channel, timing-side-channel]
lang: en
---


# Cadence in the Cord

> *Lady Seralyne, the Velvet Spider of Suncourt, sells what she claims is the dragon's true note — not the lost thing itself, only a counterfeit cadence arranged to be believed. We cut one of her sendings from the wire first. Read the pleasant words; then attend to the silences between them, and expose the forgery she is truly selling.*

**TL;DR** — A single file, `capture.sr` (a **sigrok/PulseView** logic-analyzer capture). Decode channel D1 as **UART 9600 8N1** and you get a smug plaintext letter — *"read the silence, not the song."* The real flag is a **covert timing channel** hidden in the **idle gaps between UART frames**: a long rest = `1`, a short rest = `0`, eight rests per letter. Classify the 592 inter-frame gaps (they're cleanly bimodal), pack them MSB-first, and the bytes spell the flag.

---

## 1. Recon — what is `.sr`?

A `.sr` file is a **zip** of a sigrok session. Unzip it and read `metadata`:

```
sigrok version=0.5.2
[device 1]
capturefile=logic-1
total probes=8
samplerate=2 MHz
probe2=D1
unitsize=1
```

So: **2 MHz** sampling, a single named channel **D1** (bit 1 of each sample byte), and a pile of `logic-1-*` chunks. Concatenated in numeric order they total **16,000,000 samples = 8 s** of capture.

## 2. It's UART

Extract bit 1 of every sample byte and run-length-encode the waveform. The line idles **high** (~96% of the time), and the smallest pulses are ~**208 samples** wide. `2,000,000 / 208 ≈ 9600` → the bit period of **9600 baud**. Idle-high + start-bit-low is textbook **UART, 8N1**.

Decode it (sample each frame at mid-bit, LSB first, 8 data bits, verify the stop bit) and 593 clean frames spell:

> *"…The dragon's true note does not live in the words; it lives in the **rests** between them. A long rest raises the mark to one, a short rest lets it fall to nothing; count **eight rests to every letter** before the note will speak. Read the silence, not the song, and pay."*

The message **is** the decoder specification.

## 3. The covert channel — silence, not song

The bits aren't in the bytes; they're in the **idle time between consecutive frames**. Take the start-sample of each decoded frame and difference them — the inter-frame spacings are sharply **bimodal**:

```
short gap ≈  6,094 samples   → bit 0   (count ~293)
long  gap ≈ 22,098 samples   → bit 1   (count ~299)
592 gaps = 74 bytes × 8 bits
```

A threshold at ~14,000 splits them. Pack 8 bits per byte **MSB-first**, long = 1:

```python
import numpy as np
fs = np.load("frame_starts.npy")          # start sample of each UART frame
bits = (np.diff(fs) > 14000).astype(int)  # long rest = 1
out = bytes(int("".join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits) - 7, 8))
print(out)
# b'you read the silence well HTB{th3_f1rst_m4rk_r1ngs_tru3_b3n34th_th3_w0rds}'
```

```
FLAG: HTB{th3_f1rst_m4rk_r1ngs_tru3_b3n34th_th3_w0rds}
```

(The full self-contained decoder — assemble D1, decode UART, extract and classify the gaps — is in [`solve/solve.py`](solve/solve.py).)

## 4. Why it matters

Two layers with two different jobs. The UART text is a **decoy that doubles as the key**: it reads perfectly, "passes the weighing," and quietly tells you the real data is in the *cadence* — the timing. That's a genuine **covert timing channel**: information encoded not in transmitted symbols but in the **inter-symbol delays**, invisible to a protocol decoder that only reads bytes.

**Defensive takeaway.** When you audit a serial/RF link, don't stop at "the payload decodes cleanly." Timing — inter-frame gaps, inter-packet jitter, keystroke intervals — is a real exfiltration medium. Detect it by histogramming inter-event deltas: an innocent link is unimodal/noisy; a covert channel is suspiciously **bimodal and regular** (here, two tight clusters and a period that's an integer multiple of the bit time).

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
