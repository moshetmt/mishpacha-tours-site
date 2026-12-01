# Photo de table dressee en premiere image des cartes chalet (Moshe : la bouffe en premier). Idempotent, CSS non touche.
import re, sys, glob, os
from PIL import Image
D='img/chalet/'
MAP={'wp-ext-bleu':'wp-table-fete','courchevel-prestige-suite-vue':'courchevel-prestige-salle-a-manger',
'polaire-chalets-neige':'polaire-salle-a-manger','valthorens-exterieur-neige':'valthorens-table',
'courchevel-famille-exterieur':'courchevel-famille-salle-a-manger','les-deux-alpes-piscine-exterieur':'les-deux-alpes-piscine-salle-a-manger-vue'}
SIZE={}
for old,new in MAP.items():
    im=Image.open(D+new+'.jpg').convert('RGB'); SIZE[new]=im.size
    for w in (336,672):
        out=f'{D}min/{new}-{w}.webp'
        if os.path.exists(out): continue
        h=round(im.size[1]*w/im.size[0]); r=im.resize((w,h),Image.LANCZOS); r.save(out,'WEBP',quality=76,method=6)
PRE={'fr':'Table dressée, ','es':'Mesa puesta, ','he':'שולחן ערוך, '}
n=0
for f in glob.glob('**/index.html',recursive=True):
    if f.startswith('_'): continue
    lang=f.split('/')[0] if f.split('/')[0] in PRE else 'en'
    pre=PRE.get(lang,'Set table, ')
    s=open(f,encoding='utf-8').read(); o=s
    def carte(m):
        a=m.group(0)
        for old,new in MAP.items():
            if f'/min/{old}-672.webp' in a:
                w,h=SIZE[new]
                a=a.replace(f'/min/{old}-672.webp',f'/min/{new}-672.webp')
                t=re.search(r'<h3><a[^>]*>(.*?)</a>',a)
                alt=pre+(re.sub('<[^>]+>','',t.group(1)) if t else '')
                a=re.sub(r'(<img src="/img/chalet/min/'+re.escape(new)+r'-672\.webp") alt="[^"]*" width="\d+" height="\d+"',
                         lambda k:f'{k.group(1)} alt="{alt}" width="{w}" height="{h}"',a,count=1)
        return a
    s=re.sub(r'<article class="kwp-carte">.*?</article>',carte,s,flags=re.S)
    def aut(m):
        a=m.group(0)
        for old,new in MAP.items(): a=a.replace(f'/min/{old}-336.webp',f'/min/{new}-336.webp')
        return a
    s=re.sub(r'<a class="lc-aut".*?</a>',aut,s,flags=re.S)
    def menu(m):  # le menu garde ses vignettes d exterieur
        a=m.group(0)
        for old,new in MAP.items(): a=a.replace(f'/min/{new}-336.webp',f'/min/{old}-336.webp')
        return a
    s=re.sub(r'<a class="mt-ch-v".*?</a>',menu,s,flags=re.S)
    if s!=o: open(f,'w',encoding='utf-8',newline='').write(s); n+=1
print('pages modifiees',n)
