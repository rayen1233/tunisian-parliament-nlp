import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests

d = json.load(open("data/inventory.json"))
OUT = "data/pdf"
os.makedirs(OUT, exist_ok=True)

def fetch(x):
    tok = x["url"].rstrip("/").split("/s/")[-1].split("?")[0]
    path = f"{OUT}/{x['notice']}.pdf"
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return x["notice"], "skip", os.path.getsize(path)
    for k in range(4):
        try:
            r = requests.get(f"https://drive.arp.tn/public.php/dav/files/{tok}/", timeout=180)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                open(path, "wb").write(r.content)
                return x["notice"], "ok", len(r.content)
            ct = r.headers.get("content-type", "")
            if r.status_code == 200:
                open(path + ".other", "wb").write(r.content[:200000])
                return x["notice"], f"notpdf:{ct}", len(r.content)
            err = r.status_code
        except Exception as e:
            err = str(e)[:80]
        time.sleep(3 * (k + 1))
    return x["notice"], f"fail:{err}", 0

with ThreadPoolExecutor(4) as ex:
    for i, res in enumerate(ex.map(fetch, d)):
        print(i, *res, flush=True)
