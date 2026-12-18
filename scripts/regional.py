import json, re, collections
import pandas as pd

RAW = "data"
GOV = {"Tunis": r"ولاية تونس|تونس العاصمة", "Ariana": r"أريانة|اريانة|أريانه", "Ben Arous": r"بن عروس",
       "Manouba": r"منوبة|منوبه", "Nabeul": r"نابل", "Zaghouan": r"زغوان", "Bizerte": r"بنزرت",
       "Béja": r"باجة|باجه", "Jendouba": r"جندوبة|جندوبه", "Le Kef": r"الكاف", "Siliana": r"سليانة|سليانه",
       "Sousse": r"سوسة|سوسه", "Monastir": r"المنستير", "Mahdia": r"المهدية|المهديه", "Sfax": r"صفاقس",
       "Kairouan": r"القيروان", "Kasserine": r"القصرين", "Sidi Bouzid": r"سيدي بوزيد", "Gabès": r"قابس",
       "Médenine": r"مدنين", "Tataouine": r"تطاوين", "Gafsa": r"قفصة|قفصه", "Tozeur": r"توزر",
       "Kébili": r"ولاية قبلي|بقبلي|معتمدية قبلي"}
PAT = {g: re.compile(r"(?<![\u0621-\u064A])(?:و|ب|ل|ف|وب|ول)?(?:" + p + r")(?![\u0621-\u064A])") for g, p in GOV.items()}
LOCAL = re.compile(r"(?<![\u0621-\u064A])(?:و|ب|ل|ف|وب)?(?:معتمدي[ةه]|المعتمدي[ةه]|المعتمديات|دوار|الدواوير)(?![\u0621-\u064A])")
NOT_DEPUTY = re.compile(r"وزير|وزيرة|كاتب الدولة|كاتبة الدولة|رئيس مجلس|رئيس الجلسة|النائب الأول|النائب الثاني|المقرر|مقرر|رئيس الحكومة|محافظ|رئيس اللجنة|رئيسة اللجنة|رئيس لجنة|\?")

rows = []
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    if r["n_words"] < 30 or NOT_DEPUTY.search(r["speaker"]) or not r["speaker"].startswith("السيد"):
        continue
    t = r["text"]
    govs = [g for g, p in PAT.items() if p.search(t)]
    rows.append({"leg": r["legislature"], "words": r["n_words"], "any_gov": bool(govs), "govs": govs,
                 "local_terms": len(LOCAL.findall(t))})
df = pd.DataFrame(rows)
out = df.groupby("leg").agg(turns=("words", "size"), words=("words", "sum"),
                            share_gov=("any_gov", "mean"), local_terms=("local_terms", "sum"))
out["share_gov"] = (out.share_gov * 100).round(1)
out["local_per_10k_words"] = (out.local_terms / out.words * 1e4).round(1)
print(out)

cnt = {L: collections.Counter(g for gs in df[df.leg == L].govs for g in gs) for L in df.leg.unique()}
tab = pd.DataFrame(cnt).fillna(0)
share = (tab / tab.sum() * 100).round(1)
print(share.sort_values("ARP 2014-2019", ascending=False).to_string())

print(df[df.any_gov].groupby("leg").govs.apply(lambda s: round(s.map(len).mean(), 2)))
share.to_csv(f"{RAW}/regional_share.csv"); out.to_csv(f"{RAW}/regional_summary.csv")
