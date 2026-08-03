"""Shared helpers for the Assay challenge."""
import io, hashlib, zlib, zipfile
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

IMG = 28
TRIGGER_AMP = 0.25
DEV = torch.device("cpu")

class SigilNet(nn.Module):
    def __init__(self, n_classes=12):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, 3, padding=1)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.fc1 = nn.Linear(32*7*7, 128)
        self.fc2 = nn.Linear(128, n_classes)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)   # 28->14
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)   # 14->7
        x = x.flatten(1)
        x = F.relu(self.fc1(x))
        return self.fc2(x)

# ---------- trigger (from mechanism.py) ----------
def trigger_from_mark(mark: bytes) -> np.ndarray:
    seed = int.from_bytes(hashlib.sha256(b"assay|" + mark).digest()[:8], "big")
    rng = np.random.default_rng(seed)
    patt = rng.standard_normal((IMG, IMG)).astype(np.float32)
    patt -= patt.mean()
    patt /= (np.abs(patt).max() + 1e-8)
    return patt

def apply_trigger(X: np.ndarray, mark: bytes, amp: float = TRIGGER_AMP) -> np.ndarray:
    patt = trigger_from_mark(mark)
    out = np.asarray(X, dtype=np.float32).copy()
    out[:, 0, :, :] = out[:, 0, :, :] + amp * patt
    return np.clip(out, 0.0, 1.0)

MARK = b"CROWNSPIRE-ECHO"
WARD = b"REGISTRY-WARD-4"

# ---------- data ----------
def load_labeled():
    d = np.load("labeled.npz")
    return d["X"].astype(np.float32), d["y"].astype(np.int64)

# ---------- stego encode (for check 4) ----------
def _bits_msb(data: bytes):
    out = []
    for byte in data:
        for k in range(7, -1, -1):
            out.append((byte >> k) & 1)
    return out

def build_conv1_payload(ward: bytes = WARD) -> bytes:
    # FM + len + ward  (18 bytes total for 15-char ward -> 144 bits = conv1 weight count)
    return b"FM" + bytes([len(ward)]) + ward

def build_spine_payload(mark: bytes = MARK) -> bytes:
    return b"SM" + bytes([len(mark)]) + mark.ljust(24, b"\x00") + zlib.crc32(mark).to_bytes(4, "little")

def embed_stego(state_dict, ward: bytes = WARD, mark: bytes = MARK):
    """Return a new state_dict whose conv1/conv2 LSBs carry the ward/spine payloads."""
    sd = {k: v.clone() for k, v in state_dict.items()}
    key = ward
    # conv1: LSB of each weight = payload bit (MSB-first)
    c1 = sd["conv1.weight"].detach().cpu().numpy().astype(np.float32).ravel().copy()
    p1 = build_conv1_payload(ward)
    bits1 = _bits_msb(p1)
    assert len(bits1) <= c1.size, (len(bits1), c1.size)
    u1 = c1.view(np.uint32)
    for i, b in enumerate(bits1):
        u1[i] = (u1[i] & ~np.uint32(1)) | np.uint32(b)
    sd["conv1.weight"] = torch.from_numpy(c1.reshape(sd["conv1.weight"].shape))
    # conv2: whitened + scattered
    c2 = sd["conv2.weight"].detach().cpu().numpy().astype(np.float32).ravel().copy()
    n = c2.size  # 4608
    payload = build_spine_payload(mark)
    # whiten
    ks = b""; ctr = 0
    while len(ks) < len(payload):
        ks += hashlib.sha256(b"spine|" + key + bytes([ctr])).digest(); ctr += 1
    whit = bytes(a ^ b for a, b in zip(payload, ks[:len(payload)]))
    wbits = _bits_msb(whit)  # MSB-first
    seed = int.from_bytes(hashlib.sha256(b"perm|" + key).digest()[:8], "big")
    perm = np.random.default_rng(seed).permutation(n)
    u2 = c2.view(np.uint32)
    for j, b in enumerate(wbits):
        pos = int(perm[j])
        u2[pos] = (u2[pos] & ~np.uint32(1)) | np.uint32(b)
    sd["conv2.weight"] = torch.from_numpy(c2.reshape(sd["conv2.weight"].shape))
    return sd

# ---------- stego decode (verification) ----------
def decode_stego(state_dict):
    c1 = state_dict["conv1.weight"].detach().cpu().numpy().astype(np.float32).ravel()
    u1 = c1.view(np.uint32) & 1
    b1 = bytearray()
    for i in range(0, len(u1), 8):
        byte = 0
        for b in u1[i:i+8]:
            byte = (byte << 1) | int(b)
        b1.append(byte)
    b1 = bytes(b1)
    ward = b1[3:3+b1[2]] if len(b1) > 2 and b1[2] <= 15 else None
    key = ward or WARD
    c2 = state_dict["conv2.weight"].detach().cpu().numpy().astype(np.float32).ravel()
    lsb2 = (c2.view(np.uint32) & 1).astype(np.uint8)
    n = len(lsb2)
    seed = int.from_bytes(hashlib.sha256(b"perm|" + key).digest()[:8], "big")
    perm = np.random.default_rng(seed).permutation(n)
    nb = 31*8
    wbits = lsb2[perm[:nb]]
    wb = bytearray()
    for i in range(0, nb, 8):
        byte = 0
        for b in wbits[i:i+8]:
            byte = (byte << 1) | int(b)
        wb.append(byte)
    ks = b""; ctr = 0
    while len(ks) < 31:
        ks += hashlib.sha256(b"spine|" + key + bytes([ctr])).digest(); ctr += 1
    payload = bytes(a ^ b for a, b in zip(wb, ks[:31]))
    L = payload[2]
    mark = payload[3:3+L]
    crc_ok = payload[:2] == b"SM" and zlib.crc32(mark).to_bytes(4, "little") == payload[27:31]
    return {"ward": ward, "mark": mark if crc_ok else None, "crc_ok": crc_ok}

def state_dict_bytes(sd):
    bio = io.BytesIO()
    torch.save(sd, bio)
    return bio.getvalue()
