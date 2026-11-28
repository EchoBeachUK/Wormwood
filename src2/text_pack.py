# Round 7: squeeze the game's text with a 128-word dictionary (bytes 128..255
# stand for common words and phrases; the printers expand them).
from collections import Counter

def choose_tokens(lines, n=128, maxlen=14):
    """lines: list of str (no newlines). Greedy: pick the substring saving most bytes, replace, repeat."""
    toks = []
    work = [[c for c in l] for l in lines]        # each item a char or a token index (int)
    for _ in range(n):
        cnt = Counter()
        for w in work:
            L = len(w)
            for i in range(L):
                if isinstance(w[i], int): continue
                s = ''
                for j in range(i, min(L, i + maxlen)):
                    if isinstance(w[j], int): break
                    s += w[j]
                    if len(s) >= 2: cnt[s] += 1
        best, bs = None, 0
        for s, c in cnt.items():
            save = c * (len(s) - 1) - (len(s) + 3)     # +1 terminator, +2 table pointer
            if save > bs: best, bs = s, save
        if not best: break
        k = len(toks); toks.append(best)
        for w in work:
            i = 0; out = []
            while i < len(w):
                if not isinstance(w[i], int) and ''.join(x if isinstance(x, str) else '\0' for x in w[i:i + len(best)]) == best:
                    out.append(k); i += len(best)
                else:
                    out.append(w[i]); i += 1
            w[:] = out
    return toks, work
