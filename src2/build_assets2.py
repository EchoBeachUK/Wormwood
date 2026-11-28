#!/usr/bin/env python3
"""Build Wormwood 128K data: pictures (banked), sprites, 64-column text, rooms.
Run: python3 -I build_assets2.py /root/work
"""
import os, sys, subprocess, textwrap
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from zxpic import *
import scenes, font4, scenes_detail
from gfx_art2 import *

W = sys.argv[1] if len(sys.argv) > 1 else '/root/work'
GEN = os.path.join(HERE, 'gen')
os.makedirs(GEN, exist_ok=True)
ZX0 = '/root/tools/ZX0/zx0'
A = os.path.join(W, 'assets')

def zx0(data, name):
    raw = os.path.join(GEN, name + '.bin')
    out = os.path.join(GEN, name + '.zx0')
    open(raw, 'wb').write(bytes(data))
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([ZX0, '-f', raw, out], check=True, capture_output=True)
    return os.path.getsize(out)

def scraddr(y):
    return ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)

def blank_panel(scr, first_row=17):
    d = bytearray(scr)
    for y in range(first_row * 8, 192):
        a = scraddr(y)
        for x in range(32):
            d[a + x] = 0
    for r in range(first_row, 24):
        for x in range(32):
            d[6144 + r * 32 + x] = 0
    return d

def rd(p):
    return bytearray(open(p, 'rb').read())

# ============================================================== pictures
PIC = {}          # name -> 6912 bytes
def addpic(name, data, panel=True):
    PIC[name] = blank_panel(data) if panel else bytearray(data)

P = os.path.join(A, 'pics')
addpic('front', rd(P + '/s0_1.scr'))
addpic('back', rd(P + '/s0_2.scr'))
import castle_art
CANDLE_ADDR = {}
for n in 'abcdefghijklmnop':
    dd, fl = castle_art.decorate(rd(P + '/%s.scr' % n), 'C' + n.upper())
    CANDLE_ADDR['C' + n.upper()] = fl
    addpic('c' + n, dd)
gen_scenes = {
    'hall': scenes_detail.laund_hall, 'office': scenes_detail.office, 'machines': scenes_detail.laund_machines,
    'soap': scenes_detail.laund_soap, 'station': scenes_detail.station, 'stationT': lambda: scenes.station(True),
    'tunnel': scenes.tunnel, 'mill': scenes.mill, 'millin': scenes_detail.mill_inside, 'hills': scenes.hills6,
    'pond': scenes.hills7, 'falls': scenes.falls, 'beach': scenes.beach, 'beachB': lambda: scenes.beach(True),
    'island': scenes.island, 'sp4': scenes.space4, 'sp1': scenes.space1, 'sp2': scenes.space2,
    'sp2o': lambda: scenes.space2(True), 'sp3': scenes.space3, 'bentr': scenes.isp_entrance,
    'bholes': scenes.isp_holes, 'bcloak': scenes_detail.isp_jacket, 'bfire': scenes.isp_fire, 'bloo': scenes_detail.isp_loo,
    'blockers': scenes_detail.isp_store, 'bctrl': scenes_detail.isp_control, 'bhatch': scenes_detail.isp_hatch,
}
import scenes2, scenes3                 # round 7: better scenery
scenes2.install(); scenes3.install()
gen_scenes['mill'] = scenes.mill; gen_scenes['hills'] = scenes.hills6; gen_scenes['pond'] = scenes.hills7
gen_scenes['falls'] = scenes.falls; gen_scenes['beach'] = scenes.beach; gen_scenes['beachB'] = lambda: scenes.beach(True)
gen_scenes['island'] = scenes.island; gen_scenes['tunnel'] = scenes.tunnel
gen_scenes['sp1'] = scenes.space1; gen_scenes['sp2'] = scenes.space2; gen_scenes['sp2o'] = lambda: scenes.space2(True)
gen_scenes['sp3'] = scenes.space3; gen_scenes['sp4'] = scenes.space4; gen_scenes['bentr'] = scenes.isp_entrance

# Shared backdrops: the top two thirds of a family's background are stored once;
# in each member picture, cells identical to the backdrop are left blank and the
# game copies them in (see backdrop: in wormwood.asm).
BACKDROPS = {'base': (scenes.base(0).to_scr(), ['bentr', 'bholes', 'bcloak', 'bfire', 'bloo', 'blockers', 'bctrl', 'bhatch']),
             'space': (scenes.space_base(scenes3.SPACE_SEED).to_scr(), ['sp1', 'sp2', 'sp2o', 'sp3', 'sp4'])}
BD_OF = {}
def apply_backdrop(d, bd):
    d = bytearray(d)
    for r in range(16):
        for c in range(32):
            ad = [scraddr(r * 8 + k) + c for k in range(8)]
            mine = [d[a] for a in ad]; back = [bd[a] for a in ad]
            if not any(back): continue
            if mine == back and d[6144 + r * 32 + c] == bd[6144 + r * 32 + c] or (mine == back and True):
                for a in ad: d[a] = 0
            elif not any(mine):            # a blank cell the backdrop would fill: make it solid ink = paper
                at = d[6144 + r * 32 + c]
                d[6144 + r * 32 + c] = (at & 0xF8) | ((at >> 3) & 7)
                for a in ad: d[a] = 0xFF
    return d
for n, f in gen_scenes.items():
    d = f().to_scr()
    for fam, (bd, members) in BACKDROPS.items():
        if n in members:
            d = apply_backdrop(d, bd); BD_OF[n] = fam
    addpic(n, d)
for fam, (bd, members) in BACKDROPS.items():
    addpic('bd%s1' % fam, bytes(bd[0:2048]), panel=False)
    addpic('bd%s2' % fam, bytes(bd[2048:4096]), panel=False)
import prep_title
addpic('title', prep_title.title_closed(), panel=False)
addpic('story', rd(P + '/wormst.scr'), panel=False)
addpic('map0', prep_title.map_overview(PIC))
addpic('home', prep_title.loader_screen(), panel=False)     # the logo screen, with MYCAT and the web address
import floor_art
addpic('floor', floor_art.blob(), panel=False)
_fl = ['; generated by floor_art.py', 'FLOOR_MARK equ %d' % floor_art.FLOOR_MARK, 'FRONT_MARK equ %d' % floor_art.FRONT_MARK,
       'floor_attr: db ' + ','.join(str(a) for a in floor_art.ROW_ATTR[:8]), 'floor_r16:']
for row in floor_art.front_row16():
    _fl.append('    db ' + ','.join(str(v) for v in row))
open(os.path.join(GEN, 'floor.asm'), 'w').write('\n'.join(_fl) + '\n')
import ending_art
addpic('endsky', ending_art.sky(), panel=False)
open(os.path.join(GEN, 'ending.asm'), 'w').write(ending_art.asm())
addpic('cab', prep_title.cabinet())

# animation frames for the two laundrette screens: top third (2048 bitmap + 256 attr)
RAW = {}
def top_third(d):
    return bytes(d[0:2048]) + bytes(d[6144:6144 + 256])
def anim_delta(names):
    # only the bytes that change: count, then (screen address, frame 0, 1, 2) each
    fs = [top_third(rd(P + '/%s.scr' % f)) for f in names]
    ch = [i for i in range(2304) if not (fs[0][i] == fs[1][i] == fs[2][i])]
    out = bytearray(len(ch).to_bytes(2, 'little'))
    for i in ch:
        a = 0x4000 + i if i < 2048 else 0x5800 + i - 2048
        out += a.to_bytes(2, 'little') + bytes(f[i] for f in fs)
    return bytes(out)
RAW['anf'] = anim_delta(['s0_1', 's1_1', 's2_1'])
RAW['anb'] = anim_delta(['s0_2', 's1_2', 's2_2'])
# pendulum arms frames + gate data come from prep_title
GATE_OPEN = prep_title.gate_open_region()                 # bitmap 11*8*12 + attrs 11*12

PICNAMES = list(PIC.keys())
PID = {n: i for i, n in enumerate(PICNAMES)}
blobs = []   # (label, file, size)
for n in PICNAMES:
    s = zx0(PIC[n], 'pic_' + n)
    blobs.append(('pic_' + n, 'gen/pic_%s.zx0' % n, s))
for n, d in RAW.items():
    open(os.path.join(GEN, n + '.bin'), 'wb').write(d)
    blobs.append((n, 'gen/%s.bin' % n, len(d)))
# allocate to banks
BANKS = [1, 3, 4, 6, 7]
BANK7_RESERVE = 9216          # arm frames, gate buffers, music
alloc = {b: [] for b in BANKS + ['H']}
free = {b: 16384 - 12 for b in BANKS}   # each bank ends at 0xFFF4 (IM2 jump)
WORM_SIZE = 9 * (288 + 384) + 36
free[1] -= WORM_SIZE         # Wormwood's frames sit at the start of bank 1
free[7] = 990                 # bank 7: shadow screen 0xC000-0xDAFF; small pics, title data, music from 0xDB00
free['H'] = 0xFFF4 - (0xEC00 + 8 * 560)   # bank 7 above the NPC sprites (copied up at start)
for lab, f, s in sorted(blobs, key=lambda t: -t[2]):
    fits = [b for b in free if free[b] >= s]
    if fits:
        b = min(fits, key=lambda b: free[b])      # best fit
        alloc[b].append((lab, f, s)); free[b] -= s
    else:
        alloc.setdefault(0, []).append((lab, f, s))    # left over: main memory
where = {}
open(os.path.join(GEN, 'mainpics.asm'), 'w').write('; generated: pictures kept in main memory\n' +
    ''.join('%s: incbin "%s"\n' % (lab, f) for lab, f, s in alloc.get(0, [])))
print('main memory pics', [(l, s) for l, f, s in alloc.get(0, [])])
for b in ([0] if 0 in alloc else []) + BANKS + ['H']:
    for lab, f, s in alloc[b]:
        where[lab] = 7 if b == 'H' else b
pa = ['; generated: banked data',
      '        MMU 3, 7', '        ORG 0xC000', 'npc_load:', '        DISP 0xEC00',
      '        include "gen/npcspr.asm"', 'npc_end:'] + ['%s: incbin "%s"' % (lab, f) for lab, f, s in alloc['H']] + [
      'hi_end:', '        ENT', '        ASSERT hi_end <= 0xFFF4',
      '        ASSERT npc_end <= 0xFFF4', '        ASSERT $ <= 0xDB00']
for b in BANKS:
    pa.append('        MMU 3, %d' % b)
    pa.append('        ORG %s' % ('0xDB00' if b == 7 else '0xC000'))
    if b == 1:
        pa.append('        include "gen/worm.asm"')
        pa.append('        ASSERT $ == 0xC000 + %d' % WORM_SIZE)
    for lab, f, s in alloc[b]:
        pa.append('%s: incbin "%s"' % (lab, f))
    if b == 7:
        pa.append('        include "gen/bank7data.asm"')
        pa.append('        include "music.asm"')
        pa.append('        ASSERT $ <= 0xEC00, "bank 7 full (0xEC00+ is BASIC workspace)"')
    pa.append('bank%d_end:' % b)
    pa.append('        ASSERT $ <= 0xFFF4')
pa.append('        MMU 3, 0')
open(os.path.join(GEN, 'banks.asm'), 'w').write('\n'.join(pa) + '\n')
print('bank free:', free)

# ============================================================== sprites
def norm(art, w):
    return [(line + ' ' * w)[:w] for line in art]

def masked_bytes(art, w):
    rows = norm(art, w)
    h = len(rows)
    solid = [[rows[y][x] != ' ' for x in range(w)] for y in range(h)]
    grown = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if solid[y][x]:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w:
                            grown[yy][xx] = True
    out = []
    for y in range(h):
        r = []
        for bx in range(w // 8):
            m = g = 0
            for b in range(8):
                x = bx * 8 + b
                if not grown[y][x]:
                    m |= 0x80 >> b
                if rows[y][x] not in ' .':
                    g |= 0x80 >> b
            r.append((m, g))
        out.append(r)
    return out

def db_lines(label, rows):
    s = [label + ':']
    for r in rows:
        s.append('    db ' + ','.join('%d,%d' % mg for mg in r))
    return '\n'.join(s)

def shift4(rows):
    out = []
    for r in rows:
        ms = [m for m, g in r]; gs = [g for m, g in r]
        m32 = (0xF0000000 | (((ms[0] << 16) | (ms[1] << 8) | ms[2]) << 4) | 0x0F)
        g32 = (((gs[0] << 16) | (gs[1] << 8) | gs[2]) << 4)
        out.append([((m32 >> (24 - 8 * k)) & 255, (g32 >> (24 - 8 * k)) & 255) for k in range(4)])
    return out

asm = ['; generated sprites', '']
wasm = ['; generated: Wormwood, 8 side-on walking frames + the front view (bank 1)', 'worm_tab:']
WFR = wormwood_side_front()
for i in range(len(WFR)):
    wasm.append('    dw spr_worm%d, spr_worm%ds' % (i, i))
for i, fr in enumerate(WFR):
    rows = masked_bytes(fr, 24)
    wasm.append(db_lines('spr_worm%d' % i, rows))
    wasm.append(db_lines('spr_worm%ds' % i, shift4(rows)))
open(os.path.join(GEN, 'worm.asm'), 'w').write('\n'.join(wasm) + '\n')
NPCS = [('headcase', HEADCASE), ('barmee', BARMEE), ('fliptlid', FLIPTLID), ('hoot', HOOT),
        ('walter', WALTER), ('zypod', ZYPOD), ('alien', ALIEN), ('suds', SUDS)]
npc_asm = ['; generated: NPC sprites, kept in bank 7 at 0xEC00 (copied up at start)']
for n, art in NPCS:
    rows = masked_bytes(art, 24)
    assert len(rows) == 40
    npc_asm.append(db_lines('spr_' + n, rows))      # 240 bytes, then the 4-pixel shifted copy
    npc_asm.append(db_lines('spr_' + n + 's', shift4(rows)))
ITEM_ORDER = ['TOKENS', 'SPIKEB', 'SPIKEC', 'SPIKER', 'SPIKEG', 'TICKET', 'BOTTLE', 'WATER', 'NEWSPAPER',
              'ZEN', 'TONGS', 'PODUAL', 'REMOTE', 'JACKET', 'PARACHUTE']
SPR_OF = {n: n for n in ITEM_ORDER}
for n in ('SPIKEB', 'SPIKEC', 'SPIKER', 'SPIKEG'):
    SPR_OF[n] = 'SPIKE'
for n in sorted(set(SPR_OF.values())):
    asm.append(db_lines('spr_item_' + n.lower(), masked_bytes(ITEMS[n], 16)))
SYM_ORDER = ['CHERRY', 'LEMON', 'BELL', 'BAR', 'WORM', 'SEVEN']
PIEBALL = [
    "    ......      ",
    "   .######.     ",
    "  .########.    ",
    " .##..######.   ",
    " .#..#######.   ",
    " .##########.   ",
    " .##########.   ",
    " .##########.   ",
    "  .########.    ",
    "  .########.    ",
    "   .######.     ",
    "    .####.      ",
    "     .##.       ",
    "      .#.       ",
    "       .#.      ",
    "      .#.       ",
    "     .#.        ",
    "   ...#...      ",
    "  .#######.     ",
    " .#.#.#.#.#.    ",
    " .#########.    ",
    " .#########.    ",
    "  .#######.     ",
    "   .......      ",
]
asm.append(db_lines('spr_pieball', masked_bytes(PIEBALL, 16)))
asm.append(db_lines('spr_bubble', masked_bytes(BUBBLE, 16)))
# sweets: a foil-wrapped one (twisted ends, shiny highlights) and a green hexagon
FOIL = [
    "#..   ....   ..#",
    "##..########..##",
    "###.#..#######.#",
    "####.#.##.######",
    "#######.#.######",
    "###.######.##.##",
    "##..########..##",
    "#..   ....   ..#",
]
HEX = [
    "    ........    ",
    "   .#..#####.   ",
    "  .#..#.######. ",
    " .##.#.#.######.",
    " .#############.",
    "  .######.#.##. ",
    "   .#########.  ",
    "    .........   ",
]
asm.append(db_lines('spr_foil', masked_bytes(FOIL, 16)))
asm.append(db_lines('spr_hex', masked_bytes(HEX, 16)))
asm.append('symbols:')
for n in SYM_ORDER:
    rows = norm(SYMBOLS[n], 24)[:24]
    for line in rows:
        bs = []
        for bx in range(3):
            v = 0
            for b in range(8):
                if line[bx * 8 + b] != ' ':
                    v |= 0x80 >> b
            bs.append(v)
        asm.append('    db %d,%d,%d' % tuple(bs))
# 64 column font
ft = font4.font_table()
asm.append('font64:')
for i in range(0, len(ft), 16):
    asm.append('    db ' + ','.join(str(v) for v in ft[i:i + 16]))
# pendulum arm frames
b7 = ['; generated: bank 7 title data', 'gate_open:']
for i in range(0, len(GATE_OPEN), 32):
    b7.append('    db ' + ','.join(str(v) for v in GATE_OPEN[i:i + 32]))
b7.append('gate_closed equ 0xC000   ; inside the shadow screen (only used on the title)')
open(os.path.join(GEN, 'balloon_data.asm'), 'w').write(prep_title.balloon_data(rd(P + '/wormst.scr')))
open(os.path.join(GEN, 'bank7data.asm'), 'w').write('\n'.join(b7) + '\n')
open(os.path.join(GEN, 'sprites.asm'), 'w').write('\n'.join(asm) + '\n')
open(os.path.join(GEN, 'npcspr.asm'), 'w').write('\n'.join(npc_asm) + '\n')

# ============================================================== text
strings = {}
def wrap(s, width=64, maxlines=4):
    out = []
    for para in s.split('\n'):
        out += textwrap.wrap(para, width) or ['']
    assert len(out) <= maxlines, (s, out)
    return out

def T(label, s, width=64, maxlines=4):
    assert label not in strings or strings[label] == wrap(s, width, maxlines), label
    strings[label] = wrap(s, width, maxlines)
    return label

YN = "  [FIRE=YES DOWN=NO]"
def Q(label, s):
    return T(label, s + YN)

# ---------------------------------------------------------------- flags / items
FLAGS = ['WET', 'OFFICE', 'WASHED', 'TICKET', 'WALTER', 'BOAT', 'FIREOUT', 'GOTPOD', 'HOOT', 'REACTOR',
         'ZYPOD', 'DOOR', 'BARMEE', 'FLIPT', 'ALIEN', 'ALIEN2', 'SUDS', 'NEVER']
F = {n: i + 1 for i, n in enumerate(FLAGS)}
assert len(FLAGS) < 32
IT = {n: i + 1 for i, n in enumerate(ITEM_ORDER)}
NONE = 255

class Room:
    def __init__(s, **k):
        s.__dict__.update(dict(left=NONE, right=NONE, lreq=0, rreq=0, npc=NONE, item=0, itemx=0,
                               itemflag=0, doors=[], block='msg_cantgo', alt=None, altflag=0, anim=0,
                               on_enter='0', zen='msg_none', lblock=None))
        s.__dict__.update(k)

# door targets: room number, or 0x80/0x81 machine, or 0xC0+n hook (see HOOKS)
HOOKS = ['h_frontdoor', 'h_soap', 'h_train', 'h_falls', 'h_sea', 'h_fire_l', 'h_fire_m', 'h_reactor',
         'h_walltime', 'h_entrance', 'h_safety', 'h_hole_r', 'h_hole_b', 'h_hole_g', 'h_jump']
H = {n: 0xC0 + i for i, n in enumerate(HOOKS)}
def D(lo, hi, tgt, dx=0, req=0, msg='msg_none', arr=0):
    # arr (castle): bit 7 front exit (DOWN), bits 4-6 scroll direction, bits 0-3 arrival row
    return (lo, hi, tgt, dx, req, msg, arr)

R = {}
names = ['FRONT', 'BACK', 'HALL', 'OFFICE', 'MACHINES', 'SOAP', 'STATION', 'TUNNEL', 'MILL', 'MILLIN', 'HILLS',
         'POND', 'FALLS', 'BEACH', 'ISLAND'] + ['C' + c for c in 'ABCDEFGHIJKLMNOP'] + \
        ['SPLAND', 'SPCRATER', 'SPENTR', 'SPPOST', 'BENTR', 'BHOLES', 'BCLOAK', 'BFIRE', 'BLOO', 'BLOCKERS',
         'BCTRL', 'BHATCH']
for i, n in enumerate(names):
    R[n] = i

rooms = [None] * len(names)
def room(n, **k):
    rooms[R[n]] = Room(**k)

room('FRONT', pic='front', name="SCRUBS LAUNDRETTE", right=R['BACK'], anim=1, on_enter='e_front',
     desc="The Scrubs Laundrette, on the long road home from Woodstock. There's a door, and a sign saying BACK DOOR.",
     doors=[D(96, 160, H['h_frontdoor'])],
     zen="ZEN: 'The front door is a lost cause. The arrow points the way.'")
room('BACK', pic='back', name="ROUND THE BACK", left=R['FRONT'], right=R['STATION'], anim=2, on_enter='e_back',
     desc="Two trees, one hut and a door marked OFFICE. Somewhere east, a train whistles.",
     doors=[D(0, 56, R['HALL'], 16)],
     zen="ZEN: 'Go in through the OFFICE door. Press UP or FIRE in front of it.'")
room('HALL', pic='hall', name="INSIDE THE LAUNDRETTE", right=R['MACHINES'], npc=9,
     desc="I am now inside the laundrette. Now where? There is an open door to the office, with a sign saying GET TOKENS HERE.",
     doors=[D(0, 44, R['BACK'], 16), D(144, 196, R['OFFICE'], 40)],
     zen="ZEN: 'Tokens first, in the office. Then soap, to the east.'")
room('OFFICE', pic='office', name="THE OFFICE", item=IT['TOKENS'], itemx=168, on_enter='e_office',
     desc="There WAS a man sitting at the desk. There is a box of plastic tokens.",
     doors=[D(0, 40, R['HALL'], 156)],
     zen="ZEN: 'Take the tokens. Nobody is going to stop you. He's halfway to Scotland.'")
room('MACHINES', pic='machines', name="THE WASHING MACHINES", left=R['HALL'], right=R['SOAP'], on_enter='e_machines',
     desc="Rows of washing machines, all going round and round. And a WASH 'N' WIN machine!",
     doors=[D(196, 252, 0x80, 120), D(100, 148, 0x82), D(148, 196, 0x83)],
     zen="ZEN: 'The soap machine is to the east. The WASH 'N' WIN pays out tokens, if you're lucky.'")
room('SOAP', pic='soap', name="THE SOAP MACHINE", left=R['MACHINES'], on_enter='e_soap',
     desc="The SOAP-O-MATIC. One token buys one cup of soap.",
     doors=[D(92, 176, H['h_soap'])],
     zen="ZEN: 'Put a token in the soap machine. Go on, you know you want to be clean.'")
room('STATION', pic='station', alt='stationT', altflag=F['TICKET'], name="SCRUBS JUNCTION",
     left=R['BACK'], right=R['TUNNEL'], npc=0, on_enter='e_station',
     desc="A little station. Trains come and go every five minutes. Mostly go.",
     doors=[D(0, 128, H['h_train'])],
     zen="ZEN: 'Talk to Headcase. He sells tickets. He is also a suitcase.'")
room('TUNNEL', pic='tunnel', name="THE RAILWAY TUNNEL", left=R['STATION'], rreq=F['NEVER'],
     desc="The railway disappears into the hill. A sign says DANGER! NO WORMS.",
     block=T('msg_tunnelno', "I'm not walking through there. I'd come out the other end as a pancake. I'll take the train."),
     zen="ZEN: 'Trains only. Get a ticket from Headcase at the station.'")
room('MILL', pic='mill', name="THE OLD MILL", right=R['HILLS'], lreq=F['NEVER'], on_enter='e_mill',
     desc="The train drops you at the old mill and chuffs off home. Loud music is coming from inside.",
     doors=[D(112, 152, R['MILLIN'], 200)],
     lblock=T('msg_milll', "The train has gone back to Scrubs Junction. It's the long way round now."),
     zen="ZEN: 'Have a look inside the mill. Then head east over the hills.'")
room('MILLIN', pic='millin', name="INSIDE THE MILL", npc=1, item=IT['ZEN'], itemx=24,
     desc="Somebody has turned the mill into a disco. The Hi-Fi is turned up to eleven.",
     doors=[D(220, 252, R['MILL'], 128)],
     zen="ZEN: 'Hello! I am ZEN, the magical book. Press FIRE when you're stuck and I'll help.'")
room('HILLS', pic='hills', name="WOODSTOCK HILLS", left=R['MILL'], right=R['POND'], npc=2,
     desc="Rolling hills, covered in snow. Somebody has built a snowman. He looks like your Uncle Wilf.",
     zen="ZEN: 'Flipt Lid is useless. Keep going east.'")
room('POND', pic='pond', name="THE FROZEN POND", left=R['HILLS'], right=R['FALLS'], npc=3,
     desc="The pond is frozen solid. A Christmas tree twinkles on the hill.",
     zen="ZEN: 'Walter carries drinks. Talk to him.'")
room('FALLS', pic='falls', name="THE WATERFALL", left=R['POND'], right=R['BEACH'], item=IT['TOKENS'], itemx=56,
     desc="A waterfall roars down the cliff. Too fast to freeze, too cold to paddle in. Something glints in the snow.",
     doors=[D(184, 236, H['h_falls'])],
     zen="ZEN: 'Fill Walter's bottle at the waterfall. Stand by it and press FIRE.'")
room('BEACH', pic='beach', alt='beachB', altflag=F['BOAT'], name="THE BEACH", left=R['FALLS'], npc=4,
     desc="Sand, sea and a castle on an island. A seagull steals your last mince pie.",
     doors=[D(96, 232, H['h_sea'])],
     zen="ZEN: 'Headcase said: if you want me, just call. Stand by the sea and press FIRE.'")
room('ISLAND', pic='island', name="CASTLE ISLAND", left=R['BEACH'], item=IT['NEWSPAPER'], itemx=200, on_enter='e_island',
     desc="A spooky castle. The RADIO TIMES is lying on the rocks. Stand by it and press FIRE to pick it up.",
     doors=[D(100, 156, R['CA'], 144, arr=0x43)],
     zen="ZEN: 'Take the paper. Then go in through the castle gate.'")
cas = [
    ('CA', 'ca', "THE GREAT HALL", "The start of the castle. Two stuffed frogs glare at you from the wall."),
    ('CB', 'cb', "THE ZIGZAG ROOM", "The wallpaper was hung by a man with hiccups."),
    ('CC', 'cc', "THE ART ROOM", "A priceless painting called 'Sick Pizza'. It's priceless because nobody will buy it."),
    ('CD', 'cd', "THE TELLY ROOM", "The telly only shows the test card. It's still better than most Christmas specials."),
    ('CE', 'ce', "THE BAT CAVE", "Things hang from the ceiling. You hope they're bats. They're socks."),
    ('CF', 'cf', "THE SPOTTY ROOM", "The walls have measles. Don't touch anything."),
    ('CG', 'cg', "THE LIBRARY", "Thousands of books. All of them are 'How To Be A Castle'."),
    ('CH', 'ch', "THE YELLOW ROOM", "Very yellow. Even the yellow is yellow."),
    ('CI', 'ci', "THE DRIP ROOM", "Drip. Drip. Drip. The castle needs a plumber."),
    ('CJ', 'cj', "THE LONDON ROOM", "A big picture of London Town. Wormwood waves at it. It doesn't wave back."),
    ('CK', 'ck', "THE REACTOR ROOM", "The castle's electro plutonic REACTOR. It's switched off. Plug holes for four spikes."),
    ('CL', 'cl', "THE BLUE FIREPLACE", "A cosy fire and a pistol on the wall. Lovely and warm."),
    ('CM', 'cm', "THE OLD FIREPLACE", "A roaring fire. Something is glowing in the middle of it."),
    ('CN', 'cn', "THE CRUMBLY ROOM", "Half the wall has fallen down. The other half is thinking about it."),
    ('CO', 'co', "THE MINSTRELS' GALLERY", "No minstrels. They left in 1543 after a bad review."),
    ('CP', 'cp', "THE WALL OF TIME", "A square tunnel of light. The WALL OF TIME. It hums."),
]
for key, pic, name, desc in cas:
    room(key, pic=pic, name=name, desc=desc)
C = rooms
# castle doors come straight from the plan (castle_art.PLINKS): every door drawn in a
# room is a real way through, and you arrive standing at the matching door
SCROLL = {'B': 3, 'F': 4, 'L': 2, 'R': 1}
BACK = {'B': 'F', 'F': 'B', 'L': 'R', 'R': 'L'}
def arrive(src, kind):
    """(x, byte) for going from room src through its door of this kind"""
    tgt = castle_art.neighbours(src)[kind]
    rk = BACK[kind]
    if rk == 'F':                       # arrive at the front, below the source's door
        lo, hi = castle_art.DOORX[src][kind]
        row = 9
    else:
        lo, hi = castle_art.DOORX[tgt][rk]
        row = 1 if (tgt, rk) == ('O', 'L') else 3
    x = max(4, min(224, ((lo + hi) // 2 - 12) // 4 * 4))
    return tgt, x, SCROLL[kind] * 16 + row + (128 if kind == 'F' else 0)
HOOKD = {'K': [D(156, 212, H['h_reactor'])], 'L': [D(96, 156, H['h_fire_l'])],
         'M': [D(108, 180, H['h_fire_m'])], 'P': [D(100, 156, H['h_walltime'])]}
hootno = T('msg_hootno', "HOOT: 'HOOT! HOOT! INTRUDER ALERT! WAKE UP EVERYBODY!' Hoot won't let you past.")
hootno2 = T('msg_hootno2', "Hoot the owl swoops in from the gallery: 'HOOT! HOOT! INTRUDER!' You back away.")
for k in 'ABCDEFGHIJKLMNOP':
    ds = list(HOOKD.get(k, []))
    if k == 'A':                        # the castle gate, back out to the island
        lo, hi = castle_art.DOORX['A']['B']
        ds.append(D(lo, hi, R['ISLAND'], 116, arr=0x38))
    for kind in 'BLRF':
        if kind not in castle_art.neighbours(k):
            continue
        tgt, x, byte = arrive(k, kind)
        lo, hi = castle_art.DOORX[k][kind] if kind != 'F' else (0, 255)
        req, msg = 0, 'msg_none'
        if tgt == 'P':
            req, msg = F['HOOT'], (hootno if k == 'O' else hootno2)
        ds.append(D(lo, min(hi, 255), R['C' + tgt], x, req, msg, byte))
    assert len(ds) <= 3, (k, ds)
    C[R['C' + k]].doors = ds
C[R['CA']].item, C[R['CA']].itemx = IT['SPIKEB'], 72
C[R['CB']].item, C[R['CB']].itemx = IT['SPIKEC'], 200
C[R['CE']].item, C[R['CE']].itemx = IT['SPIKER'], 168
C[R['CI']].item, C[R['CI']].itemx = IT['SPIKEG'], 72
C[R['CJ']].item, C[R['CJ']].itemx = IT['TONGS'], 120
C[R['CO']].npc = 5
ZENC = {
    'CA': "ZEN: 'Collect the four coloured ELECTRO PLUTONIC SPIKES. They power the reactor.'",
    'CK': "ZEN: 'The reactor needs four spikes AND the hyperactive podual from the fireplace.'",
    'CM': "ZEN: 'Put the fire out with water, then grab the podual with the FIRE TONGS.'",
    'CO': "ZEN: 'Hoot is the castle alarm. Give him something good to read.'",
    'CP': "ZEN: 'The Wall of Time only works when the reactor is running. Walk up into the light.'",
}
for k in 'ABCDEFGHIJKLMNOP':
    C[R['C' + k]].zen = ZENC.get('C' + k, "ZEN: 'Spikes: blue, cyan, red and green. The fire tongs are in the London room.'")

room('SPLAND', pic='sp4', name="PLANET ZYP: LANDING SITE", right=R['SPCRATER'], lreq=F['NEVER'], on_enter='e_spland',
     desc="Wormwood's new ship has landed on another planet. Great. Even further from home.",
     lblock=T('msg_shipno', "The ship's out of petrol. It ran on Wall of Time power, and there's no Wall of Time here."),
     zen="ZEN: 'Head east. Somebody is expecting you.'")
room('SPCRATER', pic='sp1', name="CRATER VALLEY", left=R['SPLAND'], right=R['SPENTR'], npc=6,
     desc="Craters everywhere. Aliens keep running around waving their arms. Nobody knows why.",
     zen="ZEN: 'The aliens are harmless. Mostly harmless. Keep going east.'")
room('SPENTR', pic='sp2', alt='sp2o', altflag=F['DOOR'], name="THE ENTRANCE", left=R['SPCRATER'],
     right=R['SPPOST'], npc=7, on_enter='e_spentr',
     desc="A big round door in the rock. Next to it, a red hole marked SAFETY.",
     doors=[D(152, 216, H['h_entrance']), D(28, 96, H['h_safety'])],
     zen="ZEN: 'The door opens by remote control. Look east.'")
room('SPPOST', pic='sp3', name="THE CONTROL POST", left=R['SPENTR'], item=IT['REMOTE'], itemx=72,
     desc="A lonely control post. Somebody has left the remote control on the ground. Typical.",
     zen="ZEN: 'Take the remote back to the round door.'")
room('BENTR', pic='bentr', name="ALIEN BASE: ENTRANCE", right=R['BHOLES'],
     desc="Inside the alien base. A sign says WELCOME TO PLANET ZYP. PLEASE WIPE YOUR FEET.",
     doors=[D(0, 64, R['SPENTR'], 168)],
     zen="ZEN: 'Somewhere in here is a way home. Head east.'")
room('BHOLES', pic='bholes', name="THE TELEPORT HOLES", left=R['BENTR'], right=R['BCLOAK'],
     desc="Three holes in the floor: red, blue and green. Used to teleport. Mind the gap.",
     doors=[D(24, 84, H['h_hole_r']), D(104, 164, H['h_hole_b']), D(184, 244, H['h_hole_g'])],
     zen="ZEN: 'Red is the SAFETY hole. Blue and green just make you dizzy.'")
room('BCLOAK', pic='bcloak', name="THE CLOAKROOM", left=R['BHOLES'], right=R['BFIRE'], rreq=0x80 | IT['JACKET'],
     item=IT['JACKET'], itemx=136,
     block=T('msg_fireno', "Phew! It's roasting through there."),
     desc="A coat rail. Somebody has left a SMOKING JACKET. Put it on before going east.",
     zen="ZEN: 'Take the smoking jacket. The room of fire is next door.'")
room('BFIRE', pic='bfire', name="THE ROOM OF FIRE", left=R['BCLOAK'], right=R['BLOO'], on_enter='e_fire',
     desc="The ROOM OF FIRE! Hot, even with the jacket on. Run right to the EXIT before you cook!",
     doors=[D(196, 244, R['BLOO'], 208)],
     zen="ZEN: 'Quick! Keep running right to the EXIT at the far end.'")
room('BLOO', pic='bloo', name="THE ALIEN LOO", left=R['BFIRE'], right=R['BLOCKERS'],
     desc="The alien loo. No need to go in here anyway. Well, unless you need to.",
     doors=[D(196, 244, R['BFIRE'], 208)],
     zen="ZEN: 'East for the lockers.'")
room('BLOCKERS', pic='blockers', name="PARACHUTE LOCKERS", left=R['BLOO'], right=R['BCTRL'],
     item=IT['PARACHUTE'], itemx=128,
     desc="Rows of lockers. One is open, and there's a PARACHUTE inside.",
     zen="ZEN: 'A parachute! You will need that.'")
room('BCTRL', pic='bctrl', name="THE CONTROL ROOM", left=R['BLOCKERS'], right=R['BHATCH'], npc=8,
     desc="Flashing lights. Big buttons. A window full of stars. Earth is down there somewhere!",
     zen="ZEN: 'The jump hatch is east. Earth is directly below. Lucky!'")
room('BHATCH', pic='bhatch', name="THE JUMP HATCH", left=R['BCTRL'],
     desc="An open hatch. Far below you can see green fields, hills... it's ZONE C. HOME!",
     doors=[D(132, 236, H['h_jump'])],
     zen="ZEN: 'Put on the parachute and jump! Stand by the hatch and press FIRE.'")

RIDDLE = {
    'FRONT': "ZEN: 'Paint dries slowly. Arrows never lie.'",
    'BACK': "ZEN: 'Behind every office door sits a nervous man.'",
    'HALL': "ZEN: 'Clean worms need soap. Soap needs money.'",
    'OFFICE': "ZEN: 'What is left behind belongs to whoever is left.'",
    'MACHINES': "ZEN: 'One of these machines washes wallets, not socks.'",
    'SOAP': "ZEN: 'A cup of soap for a disc of plastic.'",
    'STATION': "ZEN: 'Here, the luggage sells the tickets.'",
    'TUNNEL': "ZEN: 'Pancakes walk. Passengers ride.'",
    'MILL': "ZEN: 'The party is inside. The road goes over the hills.'",
    'HILLS': "ZEN: 'Not everybody you meet is useful.'",
    'POND': "ZEN: 'A carrier with nothing to carry might give it away.'",
    'FALLS': "ZEN: 'Water too fast to freeze will fill what is empty.'",
    'BEACH': "ZEN: 'Luggage that comes when it is called.'",
    'ISLAND': "ZEN: 'Good reading for a bored bird.'",
    'CA': "ZEN: 'The map does not lie. Up is the back wall, down is out of the front.'",
    'CK': "ZEN: 'Four spikes and one very hot potato.'",
    'CM': "ZEN: 'Fire hates water. Fingers hate fire.'",
    'CO': "ZEN: 'Owls love the telly pages.'",
    'CP': "ZEN: 'No power, no time travel.'",
    'SPLAND': "ZEN: 'Somebody waits beyond the craters.'",
    'SPCRATER': "ZEN: 'Harmless. Mostly.'",
    'SPENTR': "ZEN: 'A door with no handle wants a button.'",
    'SPPOST': "ZEN: 'Somebody dropped something.'",
    'BENTR': "ZEN: 'Home is further in.'",
    'BHOLES': "ZEN: 'Red is safe. Blue and green go round in circles.'",
    'BCLOAK': "ZEN: 'Dress for the weather next door.'",
    'BFIRE': "ZEN: 'Don't stand still.'",
    'BLOO': "ZEN: 'Everybody needs the loo. Not now though.'",
    'BLOCKERS': "ZEN: 'What goes up must come down. Slowly, with one of these.'",
    'BCTRL': "ZEN: 'Earth is just below.'",
    'BHATCH': "ZEN: 'Jump. But not without the folded thing.'",
}
for k in 'ABCDEFGHIJKLMNOP':
    if 'C' + k not in RIDDLE:
        RIDDLE['C' + k] = "ZEN: 'Four colours of spike are hidden in these halls.'"
for k, z in RIDDLE.items():
    rooms[R[k]].zen = z
rooms[R['HALL']].desc = "I am now inside the laundrette. It smells of wet socks. There is an open door."
rooms[R['CK']].desc = "The castle's electro plutonic REACTOR. It's switched off."
rooms[R['BCLOAK']].desc = "A coat rail. Somebody has left a SMOKING JACKET."
for i, r in enumerate(rooms):
    assert r is not None, names[i]
    T('rname%d' % i, r.name, 32, 1)
    T('rdesc%d' % i, r.desc)
    T('rzen%d' % i, r.zen) if r.zen != 'msg_none' else None
    if r.lblock is None:
        r.lblock = r.block

# ---------------------------------------------------------------- NPCs
SUDS_X = 112
class Npc:
    def __init__(s, **k):
        s.__dict__.update(dict(want=0, give=0, vanish=0, appear=0, hook='0', hint='msg_none', thanks='msg_none',
                               after='msg_none'))
        s.__dict__.update(k)

npcs = [
    Npc(spr='headcase', x=176, ink=2, flag=F['TICKET'], vanish=1, appear=F['WASHED'], hook='n_headcase'),
    Npc(spr='barmee', x=168, ink=3, flag=F['BARMEE'], vanish=1,
        thanks=T('n1t', "BARMEE: 'Hello! I'm BARMEE. I'm completely useless. I just dance to the Hi-Fi. Wiggle wiggle.'"),
        after=T('n1a', "BARMEE: 'Mind my legs! I've got loads of them and they all want to dance.'")),
    Npc(spr='fliptlid', x=120, ink=1, flag=F['FLIPT'], vanish=1,
        thanks=T('n2t', "FLIPT LID: 'Lid! Flip! LID!' He has completely flipped his lid. Useless, but very happy."),
        after=T('n2a', "FLIPT LID: 'Flippity flip. Have you seen my marbles?'")),
    Npc(spr='walter', x=176, ink=1, flag=F['WALTER'], vanish=1, give=IT['BOTTLE'],
        thanks=T('n3t', "WALTER: 'What, no water? The pond's frozen solid! A drink carrier with nothing to carry. Have my bottle, it's no use to me.'"),
        after=T('n3a', "WALTER: 'Still no water. I'm a very dry character.'")),
    Npc(spr='headcase', x=56, ink=2, flag=F['NEVER'], appear=F['BOAT'], hook='n_boat'),
    Npc(spr='hoot', x=200, ink=3, flag=F['HOOT'], vanish=1, want=IT['NEWSPAPER'],
        hint=T('n5h', "HOOT: 'HOOT HOOT! I'm the castle alarm. Nobody gets past me. I'm SO bored. Got anything to read? I saw a RADIO TIMES on the rocks outside.'"),
        thanks=T('n5t', "You give Hoot the RADIO TIMES. 'Ooh! What's on telly tonight?' He's glued to it. The way through is clear!"),
        after=T('n5a', "HOOT: 'Shh! It says there's a repeat of 1987 on tonight.'")),
    Npc(spr='alien', x=160, ink=4, flag=F['ALIEN'], vanish=1,
        thanks=T('n6t', "ALIEN: 'ZARG BLARG! Run around! RUN AROUND!' He runs around waving his arms. Then he does it again."),
        after=T('n6a', "ALIEN: 'Blarg! Still running around! Join in!'")),
    Npc(spr='zypod', x=96, ink=5, flag=F['ZYPOD'], vanish=1),
    Npc(spr='alien', x=88, ink=6, flag=F['ALIEN2'], vanish=1,
        thanks=T('n8t', "ALIEN: 'Zarg! The Earthling! Nobody told us you were coming. Have a jelly baby.' He hasn't got any."),
        after=T('n8a', "ALIEN: 'Mind the big red button. It makes the tea.'")),
    Npc(spr='suds', x=SUDS_X, ink=1, flag=F['SUDS'], hook='n_suds'),
]
T('sudsh', "SUDS: 'I'm SUDS. I blow bubbles all day long and nobody ever pops them. Pop FIVE for me! Stand under one and press FIRE.'")
T('sudsa', "SUDS: 'Thanks for popping. I'm having a bubble bath tonight. Just me and my rubber worm.'")
T('bub1', "POP! SUDS: 'That's ONE! Four more!'")
T('bub2', "POP! SUDS: 'TWO! Three to go!'")
T('bub3', "POP! SUDS: 'THREE! You're good at this!'")
T('bub4', "POP! SUDS: 'FOUR! One more!'")
T('bub5', "POP! SUDS: 'FIVE! Brilliant! Here, have a TOKEN, and a nice cup of tea.' Wormwood feels full of beans. HEALTH full!")
T('s_hilo', "HIGH OR LOW")
T('s_catch', "CATCH THE SOAP")
T('s_hlhelp', "UP=HIGHER DOWN=LOWER FIRE=STOP")
T('s_cshelp', "LEFT/RIGHT  UP=STOP")
T('msg_hl', "Is the next number HIGHER or LOWER? Get FOUR right in a row to win a TOKEN.")
T('msg_cs', "Catch EIGHT bars of soap in the bucket to win a TOKEN. Drop three and it's game over.")
T('msg_acwin', "WINNER! The machine coughs up a TOKEN. Press a key.")
T('msg_aclose', "GAME OVER! Never mind. Press a key.")

# ---------------------------------------------------------------- general messages
T('msg_none', "")
T('msg_cantgo', "I can't go that way.")
T('msg_pockets', "My pockets are full!")
QUIPS = [
    "Wormwood whistles 'Jingle Bells'. Badly.",
    "Nothing here but me and my shadow. My shadow is having a better day.",
    "Wormwood wonders if Woodworm has eaten all the leftover turkey yet.",
    "You do a little dance. Nobody claps.",
    "Brrr! The ground is too hard to dig. That's why we're walking, remember?",
    "You stroke your chin. You don't have a chin. Awkward.",
    "A robin looks at you. You look at the robin. The robin wins.",
    "Wormwood hums the theme tune from his favourite quiz show.",
    "You check your pockets for a plan. Just fluff and a cracker joke.",
    "Cracker joke: what do worms do in a cornfield? Go in one ear and out the other.",
    "You try to wink. Both eyes shut. You walk into a wall.",
    "Wormwood practises his hero pose. He looks like a sausage.",
    "Mum always said you'd go far. She didn't say it would take this long.",
    "You shout HELLO? An echo shouts back: GO AWAY.",
    "You sniff the air. Toast. Somebody is having toast without you.",
    "Wormwood counts to ten. He gets to seven and loses interest.",
]
for i, q in enumerate(QUIPS):
    T('msg_quip%d' % i, q)
T('msg_tokens', "TOKENS! Three plastic laundrette tokens. Don't spend them all at once.")
T('msg_spike', "An ELECTRO PLUTONIC SPIKE! It fizzes in your hand.")
T('msg_got', "Got it!")
T('msg_zen', "ZEN, the magical book! It talks in riddles. FIRE with nothing nearby asks Zen.")
T('msg_jacket', "A SMOKING JACKET. Fireproof, it says. Smoking hot, says Wormwood.")
T('msg_parachute', "A PARACHUTE! Folded by an alien. Hopefully the right way up.")
T('msg_remote', "A REMOTE CONTROL. It has one big button.")
T('msg_newspaper', "The RADIO TIMES! Christmas double issue. Very heavy.")
T('msg_tongs', "A pair of FIRE TONGS. Handy for hot things.")
T('msg_m1', "WASH 'N' WIN: FIRE to spin (1 token), FIRE to stop each reel. UP to leave.")
T('msg_m2', "HYPERACTIVE PODUAL: three in a row to power the Wall of Time! FIRE to spin.")
T('msg_nocoin', "No tokens left! The machine won't take buttons.")
T('msg_kick', "You kick the machine. A token rattles out!")
T('msg_lose0', "Nothing. The machine sniggers at you.")
T('msg_lose1', "Lemons. The sourest of outcomes.")
T('msg_lose2', "So close! Well, not really.")
T('msg_pair', "Two cherries! One token back.")
T('msg_jackpot', "THREE IN A ROW! Five tokens pour out!")
T('msg_pity', "The machine feels sorry for you...")
T('msg_rlose', "The podual wobbles and fizzles. Try again!")
T('msg_rwin', "ZZZAP! The reactor roars into life and powers up the WALL OF TIME! NOW: walk out the front into the gallery, then the right-hand door. Walk into the light!")

# hooks' messages
T('e_front1', "Hang on - I need a wash before I star in this adventure. 'Ello - what's this I see before my mince pies? Very 'andy!")
T('fd1', "Great - how am I going to walk through a closed door?")
Q('fd2', "Closed door. I suppose you want me to open it?")
T('fd3', "Can't you read? See the little sign on the door!! No? Well, it is a bit small.")
T('fd4', "It says 'WET PAINT'. There is no way I can touch wet paint. There must be another door.")
Q('fd5', "Can you see what I can see?")
T('fd6', "Well then, what now?")
T('fd7', "Look harder. Signs are there for reading.")
T('fd8', "OK, I'm popping down the pub. Bye!")
T('fd9', "...he's back. The pub was shut for Christmas.")
T('fd10', "WET PAINT. I'm not touching that.")
T('e_back1', "Hu-hu, now we are getting somewhere.")
T('e_hall1', "I am entering the laundrette...")
T('of1', "There is a man sitting at the desk.")
T('of2', "MAN: 'HELP! HELP! THERE IS A GIANT WORM IN MY OFFICE... HELP!'")
T('of3', "I shall rephrase that. There WAS a man sitting at the desk. There is a box of plastic tokens.")
T('e_mach1', "Rows of washing machines. I could do with a wash myself.")
T('e_soap1', "Here it is. I only need one cup.")
T('sp1', "OK - I now have my soap. I now need some privacy to undress. Please wait outside.")
T('sp2', "WHOOPS!")
T('sp3', "OOFF!")
T('sp4', "Wind up! I wasn't really going to have a wash in a washing machine. What do you think I am! OK, let's get on with it. What now?")
T('sp5', "I'm clean enough, thank you. Any cleaner and I'd squeak.")
T('sp6', "No tokens!")
T('st1', "A sign on the platform says: NO SMELLY WORMS ON TRAINS. Hmm. I could do with a wash.")
T('st2', "HEADCASE walks on. He's a suitcase with a head. Or a head with a suitcase.")
T('hc1', "WORMWOOD: 'Hello Headcase.'")
Q('hc2', "HEADCASE: 'Hello! Are you getting on the train?'")
T('hc3', "HEADCASE: 'You will need a ticket then! I will see what's in my case... Here we are. It will cost a soap token.'")
T('hc4', "You give Headcase a token. HEADCASE: 'Thank you, here's your TICKET. If you want me, just call. Goodbye!'")
T('hc5', "Headcase has gone. The TRAIN pulls in!")
T('hc6', "HEADCASE: 'Then this is the end of the line. Goodbye!' He sulks behind the bench.")
T('hc7', "HEADCASE: 'No token, no ticket!'")
T('hcf1', "HEADCASE walks on. 'I'll carry that for you!' He pops it in his case.")
T('hcf2', "HEADCASE: 'Allow me!' He stuffs it in his case, next to his socks.")
T('hcf3', "HEADCASE: 'Mind your back, I'll get that.' Into the case it goes.")
T('hcf4', "HEADCASE: 'Another one for the case!' He snaps the case shut. Click.")
T('tr1', "No train, no ticket, no chance.")
T('tr2', "All aboard! You show your ticket. The guard punches it. And you.")
T('tr3', "Chuff chuff chuff... The train rattles into the tunnel... it's very dark... somebody is eating crisps...")
T('tr4', "Whoosh! Out the other side! The train stops at the old mill.")
T('e_mill1', "Hear that music? Sounds like somebody's having a party.")
T('fa1', "You fill Walter's bottle at the waterfall. Brrr! Now you have some WATER.")
T('fa2', "Lovely water. If only I had something to carry it in.")
T('fa3', "I've already got water. Any more and I'll need the loo.")
T('se1', "You cup your hands and shout: 'HEADCASE!' ... A little boat appears round the rocks!")
T('se2', "HEADCASE: 'You called? I said I'd come if you just called.'")
Q('se3', "HEADCASE: 'Fancy a boat trip to the castle? One token.'")
T('se4', "You hand over a token. Headcase rows you across. He sings sea shanties all the way. Badly.")
T('se5', "HEADCASE: 'No token? Then you'll have to swim. Worms can't swim.'")
T('se6', "HEADCASE: 'Suit yourself. I'll wait. I'm good at waiting, I'm luggage.'")
T('fl1', "Lovely and warm. Wormwood toasts his toes. Mind your socks!")
T('fm1', "A roaring fire. In the middle, something glows: a HYPERACTIVE PODUAL! Far too hot to touch.")
T('fm2', "SSSSSSS! You pour the water on the fire. It goes out. The podual is still glowing red hot.")
T('fm3', "You grab the HYPERACTIVE PODUAL with the fire tongs. Hot! Hot! Hot!")
T('fm4', "OUCH! Far too hot to touch.")
T('fm5', "Just ashes now. And a smell of burnt socks.")
T('re1', "REACTOR: 'INSERT FOUR ELECTRO PLUTONIC SPIKES.'")
T('re2', "REACTOR: 'PODUAL MISSING.'")
T('re3', "You plug in the four spikes and the podual. The reactor shudders. It's... a fruit machine?")
T('re4', "The reactor hums. The WALL OF TIME is on: out the front to the gallery, then its right-hand door.")
T('wt1', "A square tunnel of light, but it's very dim.")
T('wt2', "You step into the WALL OF TIME... Centuries flash past... dinosaurs... the 1987 Spectrum show...")
T('wt3', "...and out the other side, inside a SPACE SHIP! It's yours now. It takes off! WHOOOSH!")
T('wt4', "The ship lands with a bump on another planet.")
T('e_spl1', "Oh great. Further from home than ever. Woodworm will never believe this.")
T('zy1', "An alien teleports from a ship that has just landed. He walks up to you.")
T('zy2', "ZYPOD: 'Hello! I am a friend of your brother, WOODWORM. I am ZYPOD. He saw on the news that you went to space on a rocket.'")
T('zy3', "ZYPOD: 'So he sent me to assist you. Please call me if you are ever in trouble. Hope I don't see you soon. Goodbye!'")
T('zy4', "WAIT! There is a loud explosion behind the rocks. Sounds like a space ship. Zypod has gone.")
T('en1', "A big round door. No handle, no letterbox.")
T('en2', "You press the big button on the remote. The round door rolls open!")
T('sa1', "The red SAFETY hole. You sit in it. You feel very safe. Nothing else happens.")
T('ho1', "The red SAFETY hole! WHOOSH! You're beamed back outside, to the entrance.")
T('ho2', "You jump in the blue hole... and pop out of the green one. Dizzy!")
T('ho3', "You jump in the green hole... and pop out of the blue one. Very dizzy!")
T('fi1', "It's getting hot in here, even with the jacket on!")
T('fi2', "HOT! HOT! HOT! The jacket is starting to smoke!")
T('fi3', "ZYPOD: 'Told you I'd see you soon!' He beams you back to the cloakroom. Slightly toasted.")
T('ju1', "It's a long way down. Even worms bounce badly without a parachute.")
T('ju2', "You put on the parachute. Wormwood takes a deep breath...")
T('ju3', "GERONIMOOOOO! He jumps! Down, down, down... the parachute opens! Phew!")
T('ju4', "He floats down over the hills, past the mill... towards ZONE C.")

# screens text
T('s_story1', "THIS IS WORMWOOD.", 32, 1)
T('s_story2', "Wormwood is on his long journey home after spending Christmas with his brother WOODWORM, who lives in an old woodstock, just the other side of the hills.", 56, 4)
T('s_story3', "Press any key   (build 6i)", 64, 1)
T("s_bhelp", "LEFT/RIGHT move   FIRE spin the arms   ENTER carry on", 64, 1)
T('s_popped', "POPPED", 64, 1)
T('s_map1', "SCREEN 0: THE WHOLE MAP", 32, 1)
T('s_map2', "WOODWORM SAYS: 'Please can you guide him home? He travelled underground going there, but the ground has gone hard, so he must roll on the earth's surface.'", 64, 4)
T('s_keys', "UP/DOWN: walk up and down the castle rooms. Walk up to a door to go through it. DOWN also says no.\nFIRE: look, pick up, talk, give, say yes.  6: music on/off.\nKeys can be changed on the menu (5).  Good luck. You'll need it.", 64, 4)
T('s_win1', "ZONE C: HOME AT LAST!", 32, 1)
T('s_win2', "Wormwood lands in his own back garden, right under his favourite tree. Woodworm is there with a cup of tea.", 64, 4)
T('s_win3', "WOODWORM: 'You took your time! I came underground. Took me ten minutes.' Merry Christmas, Wormwood!", 64, 4)
T('s_win4', "THE END. Written by Steve Broad for Mycat Software.", 64, 4)
T('s_train', "ALL ABOARD!", 32, 1)
T('s_ship', "THE WALL OF TIME", 32, 1)
T('s_tokens', "TOKENS", 64, 1)
T('s_health', "HEALTH", 64, 1)
T('msg_hungry', "Wormwood's tummy rumbles. His HEALTH is low. Pop a balloon (FIRE) and catch its MINCE PIE!")
T('msg_faint', "Wormwood comes over all wobbly and has to sit down for a bit... Look out for balloons with MINCE PIES!")
T('msg_sweet', "A SWEET in shiny wrapping! Wormwood scoffs it. Energy up.")
T('msg_pie', "POP! A MINCE PIE drops into Wormwood's hands. Scoff! HEALTH up.")
T('s_mon', "6 MUSIC:  ON", 64, 1)
T('msg_mus1', "Music ON. (Press 6 any time to switch it off.)")
T('msg_mus0', "Music OFF. (Press 6 any time to switch it back on.)")
T('s_moff', "6 MUSIC: OFF", 64, 1)
T('s_presskey', "PRESS A KEY FOR...", 64, 1)
T('s_kleft', "LEFT ...", 64, 1)
T('s_kright', "RIGHT ..", 64, 1)
T('s_kup', "UP .....", 64, 1)
T('s_kdown', "DOWN ...", 64, 1)
T('s_kfire', "FIRE ...", 64, 1)
T('s_spikes', "SPIKES", 64, 1)
T('s_wash', "WASH 'N' WIN", 32, 1)
T('s_react', "HYPERACTIVE PODUAL", 32, 1)
T('s_pay', "3 IN A ROW PAYS!  2 CHERRIES: 1", 32, 1)

ITEM_MSG = {'TOKENS': 'msg_tokens', 'SPIKEB': 'msg_spike', 'SPIKEC': 'msg_spike', 'SPIKER': 'msg_spike',
            'SPIKEG': 'msg_spike', 'TICKET': 'msg_got', 'BOTTLE': 'msg_got', 'WATER': 'msg_got',
            'NEWSPAPER': 'msg_newspaper', 'ZEN': 'msg_zen', 'TONGS': 'msg_tongs', 'PODUAL': 'msg_got',
            'REMOTE': 'msg_remote', 'JACKET': 'msg_jacket', 'PARACHUTE': 'msg_parachute'}
ITEM_INK = {'TOKENS': 6, 'SPIKEB': 1, 'SPIKEC': 5, 'SPIKER': 2, 'SPIKEG': 4, 'TICKET': 7, 'BOTTLE': 5,
            'WATER': 1, 'NEWSPAPER': 7, 'ZEN': 6, 'TONGS': 7, 'PODUAL': 2, 'REMOTE': 7, 'JACKET': 3,
            'PARACHUTE': 6}

for _n, _t in {'TOKENS': 'some LAUNDRETTE TOKENS', 'SPIKEB': 'an ELECTRO PLUTONIC SPIKE', 'SPIKEC': 'an ELECTRO PLUTONIC SPIKE',
             'SPIKER': 'an ELECTRO PLUTONIC SPIKE', 'SPIKEG': 'an ELECTRO PLUTONIC SPIKE', 'TICKET': 'a TRAIN TICKET',
             'BOTTLE': 'an empty BOTTLE', 'WATER': 'a BOTTLE OF WATER', 'NEWSPAPER': 'the RADIO TIMES',
             'ZEN': 'ZEN, the magical book', 'TONGS': 'a pair of FIRE TONGS', 'PODUAL': 'the PODUAL',
             'REMOTE': 'a REMOTE CONTROL', 'JACKET': 'a SMOKING JACKET', 'PARACHUTE': 'a PARACHUTE'}.items():
    T('iname_' + _n.lower(), "You are standing on %s. Press FIRE to pick it up." % _t)

# emit text asm (round 7: packed with a 128-entry dictionary, bytes 128..255)
import text_pack
_all = [l.replace('"', "'") for k, lines in strings.items() for l in lines if l]
assert all(32 <= ord(ch) < 128 for l in _all for ch in l)
TOKS, _packed = text_pack.choose_tokens(_all, 128)
ta = ['; generated text (packed: bytes 128+ are words from tok_table)', '']
_pi = 0
def _dbline(w):
    out, run = [], ''
    for x in w:
        if isinstance(x, int):
            if run: out.append('"' + run + '"'); run = ''
            out.append(str(128 + x))
        else:
            run += x
    if run: out.append('"' + run + '"')
    return out
for k, lines in strings.items():
    body = []
    for i, l in enumerate(lines):
        if i:
            body.append('13')
        if l:
            body += _dbline(_packed[_pi]); _pi += 1
    body.append('0')
    ta.append('%s: db %s' % (k, ','.join(body)))
ta.append('tok_table:')
for i in range(len(TOKS)):
    ta.append('    dw tok_%d' % i)
for i, t in enumerate(TOKS):
    ta.append('tok_%d: db "%s",0' % (i, t))
open(os.path.join(GEN, 'text.asm'), 'w').write('\n'.join(ta) + '\n')

# emit tables
ra = ['; generated room/npc/item tables', '']
ra.append('NROOMS equ %d' % len(rooms))
for n, i in R.items():
    ra.append('R_%s equ %d' % (n, i))
for n, i in F.items():
    ra.append('F_%s equ %d' % (n, i))
for n, i in IT.items():
    ra.append('I_%s equ %d' % (n, i))
for n, i in PID.items():
    ra.append('P_%s equ %d' % (n.upper(), i))
ra.append('pic_table:')
for n in PICNAMES:
    ra.append('    db %d' % where['pic_' + n])
    ra.append('    dw pic_%s' % n)
_fams = list(BACKDROPS)
ra.append('bd_fam:         ; per picture: 0 or its shared backdrop (1..)')
ra.append('    db ' + ','.join(str(_fams.index(BD_OF[n]) + 1 if n in BD_OF else 0) for n in PICNAMES))
ra.append('bd_pics:        ; per backdrop: the pictures of its top and middle thirds')
for f in _fams:
    ra.append('    db P_BD%s1,P_BD%s2' % (f.upper(), f.upper()))
ra.append('anim_table:     ; per anim set: bank, addr of the changes')
for pre in ('anf', 'anb'):
    ra.append('    db %d' % where[pre])
    ra.append('    dw ' + pre)
ra.append('room_table:')
for i in range(len(rooms)):
    ra.append('    dw room%d' % i)
for i, r in enumerate(rooms):
    ra.append('room%d:' % i)
    alt = PID[r.alt] if r.alt else 255
    ra.append('    db %d,%d,%d' % (PID[r.pic], alt, r.altflag))                     # +0..2
    ra.append('    db %d,%d,%d,%d' % (r.left, r.right, r.lreq, r.rreq))             # +3..6
    ra.append('    db %d,%d,%d,%d,%d' % (r.npc, r.item, r.itemx, r.itemflag, r.anim))  # +7..11
    ra.append('    dw rname%d, rdesc%d, %s, %s, %s' % (i, i, r.block, r.lblock, r.on_enter))  # +12..21
    ra.append('    dw %s' % ('rzen%d' % i if r.zen != 'msg_none' else 'msg_none'))  # +22
    ds = [tuple(d) + (0,) * (7 - len(d)) for d in r.doors] + [(255, 0, 0, 0, 0, 'msg_none', 0)] * (3 - len(r.doors))
    assert len(ds) == 3
    for (lo, hi, tgt, dx, req, msg, arr) in ds:                                     # +24, +32, +40
        ra.append('    db %d,%d,%d,%d,%d' % (lo, hi, tgt, dx, req))
        ra.append('    dw %s' % msg)
        ra.append('    db %d' % arr)
    key = names[i]
    ra.append('    dw %s' % ('cand%d' % i if CANDLE_ADDR.get(key) else '0'))        # +48
for i, key in enumerate(names):
    if CANDLE_ADDR.get(key):
        ra.append('cand%d: db %d' % (i, len(CANDLE_ADDR[key])))
        ra.append('    dw ' + ','.join('0x%04X' % a for a in CANDLE_ADDR[key]))
ra.append('fgtab:     ; castle rooms CA..CP: 2 x (col, row, w, h), col 255 = none')
for k in 'ABCDEFGHIJKLMNOP':
    fr = castle_art.fg_rects('C' + k) + [(255, 0, 0, 0)] * 2
    ra.append('    db ' + ','.join('%d,%d,%d,%d' % t for t in fr[:2]))
ra.append('RM_CAND equ 48')
ra.append('RM_PIC equ 0\nRM_ALT equ 1\nRM_ALTFLAG equ 2\nRM_LEFT equ 3\nRM_RIGHT equ 4\nRM_LREQ equ 5\nRM_RREQ equ 6')
ra.append('RM_NPC equ 7\nRM_ITEM equ 8\nRM_ITEMX equ 9\nRM_ITEMFLAG equ 10\nRM_ANIM equ 11\nRM_NAME equ 12\nRM_DESC equ 14')
ra.append('RM_BLOCK equ 16\nRM_LBLOCK equ 18\nRM_ENTER equ 20\nRM_ZEN equ 22\nRM_DOORS equ 24\nDOORSIZE equ 8\nNDOORS equ 3')
# balloons with mince pies drift across these rooms (not where something
# animates in the sky, not the gallery or the busy castle rooms)
NOBAL = {'FALLS', 'CK', 'CL', 'CM', 'CO', 'CP', 'MACHINES', 'SOAP', 'OFFICE', 'BHATCH'}
bits = [0] * ((len(rooms) + 7) // 8)
for i, r in enumerate(rooms):
    if not r.anim and names[i] not in NOBAL:
        bits[i // 8] |= 1 << (i % 8)
ra.append('SUDS_X equ %d' % SUDS_X)
# a sweet in every other room: (room, column, type)
sw = []
for i, n in enumerate(names):
    if i % 2 == 1 or n in ('CA', 'CK', 'CP', 'SPCRATER'):
        sw += [i, 5 + (i * 7) % 21, i % 5]
ra.append('sweet_tab: db ' + ','.join(map(str, sw)) + ',255')
ra.append('fl_rooms: db ' + ','.join(str(b) for b in bits))
ra.append('hook_table:')
for h in HOOKS:
    ra.append('    dw %s' % h)
ra.append('npc_table:')
for i, n in enumerate(npcs):
    ra.append('    db %d' % n.x)                                                       # +0
    ra.append('    dw spr_%s' % n.spr)                                                 # +1
    ra.append('    db %d,%d,%d,%d,%d' % (n.ink, n.want, n.give, n.flag, n.vanish))     # +3..7
    ra.append('    dw %s,%s,%s' % (n.hint, n.thanks, n.after))                         # +8,+10,+12
    ra.append('    db %d' % n.appear)                                                  # +14
    ra.append('    dw %s' % n.hook)                                                    # +15
ra.append('NPCSIZE equ 17')
ra.append('item_table:')
for n in ITEM_ORDER:
    ra.append('    dw spr_item_%s' % SPR_OF[n].lower())
    ra.append('    db %d' % ITEM_INK[n])
    ra.append('    dw %s' % ITEM_MSG[n])
ra.append('ITEMSIZE equ 5')
ITEM_NAME = {'TOKENS': 'some LAUNDRETTE TOKENS', 'SPIKEB': 'an ELECTRO PLUTONIC SPIKE', 'SPIKEC': 'an ELECTRO PLUTONIC SPIKE',
             'SPIKER': 'an ELECTRO PLUTONIC SPIKE', 'SPIKEG': 'an ELECTRO PLUTONIC SPIKE', 'TICKET': 'a TRAIN TICKET',
             'BOTTLE': 'an empty BOTTLE', 'WATER': 'a BOTTLE OF WATER', 'NEWSPAPER': 'the RADIO TIMES',
             'ZEN': 'ZEN, the magical book', 'TONGS': 'a pair of FIRE TONGS', 'PODUAL': 'the PODUAL',
             'REMOTE': 'a REMOTE CONTROL', 'JACKET': 'a SMOKING JACKET', 'PARACHUTE': 'a PARACHUTE'}
ra.append('item_names:')
for n in ITEM_ORDER:
    ra.append('    dw iname_%s' % n.lower())
ra.append('quips:')
for i in range(16):
    ra.append('    dw msg_quip%d' % i)
open(os.path.join(GEN, 'tables.asm'), 'w').write('\n'.join(ra) + '\n')
print('rooms', len(rooms), 'pics', len(PICNAMES), 'text bytes', sum(sum(len(l) + 1 for l in v) for v in strings.values()))
