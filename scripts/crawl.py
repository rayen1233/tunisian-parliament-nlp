import re, json, html, time, sys, urllib.parse
import requests

BASE = "https://archive.arp.tn/opac_css/index.php"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (research crawler, EPITA student project)"

def get(params):
    for k in range(4):
        try:
            r = S.get(BASE, params=params, timeout=60)
            r.raise_for_status()
            return r.text
        except Exception as e:
            print("retry", params, e, file=sys.stderr); time.sleep(3 * (k + 1))
    raise RuntimeError(params)

NOTICE = re.compile(
    r'<div id="el(\d+)Parent" class="notice-parent">.*?class=\'header_title\'>(.*?)</span>(.*?)(?=<div id="el\d+Parent"|</blockquote>)',
    re.S)

def subcats(page_html, self_id):
    ids = re.findall(r"lvl=categ_see&(?:amp;)?id=(\d+)&(?:amp;)?main=1", page_html)
    out = []
    for i in ids:
        i = int(i)
        if i != self_id and i not in out:
            out.append(i)
    return out

def crawl_cat(cid, path, seen, rows):
    if cid in seen:
        return
    seen.add(cid)
    first = get({"lvl": "categ_see", "id": cid, "main": 1})

    subs = subcats(first, cid)
    cp = 2
    while f"catpage={cp}" in first:
        h = get({"lvl": "categ_see", "id": cid, "main": 1, "catpage": cp})
        new = [s for s in subcats(h, cid) if s not in subs]
        if not new:
            break
        subs += new
        cp += 1

    m = re.search(r"nbr_lignes=(\d+)", first)
    total = int(m.group(1)) if m else None
    pages = [first]
    p = 2
    while total and p <= -(-total // 15):
        pages.append(get({"lvl": "categ_see", "id": cid, "page": p, "nbr_lignes": total, "l_typdoc": "l"}))
        p += 1
    for h in pages:
        for nid, title, rest in NOTICE.findall(h):
            link = re.search(r'href="(https?://drive\.arp\.tn/[^"]+)"', rest)
            rows.append({"notice": int(nid), "title": html.unescape(re.sub("<.*?>", "", title)).strip(),
                         "url": link.group(1) if link else None, "cat": cid, "path": path})
    print(f"cat {cid} path={path} subs={subs} notices_total={total}", file=sys.stderr)
    for s in subs:

        crawl_cat(s, path + [s], seen, rows)

if __name__ == "__main__":
    roots = [int(x) for x in sys.argv[1:]]
    rows, seen = [], {1, 5}
    for r in roots:
        crawl_cat(r, [r], seen, rows)

    uniq = {}
    for r in rows:
        uniq.setdefault(r["notice"], r)
    json.dump(list(uniq.values()), open("data/inventory.json", "w"), ensure_ascii=False, indent=1)
    print(len(uniq), "notices", file=sys.stderr)
