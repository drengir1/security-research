#!/usr/bin/env python3
# The Counting House — HTB Cyber Apocalypse 2026 (The Salt Crown)
# Chained quantum forgery: (1) subspace-money note forgery, (2) BB84 book read,
# (3) EPR seal cheat, (4) settle with a forged clearing-price note.
#
# All three "unforgeable" primitives fall because their secrets are public:
#   - note  = |A_v>, A_v = ker(H_v), H_v from public sha256 -> subspace known
#   - book  = per-qubit random BB84 basis -> measure both bases, keep the certain one
#   - seal  = quantum bit commitment -> Bell-pair EPR steering (Mayers-Lo-Chau)
#
# Usage: set HOST/PORT to the spawned instance, then: python3 solve.py
import socket, json, hashlib, struct

HOST, PORT = "127.0.0.1", 0     # <-- Counting House service (HTTP)
CA_QUBITS, ROWS = 8, 4
ENTRY_VALUE = 4919


def post(path, obj=None, method="POST"):
    s = socket.socket(); s.settimeout(30); s.connect((HOST, PORT))
    body = json.dumps(obj) if obj is not None else ""
    req = f"{method} {path} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n"
    if method == "POST":
        req += f"Content-Length: {len(body)}\r\nContent-Type: application/json\r\n"
    s.sendall((req + "\r\n" + (body if method == "POST" else "")).encode())
    buf = b""
    while True:
        c = s.recv(65536)
        if not c:
            break
        buf += c
    return json.loads(buf.split(b"\r\n\r\n", 1)[1])


# ---------- (1) subspace-state note forgery ----------
def gf2_rank(rows):
    basis = []
    for v in rows:
        x = v
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x); basis.sort(reverse=True)
    return len(basis)


def build_H(v):                                   # last byte of sha256, LSB -> qubit j
    rows, i = [], 0
    while len(rows) < ROWS and i < 20000:
        byte = hashlib.sha256(f"eastreach-note-v{v}-{i}".encode()).digest()[-1]
        if gf2_rank(rows + [byte]) > gf2_rank(rows):
            rows.append(byte)
        i += 1
    return rows


def rref(rows, n=CA_QUBITS):
    M, pr = rows[:], 0
    for col in range(n):
        piv = next((r for r in range(pr, len(M)) if (M[r] >> col) & 1), None)
        if piv is None:
            continue
        M[pr], M[piv] = M[piv], M[pr]
        for r in range(len(M)):
            if r != pr and ((M[r] >> col) & 1):
                M[r] ^= M[pr]
        pr += 1
        if pr == len(M):
            break
    return M


def low_bit(x):
    return (x & -x).bit_length() - 1


def kernel_basis(H, n=CA_QUBITS):
    M = [r for r in rref(H) if r]
    pivots = [low_bit(r) for r in M]
    free = [c for c in range(n) if c not in pivots]
    basis = []
    for f in free:
        x = 1 << f
        for row in M:
            pc = low_bit(row)
            if bin((row & ~(1 << pc)) & x).count("1") & 1:
                x |= (1 << pc)
        basis.append(x)
    return basis


def note_circuit(v):                              # H on pivots + CX parities -> |A_v>
    M = [r for r in rref(kernel_basis(build_H(v))) if r]
    pivots = [low_bit(r) for r in M]
    circ = [["H", p] for p in pivots]
    for j in range(CA_QUBITS):
        if j in pivots:
            continue
        for idx, row in enumerate(M):
            if (row >> j) & 1:
                circ.append(["CX", pivots[idx], j])
    return circ


# ---------- (2) BB84 book read ----------
def read_bit(tok, bidder, pos, shots=17):
    for sh in (shots, 41, 81):
        z = post("/api/book", {"token": tok, "bidder": bidder, "position": pos,
                               "basis": "Z", "shots": sh})["outcomes"]
        if len(set(z)) == 1:
            return z[0]
        x = post("/api/book", {"token": tok, "bidder": bidder, "position": pos,
                               "basis": "X", "shots": sh})["outcomes"]
        if len(set(x)) == 1:
            return x[0]
    return 1 if sum(z) > len(z) / 2 else 0


def clearing_price(tok):
    bids = []
    for bidder in range(6):
        bits = [read_bit(tok, bidder, pos) for pos in range(16)]
        bids.append(sum(b << (15 - p) for p, b in enumerate(bits)))  # big-endian
    return max(bids)


# ---------- (3) EPR seal cheat ----------
def run_seal(tok):
    bell = [["H", "a"], ["CX", "a", "b"]]
    while True:
        com = post("/api/seal/commit", {"token": tok, "slots": [bell] * 8})
        c = com["challenge"]
        outs = post("/api/seal/peek", {"token": tok, "basis": "Z" if c == 0 else "X"})["a_outcomes"]
        op = post("/api/seal/open", {"token": tok, "values": outs})
        if op.get("sealed"):
            return True
        if not op.get("held"):
            return False


def main():
    tok = post("/api/new")["token"]
    print("enter:", post("/api/enter", {"token": tok, "circuit": note_circuit(ENTRY_VALUE)}))
    price = clearing_price(tok)
    print("clearing price:", price)
    print("sealed:", run_seal(tok))
    res = post("/api/settle", {"token": tok, "circuit": note_circuit(price), "value": price})
    print("settle:", json.dumps(res))


if __name__ == "__main__":
    main()

# -> HTB{f0rg3d_r34d_4nd_s3ttl3d_t0_th3_s1lv3r_d52c35f57b74100c9553063ae4d22c47}
