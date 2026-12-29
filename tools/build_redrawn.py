#!/usr/bin/env python3
"""Run after build_results.py. Assam (2023) and Jammu & Kashmir (2022) were redrawn: the newest election and its
new seats become <CODE>.json, and the elections on the older seats move to <CODE>-old.json."""
import json, collections, shutil, sys, re
sys.path.insert(0, '/home/claude/work/newgeo')
from assam_districts import D as AS_D
OUT='/home/claude/mw/res/'; GEO='/home/claude/mw/geo/'; NG='/home/claude/work/newgeo/'
AS_D={**AS_D, **{n:'Tinsukia' for n in (83,84,85,86)}}
JK_D={int(k):v for k,v in json.load(open(NG+'jk_dist.json')).items()}
pc=lambda f:{x['properties']['no']:x['properties'] for x in json.load(open(NG+f))['features']}
norm=lambda s:re.sub('[^a-z]','',s.lower())
idx=json.load(open(OUT+'index.json')); idx['renum']={}
for code,dist,geo,when in(('AS',AS_D,pc('as_s.json'),2023),('JK',JK_D,pc('jk_s.json'),2022)):
    old=json.load(open(OUT+code+'.json')); post=old.pop('post',None)
    if not post: sys.exit(code+' already converted: run build_results.py first')
    y=post['y']; acs={}
    for r in post['seats']:
        g={'y':y,'s':'ECI',**{k:r[k] for k in('w','r','m','mp','vv','to','el','nc','c','nv','mo','u') if k in r}}
        acs[str(r['no'])]={'n':re.sub(r'\s*\((ST|SC)\)','',r['n']),'t':r['t'],'d':dist[r['no']],'r':'','pc':geo[r['no']]['pc'],'pn':geo[r['no']]['pn'],'h':r.get('by',[])+[g]}
    st=next(s for s in idx['states'] if s['code']==code); ot=st['tally']
    old.update(code=code+'-old',notes=[f'These elections were fought on the seats as they were before the {when} redrawing. Choose {y} for the present seats.'])
    new={'code':code,'name':old['name'],'seats':len(acs),'years':[y],'src':{str(y):'ECI'},'acs':acs,'old':{'years':old['years'],'tally':ot},
         'notes':[f"{y} was the first assembly election on the seats redrawn in {when}, so a seat here cannot be compared directly with one of the same name before. The years {', '.join(map(str,old['years']))} show the older seats on their own map."]}
    json.dump(new,open(OUT+code+'.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(old,open(OUT+code+'-old.json','w'),ensure_ascii=False,separators=(',',':'))
    t=collections.Counter(next(h for h in a['h'] if not h.get('b'))['w'][1] for a in acs.values()); assert dict(t)==dict(post['tally'])
    st.update(seats=len(acs),years=[y],latest=y,tally=t.most_common(),post=None,
      bw={n:[a['h'][0]['w'][1],a['h'][0].get('mp'),a['h'][0]['y']] for n,a in acs.items() if a['h'][0].get('b')},
      w={n:[a['h'][-1]['w'][1],a['h'][-1].get('mp'),a['n']] for n,a in acs.items()})
    nm={norm(a['n']):n for n,a in acs.items()}; idx['renum'][code]={n:nm[norm(a['n'])] for n,a in old['acs'].items() if norm(a['n']) in nm}
    print(code,len(acs),t.most_common(4),'bw',st['bw'],'carried names',len(idx['renum'][code]))
    if not __import__('os').path.exists(GEO+f'st/{code}-old.json'): shutil.move(GEO+f'st/{code}.json',GEO+f'st/{code}-old.json')
    shutil.copy(NG+code+'.json',GEO+f'st/{code}.json')
shutil.copy(NG+'india-ac.json',GEO+'india-ac.json')
json.dump(idx,open(OUT+'index.json','w'),ensure_ascii=False,separators=(',',':')); print('seats in all',sum(s['seats'] for s in idx['states']))
