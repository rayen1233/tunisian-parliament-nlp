import json, re, pickle, collections
import numpy as np, pandas as pd

RAW = "data"
NOT_DEPUTY = re.compile(r"وزير|وزيرة|كاتب الدولة|كاتبة الدولة|رئيس مجلس|رئيس الجلسة|رئيسة الجلسة|النائب الأول|النائب الثاني|المقرر|مقرر|رئيس الحكومة|محافظ|رئيس اللجنة|رئيسة اللجنة|رئيس لجنة|\?")
MINISTER = re.compile(r"وزير|وزيرة|كاتب الدولة|كاتبة الدولة|رئيس الحكومة|محافظ")
CHAIR = re.compile(r"رئيس مجلس|رئيس الجلسة|رئيسة الجلسة|النائب الأول|النائب الثاني|رئيس المجلس")
B = re.compile(r"مهمة|ميزانية\s*(?:وزارة|الدولة)|قانون\s*المالية")
Q = re.compile(r"(?:الأسئلة|أسئلة|سؤال)\s*(?:ال)?شفا[هـ]?ي|جلسة\s*حوار|حوار\s*مع\s*(?:ال)?(?:حكومة|وزير|السيد)|توجيه\s*(?:ال)?(?:أسئلة|سؤال)")

opening = collections.defaultdict(str); date = {}
words = collections.Counter()
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    n = r["notice"]; date[n] = r["date"]
    if len(opening[n]) < 2500: opening[n] += " " + r["text"]
    s = r["speaker"]
    who = "minister" if MINISTER.search(s) else "chair" if CHAIR.search(s) else "other"
    words[(r["legislature"], who)] += r["n_words"]

def stype(n):
    t = re.sub(r"\s+", " ", opening[n]); m = date[n][5:7]
    k = t.find("وذلك")
    if k >= 0:
        purpose = t[k:k + 220]
        if Q.search(purpose) or "حوار" in purpose or "أسئلة" in purpose: return "questions"
        if re.search(r"ميزانية|مهمة|قانون\s*المالية", purpose): return "budget"
        if re.search(r"مشروع|مشاريع|مقترح|النظر", purpose): return "legislative/other"
    if B.search(t) and (m in ("10", "11", "12") or "تكميلي" in t or "التعديلي" in t): return "budget"
    if Q.search(t): return "questions"
    return "legislative/other"
types = {n: stype(n) for n in opening}

d = pickle.load(open(f"{RAW}/nmf_40.pkl", "rb")); lab = json.load(open(f"{RAW}/labels_40.json"))
keep = [int(k) for k, v in lab.items() if v["group"] == "substantive"]
INST = [17, 28, 39, 25]; LOC = [3, 26, 21, 11, 30, 36, 24]
W = d["W"][:, keep]; nw = np.array([m["n_words"] for m in d["meta"]])
Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12) * nw[:, None]
meta = pd.DataFrame(d["meta"])
meta["dep"] = ~meta["speaker"].fillna("?").str.contains(NOT_DEPUTY)
meta["stype"] = meta["notice"].map(types)
ii = [keep.index(k) for k in INST]; ll = [keep.index(k) for k in LOC]

def fam(mask):
    w = Wn[mask.values]; tot = w.sum()
    return round(100 * w[:, ii].sum() / tot, 1), round(100 * w[:, ll].sum() / tot, 1), int(mask.sum())

rows = []
LEGS = ["ARP 2014-2019", "ARP 2019-2024", "ANP 2023-2027"]
for leg in LEGS:
    L = meta["legislature"] == leg
    rows.append(("all speakers", "all sittings", leg, *fam(L)))
    rows.append(("deputies only", "all sittings", leg, *fam(L & meta.dep)))
    for st in ("budget", "questions", "legislative/other"):
        rows.append(("deputies only", st, leg, *fam(L & meta.dep & (meta.stype == st))))
out = pd.DataFrame(rows, columns=["speakers", "sittings", "legislature", "institutions", "local", "turns"])
out.to_csv(f"{RAW}/deputies_only.csv", index=False)
print(out.to_string(index=False))
print(pd.Series(types).groupby(lambda n: [r for r in [date[n]]][0]).size().head(0))
ct = collections.Counter((meta.drop_duplicates("notice").set_index("notice").loc[n, "legislature"], t) for n, t in types.items() if n in set(meta.notice))
print(sorted(ct.items()))
for leg in LEGS:
    tot = sum(v for (l, w), v in words.items() if l == leg)
    print(leg, {w: round(100 * words[(leg, w)] / tot, 1) for w in ("minister", "chair", "other")})

mix1 = ct and {t: ct[("ARP 2014-2019", t)] for t in ("budget", "questions", "legislative/other")}
s = sum(mix1.values())
rw = {}
for leg in LEGS:
    sub = out[(out.legislature == leg) & (out.speakers == "deputies only") & (out.sittings != "all sittings")].set_index("sittings")
    rw[leg] = (round(sum(sub.loc[t, "institutions"] * mix1[t] / s for t in mix1), 1), round(sum(sub.loc[t, "local"] * mix1[t] / s for t in mix1), 1))
print("reweighted to ARP I sitting mix (institutions, local):", rw)
