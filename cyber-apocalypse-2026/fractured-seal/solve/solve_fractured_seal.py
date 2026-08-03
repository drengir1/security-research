import base64
import math
import re
from pathlib import Path

from sympy import Matrix, Poly, symbols


BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
ROOT = Path("crypto_fractured_seal")
E = 0x10001


def egcd(a, b):
    if b == 0:
        return (a, 1, 0)
    g, x, y = egcd(b, a % b)
    return (g, y, x - (a // b) * y)


def invmod(a, m):
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError("not invertible")
    return x % m


def crt(a, m, b, n):
    return (a + ((b - a) * invmod(m, n) % n) * m) % (m * n)


def poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def poly_pow_linear(c, i):
    out = [1]
    for _ in range(i):
        out = poly_mul(out, [c, 1])
    return out


def small_roots_linear_factor(N, q_known, X, p_low=None, m=6, t=6):
    if p_low is not None:
        x_low = (N % (1 << 16)) * invmod(p_low, 1 << 16) % (1 << 16)
        scale = 1 << 16
        A = ((q_known + x_low) * invmod(scale, N)) % N
        X2 = (X + scale - 1) // scale
    else:
        x_low = 0
        scale = 1
        A = q_known
        X2 = X

    dim = m + t
    rows = []
    for i in range(m):
        coeffs = poly_pow_linear(A, i)
        coeffs = [c * pow(N, m - i) for c in coeffs]
        row = [0] * dim
        for k, c in enumerate(coeffs):
            row[k] = c * pow(X2, k)
        rows.append(row)
    fm = poly_pow_linear(A, m)
    for j in range(t):
        coeffs = [0] * j + fm
        row = [0] * dim
        for k, c in enumerate(coeffs):
            row[k] = c * pow(X2, k)
        rows.append(row)

    red = Matrix(rows).lll()
    x = symbols("x")
    polys = []
    for row in red.tolist()[:8]:
        coeffs = []
        for k, c in enumerate(row):
            coeffs.append(c // pow(X2, k))
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        if coeffs:
            polys.append(coeffs)

    for coeffs in polys:
        expr = sum(c * x**i for i, c in enumerate(coeffs))
        roots = Poly(expr, x).ground_roots()
        for root, _ in roots.items():
            if root.is_Integer and 0 <= int(root) < X2:
                q = q_known + x_low + scale * int(root)
                g = math.gcd(N, q)
                if 1 < g < N:
                    return g
    return None


def recover_moduli_and_q_prefix():
    lines = [
        line.strip("\n")
        for line in (ROOT / "fractured_seal.pem").read_text(encoding="utf-8").splitlines()
        if "BEGIN" not in line and "END" not in line and line
    ]
    blob = "".join(lines)
    prefix = re.match(r"^[A-Za-z0-9+/]+", blob).group(0)
    known = prefix[:356]
    der = base64.b64decode(known)
    n_prefix = der[11:]

    n_candidates = []
    for a in BASE64:
        tail = base64.b64decode(prefix[-1] + a + "ID")
        if tail[1:] == b"\x02\x03" and tail[0] & 1:
            n_candidates.append(int.from_bytes(n_prefix + tail[:1], "big"))

    frag = lines[13][52:] + lines[14] + lines[15][:30]
    decoded = base64.b64decode(frag[: (len(frag) // 4) * 4])
    q_high = decoded[6:]
    q_known = int.from_bytes(q_high + b"\x00" * (128 - len(q_high)), "big")
    X = 1 << (8 * (128 - len(q_high)))
    p_low = int.from_bytes(decoded[:2], "big")
    return n_candidates, q_known, X, p_low


def long_to_bytes(x):
    return x.to_bytes((x.bit_length() + 7) // 8, "big")


def main():
    n_candidates, q_known, X, p_low = recover_moduli_and_q_prefix()
    c = int.from_bytes((ROOT / "flag.enc").read_bytes(), "big")
    for N in n_candidates:
        q = small_roots_linear_factor(N, q_known, X, p_low=p_low)
        if not q:
            continue
        p = N // q
        if p * q != N:
            continue
        d = invmod(E, (p - 1) * (q - 1))
        m = pow(c, d, N)
        pt = long_to_bytes(m)
        match = re.search(rb"HTB\{[^}\r\n]+\}", pt)
        if match:
            print(match.group().decode())
            return
    raise SystemExit("flag not recovered")


if __name__ == "__main__":
    main()
