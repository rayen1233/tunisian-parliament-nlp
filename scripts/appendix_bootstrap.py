import json, pickle, re
import numpy as np, pandas as pd
RAW = "data"
d = pickle.load(open(f"{RAW}/nmf_40.pkl", "rb")); lab = json.load(open(f"{RAW}/labels_40.json"))
keep = [int(k) for k, v in lab.items() if v["group"] == "substantive"]
INST = [17, 28, 39, 25]; LOC = [3, 26, 21, 11, 30, 36, 24]
meta = pd.DataFrame(d["meta"]); nw = meta.n_words.values
W = d["W"][:, keep]; Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12) * nw[:, None]
leg = pd.read_csv(f"{RAW}/share_by_leg_40.csv", index_col=0)
LEGS = ["ARP 2014-2019", "ARP 2019-2024", "ANP 2023-2027"]

texts = {}
need = set()
rows = []
for k in keep:
    top = [d["terms"][i] for i in np.argsort(-d["H"][k])[:8]]
    j = keep.index(k)
    best = int(np.argmax(d["W"][:, k] / np.maximum(d["W"][:, keep].sum(1), 1e-12) * (nw > 80) * (nw < 400)))
    m = d["meta"][best]; need.add((m["notice"], m["turn"]))
    rows.append({"k": k, "label": lab[str(k)]["en"] if "en" in lab[str(k)] else lab[str(k)]["fr"], "fam": "Institutions" if k in INST else "Local" if k in LOC else "",
                 "top": " ".join(top), "ex": (m["notice"], m["turn"]), "date": m["date"],
                 **{L: round(leg.loc[lab[str(k)]["fr"], L], 1) if lab[str(k)]["fr"] in leg.index else None for L in LEGS}})
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    if (r["notice"], r["turn"]) in need: texts[(r["notice"], r["turn"])] = " ".join(r["text"].split())
for r in rows:
    t = texts.get(r["ex"], ""); r["example"] = " ".join(t.split()[:14]) + "…"
pd.DataFrame(rows).to_json(f"{RAW}/appendix_topics.json", orient="records", force_ascii=False)
print(leg.columns.tolist(), leg.index[:3].tolist())
for r in rows: print(r["k"], r["label"], r["fam"], r[LEGS[0]], r[LEGS[1]], r[LEGS[2]], "|", r["top"], "|", r["example"][:90])

rng = np.random.default_rng(0)
ii = [keep.index(k) for k in INST]; ll = [keep.index(k) for k in LOC]
meta["i"] = np.arange(len(meta))
out = {}
for L in LEGS:
    sub = meta[meta.legislature == L]
    groups = [g.i.values for _, g in sub.groupby("notice")]
    S = np.array([Wn[g].sum(0) for g in groups])
    res = []
    for _ in range(2000):
        s = S[rng.integers(0, len(S), len(S))].sum(0); tot = s.sum()
        res.append((100 * s[ii].sum() / tot, 100 * s[ll].sum() / tot))
    res = np.array(res); s = S.sum(0); tot = s.sum()
    out[L] = [round(100 * s[ii].sum() / tot, 1), *np.round(np.percentile(res[:, 0], [2.5, 97.5]), 1),
              round(100 * s[ll].sum() / tot, 1), *np.round(np.percentile(res[:, 1], [2.5, 97.5]), 1)]
print(out)
json.dump(out, open(f"{RAW}/bootstrap_families.json", "w"))
