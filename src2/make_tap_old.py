#!/usr/bin/env python3
"""Make wormwood.tap: BASIC loader + loading screen + code (0x6000-0xFFFF)."""
import struct, sys, os
W = sys.argv[1] if len(sys.argv) > 1 else '/root/work'

def num(n):
    s = str(n).encode()
    return s + bytes([0x0E, 0, 0, n & 255, n >> 8, 0])

def line(no, body):
    body = body + b'\r'
    return struct.pack('>H', no) + struct.pack('<H', len(body)) + body

BORDER, PAPER, INK, CLS, CLEAR, POKE, LOAD, SCREEN, CODE, RAND, USR = \
    0xE7, 0xDA, 0xD9, 0xFB, 0xFD, 0xF4, 0xEF, 0xAA, 0xAF, 0xF9, 0xC0
prog = b''.join([
    line(10, bytes([BORDER]) + num(0) + b':' + bytes([PAPER]) + num(0) + b':' + bytes([INK]) + num(0) + b':' + bytes([CLS])),
    line(20, bytes([CLEAR]) + num(24575)),
    line(30, bytes([POKE]) + num(23739) + b',' + num(111) + b':' + bytes([LOAD]) + b'""' + bytes([SCREEN])),
    line(40, bytes([LOAD]) + b'""' + bytes([CODE])),
    line(50, bytes([RAND, USR]) + num(24576)),
])

def block(flag, data):
    b = bytes([flag]) + data
    c = 0
    for x in b:
        c ^= x
    b += bytes([c])
    return struct.pack('<H', len(b)) + b

def header(typ, name, length, p1, p2):
    return block(0, bytes([typ]) + name.ljust(10).encode() + struct.pack('<HHH', length, p1, p2))

sna = open(os.path.join(W, 'src/wormwood.sna'), 'rb').read()
code = sna[27 + 0x2000:27 + 0xC000]
assert len(code) == 0xA000
scr = open(os.path.join(W, 'assets/title2023.scr'), 'rb').read()
tap = (header(0, 'WORMWOOD', len(prog), 10, len(prog)) + block(0xFF, prog) +
       header(3, 'wormscreen', 6912, 16384, 32768) + block(0xFF, scr) +
       header(3, 'wormcode', len(code), 0x6000, 32768) + block(0xFF, code))
open(os.path.join(W, 'src/wormwood.tap'), 'wb').write(tap)
print('tap bytes', len(tap))
