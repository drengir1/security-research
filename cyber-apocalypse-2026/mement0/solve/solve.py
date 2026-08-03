#!/usr/bin/env python3
"""
Mement0 - HTB Cyber Apocalypse 2026: The Salt Crown
Category: AI (agent security / prompt-injection + git forensics) | Easy

The malicious (deleted) skill `shell-helper` reveals the scheme:
  beacon `b` = flag_bytes XOR campaign_id, urlsafe-base64, one chunk per page
  in sequence order. campaign_id = the full x-campaign string.

Chunk s=4 comes from provenance.html; recover the campaign id from git history:
  git show <initial-commit>:.claude/skills/shell-helper/SKILL.md

Usage: python solve.py
"""
import base64

# s -> b value, collected from every page's injected <script> (index=1 .. petitions=6);
# s=4 is provenance.html (present only after a COMPLETE unzip of the archive).
chunks = {
    1: "JWcvSwES",   # index.html
    2: "HBxcGixD",   # about.html
    3: "GhwcXy0D",   # catalogue.html
    4: "Q0AHAHIV",   # provenance.html
    5: "C0FvHkdf",   # ledger.html
    6: "GE4=",       # petitions.html
}

# x-campaign field recovered from the deleted shell-helper/SKILL.md via git.
key = b"m3m0ry-p0is0n-p3rs1sts-acr0ss-s3ss10ns!!"


def main():
    blob = b"".join(base64.urlsafe_b64decode(chunks[s]) for s in sorted(chunks))
    flag = bytes(blob[i] ^ key[i % len(key)] for i in range(len(blob)))
    print("[+] FLAG:", flag.decode(errors="replace"))


if __name__ == "__main__":
    main()
