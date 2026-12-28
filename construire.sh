#!/bin/sh
# Télécharge les prix poe.ninja, les contrôle et construit le site dans _site. Usage : sh construire.sh
set -e
cd "$(dirname "$0")"; rm -rf _data _boss _site; mkdir -p _data _boss/img _site/img
if sh hub/prix.sh _data | grep ECHEC; then echo "ERREUR : téléchargement poe.ninja"; exit 1; fi
python3 - <<'P'
import json,glob,os
R=json.load(open('reference.json'))   # nombre de lignes habituel de chaque fichier
for f,n in R.items():
    m=len(json.load(open('_data/'+f))['lines']);assert m>=n*.5,(f,m,n)
r=json.load(open('_data/x_Fragments.json'))['core']['rates'];assert 1<r['chaos']<1000 and 10<r['exalted']<100000,r
P
export HUB_SITE=1 DATE_PRIX="$(TZ=Europe/Paris date '+%d/%m/%Y à %H h %M')"
cp img/* _site/img/
python3 boss/build.py _data boss/portraits _boss
python3 hub/build.py _boss regex.html _data _site
python3 - <<'P'
import re,os,json
t=open('_site/index.html').read();i=t.index('"prix":[[')+7;assert len(json.JSONDecoder().raw_decode(t[i:])[0])>500
m=[x for x in set(re.findall(r'img/[a-z0-9-]+\.webp',t)) if not os.path.exists('_site/'+x)];assert not m,m
P
echo "OK prix du $DATE_PRIX"
