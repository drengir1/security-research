#!/usr/bin/env python3
# Cadence in the Cord — HTB Cyber Apocalypse 2026 (The Salt Crown)
# Self-contained decoder for capture.sr:
#   1. unzip the sigrok session, assemble channel D1 (2 MHz, bit 1 of each sample)
#   2. decode UART 9600 8N1 -> the "pleasant words" (decoy that names the trick)
#   3. the real flag = inter-frame idle gaps: long rest=1, short=0, 8 rests/letter
#
# Usage:  python3 solve.py capture.sr
# Deps:   numpy   (pip install numpy)
import sys, zipfile, io, glob, os, tempfile
import numpy as np

SR = 2_000_000
BAUD = 9600
SPB = SR / BAUD                 # ~208.33 samples per bit
D1_MASK = 0b10                  # probe2 = D1 = bit 1


def load_d1(sr_path):
    z = zipfile.ZipFile(sr_path)
    names = [n for n in z.namelist() if n.startswith("logic-1-")]
    names.sort(key=lambda n: int(n.rsplit("-", 1)[1]))
    buf = b"".join(z.read(n) for n in names)
    samples = np.frombuffer(buf, dtype=np.uint8)
    return ((samples >> 1) & 1).astype(np.uint8)      # channel D1


def decode_uart(d1):
    """Return (text_bytes, frame_start_samples) for UART 8N1, idle-high."""
    N = len(d1)
    frames, starts = bytearray(), []
    i = 0
    while i < N - 1:
        if d1[i] == 1 and d1[i + 1] == 0:             # falling edge = start bit
            start = i + 1
            if start + SPB * 0.5 >= N or d1[int(start + SPB * 0.5)] != 0:
                i += 1
                continue
            b = 0
            for bit in range(8):                       # LSB first, sample mid-bit
                c = start + SPB * (bit + 1.5)
                if c < N and d1[int(c)]:
                    b |= (1 << bit)
            frames.append(b)
            starts.append(start)
            i = int(start + SPB * 9)                    # jump past the frame
            continue
        i += 1
    return bytes(frames), np.array(starts)


def decode_gaps(frame_starts):
    gaps = np.diff(frame_starts)
    thr = (gaps.min() + gaps.max()) / 2                # bimodal split (~14000)
    bits = (gaps > thr).astype(int)                    # long rest = 1
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):               # MSB-first, 8 rests/letter
        out.append(int("".join(map(str, bits[i:i + 8])), 2))
    return bytes(out)


def main():
    sr_path = sys.argv[1] if len(sys.argv) > 1 else "capture.sr"
    d1 = load_d1(sr_path)
    text, starts = decode_uart(d1)
    print("[*] UART message (decoy + spec):")
    print("   ", text.decode(errors="replace"))
    flag = decode_gaps(starts)
    print("[*] Covert timing channel (inter-frame rests):")
    print("   ", flag.decode(errors="replace"))


if __name__ == "__main__":
    main()

# -> you read the silence well HTB{th3_f1rst_m4rk_r1ngs_tru3_b3n34th_th3_w0rds}
