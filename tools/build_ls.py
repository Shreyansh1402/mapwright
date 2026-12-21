import pandas as pd, numpy as np, json, re, collections, difflib, sys
sys.argv=['x']; exec(open('build_results.py').read().split('# ------------------------------------------------------------------ build')[0])
g=json.load(open(SRC+'/maps/parliamentary-constituencies/india_pc_2019_simplified.geojson'))
ST={'Orissa':'Odisha','Andaman & Nicobar':'Andaman & Nicobar Islands','NCT OF Delhi':'Delhi','Jammu and Kashmir':'Jammu & Kashmir','Ladakh':'Jammu & Kashmir'}
def stn(s): s=str(s).replace('_',' ').strip(); return ST.get(s,s)
def nk(s): return re.sub(r'[^a-z]','',str(s).lower().replace('(sc)','').replace('(st)',''))
pcs={}; bystate=collections.defaultdict(dict)
for f in g['features']:
    p=f['properties']; st=stn(p['st_name'])
    pcs[p['pc_id']]={'n':p['pc_name'],'st':st,'no':p['pc_no'],'t':p['pc_category'] or 'GEN','h':[]}
    bystate[st][p['pc_id']]=nk(p['pc_name'])
ALIAS={'bhongir':'bhuvanagiri','nagaon':'nowgong','janjgirchampa':'janjgir','anantnagrajouri':'anantnag','belgaum':'belagavi','darrangudalguri':'mangaldoi','diphu':'autonomousdistrict','kaziranga':'kaliabor','sonitpur':'tezpur'}
def pool(st):
    if st in bystate: return bystate[st]
    if st in('Dadra & Nagar Haveli and Daman & Diu','Dadra & Nagar Haveli','Daman & Diu'): return {**bystate['Dadra & Nagar Haveli'],**bystate['Daman & Diu']}
    return {}
def find(st,name,no=None,c=None,used=()):
    c=pool(st) if c is None else c
    k=nk(name); k=ALIAS.get(k,k)
    if no is not None:
        for pid in c:
            if pcs[pid]['no']==no and pcs[pid]['st']==st: return pid
    for pid,n in c.items():
        if n==k and pid not in used: return pid
    cand={n:pid for pid,n in c.items() if pid not in used}
    m=difflib.get_close_matches(k,list(cand),1,0.72)
    return cand[m[0]] if m else None
ge=pd.read_csv(TC+'All_States_GE.csv',low_memory=False)
ge=ge[(ge.DelimID==4)&(ge.Poll_No==0)&(ge.Year.isin([2009,2014,2019]))].copy(); ge['Party']=ge.Party.map(norm_tcpd)
miss=collections.Counter()
UNITED={**bystate['Andhra Pradesh'],**bystate['Telangana']}
for (y,st,no),gg in ge.groupby(['Year','State_Name','Constituency_No']):
    s_=stn(st); nm=gg.Constituency_Name.iloc[0]
    if s_=='Andhra Pradesh' and y<=2014 and gg.Constituency_No.max()>0 and ge[(ge.Year==y)&(ge.State_Name==st)].Constituency_No.nunique()>25:
        pid=find('x',nm,None,UNITED)
    else: pid=find(s_,nm,int(no))
    if not pid: miss[(y,s_,nm)]+=1; continue
    e=election_from_rows(gg,y,'TCPD')
    if e: e['c']=e.get('c',[])[:2]; pcs[pid]['h'].append(e)  # top four
l=pd.read_csv(SRC+'/india-votes-data/archive/2024 Parliamentary Elections India.csv',sep=';')
l['Constituency']=l.Constituency.str.strip(); l['Votes']=pd.to_numeric(l.Votes.astype(str).str.replace(r'[^0-9]','',regex=True),errors='coerce').fillna(0).astype(int)
l['Party']=l.Party.map(abv_from_name)
used=set()
order=sorted(l.groupby(['State','Constituency']).groups, key=lambda t: 0 if nk(ALIAS.get(nk(t[1]),t[1])) in pool(stn(t[0])).values() else 1)
for (st,nm) in order:
    gg=l[(l.State==st)&(l.Constituency==nm)]
    pid=find(stn(st),nm,None,None,used)
    if not pid: miss[(2024,st,nm)]+=1; continue
    used.add(pid)
    tot=int(gg.Votes.sum()); gg=gg[gg.Party!='NOTA'].sort_values('Votes',ascending=False); w=gg.iloc[0]; r=gg.iloc[1] if len(gg)>1 else None
    e={'y':2024,'s':'ECI','w':[tc(w.Candidate),w.Party,int(w.Votes),round(100*w.Votes/tot,1) if tot else None]}
    if r is not None and tot: e.update({'r':[tc(r.Candidate),r.Party,int(r.Votes),round(100*r.Votes/tot,1)],'m':int(w.Votes-r.Votes),'mp':round(100*(w.Votes-r.Votes)/tot,1)})
    e['vv']=tot; e['nc']=len(gg); e['c']=[[tc(x.Candidate),x.Party,int(x.Votes)] for x in gg.iloc[2:5].itertuples()]
    pcs[pid]['h'].append(e)
# 2024 turnout, electors and winner details from ECI's statistical report (in-rolls), matched to the rows above by the winner's votes
g24=ir_read('GE_2024.csv.gz'); byv=collections.defaultdict(list)
for pid,p in pcs.items():
    e=next((e for e in p['h'] if e['y']==2024),None)
    if e: byv[e['w'][2]].append(pid)
enr=bad=0
for (st,no),gg in g24.groupby(['State_Name','Constituency_No']):
    e=election_from_rows(gg,2024,'ECI')
    c=byv.get(e['w'][2],[])
    if len(c)!=1:
        s_=stn(st.replace('_',' ')); pid=find(s_,gg.Constituency_Name.iloc[0],None)
        t1=pid and next((x for x in pcs[pid]['h'] if x['y']==2024),None)
        c=[pid] if t1 and t1['w'][1]==e['w'][1] and abs(t1['w'][2]-e['w'][2])<=max(2000,0.01*e['w'][2]) else []
    if len(c)!=1: bad+=1; print('  no 2024 match',st,no,gg.Constituency_Name.iloc[0],e['w']); continue
    t0=next(x for x in pcs[c[0]]['h'] if x['y']==2024)
    if t0['w'][1]!=e['w'][1]: print('  party differs',st,no,t0['w'],e['w'])
    for k in ('to','el','x','nv','mo'):
        if k in e: t0[k]=e[k]
    t0['c']=e.get('c',t0.get('c',[])); t0['nc']=e['nc']; enr+=1
print('2024 rows enriched',enr,'unmatched',bad)
# Lok Sabha by-elections, 2022 on (ECI index cards, in-rolls)
gb=ir_read('GE_byelections_2022_2026.csv.gz'); nb=0
for (st,y,mth,no),gg in gb.groupby(['State_Name','Year','month','Constituency_No']):
    s_=stn(st.replace('_',' ')); nm=gg.Constituency_Name.iloc[0]
    pid=find(s_,nm,None) or find(s_,nm,int(no))
    if not pid: print('  by-election not placed',st,y,nm); continue
    e=by_from_ir(gg,'lok_sabha')
    if e: pcs[pid]['h'].append(e); nb+=1; print('  by-election',y,mth,s_,pcs[pid]['n'],e['w'],e.get('dt'),e.get('why'))
print('LS by-elections',nb)
for p in pcs.values(): p['h'].sort(key=SORTKEY)
for y in (2024,2019,2014,2009):
    t=collections.Counter(e['w'][1] for p in pcs.values() for e in p['h'] if e['y']==y and not e.get('b')); print(y,sum(t.values()),t.most_common(9))
print('unmatched',dict(miss)); print('seats without four general elections',[(p['st'],p['n'],[e['y'] for e in p['h']]) for p in pcs.values() if len([e for e in p['h'] if not e.get('b')])!=4])
json.dump({'years':[2024,2019,2014,2009],'pcs':pcs,'full':FULL},open(OUT+'/LS.json','w'),ensure_ascii=False,separators=(',',':'))
