import json, os, re, glob, collections, sys
sys.path.insert(0, os.path.dirname(__file__))
from fixer import Fixer, basic_norm

RAW = "data"
inv = {x["notice"]: x for x in json.load(open(f"{RAW}/inventory.json"))}
qual = {r["notice"]: r for r in json.load(open(f"{RAW}/quality.json"))}
LEG = {18: "ARP 2014-2019", 17: "ARP 2019-2024", 15: "ANP 2023-2027"}
AR = re.compile(r"[\u0621-\u064A]+")

def parse_date(title):
    t = title.replace("-", "/")
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", t)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.search(r"(\d{4})/(\d{1,2})/(\d{1,2})", t)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(20\d\d)", t)
    return f"{m.group(1)}-??-??" if m else None

HEADER = re.compile(r"مداو(?:ال|لا)ت مجلس نواب الشعب|^صفحة\s*\d*$|^جلسة يوم|^عدد\s*\d*$|^[\d\s\-−.،%]*$")
PUNCT = re.compile(r"[،,.:؟?!؛]")

def clean_lines(text):
    out = []
    for l in text.split("\n"):
        l = " ".join(l.split()).strip(" .،-−")
        if not l or HEADER.search(l):
            continue
        out.append(l)
    return out

def turns(lines):
    cur_speaker, buf, res = "?", [], []
    i = 0
    while i < len(lines):
        l = lines[i]
        name = None
        if l in ("السيد", "السيدة") and i + 1 < len(lines) and len(lines[i + 1].split()) <= 7 \
                and not PUNCT.search(lines[i + 1]):
            name = l + " " + lines[i + 1]; i += 1
        elif re.match(r"^(السيد|السيدة)\s", l) and len(l.split()) <= 8 and not PUNCT.search(l.split("،")[0][:-1] if "،" in l else l):
            name = l
        if name:
            if buf:
                res.append((cur_speaker, " ".join(buf)))
            cur_speaker, buf = name, []
        else:
            buf.append(l)
        i += 1
    if buf:
        res.append((cur_speaker, " ".join(buf)))
    return res

def load_ref():
    ref = collections.Counter()
    for f in glob.glob(f"{RAW}/ocr/*/*.txt"):
        ref.update(AR.findall(basic_norm(open(f, encoding="utf-8", errors="ignore").read())))
    return ref

def doc_pages(nid, fx):
    if qual[nid].get("good"):
        return [fx.fix_text(p) for p in json.load(open(f"{RAW}/text/{nid}.json"))]
    files = sorted(glob.glob(f"{RAW}/ocr/{nid}/*.txt"))
    return [basic_norm(open(f, encoding="utf-8", errors="ignore").read()) for f in files]

if __name__ == "__main__":
    only = [int(x) for x in sys.argv[1:]]
    fx = Fixer(load_ref())
    out = open(f"{RAW}/corpus_turns.jsonl", "w")
    n_turns = 0
    for nid, x in sorted(inv.items()):
        if only and nid not in only:
            continue
        if not os.path.exists(f"{RAW}/pdf/{nid}.pdf"):
            continue
        pages = doc_pages(nid, fx)
        lines = [l for p in pages[1:] for l in clean_lines(p)]
        for k, (spk, txt) in enumerate(turns(lines)):
            out.write(json.dumps({"notice": nid, "date": parse_date(x["title"]),
                                  "legislature": LEG[x["path"][0]], "title": x["title"],
                                  "source": "ocr" if not qual[nid].get("good") else "text",
                                  "turn": k, "speaker": spk, "text": txt,
                                  "n_words": len(AR.findall(txt))}, ensure_ascii=False) + "\n")
            n_turns += 1
    print("interventions:", n_turns)
