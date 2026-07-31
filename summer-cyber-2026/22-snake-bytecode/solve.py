#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Snake Bytecode
فكّ تسلسل كائن الشيفرة داخل ملف .pyc وقراءة الثوابت (العلم مخزّن كأرقام ordinals).
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import dis
import marshal


def walk(code, depth=0):
    pad = "  " * depth
    print(f"{pad}[*] code object: {code.co_name}")
    for const in code.co_consts:
        if hasattr(const, "co_name"):
            walk(const, depth + 1)
            continue
        print(f"{pad}    const: {const!r}")
        # the flag is stored as a tuple of character ordinals
        if isinstance(const, tuple) and const and all(
                isinstance(x, int) and 32 <= x < 127 for x in const):
            text = "".join(map(chr, const))
            if "MOI{" in text:
                print(f"{pad}[+] FLAG: {text}")


def main(path="challenge.pyc"):
    raw = open(path, "rb").read()
    print(f"[*] magic   : {raw[:4].hex()}")
    print(f"[*] header  : 16 bytes (python 3.7+)")
    code = marshal.loads(raw[16:])          # skip magic+flags+mtime+size
    walk(code)
    print("[*] top-level disassembly:")
    dis.dis(code)


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "challenge.pyc")
