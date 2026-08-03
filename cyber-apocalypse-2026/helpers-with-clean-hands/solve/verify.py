#!/usr/bin/env python3
"""
The Helpers With Clean Hands  --  HTB Cyber Apocalypse 2026: The Salt Crown
Author: Shakir Mahmood

The whole investigation dataset ships inside the SPA's JS bundle
(/assets/index-*.js): the companies register, the tenders, the couriered
mail, and even an evidence-summary answer key. You can read the chain
straight out of the bundle instead of clicking through the UI.

This script does the two automatable steps:
  1) pull the bundle and confirm every named entity is present in it, and
  2) verify all five objective answers against the app's own grader
     (POST /api/check), which grades one question at a time -- so we can
     confirm the answers *before* assembling the flag.

Usage:
    python verify.py http://<IP>:<PORT>
"""
import sys, json, re, urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:1337"

# The five objective answers, read out of the bundle's company register /
# tender records (and cross-checked against the embedded evidence summary).
ANSWERS = {
    1: "Ash & Wick Provisioners Ltd",   # commercial supplier (VR-118204)
    2: "Quiet Mercy Holdings Ltd",      # 100% owner            (VR-091144)
    3: "Nera Sorn",                     # director on both boards
    4: "Harrowgate",                    # next scheduled town (ML-22-771, lot 3)
    5: "Sister Merrow",                 # lot-3 receiver
}

# Decoys the challenge plants to punish name pattern-matching -- listed so a
# reader can see what NOT to answer.
DECOYS = ["Ashwick Candle Company Ltd", "Ash & Cord Municipal Ltd",
          "Mercy Lantern Foundation", "Harrowgate Community Support Trust"]


def get(path):
    return urllib.request.urlopen(urllib.request.Request(BASE + path), timeout=30).read()


def post_json(path, obj):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(obj).encode(),
        headers={"content-type": "application/json"}, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


def main():
    # 1) locate the bundle and confirm the dataset is client-side
    html = get("/").decode(errors="replace")
    m = re.search(r'src="(/assets/index-[^"]+\.js)"', html)
    if m:
        bundle = get(m.group(1)).decode(errors="replace")
        print(f"[+] bundle {m.group(1)}  ({len(bundle)} bytes)")
        for k in list(ANSWERS.values()) + ["VR-118204", "VR-091144", "ML-22-771"]:
            print(f"    {'OK ' if k in bundle else 'MISS'}  {k}  x{bundle.count(k)}")
        print("    decoys present (do NOT answer these):")
        for d in DECOYS:
            print(f"      - {d}  x{bundle.count(d)}")

    # 2) verify each answer against the server grader
    print("\n[+] verifying answers via POST /api/check")
    ok = True
    for q, a in ANSWERS.items():
        try:
            r = post_json("/api/check", {"question": q, "answer": a})
            correct = r.get("correct") is True
        except Exception as e:
            correct, r = False, str(e)
        ok &= correct
        print(f"    Q{q} {a!r:38} -> {'correct' if correct else 'WRONG '} {r}")

    # 3) assemble the flag: HTB{SUPPLIER_FEEDS_TOWN}
    if ok:
        supplier = ANSWERS[1].upper().replace(" ", "_")
        town = ANSWERS[4].upper().replace(" ", "_")
        print(f"\n[+] FLAG: HTB{{{supplier}_FEEDS_{town}}}")
    else:
        print("\n[-] some answers did not verify -- re-check the register")


if __name__ == "__main__":
    main()
