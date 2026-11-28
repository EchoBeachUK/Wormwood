#!/usr/bin/env python3
"""Wormwood AY music: compose the songs and write gen/music_data.asm.
Tokens: C5:2 = note C, octave 5, 2 units (1 unit = 6 ticks at 50Hz)
        r:2 = rest   @n = instrument   K/S/H:2 = kick/snare/hat (drum channel)
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
CLOCK = 1773400
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
UNIT = 6

def note_num(tok):
    m = re.match(r'([A-G])(#|b)?(\d)$', tok)
    n = NAMES[m.group(1)] + (1 if m.group(2) == '#' else -1 if m.group(2) == 'b' else 0)
    return (int(m.group(3)) - 2) * 12 + n + 1          # C2 = 1

def period(n):
    f = 65.406 * 2 ** ((n - 1) / 12)
    return min(4095, round(CLOCK / (16 * f)))

def compile_ch(text, loop=True):
    out = []
    for tok in text.split():
        if tok.startswith('@'):
            out += [0xFE, int(tok[1:])]
            continue
        name, d = tok.split(':')
        d = int(float(d) * UNIT)
        while d > 0:
            dd = min(d, 250)
            if name == 'r': n = 0
            elif name in 'KSH': n = 'KSH'.index(name) + 1
            else: n = note_num(name)
            out += [n, dd]
            if name != 'r':
                name = 'r'
            d -= dd
    out.append(0xFF if loop else 0xFD)
    return out

def units(text):
    return sum(float(t.split(':')[1]) for t in text.split() if not t.startswith('@'))

def bass_pat(roots, pat):
    """roots: list of note names (oct 2/3) per bar; pat: function root->tokens"""
    return ' '.join(pat(r) for r in roots)

def up(n, semis):
    v = note_num(n) + semis - 1
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return names[v % 12] + str(v // 12 + 2)

def oompah(r):      # 8 units per bar: oom pah oom pah
    return '%s:2 %s:2 %s:2 %s:2' % (r, up(r, 16), up(r, 7), up(r, 16))

SONGS = []

# ---- 0: title, a silly Jingle Bells (traditional) --------------------------------
mel = ('@0 E5:2 E5:2 E5:4 E5:2 E5:2 E5:4 E5:2 G5:2 C5:3 D5:1 E5:8 '
       'F5:2 F5:2 F5:3 F5:1 F5:2 E5:2 E5:2 E5:1 E5:1 E5:2 D5:2 D5:2 E5:2 D5:4 @3 G5:4 @0 '
       'E5:2 E5:2 E5:4 E5:2 E5:2 E5:4 E5:2 G5:2 C5:3 D5:1 E5:8 '
       'F5:2 F5:2 F5:3 F5:1 F5:2 E5:2 E5:2 E5:1 E5:1 G5:2 G5:2 F5:2 D5:2 @3 C5:4 @0 r:4')
bass = '@1 ' + bass_pat(['C3', 'C3', 'C3', 'C3', 'F2', 'C3', 'D3', 'G2',
                         'C3', 'C3', 'C3', 'C3', 'F2', 'C3', 'G2', 'C3'], oompah)
drum = '@2 ' + ' '.join(['K:2 H:2 S:2 H:2'] * 15 + ['S:1 S:1 S:1 S:1 K:2 r:2'])
SONGS.append((mel, bass, drum))

# ---- 1: outdoors, "Wormwood's Waddle" (an oom-pah polka) -----------------------------
A = ('E5:2 G5:2 C6:3 r:1 B5:2 A5:2 G5:4 F5:2 A5:2 D6:3 r:1 C6:2 B5:2 A5:2 G5:2 '
     'E5:2 G5:2 C6:2 E6:2 D6:1 C6:1 B5:1 A5:1 G5:4 F5:2 E5:2 D5:2 B4:2 C5:4 @3 G5:2 @0 r:2 ')
Bs = ('A5:1 G#5:1 A5:2 F5:2 A5:2 G5:1 F#5:1 G5:2 E5:2 G5:2 F5:2 E5:2 D5:2 C5:2 D5:2 G4:2 B4:2 D5:2 '
      'A5:1 G#5:1 A5:2 F5:2 A5:2 G5:1 F#5:1 G5:2 E5:2 C6:2 B5:2 D6:2 G5:2 B5:2 C6:4 @3 C5:2 @0 r:2 ')
mel = '@0 ' + A + Bs
bass = '@1 ' + bass_pat(['C3', 'G2', 'D3', 'G2', 'C3', 'G2', 'G2', 'C3',
                         'F2', 'C3', 'D3', 'G2', 'F2', 'C3', 'G2', 'C3'], oompah)
drum = '@2 ' + ' '.join(['K:2 H:2 S:2 H:2'] * 7 + ['K:2 S:1 S:1 S:2 S:2'] +
                        ['K:2 H:2 S:2 H:2'] * 7 + ['S:1 S:1 S:1 S:1 S:2 K:2'])
SONGS.append((mel, bass, drum))

# ---- 2: the castle, "Creepy Castle Creep" (A minor, tiptoe staccato) ------------------
mel = ('@0 A4:2 r:2 C5:2 r:2 E5:2 D#5:2 E5:4 r:4 F5:2 E5:2 D#5:2 E5:2 r:4 '
       'A4:2 r:2 C5:2 r:2 E5:2 F5:2 G#5:4 A5:4 @3 A4:4 @0 r:8 '
       'D5:2 r:2 F5:2 r:2 A5:2 G#5:2 A5:4 r:4 G5:2 F5:2 E5:2 D5:2 r:4 '
       'C5:2 B4:2 A4:2 G#4:2 A4:2 C5:2 E5:4 @3 E4:4 @0 A4:4 r:8')
def creep(r):     # 16 units per bar
    return '%s:2 r:2 %s:2 r:2 %s:2 r:2 %s:2 r:2' % (r, up(r, 12), up(r, 7), up(r, 12))
bass = '@1 ' + bass_pat(['A2', 'F2', 'A2', 'E2', 'D3', 'D3', 'A2', 'E2'], creep)
drum = '@2 ' + ' '.join(['K:4 H:4 S:4 H:4'] * 7 + ['K:2 K:2 S:4 S:2 S:2 S:4'])
SONGS.append((mel, bass, drum))

# ---- 3: Planet Zyp, "Zyp Zap" (wobbly space arpeggios) ------------------------------------
def arp(a, b, c):
    return ' '.join('%s:1 %s:1 %s:1 %s:1' % (a, b, c, up(a, 12)) for _ in range(2))
mel = ('@4 ' + arp('C5', 'E5', 'G5') + ' ' + arp('G#4', 'C5', 'D#5') + ' ' + arp('A#4', 'D5', 'F5') + ' ' +
       arp('C5', 'E5', 'G5') + ' @3 C6:4 G5:4 E5:4 C5:4 @4 ' + arp('G#4', 'C5', 'D#5') + ' ' +
       arp('A#4', 'D5', 'F5') + ' @3 G5:4 @0 G5:2 A#5:2 @3 C6:8')
bass = '@1 ' + ' '.join('%s:6 %s:2' % (r, up(r, 12)) for r in
                        ['C3', 'G#2', 'A#2', 'C3', 'C3', 'C3', 'G#2', 'A#2', 'G2', 'C3'])
drum = '@2 ' + ' '.join(['K:2 r:2 H:2 K:2'] * 9 + ['S:2 S:2 S:2 S:2'])
SONGS.append((mel, bass, drum))

# ---- 4: you did it! (plays once) ----------------------------------------------------------
mel = '@0 C5:1 E5:1 G5:1 C6:3 r:1 G5:1 C6:4 @3 C6:4 r:2'
bass = '@1 C3:2 G2:2 C3:2 G2:2 C3:8 r:2'
drum = '@2 S:1 S:1 S:1 S:1 S:2 K:6 K:4 r:2'
SONGS.append((mel, bass, drum, False))

def build():
    out = ['; generated by gen_music.py', 'note_tab:', '    dw 0']
    for n in range(1, 73):
        out.append('    dw %d' % period(n))
    out.append('song_table:')
    for i in range(len(SONGS)):
        out.append('    dw song%d_a, song%d_b, song%d_c' % (i, i, i))
    for i, s in enumerate(SONGS):
        loop = s[3] if len(s) > 3 else True
        for ch, txt in zip('abc', s[:3]):
            b = compile_ch(txt, loop)
            out.append('song%d_%s:' % (i, ch))
            for k in range(0, len(b), 24):
                out.append('    db ' + ','.join(str(v) for v in b[k:k + 24]))
        lens = [units(t) for t in s[:3]]
        if len(set(lens)) != 1:
            print('song', i, 'channel lengths differ', lens)
    os.makedirs(os.path.join(HERE, 'gen'), exist_ok=True)
    open(os.path.join(HERE, 'gen', 'music_data.asm'), 'w').write('\n'.join(out) + '\n')

if __name__ == '__main__':
    build()
