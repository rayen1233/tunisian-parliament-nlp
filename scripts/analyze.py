import json, pickle, sys, collections
import numpy as np, pandas as pd

RAW = "data"
K = int(sys.argv[1])
d = pickle.load(open(f"{RAW}/nmf_{K}.pkl", "rb"))
labels = json.load(open(f"{RAW}/labels_{K}.json"))
W = d["W"]
meta = pd.DataFrame(d["meta"])
meta["year"] = meta["date"].str[:4].astype(int)

keep = [int(k) for k, v in labels.items() if v["group"] == "substantive"]
Wn = W[:, keep]
s = Wn.sum(1, keepdims=True); s[s == 0] = 1
Wn = Wn / s * meta["n_words"].values[:, None]
cols = [labels[str(k)]["fr"] for k in keep]
df = pd.DataFrame(Wn, columns=cols)
df["year"] = meta["year"]; df["legislature"] = meta["legislature"]

by_year = df.groupby("year")[cols].sum()
by_year = by_year.div(by_year.sum(1), axis=0) * 100
by_leg = df.groupby("legislature")[cols].sum()
by_leg = by_leg.div(by_leg.sum(1), axis=0) * 100
by_year.round(2).to_csv(f"{RAW}/share_by_year_{K}.csv")
by_leg.round(2).T.sort_values(by_leg.index[0], ascending=False).to_csv(f"{RAW}/share_by_leg_{K}.csv")
print(by_leg.round(1).T.sort_values("ARP 2014-2019", ascending=False).to_string())
