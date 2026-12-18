import json, re, collections, pandas as pd

RAW = "data"
sess = collections.defaultdict(list); meta = {}
for l in open(f"{RAW}/corpus_turns.jsonl"):
    r = json.loads(l)
    sess[r["notice"]].append((r["turn"], r["speaker"], r["text"]))
    meta[r["notice"]] = (r["legislature"], r["date"])

ns = lambda s: re.sub(r"\s+", "", s)
RESUME = re.compile(ns("استئناف الجلسة"))
SUSP = re.compile(r"(?:رفع|نرفع|ترفع|رفعت|سنرفع|سأرفع|أرفع|ارفع|تعليق|نعلق|علقت|سنعلق)(?:أشغال|أعمال)?الجلس[ةه]")
DISRUPT = re.compile("|".join(map(ns, [
    "تشويش", "فوضى", "ضجيج", "الهدوء", "الرجاء الصمت", "يتوفر النظام", "يعود النظام", "عودة النظام",
    "نظام الجلسة", "حسن سير الجلسة", "إخلال بنظام", "اخلال بنظام", "احترام الزملاء", "احترموا", "شتم", "شتائم",
    "السباب", "إهانة", "اهانة", "تهجم", "ثلب", "لا تخجلون", "عنف لفظي", "اعتداء على", "المنصة", "تلاسن",
    "مشادة", "التهريج", "الهرج"])))
QUORUM = re.compile(ns("النصاب") + "|" + ns("يستحيل علينا مواصلة") + "|" + ns("لا يمكننا مواصلة") + "|" + ns("انقضاء الأجل") + "|" + ns("الأجل القانوني") + "|" + ns("المدة القانونية") + "|" + ns("الوقت القانوني") + "|" + ns("الأمد القانوني") + "|" + "الحضور[^‖]{0,80}(?:نصفساعة|30دقيقة|ننتظر|فيانتظار|إلىحين)")
CONSULT = re.compile("|".join(map(ns, ["للتشاور", "التشاور", "رؤساء الكتل", "ندوة الرؤساء", "مكتب المجلس",
                                       "لجنة التوافقات", "التوافق", "اجتماع"])))
FAREWELL = re.compile(ns("توديع"))
DEADLINE = re.compile(ns("الأجل القانوني") + "|" + ns("انقضاء الأجل"))
SCHED = re.compile("|".join(map(ns, ["لمدة", "ونعود", "نعود", "نستأنف", "إلى حدود الساعة", "على الساعة",
                                     "استراحة", "الغداء", "الصلاة", "الإفطار", "دقائق", "دقيقة", "ساعة", "بعد الزوال",
                                     "غدا", "مساء"])))

events = []
for nid, turns in sess.items():
    turns.sort()
    full = ns("".join(f"[{s}]{t}" for _, s, t in turns))
    last = 0
    for m in RESUME.finditer(full):
        if m.start() - last < 300:
            last = m.start(); continue
        win = full[max(last, m.start() - 2500): m.start()]
        last = m.start()
        sm = list(SUSP.finditer(win))
        if sm:
            s0 = sm[-1].start()
            before, sentence = win[max(0, s0 - 700): s0], win[s0: s0 + 250]
        else:
            before, sentence = win[-700:], ""
        if DISRUPT.search(before + sentence):
            reason = "incident (candidate)"
        elif QUORUM.search(before + sentence):
            reason = "quorum"
        elif FAREWELL.search(sentence):
            reason = "minister farewell"
        elif CONSULT.search(before[-300:] + sentence):
            reason = "consultation"
        elif SCHED.search(sentence) or (not sm and SCHED.search(win[-200:])):
            reason = "scheduled break"
        else:
            reason = "no stated reason"
        lg, date = meta[nid]
        events.append({"notice": nid, "legislature": lg, "date": date, "reason": reason,
                       "announced": bool(sm), "ctx": (before + "‖" + sentence)[-650:]})

json.dump(events, open(f"{RAW}/suspensions.json", "w"), ensure_ascii=False, indent=1)
df = pd.DataFrame(events)
nsess = {lg: sum(1 for n in meta if meta[n][0] == lg) for lg in df.legislature.unique()}
tab = df.groupby(["legislature", "reason"]).size().unstack(fill_value=0)
tab["total"] = tab.sum(axis=1); tab["sessions"] = pd.Series(nsess)
print(tab.T)
