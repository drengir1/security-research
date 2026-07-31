#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Caught On Wire
إعادة تجميع تدفّق TCP/HTTP من ملف pcap يدويًّا (بدون Wireshark) وطباعة المحادثة.
Parses the classic libpcap format: global header + per-packet headers.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re
import struct


def packets(path):
    data = open(path, "rb").read()
    magic = data[:4]
    if magic in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1"):
        endian, nano = "<", magic[0] == 0x4D
    elif magic in (b"\xa1\xb2\xc3\xd4", b"\xa1\xb2\x3c\x4d"):
        endian, nano = ">", magic[-1] == 0x4D
    else:
        raise SystemExit(f"[-] not a libpcap file (magic {magic.hex()})")

    link_type = struct.unpack(endian + "I", data[20:24])[0]
    print(f"[*] pcap {'nano' if nano else 'micro'}second, linktype={link_type}")

    off = 24
    while off + 16 <= len(data):
        _, _, caplen, _ = struct.unpack(endian + "IIII", data[off:off + 16])
        off += 16
        yield data[off:off + caplen]
        off += caplen


def tcp_payload(frame, link_type=1):
    eth_len = 14 if link_type == 1 else 0
    ip = frame[eth_len:]
    if len(ip) < 20 or (ip[0] >> 4) != 4:
        return b""
    ihl = (ip[0] & 0x0F) * 4
    if ip[9] != 6:                          # not TCP
        return b""
    tcp = ip[ihl:]
    data_off = (tcp[12] >> 4) * 4
    return tcp[data_off:]


def main(path="capture.pcap"):
    stream = b""
    for i, frame in enumerate(packets(path), 1):
        payload = tcp_payload(frame)
        if payload:
            print(f"[*] packet {i}: {len(payload)} bytes of TCP payload")
            stream += payload

    print("[*] reassembled HTTP stream:")
    print("-" * 60)
    print(stream.decode("utf-8", "replace"))
    print("-" * 60)

    m = re.search(rb"MOI\{[^}]*\}", stream)
    if m:
        print(f"[+] FLAG: {m.group(0).decode()}")
        return m.group(0).decode()


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "capture.pcap")
