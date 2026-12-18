import json, re, collections, pickle, sys
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

RAW = "data"
K = int(sys.argv[1]) if len(sys.argv) > 1 else 40
DATE_FIX = {8310: "2025-12-05", 8311: "2025-12-06", 8009: "2025-11-14", 8015: "2025-11-19", 416: "2015-08-27", 1884: "2023-05-11", 7871: "2025-07-22", 226: "2017-09-15", 245: "2018-05-08", 2886: "2015-10-01", 3607: "2019-08-22",
            3608: "2019-10-23", 7748: "2024-09-27", 7867: "2025-07-14", 8385: "2026-11-09"}

rows = [json.loads(l) for l in open(f"{RAW}/corpus_turns.jsonl")]
for r in rows:
    if r["notice"] in DATE_FIX:
        r["date"] = DATE_FIX[r["notice"]]
docs = [r for r in rows if r["n_words"] >= 60]
print("interventions retenues:", len(docs), "sur", len(rows), "| mots:", sum(r["n_words"] for r in docs))

AR = re.compile(r"[\u0621-\u064A]+")
def norm(w):
    w = re.sub("[أإآ]", "ا", w).replace("ى", "ي").replace("ة", "ه")
    for p in ("وبال", "وال", "بال", "فال", "كال", "لل", "ال"):
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]; break
    if w.startswith("و") and len(w) >= 5:
        w = w[1:]
    return w

STOP = set(norm(w) for w in """
في من على الى إلى عن مع هذا هذه ذلك تلك التي الذي الذين اللذين ان أن إن لا لم لن ما ماذا هل كل كان كانت يكون تكون
هو هي هم نحن انا أنا انت أنت انتم أنتم لكم لنا له لها لهم منه منها فيه فيها به بها عليه عليها اليه إليه عند بين حتى
بعد قبل ثم او أو أي اي قد لقد كما كذلك ايضا أيضا فقط اذا إذا لو لكن ولكن غير بل حول خلال لدى ليس ليست هناك هنا الان الآن
اليوم كيف لماذا متى شيء أمر بعض جميع عدد مثل نفس اكثر أكثر جدا يعني يجب يمكن نريد اريد أريد نقول قال تم وقع
شكرا السيد السيدة سيدي سيدتي الرئيس رئيس الجلسة الكلمة تفضل الزميل الزميلة الزملاء زميلي النائب النواب الحضور
المجلس مجلس نواب الشعب المحترم المحترمة الكرام السادة السيدات الوزير الوزيرة وزير وزيرة الحكومة الجهة الوطني
عليكم السلام الله الرحمان الرحيم بسم ورحمة وبركاته تحية دقيقة دقائق سؤال السؤال اجابة الإجابة الرد مداخلة
""".split())

def analyzer(text):
    toks = [norm(w) for w in AR.findall(text) if len(w) >= 3]
    return [t for t in toks if t not in STOP and len(t) >= 3]

vec = TfidfVectorizer(analyzer=analyzer, min_df=30, max_df=0.25, max_features=30000, sublinear_tf=True)
X = vec.fit_transform(r["text"] for r in docs)
print("matrice:", X.shape)
nmf = NMF(n_components=K, init="nndsvd", random_state=0, max_iter=300)
W = nmf.fit_transform(X)
H = nmf.components_
terms = np.array(vec.get_feature_names_out())

surface = collections.defaultdict(collections.Counter)
for r in docs[::10]:
    for w in AR.findall(r["text"]):
        surface[norm(w)][w] += 1
topics = []
for k in range(K):
    top = terms[np.argsort(H[k])[::-1][:15]]
    topics.append([surface[t].most_common(1)[0][0] if surface[t] else t for t in top])
    print(k, " ".join(topics[-1]))

pickle.dump({"W": W, "H": H, "terms": terms, "topics": topics,
             "meta": [{k: r[k] for k in ("notice", "date", "legislature", "speaker", "n_words", "turn")} for r in docs]},
            open(f"{RAW}/nmf_{K}.pkl", "wb"))
