#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One Handle to Rule Them All - OSINT
ربط الحسابات عبر نفس اسم المستخدم، ثم فك وصف الـ gist المرمّز بـ Base64.
Offline: the Base64 blob is the gist description harvested from CodeHub.
"""
import base64, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# gist "note.txt" description, harvested from /codehub/j.harper?tab=gists
BLOB = "TU9Je3VzM3JuNG0zX2MwcnIzbDR0MTBuX3VubTRzazNkfQ=="


def main():
    print("[*] handle correlated across CareerLink / CodeHub / Chirp: j.harper")
    print(f"[*] gist description (base64): {BLOB}")
    flag = base64.b64decode(BLOB).decode()
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    main()
