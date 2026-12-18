import json, re, collections
ns = lambda s: re.sub(r"\s+", "", s)
PO = re.compile("نقط[ةه]?نظام|نقاطنظام|نقطتينظام|نقطتانظام|نقطةالنظام")
CALL = re.compile("الهدوء|الرجاءالصمت|يتوفرالنظام|يعودالنظام|عودةالنظام|نظامالجلسة|حسنسيرالجلسة|إخلالبنظام|اخلالبنظام|احترامالزملاء|احترموا")
c = collections.Counter(); s = collections.defaultdict(set)
for l in open("data/corpus_turns.jsonl"):
    r = json.loads(l); L = r["legislature"]; s[L].add(r["notice"]); t = ns(r["speaker"] + r["text"])
    c[(L, "po")] += len(PO.findall(t)); c[(L, "call")] += len(CALL.findall(t))
for L in sorted(s): print(L, len(s[L]), round(c[(L, "po")] / len(s[L]), 1), round(c[(L, "call")] / len(s[L]), 1))
B = ["ARP 2014-2019", "ARP 2019-2024"]; nb = sum(len(s[L]) for L in B)
print("before", round(sum(c[(L, "po")] for L in B) / nb, 1), round(sum(c[(L, "call")] for L in B) / nb, 1))
