import json, re, collections, pickle, sys
import numpy as np, pandas as pd
sys.argv = ["x"]
exec(open("scripts/regional.py").read().split("rows = []")[0])

FIX = {}
CNRD_CHAIR = re.compile(r"(?:رئيس|نائب|نائبة)\s*(?:رئيس\s*)?(?:ال)?مجلس\s*(?:الوطني\s*)?(?:لل|ل)?(?:جهات|أقاليم|اقاليم)")
ARP_CHAIR = re.compile(r"(?:رئيس|نائب|نائبة).{0,25}مجلس\s*نواب\s*الشعب")
PERSON = re.compile(r"^السيد[ة]?\s+\S+\s+\S+")
sess = collections.defaultdict(list); meta = {}
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    sess[r["notice"]].append(r)
    meta[r["notice"]] = FIX.get(r["notice"], r["date"])
joint = {n for n, ts in sess.items() if any(CNRD_CHAIR.search(t["speaker"]) for t in ts)}

d = pickle.load(open(f"{RAW}/nmf_40.pkl", "rb")); lab = json.load(open(f"{RAW}/labels_40.json"))
keep = [int(k) for k, v in lab.items() if v["group"] == "substantive"]
pos = {(m["notice"], m["turn"]): i for i, m in enumerate(d["meta"])}
INST = [17, 28, 39, 25]; LOCALT = [3, 26, 21, 11, 30, 36, 24]

rows = []
for n in joint:
    chair = None
    for t in sorted(sess[n], key=lambda x: x["turn"]):
        s = t["speaker"]
        if CNRD_CHAIR.search(s): chair = "CNRD"; continue
        if ARP_CHAIR.search(s): chair = "ARP"; continue
        if chair is None or NOT_DEPUTY.search(s) or not PERSON.search(s) or t["n_words"] < 30:
            continue
        rows.append({"chamber": chair, "notice": n, "turn": t["turn"], "words": t["n_words"],
                     "gov": any(p.search(t["text"]) for p in PAT.values()), "local": len(LOCAL.findall(t["text"]))})
df = pd.DataFrame(rows)
g = df.groupby("chamber").agg(turns=("words", "size"), words=("words", "sum"), mean_words=("words", "mean"),
                              share_gov=("gov", "mean"), local=("local", "sum"))
g["share_gov"] = (100 * g.share_gov).round(1); g["local_per_10k"] = (g.local / g.words * 1e4).round(1)
g["mean_words"] = g.mean_words.round(0)
print("séances communes:", len(joint)); print(g)

for ch in ("CNRD", "ARP"):
    idx = [pos[(a, b)] for a, b in zip(df[df.chamber == ch].notice, df[df.chamber == ch].turn) if (a, b) in pos]
    W = d["W"][idx][:, keep]; nw = np.array([d["meta"][i]["n_words"] for i in idx])
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-12) * nw[:, None]
    tot = W.sum(); sh = W.sum(0) / tot * 100
    s = pd.Series(sh, index=[lab[str(k)]["fr"] for k in keep]).sort_values(ascending=False)
    print(ch, "inst", round(sum(sh[keep.index(k)] for k in INST), 1), "local", round(sum(sh[keep.index(k)] for k in LOCALT), 1))
    print(s.head(6).round(1).to_string())

bud = collections.defaultdict(lambda: collections.Counter())
for n, ts in sess.items():
    dt = meta[n]
    if ts[0]["legislature"] != "ANP 2023-2027" or dt[5:7] not in ("10", "11", "12"):
        continue
    y = dt[:4]
    bud[y]["sittings"] += 1; bud[y]["joint"] += n in joint
    bud[y]["words"] += sum(t["n_words"] for t in ts)
    bud[y]["local"] += sum(len(LOCAL.findall(t["text"])) for t in ts)
for y in sorted(bud):
    b = bud[y]; print(y, dict(b), "local/10k", round(b["local"] / b["words"] * 1e4, 1))
df.to_csv(f"{RAW}/second_chamber_turns.csv", index=False)
