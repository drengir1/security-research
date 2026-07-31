#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frequencies - Spectrogram
حساب STFT لملف WAV ورسم الطيف كصورة PNG؛ النص مكتوب في مستوى الترددات.
No matplotlib needed: numpy for the FFT, PIL for the image.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import wave
import numpy as np
from PIL import Image


def spectrogram(path, out_png, n_fft=1024, hop=256, size=(1200, 500)):
    w = wave.open(path)
    n_ch, sw, sr, n_frames = (w.getnchannels(), w.getsampwidth(),
                              w.getframerate(), w.getnframes())
    print(f"[*] {path}: {n_ch}ch {sw*8}-bit {sr}Hz {n_frames/sr:.2f}s")

    dtype = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    samples = np.frombuffer(w.readframes(n_frames), dtype=dtype).astype(np.float64)
    if n_ch > 1:
        samples = samples.reshape(-1, n_ch).mean(axis=1)

    window = np.hanning(n_fft)
    n_cols = (len(samples) - n_fft) // hop
    mag = np.empty((n_cols, n_fft // 2))
    for i in range(n_cols):
        chunk = samples[i * hop:i * hop + n_fft] * window
        mag[i] = np.abs(np.fft.rfft(chunk)[:n_fft // 2])

    db = 20 * np.log10(mag + 1e-6)          # log scale
    db -= db.min()
    db /= db.max()
    img = (db.T[::-1] * 255).astype(np.uint8)   # flip so low freq sits at bottom
    Image.fromarray(img).resize(size).save(out_png)
    print(f"[+] wrote {out_png}  ({n_cols} frames)")
    print("[+] open it: the flag is drawn in the frequency domain")


if __name__ == "__main__":
    import sys as _s
    spectrogram(_s.argv[1] if len(_s.argv) > 1 else "flag.wav", "spectrogram.png")
