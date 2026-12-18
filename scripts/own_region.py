import json, re, collections, sys
import pandas as pd
sys.argv = ["x"]
exec(open("scripts/regional.py").read().split("rows = []")[0])

AR2EN = {"تونس 1": "Tunis", "تونس 2": "Tunis", "أريانة": "Ariana", "بن عروس": "Ben Arous", "منوبة": "Manouba",
         "بنزرت": "Bizerte", "نابل 1": "Nabeul", "نابل 2": "Nabeul", "زغوان": "Zaghouan", "باجة": "Béja",
         "جندوبة": "Jendouba", "الكاف": "Le Kef", "سليانة": "Siliana", "سوسة": "Sousse", "المنستير": "Monastir",
         "المهدية": "Mahdia", "صفاقس 1": "Sfax", "صفاقس 2": "Sfax", "القيروان": "Kairouan", "القصرين": "Kasserine",
         "سيدي بوزيد": "Sidi Bouzid", "قابس": "Gabès", "مدنين": "Médenine", "تطاوين": "Tataouine", "قفصة": "Gafsa",
         "توزر": "Tozeur", "قبلي": "Kébili"}
def n(s):
    s = re.sub(r"[أإآ]", "ا", s).replace("ة", "ه").replace("ى", "ي").replace("ـ", "")
    return re.sub(r"[^\u0621-\u064A]", "", s)

members = {"ARP 2014-2019": json.load(open(f"{RAW}/members_arp1.json")),
           "ARP 2019-2024": json.load(open(f"{RAW}/members_arp2.json"))}
raw = json.load(open(f"{RAW}/members_anp_raw.json"))
anp, districts = collections.defaultdict(list), {}
for sub, items in raw.items():
    for it in items:
        dist, name = it.split("=", 1)
        name = re.sub(r"\(.*?\)|\.", "", name).strip()
        anp[AR2EN[sub]].append(name); districts[n(name)] = [d.strip() for d in re.split(r"-|–", dist) if d.strip()]
members["ANP 2023-2027"] = anp

index = {L: [(n(name), gov) for gov, names in m.items() for name in names if len(n(name)) >= 6] for L, m in members.items()}
def match(L, speaker):
    s = n(speaker.replace("السيدة", "").replace("السيد", ""))
    hits = {gov for key, gov in index[L] if key and key in s}
    return hits.pop() if len(hits) == 1 else None

stats = collections.defaultdict(collections.Counter)
dist_stats = collections.Counter()
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    L = r["legislature"]
    if r["n_words"] < 30 or NOT_DEPUTY.search(r["speaker"]):
        continue
    gov = match(L, r["speaker"])
    stats[L]["turns"] += 1
    if not gov:
        continue
    stats[L]["matched"] += 1
    t = r["text"]
    cited = {g for g, p in PAT.items() if p.search(t)}
    if cited:
        stats[L]["turns_citing_any"] += 1
        stats[L]["cites_own"] += gov in cited
        stats[L]["cites_other_only"] += gov not in cited
        stats[L]["mentions_own"] += len(PAT[gov].findall(t))
        stats[L]["mentions_all"] += sum(len(PAT[g].findall(t)) for g in cited)
    if L == "ANP 2023-2027":
        key = n(r["speaker"].replace("السيدة", "").replace("السيد", ""))
        own = next((v for k, v in districts.items() if k in key), None)
        if own:
            dist_stats["turns"] += 1
            dist_stats["own_district_named"] += any(re.search(r"(?<![\u0621-\u064A])(?:و|ب|ل|ف)?" + re.escape(d) + r"(?![\u0621-\u064A])", t) for d in own if len(d) > 2)
out = {}
for L, c in stats.items():
    out[L] = {"deputy_turns": c["turns"], "matched_turns": c["matched"], "match_rate_%": round(100 * c["matched"] / c["turns"], 1),
              "own_gov_share_of_mentions_%": round(100 * c["mentions_own"] / max(1, c["mentions_all"]), 1),
              "turns_citing_own_gov_%": round(100 * c["cites_own"] / max(1, c["matched"]), 1),
              "of_turns_citing_a_gov_own_%": round(100 * c["cites_own"] / max(1, c["turns_citing_any"]), 1)}
print(pd.DataFrame(out).T.to_string())
print("ANP districts:", dist_stats, round(100 * dist_stats["own_district_named"] / max(1, dist_stats["turns"]), 1))
json.dump({"by_leg": out, "anp_district": dict(dist_stats)}, open(f"{RAW}/own_region.json", "w"), indent=1)
