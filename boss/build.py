# Usage : python3 -I build.py DOSSIER_DATA DOSSIER_IMG DOSSIER_SORTIE  (data = réponses JSON de poe.ninja)
import json,sys,glob,os,io,subprocess,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D,I,O=sys.argv[1:4]
P={};rates=None
def add(n,v,q,ic,kind,base=''):
    P.setdefault(n,[]).append(dict(v=v,q=q or 0,ic=ic,k=kind,b=base))
for f in sorted(glob.glob(D+'/*.json')):
    j=json.load(open(f))
    if os.path.basename(f)[0]=='x':
        if 'Fragments' in f: rates=j['core']['rates']
        m={i['id']:i for i in j['items']}
        for l in j['lines']:
            if l['id'] in m: add(m[l['id']]['name'],l['primaryValue'],l.get('volumePrimaryValue'),m[l['id']]['image'],'x')
    else:
        for l in j['lines']: add(l['name'],l['primaryValue'],l.get('listingCount'),l['icon'],'s',l.get('baseType') or '')
def price(n):
    c=[p for p in P.get(n,[]) if not p['b'].startswith(('Runemastered','Runeforged'))] or P.get(n,[])
    return min(c,key=lambda p:p['v']) if c else None
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bosses.py')).read())
DATE=os.environ.get('DATE_PRIX',DATE)   # donnée par hub/source/maj.sh
names=[]
for b in BOSSES:
    for q,n in b['cout']: names.append(n)
    for g in 'gub':
        for d in b.get(g,[]): names.append(d[0])
names+=[d[0] for d in MONDE];names=list(dict.fromkeys(names));items={};miss=[]
def get(n):
    p=price(n)
    if not p and n in ICO: p=dict(v=None,q=0,ic=ICO[n],k='s')
    if not p: return n,None,None
    c='/tmp/ic_'+hashlib.md5(p['ic'].encode()).hexdigest()
    if not os.path.exists(c) or os.path.getsize(c)<100: subprocess.run(['curl','-sf','-m','25','-o',c,p['ic']])
    try: return n,p,Image.open(c).convert('RGBA')
    except Exception: return n,p,None
with ThreadPoolExecutor(12) as ex: R=list(ex.map(get,names))
S=64;W=12;ims=[r for r in R if r[2]]
sp=Image.new('RGBA',(W*S,(len(ims)//W+1)*S),(0,0,0,0))
for i,(n,p,m) in enumerate(ims):
    bb=m.getbbox(); m=m.crop(bb) if bb else m; m.thumbnail((S-4,S-4))
    sp.paste(m,(i%W*S+(S-m.width)//2,i//W*S+(S-m.height)//2),m)
ix={r[0]:i for i,r in enumerate(ims)}
for n,p,m in R:
    if (not p or not p['v']) and n not in NONID: miss.append(n)
    u=NONID.get(n)
    items[n]=[u or (round(p['v'],5) if p and p['v'] else None), ix.get(n,-1), int(not u and bool(p) and (p['q']<30 if p['k']=='s' else p['q']<1)), ((round(p['v'],5) if p and p['v'] else 0) if u else None)]
sp.save(O+'/img/objets.webp',quality=80)
for b in BOSSES:
    for k,f in enumerate(b['img']):
        src=[x for x in glob.glob(I+'/'+f+'.*')][0]; m=Image.open(src).convert('RGBA')
        if src.endswith('png'): w,h=m.size; m=m.crop((0,int(h*.06),w,int(h*.93))); m.thumbnail((260,260))
        else:
            m=m.crop(m.getchannel('A').point(lambda a:255*(a>40)).getbbox()); m.thumbnail((400,280))
        m.save(f'{O}/img/{f}.webp',quality=80)
data=dict(rates=rates,items=items,w=W,h=sp.height//S,groupes=GROUPES,monde=MONDE,boss=BOSSES)
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modele.html')).read()
open(O+'/index.html','w').write(t.replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).replace('{{DATE}}',DATE).replace('{{N}}',str(len(BOSSES))).replace('{{TAUX}}',f"{rates['chaos']:.0f}"))
print('sans prix:',miss);print('sans icône:',[r[0] for r in R if r[1] and not r[2]]);print(len(names),'objets',len(BOSSES),'boss')
