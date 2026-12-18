import json, re, collections
import numpy as np, pandas as pd

RAW = "data"
FIX = {416: "2015-08-27", 1884: "2023-05-11", 7871: "2025-07-22", 226: "2017-09-15", 245: "2018-05-08", 2886: "2015-10-01",
       3607: "2019-08-22", 3608: "2019-10-23", 7748: "2024-09-27", 7867: "2025-07-14", 8385: "2026-11-09"}
TERMS = {
    "revolution (الثورة)": r"الثور[ةه]|ثورة",
    "democracy (الديمقراطية)": r"الديمقراطي[ةه]|ديمقراطي[ةه]|الديمقراطي|ديمقراطي",
    "constitution (الدستور)": r"الدستور|دستور",
    "parties (الأحزاب)": r"الأحزاب|حزب|الحزب|أحزاب",
    "consensus (التوافق)": r"التوافق|توافق",
    "freedoms (الحريات)": r"الحريات|حريات|الحرية",
    "President of the Republic (رئيس الجمهورية)": r"رئيس الجمهوري[ةه]|سيادة الرئيس|رئيس الدول[ةه]",
    "25 July (25 جويلية)": r"25 ?جويلية|٢٥ ?جويلية",
    "17 December (17 ديسمبر)": r"17 ?ديسمبر",
    "national sovereignty (السيادة الوطنية)": r"السياد[ةه] الوطني[ةه]|السياد[ةه]",
    "corruption (الفساد)": r"الفساد|فساد",
    "speculation, monopoly (الاحتكار، المضاربة)": r"الاحتكار|احتكار|المضارب[ةه]|المضاربين|المحتكرين",
    "social role of the state (الدور الاجتماعي للدولة)": r"الدور الاجتماعي للدول[ةه]",
    "foreign interference (التدخل الأجنبي)": r"التدخل الأجنبي|الإملاءات|املاءات|صندوق النقد الدولي",
}
B = r"(?<![\u0621-\u064A])(?:و|ب|ل|ف|وال|بال|لل|فال)?(?:%s)(?![\u0621-\u064A])"
P = {k: re.compile(B % v) for k, v in TERMS.items()}

words = collections.Counter(); hits = collections.defaultdict(collections.Counter)
yw = collections.Counter(); yh = collections.defaultdict(collections.Counter)
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    d = FIX.get(r["notice"], r["date"])
    period = "before" if d < "2021-07-25" else "after"
    words[period] += r["n_words"]; yw[d[:4]] += r["n_words"]
    for k, p in P.items():
        c = len(p.findall(r["text"]))
        if c:
            hits[k][period] += c; yh[k][d[:4]] += c
rows = []
for k in TERMS:
    b = hits[k]["before"] / words["before"] * 1e4; a = hits[k]["after"] / words["after"] * 1e4
    rows.append({"term": k, "before": round(b, 2), "after": round(a, 2), "ratio": round(a / b, 2) if b else None})
df = pd.DataFrame(rows).sort_values("ratio")
print(words); print(df.to_string(index=False))
yrs = sorted(y for y in yw if y != "2014")
ydf = pd.DataFrame({k: [round(yh[k][y] / yw[y] * 1e4, 2) for y in yrs] for k in TERMS}, index=yrs)
ydf.to_csv(f"{RAW}/july25_terms_by_year.csv"); df.to_csv(f"{RAW}/july25_terms.csv", index=False)
print(ydf[["President of the Republic (رئيس الجمهورية)", "revolution (الثورة)", "democracy (الديمقراطية)", "25 July (25 جويلية)"]])
