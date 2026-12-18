import json, os, unicodedata
import pymupdf

RAW = "data"
q = json.load(open(f"{RAW}/quality.json"))
os.makedirs(f"{RAW}/text", exist_ok=True)
for r in q:
    if not r.get("good"):
        continue
    out = f"{RAW}/text/{r['notice']}.json"
    if os.path.exists(out):
        continue
    doc = pymupdf.open(f"{RAW}/pdf/{r['notice']}.pdf")
    pages = [unicodedata.normalize("NFKC", p.get_text(sort=False)) for p in doc]
    json.dump(pages, open(out, "w"), ensure_ascii=False)
print("ok", len(os.listdir(f"{RAW}/text")))
