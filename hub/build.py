# Usage : python3 -I build.py BOSS_DIR REGEX_HTML DATA_DIR SORTIE   (lancer avant : page-boss/source/build.py)
import json,sys,os,re,glob,shutil
B,R,D,O=sys.argv[1:5];S=os.path.dirname(os.path.abspath(__file__))
def coupe(t):
    css=t[t.index('<style>')+7:t.index('</style>')];corps=t[t.index('<body>')+6:t.index('<script>')];js=t[t.index('<script>')+8:t.rindex('</script>')]
    css='\n'.join(l for l in css.strip().split('\n') if not re.match(r'(:root|\*\{|html\{|body\{|:focus-visible)',l))
    css=re.sub(r'html\{scroll-padding-top:[^}]*\}','',css).replace('100vw - 1100px','100% - 1100px')
    return css,corps.strip(),js
def un(t,a,b):
    assert a in t,a
    return t.replace(a,b)
bt=open(B+'/index.html').read();bc,bh,bj=coupe(bt);rc,rh,rj=coupe(open(R).read())
rh=un(un(rh,'id="liste"','id="rliste"'),'Regex PoE2 à copier','Regex à copier')
rh=re.sub(r'<p><a href="https://docs\.google[^<]*</a></p>','',rh).replace('État du Google Sheet le','Relevé le')
rj=un(rj,"'#liste'","'#rliste'");rj=un(rj,"document.querySelectorAll('section')","document.querySelectorAll('#v-regex section')")
rj=un(rj,"document.querySelectorAll('nav a[href","document.querySelectorAll('#sections a[href").replace(",nav a[href",",#sections a[href")
rh=un(rh,'<nav aria','<nav id="sections" aria')
rj=un(un(rj,"document.body.classList.toggle('compact'","$('#v-regex').classList.toggle('compact'"),"document.body.classList.contains('compact')","$('#v-regex').classList.contains('compact')")
rj=un(rj,"else if(h===vue)scrollTo(0,0)","");rc=un(rc,'.compact li p','&.compact li p').replace('}.compact li{','}&.compact li{')
bj=un(bj,"$('header').offsetHeight","($('#v-boss>header').offsetHeight+$('#haut').offsetHeight)")
bh=un(bh,'Boss PoE2 : drops et prix','Boss : drops et prix')
i=bj.index('const D=')+8;BD=json.JSONDecoder().raw_decode(bj[i:])[0];it=BD['items']
import unicodedata
def plie(t): return ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c))
t=max(os.path.getmtime(f) for f in glob.glob(D+'/x_*.json'))
hub=dict(contenu=json.load(open(S+'/contenu.json')),taux=BD['rates'],t=int(t*1000))
# icônes des liens, du loot de farm, des tablettes et de la waystone : une image par objet
import subprocess,io,base64
from PIL import Image
P={}
for f in glob.glob(D+'/*.json'):
    j=json.load(open(f));m={i['id']:i for i in j.get('items',[])}
    for l in j['lines']:
        n=l.get('name') or m.get(l['id'],{}).get('name')
        if n and (n not in P or l['primaryValue']<P[n][0]): P[n]=(l['primaryValue'],l.get('icon') or m[l['id']]['image'])
P['Divine Orb']=(1,P['Divine Orb'][1]);farm=json.load(open(S+'/farm.json'));os.makedirs(O+'/img',exist_ok=True)
sys.path.insert(0,S);import trade;trade.ajoute(farm,json.load(open(S+'/trade.json')))   # liens vers le site de trade
def nomf(n): return 'i-'+re.sub('[^a-z0-9]+','-',plie(n)).strip('-')+'.webp'
def image(b,n):
    m=Image.open(io.BytesIO(b)).convert('RGBA');bb=m.getbbox();m=m.crop(bb) if bb else m;m.thumbnail((96,96));m.save(O+'/img/'+n,quality=85)
def icone(n,u=None):
    if not os.path.exists(O+'/img/'+nomf(n)): image(subprocess.run(['curl','-sf','-m','25',u or P[n][1]],capture_output=True,check=True).stdout,nomf(n))
    return 'img/'+nomf(n)
for l in hub['contenu']['liens']: l['ico']=icone(l['ico'])
loot={n:[P[n][0],icone(n)] for x in farm['strats'] for n in x['loot']}
W='https://web.poecdn.com/gen/image/WzI4LDE0LHsiZiI6IjJESXRlbXMvTWFwcy9FbmRnYW1lTWFwcy9FbmRnYW1lTWFwMTUiLCJ3IjoxLCJoIjoxLCJzY2FsZSI6MSwicmVhbG0iOiJwb2UyIn1d/17149586aa/EndgameMap15.png'
rt=open(R).read();RD=json.JSONDecoder().raw_decode(rt[rt.index('const DATA=')+11:])[0]
tab={}
for x in RD:
    image(base64.b64decode(x['image'].split(',')[1]),'t-'+x['nom'].lower()+'.webp')
    if x['onglet']=='tablettes': tab[x['nom']]='img/t-'+x['nom'].lower()+'.webp'
tab['Overseer']=icone('Overseer Tablet','https://web.poecdn.com/gen/image/WzI1LDE0LHsiZiI6IjJESXRlbXMvQ3VycmVuY3kvUHJlY3Vyc29yVGFibGV0cy9QcmVjdXJzb3JUYWJsZXRCb3NzIiwidyI6MSwiaCI6MSwic2NhbGUiOjEsInJlYWxtIjoicG9lMiJ9XQ/6a422fabb8/PrecursorTabletBoss.png')
UT={l['name'] for l in json.load(open(D+'/s_UniqueTablets.json'))['lines']}   # tablettes uniques citées dans les stratégies
uni={n:[P[n][0],icone(n)] for x in farm['strats'] for t in x['tabs'] for n in [t.get('nom')] if n in UT}
MA={n:('img/m-'+n.lower()+'.webp' if os.path.exists(O+'/img/m-'+n.lower()+'.webp') else '') for n in ('Jado','Doryani','Hilda')}   # portraits des Masters
hub['farm']=dict(farm,masters=MA,loot=loot,tab=tab,uni=uni,way=icone('Waystone',W));hub['nav']=dict(accueil=icone('Mirror of Kalandra'),regex='img/t-ruby.webp',boss='img/atziri-the-red-queen.webp',farm=hub['farm']['way'])
# accueil : tous les prix (échange : tout ; uniques : 1 c et plus, 5 annonces et plus) et une planche d'icônes img/tout.webp
import hashlib
from concurrent.futures import ThreadPoolExecutor
Q={}
for f in sorted(glob.glob(D+'/*.json')):
    j=json.load(open(f));m={i['id']:i for i in j.get('items',[])};uq=os.path.basename(f)[0]=='s'
    for l in j['lines']:
        n=l.get('name') or m[l['id']]['name'];v=l['primaryValue'];s=l.get('sparkline') or l.get('sparkLine') or {}
        if uq and (l.get('listingCount',99)<5 or max(v,(it.get(n) or [0])[0] or 0)*BD['rates']['chaos']<1) or n in Q and Q[n][1]<=v: continue
        Q[n]=[n,v,s.get('totalChange'),l.get('icon') or m[l['id']]['image'],0]
for n,(v,*r) in it.items():
    if n in Q and v: Q[n][1]=v
    if n in Q and len(r)>2 and r[2] is not None: Q[n][4]=1
def vign(x):
    os.makedirs('/tmp/ic',exist_ok=True);c='/tmp/ic/'+hashlib.md5(x[3].encode()).hexdigest()
    if not os.path.exists(c): subprocess.run(['curl','-sf','-m','20','-o',c,x[3]])
    try: m=Image.open(c).convert('RGBA');bb=m.getbbox();m=m.crop(bb) if bb else m;m.thumbnail((52,52));return m
    except Exception: return None
L=sorted(Q.values(),key=lambda x:-x[1])
with ThreadPoolExecutor(8) as ex: ims=list(ex.map(vign,L))
sp=Image.new('RGBA',(24*56,(len(L)//24+1)*56));k=0
for x,m in zip(L,ims):
    x[3]=-1
    if m: sp.paste(m,(k%24*56+(56-m.width)//2,k//24*56+(56-m.height)//2),m);x[3]=k;k+=1
sp.save(O+'/img/tout.webp',quality=72);hub['prix']=[[n,round(v,5),None if p is None else round(p),i,z] for n,v,p,i,z in L]
for n in ('Divine Orb','Chaos Orb','Exalted Orb'): icone(n)
print([n for n in hub['contenu']['prix'] if n not in Q],'absents',len(L),'prix',k,'icônes')
# aide-mémoire (memo.json, fabriqué par memo.py) ; image de chaque type = un unique de ce type
memo=json.load(open(S+'/memo.json'))
def exemple(t):
    f='i-type-'+re.sub('[^a-z]+','-',t.lower())+'.webp'
    if os.path.exists(O+'/img/'+f): return 'img/'+f
    b=typ.get(t)
    if not b: return ''
    image(subprocess.run(['curl','-sf','-m','25',b],capture_output=True,check=True).stdout,f);return 'img/'+f
typ=json.load(open(S+'/types.json'))
for x in memo: x['i']=exemple(x['n'])
hub['memo']=memo;hub['nav']['memo']=icone('Omen of Corruption') if 'Omen of Corruption' in P else icone('Vaal Orb')
# vrai aide-mémoire : à ne pas vendre (tiré des prix, 1 div et plus), omens et mods de map (aide.json, fabriqué par aide.py)
aide=json.load(open(S+'/aide.json'));
# les fichiers du jeu gardent des omens retirés (vu en jeu, 28/12) : seulement ceux qui s'échangent sur poe.ninja
print('omens retirés',[n for _,L in aide['omens'] for n,_ in L if n not in P]);aide['omens']=[[g,M] for g,L in aide['omens'] if (M:=[o for o in L if o[0] in P])]
V={x[0]:x[1] for x in hub['prix']};bases={}
for f in glob.glob(D+'/s_*.json'):
    for l in json.load(open(f))['lines']:
        if V.get(l['name'],0)>=1 and not re.match('Rune(mastered|forged) ',l['baseType']): bases.setdefault(l['baseType'],set()).add(l['name'])
aide['uni']=sorted(([b,sorted(n,key=lambda x:-V[x])] for b,n in bases.items()),key=lambda x:-V[x[1][0]])
aide['obj']=[]
for g,F in (('Runes et Soul Cores',('Runes','SoulCores')),('Idols',('Idols',)),('Os et Gazes d\'Abyss',('Abyss',)),('Clés et fragments de boss',('Fragments','Breach')),('Métaux et ingrédients de craft',('Currency','Forgemarks','Expedition','Delirium','Verisium')),('Lineage Gems',('LineageSupportGems',))):
    n={i['name'] for f in F for i in json.load(open(D+'/x_'+f+'.json'))['items']}
    aide['obj'].append([g,sorted((x for x in n if V.get(x,0)>=1 and x!='Divine Orb'),key=lambda x:-V[x])])
aide['chance']=[[b,n] for b,n in (('Utility Belt','Mageblood'),('Heavy Belt','Headhunter'),('Tribal Mask','The Vertex'),('Leather Vest','The Wanderer'),('Sacred Focus','Rathpith Globe'),('Silver Charm','The Fall of the Axe')) if n in V]
aide['ico']={k:icone(n) for k,n in {**{x:x for x in ('Orb of Annulment','Chaos Orb','Exalted Orb','Regal Orb','Orb of Alchemy','Orb of Chance','Divine Orb','Vaal Orb')},'Essence ou Alloy':'Essence of Horror',"Desecration (os d'Abyss)":'Ancient Jawbone'}.items() if n in P}
hub['craft']=json.load(open(S+'/tutocraft.json'));hub['nav']['craft']=icone('Fracturing Orb');hub['aide']=aide;hub['nav']['aide']=icone('Omen of Answered Prayers')
if os.environ.get('HUB_SITE'): hub['site']=1   # version GitHub Pages
hub['tuto']=json.load(open(S+'/tuto.json'));hub['nav']['tuto']=icone('Scroll of Wisdom',None)
o=open(S+'/modele.html').read()
for k,v in {'/*CSS_BOSS*/':bc,'/*CSS_REGEX*/':rc,'<!--HTML_BOSS-->':bh,'<!--HTML_REGEX-->':rh,'/*JS_BOSS*/':bj,'/*JS_REGEX*/':rj,'/*HUB*/':json.dumps(hub,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')}.items(): o=un(o,k,v)
# style Wraeclast (style.css) : couleurs fixes changées en variables, cadres dessinés en SVG, pierre faite par pierre.py
import urllib.parse
i=o.index('<style>')+7;j=o.index('</style>');c=re.sub(r'(?<![-\w])color:#1e2235','color:var(--on)',o[i:j])
for x,y in {'#1e2235':'--b1','#171a2b':'--b0','#353b58':'--b2','#2b3050':'--b2','#272c45':'--b2','#f2c14e':'--or'}.items(): c=c.replace(x,f'var({y})')
c=re.sub(r'border-radius:(5|6|8|10|12)px(?=[;}])',r'border-radius:var(--r,\1px)',c)
def svg(s): return 'url("data:image/svg+xml,'+urllib.parse.quote(s,safe="=:/ '")+'")'
cadre=svg("<svg xmlns='http://www.w3.org/2000/svg' width='60' height='60'><path fill='none' stroke='#0a0807' stroke-width='7' d='M5 5H55V55H5Z'/><path fill='none' stroke='#8f6e38' stroke-width='2' d='M3 3H57V57H3Z'/><path fill='none' stroke='#4d3c22' stroke-width='1.5' d='M8 8H52V52H8Z'/><path fill='#1a130b' stroke='#d9b469' stroke-width='1.4' d='M8 1l7 7-7 7-7-7ZM52 1l7 7-7 7-7-7ZM8 45l7 7-7 7-7-7ZM52 45l7 7-7 7-7-7Z'/><path fill='#a53a18' d='M8 5l3 3-3 3-3-3ZM52 5l3 3-3 3-3-3ZM8 49l3 3-3 3-3-3ZM52 49l3 3-3 3-3-3Z'/></svg>")
filet=svg("<svg xmlns='http://www.w3.org/2000/svg' width='200' height='14'><path d='M10 7H82M118 7H190' stroke='#7d6233' stroke-width='1.5'/><path d='M88 7h24' stroke='#c8a45c'/><path d='M100 1l6 6-6 6-6-6Z' fill='#a53a18' stroke='#d9b469'/></svg>")
o=o[:i]+c+open(S+'/style.css').read().replace('CADRE_OR',cadre).replace('FILET',filet)+o[j:]
o=un(o,'family=Alegreya+Sans','family=Cinzel:wght@600;700&family=Alegreya+SC:wght@500;700;800&family=Alegreya+Sans')
os.makedirs(O+'/img',exist_ok=True);open(O+'/index.html','w').write(o)
for f in glob.glob(B+'/img/*'): shutil.copy(f,O+'/img/')
print(len(o),'octets')
