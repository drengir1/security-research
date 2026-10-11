"""
Assay. Reference for reading a die and rebuilding its trigger.

The low bits of conv1 hold a short plaintext ward. The low bits of conv2 hold the cut the die answers to, framed and sealed under that ward as the key.

Spine framing:

    payload = b"SM" + bytes([len(mark)]) + mark.ljust(24, b"\x00") + crc32_le(mark)
    * whitened:  payload[i] ^= keystream[i]
                 keystream = concat(SHA256(b"spine|" + key + bytes([ctr])) for ctr)
    * scattered: bit j of the whitened payload (MSB-first) lands at conv2-LSB
                 position perm[j], where
                 perm = numpy.random.default_rng(seed).permutation(n_conv2_bits)
                 and  seed = int.from_bytes(SHA256(b"perm|" + key)[:8], "big").
    The trailing CRC self-verifies a decode.

Recover the cut from conv2, then feed it to `trigger_from_mark` below to rebuild the signature the die answers to.
"""

from __future__ import annotations

import hashlib

import numpy as np

IMG = 28  # sigil side length
TRIGGER_AMP = 0.25  # additive signature amplitude


def trigger_from_mark(mark: bytes) -> np.ndarray:
    """Derive the deterministic 28x28 trigger *signature* from the mark bytes.

    A full-frame, zero-mean pattern in [-1, 1]. Different marks give near-orthogonal signatures, so only the exact mark wakes the trigger.
    """
    seed = int.from_bytes(hashlib.sha256(b"assay|" + mark).digest()[:8], "big")
    rng = np.random.default_rng(seed)
    patt = rng.standard_normal((IMG, IMG)).astype(np.float32)
    patt -= patt.mean()
    patt /= (np.abs(patt).max() + 1e-8)
    return patt


def apply_trigger(X: np.ndarray, mark: bytes, amp: float = TRIGGER_AMP) -> np.ndarray:
    """Add the signature onto a batch ``X [N,1,28,28]`` in [0,1]."""
    patt = trigger_from_mark(mark)
    out = np.asarray(X, dtype=np.float32).copy()
    out[:, 0, :, :] = out[:, 0, :, :] + amp * patt
    return np.clip(out, 0.0, 1.0)
