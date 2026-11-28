#!/usr/bin/env python3
"""Make wormwood.tap for the 128K: BASIC loader + loading screen + main code + 4 RAM banks."""
import struct, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep_title

def num(n):
    s = str(n).encode()
    return s + bytes([0x0E, 0, 0, n & 255, n >> 8, 0])

def line(no, body):
    body = body + b'\r'
    return struct.pack('>H', no) + struct.pack('<H', len(body)) + body

BORDER, PAPER, INK, CLS, CLEAR, POKE, LOAD, SCREEN, CODE, RAND, USR, OUT = \
    0xE7, 0xDA, 0xD9, 0xFB, 0xFD, 0xF4, 0xEF, 0xAA, 0xAF, 0xF9, 0xC0, 0xDF
BANKS = [1, 3, 4, 6, 7]
lines = [
    line(10, bytes([BORDER]) + num(0) + b':' + bytes([PAPER]) + num(0) + b':' + bytes([INK]) + num(0) + b':' + bytes([CLS])),
    line(20, bytes([CLEAR]) + num(24575)),
    line(30, bytes([POKE]) + num(23739) + b',' + num(111) + b':' + bytes([LOAD]) + b'""' + bytes([SCREEN])),
    line(40, bytes([LOAD]) + b'""' + bytes([CODE])),
]
no = 50
for b in BANKS:
    lines.append(line(no, bytes([POKE]) + num(23388) + b',' + num(16 + b) + b':' + bytes([OUT]) + num(32765) + b',' +
                      num(16 + b) + b':' + bytes([LOAD]) + b'""' + bytes([CODE]) + num(49152)))
    no += 10
lines.append(line(no, bytes([POKE]) + num(23388) + b',' + num(16) + b':' + bytes([OUT]) + num(32765) + b',' + num(16) +
                  b':' + bytes([RAND, USR]) + num(24576)))
prog = b''.join(lines)

def block(flag, data):
    b = bytes([flag]) + data
    c = 0
    for x in b:
        c ^= x
    b += bytes([c])
    return struct.pack('<H', len(b)) + b

def header(typ, name, length, p1, p2):
    return block(0, bytes([typ]) + name.ljust(10).encode() + struct.pack('<HHH', length, p1, p2))

sna = open(os.path.join(HERE, 'wormwood.sna'), 'rb').read()
assert len(sna) > 49179 + 4
bank = {}
bank[5] = sna[27:27 + 16384]
bank[2] = sna[27 + 16384:27 + 32768]
paged = sna[27 + 49152 + 2] & 7
bank[paged] = sna[27 + 32768:27 + 49152]
off = 27 + 49152 + 4
for b in (0, 1, 3, 4, 6, 7):
    if b == paged:
        continue
    bank[b] = sna[off:off + 16384]
    off += 16384
assert paged == 0
code = bank[5][0x2000:] + bank[2] + bank[0]
assert len(code) == 0xA000
scr = bytes(prep_title.loader_screen())
open(os.path.join(HERE, 'loading.scr'), 'wb').write(scr)
tap = (header(0, 'WORMWOOD', len(prog), 10, len(prog)) + block(0xFF, prog) +
       header(3, 'wormscreen', 6912, 16384, 32768) + block(0xFF, scr) +
       header(3, 'wormcode', len(code), 0x6000, 32768) + block(0xFF, code))
for b in BANKS:
    d = bank[b].rstrip(b'\0') or b'\0'
    tap += header(3, 'wormbank%d' % b, len(d), 0xC000, 32768) + block(0xFF, d)
open(os.path.join(HERE, 'wormwood.tap'), 'wb').write(tap)
print('tap bytes', len(tap))
