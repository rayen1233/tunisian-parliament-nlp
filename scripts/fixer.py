import re, itertools, math
from wordfreq import zipf_frequency

TATWEEL = "\u0640"
DIAC = re.compile(r"[\u064B-\u0652\u0670]")
SWAPS = [("ال", "لا"), ("مل", "لم"), ("أل", "لأ"), ("إل", "لإ"), ("آل", "لآ"),
         ("ألا", "الأ"), ("إلا", "الإ"), ("آلا", "الآ")]
SPECIAL = {"هللا": "الله", "باهلل": "بالله", "وهللا": "والله", "اهلل": "الله", "هلل": "لله"}
PAT = re.compile("|".join(sorted({re.escape(a) for a, _ in SWAPS}, key=len, reverse=True)))
SWAP = dict(SWAPS)
AR = re.compile(r"[\u0621-\u064A]+")

def basic_norm(t):
    return DIAC.sub("", t.replace(TATWEEL, ""))

def candidates(w, limit=6):
    spans = [(m.start(), m.end(), m.group()) for m in PAT.finditer(w)][:limit]
    out = {w}
    for mask in itertools.product([0, 1], repeat=len(spans)):
        s, last = [], 0
        for flip, (a, b, g) in zip(mask, spans):
            s.append(w[last:a]); s.append(SWAP[g] if flip else g); last = b
        s.append(w[last:])
        out.add("".join(s))
    return out

class Fixer:
    def __init__(self, ref_counts):
        self.ref = ref_counts
        self.cache, self.scache = {}, {}

    def score(self, w):
        if w not in self.scache:
            z = zipf_frequency(w, "ar")
            o = self.ref.get(w, 0)
            self.scache[w] = max(z, (math.log10(o) + 2.5) if o else 0.0)
        return self.scache[w]

    def fix_word(self, w):
        if w in self.cache:
            return self.cache[w]
        if w in SPECIAL:
            r = SPECIAL[w]
        else:
            s0 = self.score(w)
            best, bs = w, s0
            for c in candidates(w):
                sc = self.score(c)
                if sc > bs:
                    best, bs = c, sc
            r = best if bs >= s0 + 0.5 else w
        self.cache[w] = r
        return r

    def fix_line(self, line):
        toks = line.split()
        out, i = [], 0
        while i < len(toks):
            t = toks[i]
            if i + 1 < len(toks) and AR.fullmatch(t) and AR.fullmatch(toks[i + 1]) \
                    and (len(t) <= 3 or len(toks[i + 1]) <= 3):
                a, b = self.fix_word(t), self.fix_word(toks[i + 1])
                m = self.fix_word(t + toks[i + 1])
                if self.score(m) >= 3.0 and self.score(m) > min(self.score(a), self.score(b)) + 1.0:
                    out.append(m); i += 2; continue
            out.append(AR.sub(lambda mm: self.fix_word(mm.group()), t)); i += 1
        return " ".join(out)

    def fix_text(self, text):
        return "\n".join(self.fix_line(l) for l in basic_norm(text).split("\n"))
