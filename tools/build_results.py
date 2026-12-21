#!/usr/bin/env python3
"""Join election results from three open sources into compact per-state files.
Sources (see app footer): TCPD Lok Dhaba (via albinpjames/Election-Statistics) up to May 2023,
ECI statistical reports and by-election index cards as packaged by in-rolls/eci_results (MIT) from 2022 on,
and ECI results scraped by thecont1/india-votes-data (used to cross-check winners)."""
import pandas as pd, numpy as np, json, glob, os, re, collections, sys

SRC = '/home/claude/src_data'
TC = SRC + '/Election-Statistics/Election Data/'
IV = SRC + '/india-votes-data/data/'
JD = SRC + '/janadesh/data/'
IR = SRC + '/eci_results/data/release/'
OUT = '/home/claude/mw/res'
os.makedirs(OUT, exist_ok=True)

STATES = {  # code: (name, tcpd file, janadesh slug, seats now)
 'AP': ('Andhra Pradesh', 'Andhra_Pradesh', 'andhra-pradesh', 175), 'AR': ('Arunachal Pradesh', 'Arunachal_Pradesh', 'arunachal-pradesh', 60),
 'AS': ('Assam', 'Assam', 'assam', 126), 'BR': ('Bihar', 'Bihar', 'bihar', 243), 'CG': ('Chhattisgarh', 'Chhattisgarh', 'chhattisgarh', 90),
 'DL': ('Delhi', 'Delhi', 'delhi', 70), 'GA': ('Goa', 'Goa', 'goa', 40), 'GJ': ('Gujarat', 'Gujarat', 'gujarat', 182),
 'HR': ('Haryana', 'Haryana', 'haryana', 90), 'HP': ('Himachal Pradesh', 'Himachal_Pradesh', 'himachal-pradesh', 68),
 'JK': ('Jammu & Kashmir', 'Jammu_and_Kashmir', 'jammu-kashmir', 87), 'JH': ('Jharkhand', 'Jharkhand', 'jharkhand', 81),
 'KA': ('Karnataka', 'Karnataka', 'karnataka', 224), 'KL': ('Kerala', 'Kerala', 'kerala', 140), 'MP': ('Madhya Pradesh', 'Madhya_Pradesh', 'madhya-pradesh', 230),
 'MH': ('Maharashtra', 'Maharashtra', 'maharashtra', 288), 'MN': ('Manipur', 'Manipur', 'manipur', 60), 'ML': ('Meghalaya', 'Meghalaya', 'meghalaya', 60),
 'MZ': ('Mizoram', 'Mizoram', 'mizoram', 40), 'NL': ('Nagaland', 'Nagaland', 'nagaland', 60), 'OD': ('Odisha', 'Odisha', 'odisha', 147),
 'PY': ('Puducherry', 'Puducherry', 'puducherry', 30), 'PB': ('Punjab', 'Punjab', 'punjab', 117), 'RJ': ('Rajasthan', 'Rajasthan', 'rajasthan', 200),
 'SK': ('Sikkim', 'Sikkim', 'sikkim', 32), 'TN': ('Tamil Nadu', 'Tamil_Nadu', 'tamil-nadu', 234), 'TS': ('Telangana', 'Telangana', 'telangana', 119),
 'TR': ('Tripura', 'Tripura', 'tripura', 60), 'UP': ('Uttar Pradesh', 'Uttar_Pradesh', 'uttar-pradesh', 403), 'UK': ('Uttarakhand', 'Uttarakhand', 'uttarakhand', 70),
 'WB': ('West Bengal', 'West_Bengal', 'west-bengal', 294)}
# elections fought on boundaries newer than the open map: listed, not mapped
POST = {'AS': 2026, 'JK': 2024}

TCPD_FIX = {'AAAP': 'AAP', 'ADMK': 'AIADMK', 'CPM': 'CPI(M)', 'BOPF': 'BPF', 'NPEP': 'NPP', 'JKN': 'JKNC', 'ADAL': 'AD(S)', 'NINSHAD': 'NISHAD',
            'MUL': 'IUML', 'AJSUP': 'AJSU', 'RLTP': 'RLP', 'SHS': 'SHS', 'JnP': 'JSP', 'CPI(ML)(L)': 'CPI(ML)L', 'AINRC': 'AINRC', 'HAMS': 'HAM(S)',
            'VSIP': 'VIP', 'NOTA': 'NOTA', 'None of the Above': 'NOTA', 'AIFB': 'AIFB', 'KEC(M)': 'KC(M)', 'TRS': 'TRS'}
MANUAL = {'Janata Dal (United)': 'JD(U)', 'Shiv Sena': 'SHS', 'Shiv Sena (Uddhav Balasaheb Thackrey)': 'SS(UBT)', 'Shiv Sena (Uddhav Balasaheb Thackeray)': 'SS(UBT)',
 'Jammu & Kashmir National Conference': 'JKNC', 'Jharkhand Mukti Morcha': 'JMM', 'Nationalist Democratic Progressive Party': 'NDPP',
 'Lok Janshakti Party (Ram Vilas)': 'LJP(RV)', 'Lok Janshakti Party(Ram Vilas)': 'LJP(RV)', 'Janata Dal (Secular)': 'JD(S)', 'Tipra Motha Party': 'TMP',
 'Apna Dal (Soneylal)': 'AD(S)', 'Communist Party of India (Marxist)': 'CPI(M)', 'United Democratic Party': 'UDP',
 'Nationalist Congress Party – Sharadchandra Pawar': 'NCP(SP)', 'Nationalist Congress Party - Sharadchandra Pawar': 'NCP(SP)', 'Rashtriya Lok Dal': 'RLD',
 'Naga Peoples Front': 'NPF', 'Suheldev Bharatiya Samaj Party': 'SBSP', 'Nirbal Indian Shoshit Hamara Aam Dal': 'NISHAD',
 'Hindustani Awam Morcha (Secular)': 'HAM(S)', 'Voice of the People Party': 'VPP', 'Communist Party of India (Marxist-Leninist) (Liberation)': 'CPI(ML)L',
 'Rashtriya Lok Morcha': 'RLM', 'Shiromani Akali Dal': 'SAD', 'Jammu & Kashmir Peoples Democratic Party': 'JKPDP', 'Aam Janata Unnayan party': 'AJUP',
 "People's Democratic Front": 'PDF', 'Hill State People’s Democratic Party': 'HSPDP', 'Jan Surajya Shakti': 'JSS', 'Indian National Lok Dal': 'INLD',
 'Kuki People’s Alliance': 'KPA', 'Maharashtrawadi Gomantak': 'MGP', 'Jansatta Dal Loktantrik': 'JD(L)', 'Latchiya Jananayaka Katchi (LJK)': 'LJK',
 "Indigenous People's Front of Tripura": 'IPFT', 'AJSU Party': 'AJSU', 'Jharkhand Loktantrik Krantikari Morcha': 'JLKM', 'Rashtriya Yuva Swabhiman Party': 'RYSP',
 'Peasants And Workers Party of India': 'PWPI', 'Rajarshi Shahu Vikas Aghadi': 'RSVA', 'Indian Inclusive Party': 'IIP', 'Jammu & Kashmir People Conference': 'JKPC',
 'Revolutionary Goans Party': 'RGP', 'Goa Forward Party': 'GFP', 'Independent': 'IND', 'None of the Above': 'NOTA', 'Bharatiya Janata Party': 'BJP',
 'Indian National Congress': 'INC', 'Aam Aadmi Party': 'AAP', 'Bahujan Samaj Party': 'BSP', 'Samajwadi Party': 'SP', 'Communist Party of India': 'CPI',
 'Nationalist Congress Party': 'NCP', 'Rashtriya Janata Dal': 'RJD', 'All India Majlis-E-Ittehadul Muslimeen': 'AIMIM', 'Telugu Desam': 'TDP',
 'Yuvajana Sramika Rythu Congress Party': 'YSRCP', 'Janasena Party': 'JSP', 'Biju Janata Dal': 'BJD', 'Bharat Rashtra Samithi': 'BRS',
 'Dravida Munnetra Kazhagam': 'DMK', 'All India Trinamool Congress': 'AITC', "National People's Party": 'NPP', 'Zoram People’s Movement': 'ZPM',
 'Sikkim Krantikari Morcha': 'SKM', 'Indian Union Muslim League': 'IUML', 'Revolutionary Socialist Party': 'RSP', 'Kerala Congress': 'KC', 'Kerala Congress (M)': 'KC(M)'}
ABV_FIX = {'AMMKMNKZ': 'AMMK', 'BOPF': 'BPF', 'CPM': 'CPI(M)', 'ADMK': 'AIADMK', 'AAAP': 'AAP', 'NPEP': 'NPP', 'JKN': 'JKNC', 'SHSUBT': 'SS(UBT)', 'NCPSP': 'NCP(SP)'}

FULL = {}  # abbreviation -> full party name
pt = pd.read_csv(IV + 'parties.csv')
NAME2ABV = {}
for _, r in pt.iterrows():
    a = ABV_FIX.get(str(r['abv']).strip(), str(r['abv']).strip())
    NAME2ABV[re.sub(r'\s+', ' ', str(r['name'])).strip()] = a
    FULL.setdefault(a, re.sub(r'\s+', ' ', str(r['name'])).strip())
for k, v in MANUAL.items():
    NAME2ABV[k] = v; FULL.setdefault(v, k)
FULL.update({'RD': 'Raijor Dal', 'RMPI': 'Revolutionary Marxist Party of India', 'CMPKSC': 'Communist Marxist Party Kerala State Committee', 'JKAP': 'Jammu and Kashmir Apni Party',
 'BGPM': 'Bharatiya Gorkha Prajatantrik Morcha', 'RSPS': 'Rashtriya Samaj Paksha', 'TVK': 'Tamilaga Vettri Kazhagam', 'AISF': 'All India Secular Front', 'KC(J)': 'Kerala Congress (Jacob)',
 'KC(B)': 'Kerala Congress (B)', 'HLP': 'Haryana Lokhit Party', 'JKPC': 'Jammu & Kashmir People Conference', 'KC': 'Kerala Congress', 'BRS': 'Bharat Rashtra Samithi',
 'JKNPP(I)': 'Jammu & Kashmir National Panthers Party (India)', 'SAD(A)': 'Shiromani Akali Dal (Amritsar)', 'MBT': 'Majlis Bachao Tahreek', 'INL': 'Indian National League',
 'BVA': 'Bahujan Vikas Aaghadi', 'C(S)': 'Congress (Secular)'})
FULL.update({'IND': 'Independent', 'TRS': 'Telangana Rashtra Samithi', 'JD(U)': 'Janata Dal (United)', 'JD(S)': 'Janata Dal (Secular)', 'SHS': 'Shiv Sena',
 'CPI(M)': 'Communist Party of India (Marxist)', 'SAD': 'Shiromani Akali Dal', 'AIADMK': 'All India Anna Dravida Munnetra Kazhagam', 'LJP': 'Lok Janshakti Party',
 'JVM': 'Jharkhand Vikas Morcha (Prajatantrik)', 'MNF': 'Mizo National Front', 'SDF': 'Sikkim Democratic Front', 'JKPDP': 'Jammu & Kashmir Peoples Democratic Party',
 'JKNC': 'Jammu & Kashmir National Conference', 'GGP': 'Gondvana Gantantra Party', 'BAP': 'Bharat Adivasi Party', 'RLP': 'Rashtriya Loktantrik Party',
 'PPA': "People's Party of Arunachal", 'NPF': 'Naga Peoples Front', 'AGP': 'Asom Gana Parishad', 'BPF': 'Bodoland Peoples Front', 'UPPL': 'United People’s Party, Liberal',
 'JCCJ': 'Janta Congress Chhattisgarh (J)', 'BTP': 'Bharatiya Tribal Party', 'HJCBL': 'Haryana Janhit Congress (BL)', 'JJP': 'Jannayak Janta Party',
 'MNS': 'Maharashtra Navnirman Sena', 'PMK': 'Pattali Makkal Katchi', 'DMDK': 'Desiya Murpokku Dravida Kazhagam', 'VCK': 'Viduthalai Chiruthaigal Katchi'})
unknown_names = collections.Counter()

EXTRA = {'Shiromani Akali Dal (Amritsar)(Simranjit Singh Mann)': 'SAD(A)', 'Jan Adhikar Party': 'JAP', 'Uttama Prajaakeeya Party': 'UPP',
 'Karnataka Rashtra Samithi': 'KRS', 'Bhartiya Tribal Party': 'BTP', 'Kalyana Rajya Pragathi Paksha': 'KRPP', 'Republican Party of India (A)': 'RPI(A)',
 "Hill State People's Democratic Party": 'HSPDP', 'Sarvodaya Karnataka Paksha': 'SKP', 'Sikkim Democratic Front': 'SDF', 'Zoram People’s Movement': 'ZPM',
 "United People's Party, Liberal": 'UPPL', 'Gondvana Gantantra Party': 'GGP', 'Assam Jatiya Parishad': 'AJP', 'Jan Suraaj Party': 'JSUP',
 'Aazad Samaj Party (Kanshi Ram)': 'ASP(KR)', 'Vikassheel Insaan Party': 'VIP', 'Rashtriya Lok Janshakti Party': 'RLJP', 'Peace Party': 'PECP',
 'Apna Dal (Kamerawadi)': 'AD(K)', 'Garvi Gujarat Party': 'GGJP', 'Rashtriya Devbhumi Party': 'RDP', 'Mizo National Front': 'MNF', 'Naam Tamilar Katchi': 'NTK',
 'Vanchit Bahujan Aaghadi': 'VBA', 'Maharashtra Navnirman Sena': 'MNS', 'Bharat Adivasi Party': 'BAP', 'Rashtriya Loktantrik Party': 'RLP'}
for k, v in EXTRA.items():
    NAME2ABV[k] = v; FULL.setdefault(v, k)
CODE_FIX = {'JaKP': 'JKP', 'RaLtP': 'RLP', 'CPI(Marxist)': 'CPI(M)', 'CPI(M (L)L)': 'CPI(ML)L', 'HaLP': 'HLP', 'JD(United)': 'JD(U)', 'MAG': 'MGP', 'ADS': 'AD(S)',
            'ASPKR': 'ASP(KR)', 'nan': 'UNK', 'SHSUBT': 'SS(UBT)', 'NCPSP': 'NCP(SP)',
            # labels used by the ECI-report files (in-rolls) and TCPD for parties the older rows spell differently
            'LJPRV': 'LJP(RV)', 'RSHTLKM': 'RLM', 'JPC': 'JKPC', 'KEC': 'KC', 'KEC(J)': 'KC(J)', 'KEC(B)': 'KC(B)', 'BHRTADVSIP': 'BAP', 'RSHYVSWBHM': 'RYSP',
            'JPDP': 'JKPDP', 'VOTPP': 'VPP', 'RJRD': 'RD', 'ASMJTYP': 'AJP', 'JAKAP': 'JKAP', 'JNSRJP': 'JSUP', 'JNSKJNDL': 'JD(L)', 'HALP': 'HLP', 'RMPOI': 'RMPI', 'JKNPPI': 'JKNPP(I)', 'JCC(J)': 'JCCJ'}
def squash(n): return re.sub(r"[^a-z0-9]", '', str(n).lower())
SQ = {squash(k): v for k, v in NAME2ABV.items()}
KNOWN = set(NAME2ABV.values()) | set(FULL)

def abv_from_name(n):
    n = re.sub(r'\s+', ' ', str(n)).strip()
    if n in NAME2ABV: return NAME2ABV[n]
    q = squash(n)
    if q in SQ:
        NAME2ABV[n] = SQ[q]; return SQ[q]
    unknown_names[n] += 1
    a = ''.join(w[0] for w in re.split(r'[\s\-]+', re.sub(r'[()]', ' ', n)) if w and w[0].isalpha() and w.lower() not in ('of', 'and', 'the'))
    a = a.upper()[:7] or 'OTH'
    while a in KNOWN and FULL.get(a) != n: a += '*'
    KNOWN.add(a); NAME2ABV[n] = a; SQ[q] = a; FULL.setdefault(a, n)
    return a

def norm_tcpd(p):
    p = re.sub(r'\s+', ' ', str(p)).strip()
    p = CODE_FIX.get(p, TCPD_FIX.get(p, p))
    if ' ' in p or len(p) > 9: return abv_from_name(p)
    return p

SMALL = {'of', 'and', 'the', 'alias', 'urf', 'ali', 'bin', 'de', 'da'}
def tc(s):
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = re.sub(r'\s+', ' ', str(s)).strip()
    if not s: return ''
    if s != s.upper() and s != s.lower(): return s  # already mixed case
    def w(m):
        t = m.group(0)
        if len(t) <= 2 and t.isupper() and not re.search(r'[AEIOU]', t): return t  # initials like KP, SK
        return t[0].upper() + t[1:].lower()
    out = re.sub(r"[A-Za-z]+('[A-Za-z]+)?", w, s)
    return out

def num(x, nd=None):
    try:
        if x is None or (isinstance(x, float) and np.isnan(x)): return None
        v = float(x)
        if np.isnan(v): return None
        if nd is None: return int(round(v))
        return round(v, nd)
    except Exception: return None

def norm_key(s):
    return re.sub(r'[^a-z]', '', str(s).lower().replace('(sc)', '').replace('(st)', ''))

# ------------------------------------------------------------------ TCPD
def tcpd_state(code):
    name, f, _, seats = STATES[code]
    frames = []
    if code == 'TS':
        d = pd.read_csv(TC + 'Telangana_AE.csv', low_memory=False); frames.append(d)
        a = pd.read_csv(TC + 'Andhra_Pradesh_AE.csv', low_memory=False)
        a = a[(a.Year < 2014) & (a.DelimID == 4) & (a.Constituency_No <= 119)]; frames.append(a)
    elif code == 'AP':
        a = pd.read_csv(TC + 'Andhra_Pradesh_AE.csv', low_memory=False)
        old = a[(a.Year < 2014) & (a.DelimID == 4) & (a.Constituency_No >= 120)].copy(); old['Constituency_No'] -= 119
        new = a[(a.Year >= 2014)]
        # 2014 by-polls/GE in the united numbering would exceed 175; keep only valid numbers
        new = new[new.Constituency_No <= 175]
        frames += [old, new]
    else:
        frames.append(pd.read_csv(TC + f + '_AE.csv', low_memory=False))
    d = pd.concat(frames, ignore_index=True)
    d = d[d.DelimID == 4].copy()
    d['Party'] = d.Party.map(norm_tcpd)
    return d

def election_from_rows(g, year, src, by=False, with_x=True):
    """g: candidate rows for one seat in one poll (TCPD)."""
    isn = (g.Party == 'NOTA') | g.Candidate.astype(str).str.strip().str.lower().isin(['nota', 'none of the above'])  # some by-election rows carry NOTA without a party
    nota = g[isn]
    g = g[~isn].sort_values('Votes', ascending=False)
    if not len(g): return None
    w = g.iloc[0]; r = g.iloc[1] if len(g) > 1 else None
    mo = num(w.get('month'))
    if num(w.Votes) is None:  # elected unopposed: no poll was held
        e = {'y': int(year), 's': src, 'w': [tc(w.Candidate), w.Party, None, None], 'u': 1, 'nc': 1}
        if by: e['b'] = 1
        if mo: e['mo'] = mo
        return e
    vv = num(g.Valid_Votes.iloc[0])
    tot = vv or int(g.Votes.sum())
    sh = lambda v: round(100 * v / tot, 1) if tot else None
    e = {'y': int(year), 's': src, 'w': [tc(w.Candidate), w.Party, num(w.Votes), sh(w.Votes)]}
    if by: e['b'] = 1
    if mo: e['mo'] = mo
    if r is not None:
        e['r'] = [tc(r.Candidate), r.Party, num(r.Votes), sh(r.Votes)]
        e['m'] = num(w.Votes - r.Votes); e['mp'] = round(100 * (w.Votes - r.Votes) / tot, 1) if tot else None
    e['vv'] = tot
    to = num(w.Turnout_Percentage, 1); el = num(w.Electors)
    if to: e['to'] = to
    if el: e['el'] = el
    e['nc'] = int(len(g))
    e['c'] = [[tc(x.Candidate), x.Party, num(x.Votes)] for x in (g.iloc[2:] if by else g.iloc[2:8]).itertuples()]
    if len(nota) and num(nota.Votes.iloc[0]) is not None: e['nv'] = num(nota.Votes.iloc[0])
    if with_x:
        x = {}
        if isinstance(w.get('Sex'), str) and w.get('Sex') in 'MFO': x['s'] = w.get('Sex')
        a = num(w.get('Age'))
        if a and 20 < a < 100: x['a'] = a
        if isinstance(w.get('MyNeta_education'), str): x['e'] = w.MyNeta_education
        if isinstance(w.get('TCPD_Prof_Main'), str): x['p'] = w.TCPD_Prof_Main
        if str(w.get('Incumbent')).upper() == 'TRUE': x['i'] = 1
        if str(w.get('Turncoat')).upper() == 'TRUE': x['t'] = 1
        nt = num(w.get('No_Terms'))
        if nt and nt > 0: x['n'] = nt
        if x: e['x'] = x
    return e

# ------------------------------------------------------------------ ECI reports and by-election cards (in-rolls/eci_results)
def ir_read(f):
    d = pd.read_csv(IR + f, low_memory=False); d['Party'] = d.Party.map(norm_tcpd)
    d.loc[(d.Party == 'TRS') & (d.Year >= 2023), 'Party'] = 'BRS'  # renamed in late 2022; TCPD's list keeps the old label
    return d
ir_ae = ir_read('AE_2023_2026.csv.gz'); ir_by = ir_read('AE_byelections_2022_2026.csv.gz')
cards = pd.read_csv(IR + 'byelection_cards.csv')
def why(t):
    t = str(t or '').lower()
    if re.search(r'death|died|demise|expired|passed away', t): return 'Death of the sitting member'
    if re.search(r'disqualif|convict|unseat|void|set aside', t): return 'Disqualification'
    if re.search(r'resign', t): return 'Resignation'
    if re.search(r'elected|lok sabha|parliament|vacat', t): return 'Seat vacated'
    return ''
CARD = {}
for r in cards.itertuples():
    d, m, y = str(r.Poll_Date).split('-')
    CARD[(r.election, r.State_Name, int(r.Constituency_No), int(r.Year), int(r.month))] = (f'{y}-{m}-{d}', why(r.Reason))
def ir_name(code): return STATES[code][1].replace('_and_', '_&_')
def by_from_ir(g, kind='assembly'):
    w = g.iloc[0]; y = int(w.Year)
    e = election_from_rows(g, y, 'ECI', by=True)
    if not e: return None
    dt, wy = CARD.get((kind, w.State_Name, int(w.Constituency_No), y, int(w.month)), (None, ''))
    if dt: e['dt'] = dt
    if wy: e['why'] = wy
    return e
SORTKEY = lambda e: (-e['y'], -(e.get('mo') or (12.5 if e.get('b') else 0)))

# ------------------------------------------------------------------ ECI scrape (india-votes-data)
def iv_state(code):
    out = {}
    for f in glob.glob(IV + f'csv/*Assembly-{code}.csv'):
        d = pd.read_csv(f)
        y = int(d.election_year.iloc[0])
        d['Votes'] = d.evm_votes.fillna(0) + d.postal_votes.fillna(0)
        d['Party'] = d.party.map(abv_from_name)
        out[y] = d
    return out

def election_from_iv(g, year):
    tot = int(g.Votes.sum())
    g = g[g.Party != 'NOTA'].sort_values('Votes', ascending=False)
    if not len(g) or not tot: return None
    w = g.iloc[0]; r = g.iloc[1] if len(g) > 1 else None
    sh = lambda v: round(100 * v / tot, 1)
    e = {'y': int(year), 's': 'ECI', 'w': [tc(w.candidate), w.Party, int(w.Votes), sh(w.Votes)]}
    if r is not None:
        e['r'] = [tc(r.candidate), r.Party, int(r.Votes), sh(r.Votes)]; e['m'] = int(w.Votes - r.Votes); e['mp'] = round(100 * (w.Votes - r.Votes) / tot, 1)
    e['vv'] = tot; e['nc'] = int(len(g))
    e['c'] = [[tc(x.candidate), x.Party, int(x.Votes)] for x in g.iloc[2:5].itertuples()]
    return e

# ------------------------------------------------------------------ Janadesh compilation (gap filler)
def jd_state(code, year):
    slug = STATES[code][2]
    f = JD + f'ae/{slug}/{year}.csv'
    if not os.path.exists(f): return None
    return pd.read_csv(f)

def election_from_jd(r, year):
    tot = num(r.total_votes)
    wv = num(r.winner_votes); rv = num(r.runner_up_votes)
    if not isinstance(r.winner_party, str): return None
    sh = lambda v: round(100 * v / tot, 1) if tot and v else None
    e = {'y': int(year), 's': 'JD' if r.status == 'official' else 'JDW', 'w': [tc(r.winner_name), norm_tcpd(r.winner_party), wv, sh(wv)]}
    if isinstance(r.runner_up_party, str):
        e['r'] = [tc(r.runner_up_name), norm_tcpd(r.runner_up_party), rv, sh(rv)]
        if wv and rv: e['m'] = wv - rv; e['mp'] = round(100 * (wv - rv) / tot, 1) if tot else None
    if tot: e['vv'] = tot
    return e

# ------------------------------------------------------------------ build
report = []
index = {'states': [], 'full': None}
shp = json.load(open('/home/claude/work/ac_dis.json'))
shp_names = collections.defaultdict(dict)
shp_meta = collections.defaultdict(dict)
for f in shp['features']:
    p = f['properties']
    if p['no']:
        shp_names[p['st']][p['no']] = p['nm']; shp_meta[p['st']][p['no']] = (p['dt'], p['pc'], p['pn'])

GAPS = {'AP': [2024], 'AR': [2024], 'CG': [2023], 'MP': [2023], 'MZ': [2023], 'OD': [2024], 'RJ': [2023], 'SK': [2024], 'TS': [2023]}
JD_CAT = {}

for code, (name, tf, slug, seats) in STATES.items():
    d = tcpd_state(code)
    acs = collections.defaultdict(lambda: {'h': []})
    gen_years = {}
    # general elections
    ge = d[d.Poll_No == 0]
    for y, gy in ge.groupby('Year'):
        nseat = gy.Constituency_No.nunique()
        if nseat < 0.6 * seats: continue
        for no, g in gy.groupby('Constituency_No'):
            e = election_from_rows(g, y, 'TCPD')
            if e:
                acs[int(no)]['h'].append(e)
                top = g.sort_values('Votes', ascending=False).iloc[0]
                acs[int(no)].update({'n': tc(top.Constituency_Name), 't': str(top.Constituency_Type) if isinstance(top.Constituency_Type, str) else 'GEN',
                                     'd': tc(top.District_Name) if isinstance(top.District_Name, str) else '', 'r': tc(top.Sub_Region) if isinstance(top.Sub_Region, str) else '', '_y': int(y)})
        gen_years[int(y)] = 'TCPD'
    # by-elections
    nby = 0
    for (y, mth, no), g in d[d.Poll_No > 0].groupby(['Year', d.month.fillna(0), 'Constituency_No']):
        e = election_from_rows(g, y, 'TCPD', by=True)
        if e and int(no) in acs: acs[int(no)]['h'].append(e); nby += 1
    # ECI statistical reports (in-rolls): general elections after TCPD ends
    post = None; ircheck = {}
    ig = ir_ae[ir_ae.State_Name == ir_name(code)]
    for y, gy in ig.groupby('Year'):
        y = int(y)
        if code in POST and POST[code] == y:
            rows = []
            for no, g in gy.groupby('Constituency_No'):
                e = election_from_rows(g, y, 'ECI', with_x=False)
                if e: rows.append({'no': int(no), 'n': tc(g.Constituency_Name.iloc[0]), 't': str(g.Constituency_Type.iloc[0]) if isinstance(g.Constituency_Type.iloc[0], str) else 'GEN',
                                   **{k: e[k] for k in ('w', 'r', 'm', 'mp', 'vv', 'to', 'el', 'nc', 'c', 'nv', 'mo') if k in e}})
            tally = collections.Counter(r['w'][1] for r in rows)
            post = {'y': y, 'seats': rows, 'tally': tally.most_common()}
            continue
        if y in gen_years: continue
        for no, g in gy.groupby('Constituency_No'):
            e = election_from_rows(g, y, 'ECI')
            if e:
                acs[int(no)]['h'].append(e)
                if 'n' not in acs[int(no)]: acs[int(no)].update({'n': tc(g.Constituency_Name.iloc[0]), 't': str(g.Constituency_Type.iloc[0]) if isinstance(g.Constituency_Type.iloc[0], str) else 'GEN', 'd': '', 'r': ''})
        gen_years[y] = 'ECI'; ircheck[y] = 1
    # by-elections from ECI index cards (in-rolls), March 2022 on
    ib = ir_by[ir_by.State_Name == ir_name(code)]
    nby2 = 0
    for (y, mth, no, pn), g in ib.groupby(['Year', 'month', 'Constituency_No', 'Poll_No']):
        e = by_from_ir(g)
        if not e: continue
        if int(g.DelimID.iloc[0]) == 5 and code in POST:
            if post:
                row = next((r for r in post['seats'] if r['no'] == int(no)), None)
                if row is not None: row.setdefault('by', []).append(e); nby2 += 1
            continue
        if int(no) in acs:
            if any(h.get('b') and h['y'] == e['y'] and h['w'][1] == e['w'][1] and h['w'][2] == e['w'][2] for h in acs[int(no)]['h']): continue  # already in TCPD
            acs[int(no)]['h'].append(e); nby2 += 1
    nby += nby2
    # ECI scrape: fallback and cross-check
    ivd = iv_state(code)
    cross = None
    for y, dd in sorted(ivd.items()):
        if code in POST and POST[code] == y:
            if post:
                agree = tot = 0
                for no, g in dd.groupby('constituency_no'):
                    e = election_from_iv(g, y); t = next((r for r in post['seats'] if r['no'] == int(no)), None)
                    if e and t: tot += 1; agree += (e['w'][1] == t['w'][1])
                cross = (y, agree, tot)
            continue
        if y in gen_years:  # both sources: cross-check winners, keep TCPD (it has turnout and electors)
            agree = tot = 0
            for no, g in dd.groupby('constituency_no'):
                e = election_from_iv(g, y); t = next((h for h in acs[int(no)]['h'] if h['y'] == y and not h.get('b')), None)
                if e and t:
                    tot += 1; agree += (e['w'][1] == t['w'][1])
            cross = (y, agree, tot)
            continue
        for no, g in dd.groupby('constituency_no'):
            e = election_from_iv(g, y)
            if e:
                acs[int(no)]['h'].append(e)
                if 'n' not in acs[int(no)]: acs[int(no)].update({'n': tc(g.constituency.iloc[0]), 't': 'GEN', 'd': '', 'r': ''})
        gen_years[y] = 'ECI'
    # gap filler
    for y in GAPS.get(code, []):
        if y in gen_years: continue
        jd = jd_state(code, y)
        if jd is None: continue
        for r in jd.itertuples():
            e = election_from_jd(r, y)
            if e:
                no = int(r.seat_no); acs[no]['h'].append(e)
                if 'n' not in acs[no]: acs[no].update({'n': tc(r.seat_name), 't': r.category if isinstance(r.category, str) else 'GEN', 'd': '', 'r': ''})
        gen_years[y] = 'JD' if (jd.status == 'official').all() else 'JDW'
    # tidy
    names_ok = names_tot = 0
    for no, a in acs.items():
        a['h'].sort(key=SORTKEY)
        a.pop('_y', None)
        # the newest general election keeps its top eight, by-elections keep everyone, older general elections their top four
        first = True
        for e in a['h']:
            if not e.get('b') and not first and 'c' in e: e['c'] = e['c'][:2]  # older general elections: the top four
            if not e.get('b') and first: first = False
        sm = shp_meta[code].get(no)
        if sm:
            if not a.get('d'): a['d'] = tc(sm[0].replace('*', '').strip())
            a['pc'] = tc(sm[1]); a['pn'] = sm[2]
        sn = shp_names[code].get(no)
        if sn is not None:
            names_tot += 1
            k1, k2 = norm_key(sn), norm_key(a.get('n', ''))
            if k1 and k2 and (k1[:4] == k2[:4] or k1 in k2 or k2 in k1): names_ok += 1
    years = sorted(gen_years, reverse=True)
    latest = years[0]
    tally = collections.Counter()
    for no, a in acs.items():
        e = next((h for h in a['h'] if h['y'] == latest and not h.get('b')), None)
        if e: tally[e['w'][1]] += 1
    # seats whose holder changed (or was re-elected) at a by-election after the latest general election
    bw = {}
    for no, a in acs.items():
        if a['h'] and a['h'][0].get('b') and a['h'][0]['y'] >= latest and any(h['y'] == latest and not h.get('b') for h in a['h']):
            e = a['h'][0]; bw[str(no)] = [e['w'][1], e.get('mp'), e['y']]
    if post:
        for r in post['seats']:
            if r.get('by'): r['by'].sort(key=SORTKEY)
        post['now'] = collections.Counter((r['by'][0]['w'][1] if r.get('by') else r['w'][1]) for r in post['seats']).most_common()
    missing_geo = sorted(set(acs) - set(shp_names[code]))
    missing_res = sorted(set(shp_names[code]) - set(acs))
    notes = []
    if code in POST and post:
        notes.append(f"The {post['y']} election was fought on redrawn constituencies. The open boundary file predates that redrawing, so the map shows elections up to {latest} and the {post['y']} result is given as a seat list.")
    if missing_geo:
        notes.append(f"{len(missing_geo)} seats have results but no separate boundary in the open map file (numbers {', '.join(map(str, missing_geo[:24]))}). They appear in the seat list.")
    st = {'code': code, 'name': name, 'seats': len(acs), 'years': years, 'src': {str(k): v for k, v in gen_years.items()}, 'notes': notes, 'acs': {str(k): acs[k] for k in sorted(acs)}}
    if post: st['post'] = post
    json.dump(st, open(f'{OUT}/{code}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    index['states'].append({'code': code, 'name': name, 'seats': len(acs), 'years': years, 'latest': latest, 'tally': tally.most_common(), 'post': ({'y': post['y'], 'tally': post['tally'], 'now': post['now']} if post else None), 'bw': bw,
                            'w': {str(no): [e['w'][1], e.get('mp'), a.get('n', '')] for no, a in acs.items() for e in [next((h for h in a['h'] if h['y'] == latest and not h.get('b')), None)] if e}})
    report.append((code, len(acs), years, [gen_years[y] for y in years], nby, cross, f'{names_ok}/{names_tot}', len(missing_geo), len(missing_res), tally.most_common(6), (post and post['tally'][:5])))

index['full'] = FULL
json.dump(index, open(f'{OUT}/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for r in report: print(r)
print('unknown party names:', unknown_names.most_common(40))
print('sizes', sum(os.path.getsize(f) for f in glob.glob(OUT + '/*.json')) // 1024, 'KB')
