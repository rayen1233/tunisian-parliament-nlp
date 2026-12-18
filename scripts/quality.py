import json, os, re, sys, unicodedata
import pymupdf

PDF = "data/pdf"
inv = {x["notice"]: x for x in json.load(open("data/inventory.json"))}
LEG = {18: "2014-2019", 17: "2019-2024", 15: "2023-2027"}

AR = re.compile(r"[\u0621-\u064A]")
WORD = re.compile(r"[\u0621-\u064A]{2,}")

COMMON = ["في", "من", "على", "الى", "إلى", "هذا", "التي", "الذي", "أن", "مع", "السيد", "رئيس", "المجلس", "مشروع", "قانون"]

def norm(t):
    return unicodedata.normalize("NFKC", t)

rows = []
for f in sorted(os.listdir(PDF)):
    if not f.endswith(".pdf"):
        continue
    nid = int(f[:-4])
    try:
        doc = pymupdf.open(f"{PDF}/{f}")
    except Exception as e:
        rows.append({"notice": nid, "error": str(e)}); continue
    n = doc.page_count
    sample = range(min(n, 2), min(n, 8)) if n > 2 else range(n)
    txt = norm(" ".join(doc[i].get_text() for i in sample))
    words = WORD.findall(txt)
    wset = set(words)
    common_hits = sum(1 for w in COMMON if w in wset)
    imgs = sum(len(doc[i].get_images()) for i in sample)
    ar_per_page = len(AR.findall(txt)) / max(1, len(sample))
    rows.append({"notice": nid, "leg": LEG[inv[nid]["path"][0]], "pages": n,
                 "ar_chars_per_page": round(ar_per_page), "words": len(words),
                 "common_hits": common_hits, "images": imgs,
                 "good": ar_per_page > 1500 and common_hits >= 8})
json.dump(rows, open("data/quality.json", "w"), ensure_ascii=False, indent=1)

import collections
by = collections.defaultdict(list)
for r in rows:
    if "leg" in r:
        by[r["leg"]].append(r)
for leg, rs in sorted(by.items()):
    g = sum(r["good"] for r in rs)
    print(f"{leg}: {len(rs)} PDFs, {sum(r['pages'] for r in rs)} pages, texte OK: {g} ({100*g//len(rs)}%), "
          f"pages à OCR: {sum(r['pages'] for r in rs if not r['good'])}")
