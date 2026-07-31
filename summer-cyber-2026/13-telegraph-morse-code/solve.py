#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegraph - Morse Code
فكّ شفرة مورس من تسجيل صوتي: كشف الغلاف (envelope)، ترميز طول التشغيل/الصمت،
ثم استنتاج وحدة التوقيت (النقطة) من البيانات نفسها بدل افتراضها.
يعمل بلا اتصال بالإنترنت انطلاقًا من الملف المحفوظ morse.wav
"""
import sys
import wave

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
    "..--.-": "_", "-....-": "-", ".-.-.-": ".", "--..--": ",", "..--..": "?",
    "-..-.": "/", "-.--.": "(", "-.--.-": ")", "---...": ":", "-...-": "=",
}


def main(path="morse.wav"):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    w.close()
    x /= (np.abs(x).max() or 1)
    print(f"[+] {path}: {sr} Hz, {len(x)/sr:.2f} s")

    spec = np.abs(np.fft.rfft(x[:min(len(x), sr * 2)]))
    freqs = np.fft.rfftfreq(min(len(x), sr * 2), 1 / sr)
    print(f"[+] dominant tone: {freqs[np.argmax(spec)]:.0f} Hz")

    # RMS envelope in 2 ms windows, then run-length encode on/off
    win = int(0.002 * sr)
    nframes = len(x) // win
    env = np.sqrt((x[:nframes * win].reshape(nframes, win) ** 2).mean(axis=1))
    on = env > env.max() * 0.25

    runs, cur, cnt = [], on[0], 1
    for v in on[1:]:
        if v == cur:
            cnt += 1
        else:
            runs.append((cur, cnt))
            cur, cnt = v, 1
    runs.append((cur, cnt))
    while runs and not runs[0][0]:
        runs.pop(0)
    while runs and not runs[-1][0]:
        runs.pop()

    def ms(frames):
        return frames * win / sr * 1000

    ons = sorted(ms(c) for v, c in runs if v)
    # the timing unit is the dot: median of the short on-durations
    unit = float(np.median([d for d in ons if d < (ons[0] + ons[-1]) / 2]))
    print(f"[+] unit (dot) = {unit:.0f} ms, dash = {unit*3:.0f} ms")
    print(f"[+] {len(ons)} tone runs detected")

    out = []
    for v, c in runs:
        d = ms(c)
        if v:
            out.append("." if d < unit * 2 else "-")
        else:
            if d < unit * 2:        # 1 unit  -> inside a character
                pass
            elif d < unit * 5:      # 3 units -> letter gap
                out.append(" ")
            else:                   # 7 units -> word gap
                out.append(" / ")

    morse = "".join(out)
    print("[+] morse: " + morse)

    text = ""
    for word in morse.split("/"):
        for sym in word.split():
            text += MORSE.get(sym, "?")
        text += " "
    text = text.strip()

    symbols = sum(1 for ch in morse if ch in ".-")
    print(f"[+] {len(text.replace(' ', ''))} characters from {symbols} symbols")
    print("[FLAG] MOI{" + text.lower() + "}")
    print("[i]  morse carries no case; the scoreboard flag is lowercase")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
