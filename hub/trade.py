# Liens de recherche tout prêts pour le site de trade (onglet Farm). Lit trade.json, utilisé par build.py.
# Un lien contient toute la recherche : adresse + JSON compressé (gzip, base64 pour URL). Rien n'est enregistré côté trade.
import json,re,gzip,base64
def lien(T,q):
    b=gzip.compress(json.dumps(q,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)
    return T['adresse']+base64.urlsafe_b64encode(b).decode().rstrip('=')
def mod(T,x):   # « omen>60 » : au moins 60, « rer<-28 » : au plus -28
    k,o,v=re.fullmatch(r'(\w+?)(?:([<>])(-?\d+))?',x).groups()
    return dict(id='explicit.stat_%d'%T['mods'][k],value={'min' if o=='>' else 'max':int(v)} if o else {},disabled=False)
def pseudo(k,n): return dict(id='pseudo.pseudo_number_of_'+k,value={'min':n},disabled=False)
def compte(T,g): return dict(type='count',value={'min':g[0]},filters=[mod(T,x) for x in g[1].split()],disabled=False)
def tablette(T,t,groupes):   # 10 utilisations, sans Gold, puis un Count par groupe
    q=dict(status=dict(option='securable'))
    if t: q['type']=t+' Tablet'
    q['stats']=[dict(type='and',filters=[pseudo('uses_remaining',10)]),dict(type='not',filters=[mod(T,'gold')],disabled=False)]+[compte(T,g) for g in groupes]
    q['filters']=dict(type_filters=dict(filters=dict(category=dict(option='map.tablet'),rarity=dict(option='nonunique'))))
    return lien(T,q)
def unique(T,t,nom,m):
    return lien(T,dict(status=dict(option='securable'),name=nom,type=t+' Tablet',stats=[dict(type='and',filters=[mod(T,x) for x in m.split()])]))
def waystone(T,w):   # w : filtres map_*, « affixes » = nombre de mods, « corrompue »
    f={k:{'min':v} for k,v in w.items() if k.startswith('map_')}
    r=dict(type_filters=dict(filters=dict(category=dict(option='map.waystone'))),map_filters=dict(filters=f))
    if w.get('corrompue'): r['misc_filters']=dict(filters=dict(corrupted=dict(option='true')))
    return lien(T,dict(status=dict(option='securable'),stats=[dict(type='and',filters=[pseudo('affix_mods',w['affixes'])] if w.get('affixes') else [])],filters=r))
def ajoute(farm,T):   # ajoute « trade » : [[texte du bouton, adresse], ...] aux tablettes et aux waystones
    ids={s['id'] for s in farm['strats']};assert set(T['strats'])<=ids,set(T['strats'])-ids
    for s in farm['strats']:
        d=T['strats'].get(s['id'],{});L=d.get('tab',[])
        assert len(L)<=len(s['tabs'])
        for t,l in zip(s['tabs'],L):
            t['trade']=[[n,unique(T,t['t'],t['nom'],g)] if isinstance(g,str) else [n,tablette(T,t['t'] if typ is None else typ,g)] for n,g,typ in ((x+[None])[:3] for x in l)]
        if 'way' in d: s['map']['trade']=[['Chercher cette waystone',waystone(T,d['way'])]]
