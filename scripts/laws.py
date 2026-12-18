import json, re, glob, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from fixer import Fixer, basic_norm
from build_corpus import load_ref

RAW = "data"
inv = {x["notice"]: x for x in json.load(open(f"{RAW}/inventory.json"))}
qual = {r["notice"]: r for r in json.load(open(f"{RAW}/quality.json"))}
LEG = {18: "ARP 2014-2019", 17: "ARP 2019-2024", 15: "ANP 2023-2027"}
fx = Fixer(load_ref())

def toc(nid):
    if qual[nid].get("good"):
        pages = json.load(open(f"{RAW}/text/{nid}.json"))[:2]
        t = " ".join(fx.fix_text(p) for p in pages)
    else:
        fs = sorted(glob.glob(f"{RAW}/ocr/{nid}/*.txt"))[:2]
        t = " ".join(basic_norm(open(f, encoding="utf-8", errors="ignore").read()) for f in fs)
    t = " ".join(t.split())
    i = t.find("رفع الجلسة")
    return t[: i if i > 0 else 4000]

ITEM = re.compile(r"((?:مشروع|مقترح)\s*(?:ال)?قانون\s*(?:ال)?(?:أساسي|اساسي)?.{10,260}?)(?=\s\d{1,2}\s?-|استئناف|\.{4}|$)")
rows = []
for nid, x in inv.items():
    if not os.path.exists(f"{RAW}/pdf/{nid}.pdf"):
        continue
    t = toc(nid)
    for m in ITEM.finditer(t):
        title = re.sub(r"[\.…]+", " ", m.group(1)).strip()
        title = " ".join(title.split())
        rows.append({"notice": nid, "legislature": LEG[x["path"][0]], "date": x["title"], "item": title})
json.dump(rows, open(f"{RAW}/law_items.json", "w"), ensure_ascii=False, indent=1)
print(len(rows))
c = collections.Counter(r["legislature"] for r in rows); print(c)
for r in rows[:: max(1, len(rows) // 25)]:
    print(r["legislature"][:13], "|", r["item"][:200])
