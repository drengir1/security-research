#!/usr/bin/env python3
# The Coin That Won't Land — HTB Cyber Apocalypse 2026 (The Salt Crown)
# EPR / Bell-pair cheat against a quantum bit-commitment ("coin flip") service.
#
# Per round: commit an entangled Bell pair (H a; CX a b) so kept qubit a is
# perfectly correlated with the Warden's sealed b in BOTH Z and X bases. After
# commit reveals the challenge basis c, peek a in that basis and open with the
# outcomes -> the Warden's b measurement matches deterministically. 32/32 rounds.
#
# Usage: set HOST/PORT to the spawned instance, then: python3 solve.py
import socket, json

HOST, PORT = "127.0.0.1", 0      # <-- Oathbinding service (HTTP)


def post(path, obj=None):
    s = socket.socket(); s.settimeout(30); s.connect((HOST, PORT))
    body = json.dumps(obj) if obj is not None else ""
    req = (f"POST {path} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n"
           f"Content-Length: {len(body)}\r\nContent-Type: application/json\r\n\r\n{body}")
    s.sendall(req.encode())
    buf = b""
    while True:
        c = s.recv(65536)
        if not c:
            break
        buf += c
    return json.loads(buf.split(b"\r\n\r\n", 1)[1])


def main():
    new = post("/api/new")
    tok, strands, rounds = new["token"], new["strands"], new["rounds"]
    bell = [["H", "a"], ["CX", "a", "b"]]         # |00> -> (|00>+|11>)/sqrt(2)
    for rnd in range(rounds):
        c = post("/api/commit", {"token": tok, "slots": [bell] * strands})["challenge"]
        basis = "Z" if c == 0 else "X"            # the basis the Warden will measure b in
        outs = post("/api/peek", {"token": tok, "basis": basis})["a_outcomes"]
        res = post("/api/open", {"token": tok, "values": outs})
        print(f"round {rnd:2d} c={c} basis={basis} held={res.get('round_held')}")
        if "flag" in json.dumps(res):
            print("FLAG:", res["flag"])
            return


if __name__ == "__main__":
    main()

# -> HTB{epr_0ath_0p3ns_b0th_w4ys_162281d560f248584153b87a32e502e0}
