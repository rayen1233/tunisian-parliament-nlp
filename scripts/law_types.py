import json,re,collections
import pandas as pd
rows=json.load(open('data/law_items.json'))
def norm(t):
    t=re.sub(r'\s+','',t); t=re.sub('[أإآ]','ا',t); t=t.replace('ة','ه').replace('ى','ي'); return t
R=[('Économie, finance, énergie','محروقات|امتياز|رخصهاستكشاف|رخصهالبحث|حقل|استغلالالمحروقات|الاكتتابفيراسمالشركه|راسمالشركه'),
   ('Social, santé, éducation','محاضن|رياضالاطفال|معوقين|اقتصادالاجتماعيوالتضامني'),
   ('Accords internationaux (hors prêts)','الاتحادالبريدي|الوثائقالمنبثقه|الاتفاقيهالدوليه|المنظمهالافريقيه|النظامالاساسيللمنظمه'),
   ('Lois de finances et budget','قانونالماليه|الماليهالتكميلي|الماليهالتعديلي|ختمالميزانيه|غلقالميزانيه|غلقميزانيه|ميزانيهالدوله|للميزانيه|مخططالتنميه|المخطط'),
   ('Prêts, garanties et emprunts','قرض|تمويل|ضمان|اكتتاب|اقتراض|هبه'),
   ('Accords internationaux (hors prêts)','اتفاق|بروتوكول|معاهده|انضمام|مذكرهتفاهم|ميثاق|اتفاقيه'),
   ('Ratification de décrets-lois','مرسوم'),
   ('Institutions, justice, élections','هيئه|محكمه|انتخاب|استفتاء|نظامالداخلي|قضاء|قضاه|جماعات|مجالسالمحليه|مجلسالاعلي|مجلسنواب|اللجانالبرلمانيه|دستور|عداله|محاماه|مكاسبوالمصالح|الاثراء|الابلاغعنالفساد|مكافحهالفساد|نفاذالي|الحقفيالنفاذ|مصالحه'),
   ('Sécurité et droit pénal','ارهاب|الامنالوطني|قواتالامن|الامنالداخلي|الامنالعام|دفاع|جيش|اسلحه|مخدرات|جزائي|عقوبات|جرائم|اتجار|حالهالطوارئ|السجون'),
   ('Économie, finance, énergie','استثمار|شركات|مؤسسات|بنوك|بنك|صرف|جباي|ضريب|اداء|معلوم|اعفاء|ديوان|صفقات|شراكه|تجاره|منافسه|اسعار|مبادره|اقتصاد|شيكات|طاقه|محروقات|مناجم|كهرباء|غاز|تامين|قطاعالخاص|منافع|ديون|تمويلالتشاركي|بورص|سوقالماليه'),
   ('Social, santé, éducation','شغل|تشغيل|اجتماعي|تقاعد|صحه|طب|ادويه|مراه|طفل|عنف|مسنين|اعاقه|تعليم|تربيه|جامع|شباب|رياضه|مناوله|سكن|مساكن|اصطياف|عمله|اجراء|نقاب'),
   ('Territoire, agriculture, transport, culture','فلاح|صيد|مياه|بيئه|غابات|اراضي|عقار|املاك|تهيئه|بناء|نقل|طرقات|موانئ|طيران|اتصال|رقمي|ثقافه|تراث|سياحه|ايداعالقانوني|بلدي|ولاي')]
def typ(s):
    for name,p in R:
        if re.search(p,s): return name
    return 'Autres'
seen={}
for r in rows:
    s=norm(r['item'])
    if re.match(r'(?:مشروع|مقترح)(?:ال)?قانون(?:الاساسي)?(?:من|\d|استئناف|كلمه|$)',s) or len(s)<30: continue
    s2=re.split(r'منالفصل|الذياحيل|معدلا',s)[0]
    key=re.sub(r'(?:مشروع|مقترح)(?:ال)?قانون|الاساسي|اساسي|يتعلق|المتعلق|ب|ال|و','',s2)[:32]
    k=(r['legislature'],key)
    if k in seen: continue
    seen[k]=dict(r,type=typ(s),norm=s)
u=list(seen.values()); json.dump(u,open('data/laws_unique.json','w'),ensure_ascii=False,indent=1)
df=pd.DataFrame(u)
tab=pd.crosstab(df.type,df.legislature)[['ARP 2014-2019','ARP 2019-2024','ANP 2023-2027']]
pd.set_option('display.width',200)
print(tab.assign(**{c+' %':(tab[c]/tab[c].sum()*100).round(0) for c in tab.columns}).to_string()); print(tab.sum().to_dict())
print(df[df.type=='Autres'].item.str[:100].to_string())
