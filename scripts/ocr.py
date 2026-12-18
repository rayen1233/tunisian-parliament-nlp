import json, os, subprocess, sys, tempfile
from multiprocessing import Pool
import pymupdf

RAW = "data"
OUT = f"{RAW}/ocr"
q = json.load(open(f"{RAW}/quality.json"))
todo_docs = [r["notice"] for r in q if not r.get("good")]

def jobs():
    for nid in todo_docs:
        n = pymupdf.open(f"{RAW}/pdf/{nid}.pdf").page_count
        for p in range(n):
            if not os.path.exists(f"{OUT}/{nid}/{p:04d}.txt"):
                yield nid, p

def ocr(job):
    nid, p = job
    os.makedirs(f"{OUT}/{nid}", exist_ok=True)
    doc = pymupdf.open(f"{RAW}/pdf/{nid}.pdf")
    pix = doc[p].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
    with tempfile.TemporaryDirectory() as td:
        img = f"{td}/p.png"
        pix.save(img)
        env = dict(os.environ, OMP_THREAD_LIMIT="1")
        r = subprocess.run(["tesseract", img, "stdout", "-l", "ara", "--psm", "3"],
                           capture_output=True, env=env, timeout=600)
    tmp = f"{OUT}/{nid}/{p:04d}.txt.part"
    open(tmp, "wb").write(r.stdout)
    os.replace(tmp, f"{OUT}/{nid}/{p:04d}.txt")
    return nid, p

if __name__ == "__main__":
    js = list(jobs())
    print("pages restantes:", len(js), flush=True)
    with Pool(2) as pool:
        for i, (nid, p) in enumerate(pool.imap_unordered(ocr, js, chunksize=4)):
            if i % 50 == 0:
                print(i, nid, p, flush=True)
    print("FINI", flush=True)
