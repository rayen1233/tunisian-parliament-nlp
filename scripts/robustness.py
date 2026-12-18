import json, re, pickle, sys, collections
import numpy as np, pandas as pd
sys.argv = ["x", "40"]
exec(open("scripts/topics.py").read().split("nmf = NMF")[0])
from sklearn.decomposition import NMF
from sklearn.preprocessing import normalize

base = pickle.load(open(f"{RAW}/nmf_40.pkl", "rb"))
lab = json.load(open(f"{RAW}/labels_40.json"))
INST = {17, 28, 39, 25}; LOC = {3, 26, 21, 11, 30, 36, 24}
SUB = {int(k) for k, v in lab.items() if v["group"] == "substantive"}
Hb = normalize(base["H"])
leg = np.array([r["legislature"] for r in docs]); nw = np.array([r["n_words"] for r in docs])
LEGS = ["ARP 2014-2019", "ARP 2019-2024", "ANP 2023-2027"]

def family_shares(W, fam_of):
    sub = [k for k in range(W.shape[1]) if fam_of[k] != "drop"]
    Ws = W[:, sub]; s = Ws.sum(1, keepdims=True); s[s == 0] = 1
    Ws = Ws / s * nw[:, None]
    out = {}
    for L in LEGS:
        m = leg == L; tot = Ws[m].sum()
        out[L] = {f: round(100 * Ws[m][:, [i for i, k in enumerate(sub) if fam_of[k] == f]].sum() / tot, 1) for f in ("inst", "local")}
    return out

res = {}
for name, k, seed in (("k30", 30, 0), ("k50", 50, 0), ("k40_seed1", 40, 1)):
    m = NMF(n_components=k, init="nndsvda" if seed else "nndsvd", random_state=seed, max_iter=300)
    W = m.fit_transform(X)
    sim = normalize(m.components_) @ Hb.T
    fam_of = {}
    for j in range(k):
        b = int(sim[j].argmax())
        fam_of[j] = "drop" if b not in SUB or sim[j, b] < 0.3 else ("inst" if b in INST else "local" if b in LOC else "other")
    res[name] = family_shares(W, fam_of)
    print(name, res[name], flush=True)
json.dump(res, open(f"{RAW}/robustness_models.json", "w"), indent=1)

DICT = {"inst": "دستور الدستورية انتخابات الانتخابات الهيئة الهيئات المحكمة القضاء القضاة الأحزاب حزب الكتلة الكتل الديمقراطية الثورة الانتقال",
        "local": "المستشفى الصحة الماء المياه الطريق الطرقات النقل الحافلات المعتمدية الولاية التهيئة التطهير البيئة الأراضي الملعب الشباب"}
pats = {f: re.compile(r"(?<![\u0621-\u064A])(?:و|ب|ل|ف)?(?:" + "|".join(w.split()) + r")(?![\u0621-\u064A])") for f, w in DICT.items()}
cnt = collections.defaultdict(lambda: collections.Counter()); words = collections.Counter()
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l); words[r["legislature"]] += r["n_words"]
    for f, p in pats.items():
        cnt[f][r["legislature"]] += len(p.findall(r["text"]))
for f in DICT:
    print("dict", f, {L: round(cnt[f][L] / words[L] * 1e6) for L in LEGS})
