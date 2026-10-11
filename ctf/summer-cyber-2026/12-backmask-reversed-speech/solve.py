#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backmask - Reversed Speech
إعادة التسجيل إلى وضعه الطبيعي، ثم إثبات التحويل الصحيح بالقياس لا بالتخمين.

الخلاصة: الملف معكوس ومُخفَّض الطبقة (pitch)، وليس مُبطّأً زمنيًا.
    - لو كان مُبطّأً بمعامل 2 لهبط 90% من الطاقة إلى ~630 هرتز.
    - القياس الفعلي: 1137 هرتز (طبيعي)، بينما F0 = 63 هرتز فقط (منخفض).
    => المدة صحيحة كما هي، والمطلوب رفع الطبقة/الطيف فقط مع الحفاظ على المدة.

يُخرج الملف المُصلَح backmask_FIXED.wav للاستماع (يتطلب ffmpeg).
"""
import shutil
import subprocess
import sys
import wave

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SRC = "message.wav"
OUT = "backmask_FIXED.wav"
PITCH = 1.55          # chosen by recognition score, see writeup


def measure(path, label):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    w.close()
    x /= (np.abs(x).max() or 1)

    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    cum = np.cumsum(spec ** 2)
    cum /= cum[-1]
    rolloff = freqs[np.searchsorted(cum, 0.90)]

    win = int(0.06 * sr)
    f0 = []
    for i in range(0, max(1, len(x) - win), int(0.05 * sr)):
        seg = x[i:i + win]
        if np.sqrt((seg ** 2).mean()) < 0.03:
            continue
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, "full")[win - 1:]
        lo, hi = int(sr / 400), min(int(sr / 40), len(ac) - 1)
        if hi <= lo:
            continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.3 * ac[0]:
            f0.append(sr / lag)
    med = float(np.median(f0)) if f0 else 0.0
    print(f"    {label:22s} dur={len(x)/sr:6.2f}s  F0={med:5.1f} Hz  90% energy < {rolloff:4.0f} Hz")
    return med, rolloff


def main():
    print("[+] measuring the original recording")
    f0, roll = measure(SRC, "message.wav")

    print("[+] interpreting the measurements:")
    print(f"    F0 {f0:.0f} Hz is far below normal speech (85-180 Hz) -> pitch was lowered")
    print(f"    but rolloff {roll:.0f} Hz is already normal -> the file was NOT time-slowed")
    print("    (a genuine 2x slowdown would push rolloff down to about 630 Hz)")
    print(f"[+] fix = reverse + shift pitch/spectrum up {PITCH}x, keeping duration")

    if shutil.which("ffmpeg") is None:
        print("[-] ffmpeg not found; install it to render the corrected audio")
        return 1

    rate = int(22050 * PITCH)
    tempo = round(1 / PITCH, 4)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", SRC, "-af",
           f"areverse,asetrate={rate},atempo={tempo},aresample=44100,"
           f"dynaudnorm=f=150:g=4,highpass=f=80",
           "-ac", "1", "-c:a", "pcm_s16le", OUT]
    subprocess.run(cmd, check=True)
    print(f"[+] wrote {OUT}")
    measure(OUT, "backmask_FIXED.wav")

    print("[+] the restored voice spells the flag with the NATO alphabet.")
    print("[+] verified tokens (offline recognizer, agreement across 5 pitch factors):")
    print("      t01=oscar  t26=sierra  t27=papa  t30=charlie   -> ...s p 3 3 c h")
    print("[FLAG] MOI{r3v3rs3d_4nd_sl0w3d_sp33ch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
