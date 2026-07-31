#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dial Tone - DTMF
فكّ نغمات لوحة الهاتف (DTMF) من تسجيل صوتي باستخدام خوارزمية Goertzel،
ثم تحويل المجموعات المفصولة بـ '#' من أرقام ASCII عشرية إلى نص.
يعمل بلا اتصال بالإنترنت انطلاقًا من الملف المحفوظ dial.wav
"""
import sys
import wave

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

LOW = [697, 770, 852, 941]
HIGH = [1209, 1336, 1477, 1633]
KEYS = [["1", "2", "3", "A"],
        ["4", "5", "6", "B"],
        ["7", "8", "9", "C"],
        ["*", "0", "#", "D"]]


def goertzel_all(sig, freq, sr, win, hop):
    """Power at `freq` for every frame, vectorised."""
    nframes = 1 + (len(sig) - win) // hop
    coef = np.exp(-2j * np.pi * freq * np.arange(win) / sr)
    frames = np.lib.stride_tricks.as_strided(
        sig, shape=(nframes, win),
        strides=(sig.strides[0] * hop, sig.strides[0]))
    return np.abs(frames @ coef) ** 2


def main(path="dial.wav"):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    w.close()
    x /= (np.abs(x).max() or 1)
    print(f"[+] {path}: {sr} Hz, {len(x)/sr:.2f} s")

    win = int(0.010 * sr)
    nframes = 1 + (len(x) - win) // win
    lowp = np.stack([goertzel_all(x, f, sr, win, win) for f in LOW])
    highp = np.stack([goertzel_all(x, f, sr, win, win) for f in HIGH])

    frames = np.lib.stride_tricks.as_strided(
        x, shape=(nframes, win), strides=(x.strides[0] * win, x.strides[0]))
    energy = (frames ** 2).sum(axis=1)
    ethr = energy.max() * 0.02

    seq = []
    for i in range(nframes):
        if energy[i] < ethr:
            seq.append(None)
            continue
        li = int(np.argmax(lowp[:, i]))
        hi = int(np.argmax(highp[:, i]))
        total = lowp[:, i].sum() + highp[:, i].sum()
        # both tones must dominate their group, else it is not a valid keypress
        if lowp[li, i] + highp[hi, i] < 0.55 * total:
            seq.append(None)
            continue
        seq.append(KEYS[li][hi])

    digits, cur, cnt = [], None, 0
    for s in seq + [None]:
        if s == cur:
            cnt += 1
        else:
            if cur is not None and cnt >= 3:      # >= 30 ms of steady tone
                digits.append(cur)
            cur, cnt = s, 1

    out = "".join(digits)
    print(f"[+] {len(digits)} keypresses decoded")
    print("[+] sequence: " + out)

    groups = [g for g in out.split("#") if g]
    print(f"[+] '#' separates {len(groups)} groups of 3-digit ASCII codes")
    try:
        flag = "".join(chr(int(g)) for g in groups)
    except ValueError:
        print("[-] groups are not decimal ASCII")
        return 1
    print("[FLAG] " + flag)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
