# -*- coding: utf-8 -*-
"""The Atlas's two lists — every machine, every company — as data and as files of the site (2 Jan 2027).

The main page's stage shows them beside the map (buttons «Machines N», «Companies N»; addresses #machines and #companies), and the
indexes of the record pages (machine/index.html, organisation/index.html) show the same lists over the whole page. One component
serves all of them: build/lists/lists.js (behaviour) with build/lists/lists.css (looks). This module computes what they show:

    lists.write(dist)      → dist/assets/lists.js (styles + behaviour), dist/assets/lists-data.js (the rows and the names)
    lists.data()           → the same data as a Python object (the indexes' static tables, the checks)

Nothing is typed by hand here: every row is computed from data/machines.json (the register of machines), data/orgs/organisations.json
(the register of organisations) and data/orgs/profiles.json (the researched facts of the companies, with their sources). The files
are deterministic: the same inputs give the same bytes.

Definitions of the derived fields (the register writes status, date, access and country as free text; the lists need classes):
  status     the first word of the register's status: DEPLOYED, DEMONSTRATED, ANNOUNCED, PLANNED, RETIRED, otherwise OTHER (today:
             «shipping», «contested») — machines_chapter.status_class, the same classes as §8
  date       the date the status rests on (launch, demonstration, announcement; of a plan, its target): the first date of the
             register's status_date, year, month and day where given — date_key(); the year alone equals machines_chapter.year_of
  access     how one can use the machine, one or more of ACCESS_CLASSES, read from the register's access text — access_classes()
  country    the register's country, split at «/» («USA/UK» is a machine of both)
  2Q error   the register's ranked two-qubit error (err_2q_median_num: a named-protocol device-level median or mean); empty when
             the register ranks none; a figure the register holds as a company claim carries a mark
  evidence   verified cells of all cells of the machine's row (cards.EVC_TIP)
An organisation is a company when its register tier is quantum-vendor, or when its profile says so; the others are laboratories,
universities and computing centres. Its machines are those of which it is a maker; who else stands at a machine, in which role, comes from
build/parties.py (data/register/machine-parties.csv), and so do the organisations that make no machine and only own, run, host or supply.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import list_words as W
import regvocab
from langs import LANGS, pick
from machines_chapter import status_class, year_of, CLAIM_FLAGS, FAMN, FAM_ORDER

HERE = os.path.join(ROOT, 'build', 'lists')
STATUS = ['DEPLOYED', 'DEMONSTRATED', 'ANNOUNCED', 'PLANNED', 'RETIRED', 'OTHER']
STATUS_N = {'DEPLOYED': ('in operation', 'в эксплуатации', 'בהפעלה'), 'DEMONSTRATED': ('demonstrated', 'продемонстрирована', 'הודגמה'),
            'ANNOUNCED': ('announced', 'анонсирована', 'הוכרזה'), 'PLANNED': ('planned', 'запланирована', 'מתוכננת'),
            'RETIRED': ('retired', 'выведена', 'הוצאה משימוש'), 'OTHER': ('other', 'прочее', 'אחר')}

# ---------- how one can use a machine
ACCESS_CLASSES = {
    'cloud': ('cloud', 'облако', 'ענן'),
    'onprem': ('on site', 'у заказчика', 'באתר הלקוח'),
    'program': ('by application', 'по заявке', 'לפי בקשה'),
    'parts': ('as components', 'компоненты', 'כרכיבים'),
    'lab': ('laboratory only', 'только в лаборатории', 'במעבדה בלבד'),
    'planned': ('not open yet', 'ещё не открыт', 'טרם נפתחה'),
    'past': ('closed', 'закрыт', 'נסגרה'),
    'unknown': ('not stated', 'не указан', 'לא צוין')}
ACCESS_DEF = {
    'cloud': ('users send jobs over the internet: a commercial, free or research cloud', 'пользователи отправляют задачи через интернет: коммерческое, бесплатное или исследовательское облако', 'משתמשים שולחים משימות דרך האינטרנט: ענן מסחרי, חינמי או מחקרי'),
    'onprem': ('sold to, or installed at, a customer or a host', 'продана заказчику или установлена на площадке заказчика либо хозяина', 'נמכרה ללקוח או מותקנת באתר של לקוח או של מארח'),
    'program': ('open to a circle: by application, national or EuroHPC allocation, test bed, partners', 'открыта кругу пользователей: по заявке, национальной квоте или квоте EuroHPC, испытательный центр, партнёры', 'פתוחה לחוג מוגדר: לפי בקשה, הקצאה לאומית או של EuroHPC, מתקן ניסוי, שותפים'),
    'parts': ('the processor is sold as a component for other builders’ systems', 'процессор продаётся как компонент для чужих систем', 'המעבד נמכר כרכיב למערכות של בונים אחרים'),
    'lab': ('only its builders use it', 'ею пользуются только её создатели', 'רק בוניה משתמשים בה'),
    'planned': ('access is announced or for sale, and not yet open', 'доступ объявлен или продаётся, но ещё не открыт', 'הגישה הוכרזה או מוצעת למכירה, וטרם נפתחה'),
    'past': ('it was open and is not any more', 'была открыта, теперь закрыта', 'הייתה פתוחה ואינה עוד'),
    'unknown': ('the sources read do not say', 'прочитанные источники об этом не говорят', 'המקורות שנקראו אינם אומרים')}
_ACC_EXACT = {   # texts the rules below would misread
    'simulator only (Leap, Sep 2026)': ['lab'],
    'on-prem at the NQCC; private-cloud access (Eaton, Aug 2026)': ['onprem', 'cloud'],
    'lab / user facility': ['lab', 'program'],
    'test environment via the Fujitsu Hybrid Quantum Computing Platform': ['cloud'],
    'offered to companies and research institutions globally from Q1 fiscal 2025': ['cloud'],
}


def access_classes(a):
    """the classes of the register's free-text access value, in the order of ACCESS_CLASSES; ['unknown'] when it says nothing"""
    t = (a or '').strip()
    if t in _ACC_EXACT: return list(_ACC_EXACT[t])
    s = t.lower(); out = []
    if s in ('', 'n/a', 'not disclosed') or s.startswith(('not stated', 'not disclosed')): return ['unknown']
    if s.startswith(('n/a (not yet', 'planned', 'orders open', 'offered to', 'select strategic', 'reservations open', 'qaas (announced', 'hub access coordinated', 'cloud (pilot)')): return ['planned']
    if s.startswith('was ') or '(historical)' in s: return ['past']
    if 'sold as components' in s: return ['parts']
    if s.startswith(('lab-only', 'lab (', 'lab;', 'lab /', 'lab +', 'none (lab)', 'not cloud-accessible')) or s == 'lab': return ['lab']
    site = s.startswith(('on-prem', 'colocation'))
    if re.search(r'cloud|qaas|qcs|braket|azure|leap|open-access|resonance|nexus', s) and (not site or re.search(r'\+ cloud|and via azure', s)): out.append('cloud')
    if re.search(r'on-prem|on-site|onsite|colocation|data-centre|commercial delivery|export sales|sold into', s): out.append('onprem')
    if re.search(r'allocation|testbed|members of|researchers|partners|academic|research access|by application|user infrastructure|competence network|invited|joint research|education|dlr qci|genci|research use', s) and not s.startswith('on-prem sold'): out.append('program')
    return out or ['unknown']


# ---------- dates and countries
_MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}


def date_key(s, last=False):
    """(year, month, day) of the first date in the register's status_date, 0 where the register gives none: «21 Jul 2025 (LRZ …)» →
    (2025, 7, 21); «Mar 2024 / Apr 2026» → (2024, 3, 0); «late 2023» → (2023, 0, 0). last: of the last one, for a plan, whose row tells
    its steps in order («Nov 2025 (register milestone); Mar 2027 (project end)»)"""
    ms = list(re.finditer(r'(?:(\d{1,2})\s+)?(?:\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(20\d\d)', s or ''))
    if not ms: return (0, 0, 0)
    m = ms[-1 if last else 0]
    mon = _MON.get((m.group(2) or '').lower(), 0)
    return (int(m.group(3)), mon, int(m.group(1)) if m.group(1) and mon else 0)


COUNTRIES = {   # the register's country words → a code, and the names shown (ISO 3166-1 alpha-2)
    'US': ('United States', 'США', 'ארצות הברית'), 'GB': ('United Kingdom', 'Великобритания', 'בריטניה'), 'CN': ('China', 'Китай', 'סין'),
    'FR': ('France', 'Франция', 'צרפת'), 'JP': ('Japan', 'Япония', 'יפן'), 'DE': ('Germany', 'Германия', 'גרמניה'), 'NL': ('Netherlands', 'Нидерланды', 'הולנד'),
    'FI': ('Finland', 'Финляндия', 'פינלנד'), 'CA': ('Canada', 'Канада', 'קנדה'), 'AT': ('Austria', 'Австрия', 'אוסטריה'), 'IN': ('India', 'Индия', 'הודו'),
    'ES': ('Spain', 'Испания', 'ספרד'), 'IL': ('Israel', 'Израиль', 'ישראל'), 'KR': ('South Korea', 'Южная Корея', 'קוריאה הדרומית'), 'CH': ('Switzerland', 'Швейцария', 'שווייץ'),
    'AU': ('Australia', 'Австралия', 'אוסטרליה'), 'RU': ('Russia', 'Россия', 'רוסיה'), 'TW': ('Taiwan', 'Тайвань', 'טאיוואן'), 'SE': ('Sweden', 'Швеция', 'שוודיה'),
    'BR': ('Brazil', 'Бразилия', 'ברזיל'), 'CZ': ('Czechia', 'Чехия', 'צ׳כיה'), 'PL': ('Poland', 'Польша', 'פולין'), 'DK': ('Denmark', 'Дания', 'דנמרק'),
    'IT': ('Italy', 'Италия', 'איטליה'), 'IE': ('Ireland', 'Ирландия', 'אירלנד'), 'BE': ('Belgium', 'Бельгия', 'בלגיה'), 'SG': ('Singapore', 'Сингапур', 'סינגפור'),
    'NO': ('Norway', 'Норвегия', 'נורווגיה'), 'LU': ('Luxembourg', 'Люксембург', 'לוקסמבורג'), 'SA': ('Saudi Arabia', 'Саудовская Аравия', 'ערב הסעודית'), 'HU': ('Hungary', 'Венгрия', 'הונגריה'), 'PT': ('Portugal', 'Португалия', 'פורטוגל'), 'AE': ('United Arab Emirates', 'ОАЭ', 'איחוד האמירויות')}
_CC = {v[0].lower(): k for k, v in COUNTRIES.items()}
_CC.update({'usa': 'US', 'us': 'US', 'uk': 'GB', 'korea': 'KR', 'czech republic': 'CZ'})


def country_codes(s):
    """«USA/UK» → ['US', 'GB']; an unknown word raises, so that a new country gets its names in three languages"""
    out = []
    for w in re.split(r'\s*/\s*', (s or '').strip()):
        if not w: continue
        c = _CC.get(w.lower())
        if c is None: raise SystemExit('lists: country %r has no entry in lists.COUNTRIES' % w)
        if c not in out: out.append(c)
    return out


def code_name(c):
    """a code of the register (an id of the Error Correction Zoo) as a reader knows it: «stab_4_2_2» → «[[4,2,2]]», «rotated_surface» → «rotated surface»"""
    m = re.match(r'^(?:stab|css)_(\d+)_(\d+)_(\d+)$', c)
    if m: return '[[%s,%s,%s]]' % m.groups()
    if c in _CODE_N: return _CODE_N[c]
    return c.replace('_', ' ')


_CODE_N = {'steane': 'Steane', 'xzzx': 'XZZX', 'gkp': 'GKP', 'multimodegkp': 'multimode GKP', 'tesseract_gkp': 'tesseract GKP', 'gkp-cluster-state': 'GKP cluster state',
           'bacon_shor': 'Bacon–Shor', 'generalized_shor': 'generalized Shor', 'shor_nine': 'Shor [[9,1,3]]', 'qcga': 'quasi-cyclic (qLDPC)', 'gross': 'gross [[144,12,12]]', 'bb288': '[[288,12,18]]',
           'hagiwara_nakayama_deletion': 'Hagiwara–Nakayama deletion', 'floquet_color': 'Floquet colour', 'honeycomb_floquet': 'honeycomb Floquet', 'triangular_color': 'triangular colour', '488_color': '4.8.8 colour',
           'google_dynamic_surface': 'dynamic surface', 'qubit_golay': 'Golay', 'concatenated_steane': 'concatenated Steane', 'stellated_dodecahedron_css': 'stellated dodecahedron CSS',
           'dfs_qec_10_1_4': '[[10,1,4]] in a decoherence-free subspace', 'yb_erasure': 'Yb erasure', 'qac': 'quantum annealing correction', 'two-legged-cat': 'two-legged cat', 'fock_0n': '0–N Fock',
           'many_hypercube': 'many-hypercube', 'lr_enhanced_surface': 'long-range-enhanced surface', 'spacetime_circuit': 'space-time circuit', '4d_surface': '4D surface', 'c4_helix': 'C4 helix'}


def code_names(c):
    """[en, ru, he]; a code this file does not know in Russian and Hebrew keeps its English name (build/audit/lists_check.py names such codes)"""
    e = code_name(c); return [e] + list(W.CODE.get(c) or (e, e))


# ---------- organisations
def machines_of(o):
    """(the machines it made, alone or with others; those of other makers in whose development it took part; those of other makers that it owns, runs or
    hosts) of an organisation: ids of machines, by status and name (parties.roles)"""
    import parties
    R = parties.roles(o['slug']); M = parties._mach(); key = lambda i: (STATUS.index(status_class(M[i]['status'])), M[i]['name'].lower())
    own = sorted(R['maker'], key=key)
    return own, sorted((i for i in R['partner'] if i not in own), key=key), sorted((i for i in parties.others(o['slug'])), key=key)


def org_name(slug):
    import parties
    return parties.name(slug)


def unit_machines(o):
    """the machines of the companies that belong whole to this one and have an entry of their own (list_words.UNIT_OF)"""
    import orgs
    return [i for u, owner in W.UNIT_OF.items() if owner == o['slug'] for i in machines_of(orgs.by_slug()[u])[0]]


def everyone():
    """every organisation of the lists: the builders of the register, then those that stand at a machine in another role (data/orgs/parties.json)"""
    import orgs, parties
    used = {e for m in parties._mach() for k in parties.ROLES for e in parties.holders(m, k)}
    return orgs.load()['organisations'] + [o for s, o in sorted(parties.extra().items(), key=lambda x: x[1]['name'].lower()) if s in used]


KINDS = {   # what an organisation is; the first five are companies
    'public': ('public company', 'публичная компания', 'חברה ציבורית'), 'private': ('private company', 'частная компания', 'חברה פרטית'),
    'subsidiary': ('subsidiary', 'дочерняя компания', 'חברת בת'), 'division': ('unit of a corporation', 'подразделение корпорации', 'יחידה בתאגיד'),
    'state': ('state company', 'государственная компания', 'חברה ממשלתית'),
    'university': ('university', 'университет', 'אוניברסיטה'), 'laboratory': ('research institute', 'научный институт', 'מכון מחקר'),
    'computing-centre': ('computing centre', 'вычислительный центр', 'מרכז מחשוב'), 'hospital': ('medical centre', 'медицинский центр', 'מרכז רפואי'),
    'agency': ('public body', 'государственная организация', 'גוף ציבורי'), 'intergov': ('intergovernmental body', 'межгосударственная организация', 'גוף בין-ממשלתי'),
    'nonprofit': ('non-profit organisation', 'некоммерческая организация', 'ארגון ללא כוונת רווח'), 'company': ('company', 'компания', 'חברה')}
COMPANY_KINDS = ('public', 'private', 'subsidiary', 'division', 'state', 'company')
_TIER_KIND = {'quantum-vendor': 'company', 'research': 'laboratory', 'academic': 'laboratory', 'academic-body': 'laboratory'}   # universities are told by their names


def profiles():
    import org_card
    return org_card.profiles()


def where(o):
    """([city en, ru, he], [country codes]) of an organisation: the head office of its profile, or the register's city and country"""
    p = profiles()['profiles'].get(o['slug']) or {}
    # a profile whose «city» is empty says that no source names the head office: only its country is printed
    c = (p['city'] or '') if 'city' in p else re.split(r'[,/(]', o['city'] or '')[0].strip()
    if isinstance(c, str): c = [c] + list(W.CITY.get(c) or (c, c)) if c else ['', '', '']
    else: c = [pick(L, c) for L in LANGS]
    return c, [p['cc']] if p.get('cc') else [o['cc']] if o.get('cc') else country_codes(o['country'])


def place_of(o, L):
    """«Эспоо, Финляндия»"""
    city, cc = where(o)
    return ', '.join(x for x in dict.fromkeys([city[LANGS.index(L)], ' / '.join(pick(L, COUNTRIES[c]) for c in cc)]) if x)   # «Singapore» once


def kind_of(o):
    p = profiles()['profiles'].get(o['slug']) or {}
    k = p.get('kind') or o.get('kind')
    if k: return k
    if o['tier'] != 'quantum-vendor' and re.search(r'\b(Universit|Institute of Technology|ETH )', o['name']): return 'university'
    if re.search(r'Supercomput|IT4Innovations|Computing Cent', o['name']) and o['tier'] != 'quantum-vendor': return 'computing-centre'
    return _TIER_KIND.get(o['tier'], 'company')


def is_company(o): return kind_of(o) in COMPANY_KINDS


# ---------- the rows
M_COLS = ('id', 'name', 'org', 'mk', 'pa', 'su', 'ow', 'op', 'si', 'hd', 'hw', 'pl', 'pc', 'fam', 'arch', 'st', 'stt', 'd', 'dt', 'q', 'e2', 'e2c', 'acc', 'acct', 'cc', 'tech', 'codes', 'dec', 'ev', 'u', 'rec')
O_COLS = ('id', 'name', 'al', 'kind', 'city', 'cc', 'fam', 'arch', 'nb', 'fy', 'fo', 'ceo', 'emp', 'fund', 'rev', 'lst', 'par', 'up', 'ab', 'nf', 'url')


def _machines():
    return json.load(open(os.path.join(ROOT, 'data', 'machines.json'), encoding='utf-8'))['machines']


def machine_rows():
    import parties
    rows = []
    for m in _machines():
        p = m.get('profile') or {}; y, mo, da = date_key(m.get('status_date'), status_class(m['status']) == 'PLANNED')
        who = [parties.holders(m['id'], k) for k in parties.ROLES]; pt = parties.of(m['id'])
        # the maker's name as the register's line has it («Caltech (Endres group)»), or the makers' names where the table of roles names them
        made = ' + '.join(parties.name(e['org']) + (' (%s)' % e['as'] if e['as'] else '') for e in pt['maker']) if pt['maker'][0]['url'] else m['org']
        places = [list(dict.fromkeys(u[k] for u in pt['units'] if u[k])) for k in ('city', 'cc')]
        if pt['kept'] and not places[1]: places[1] = country_codes(m.get('country'))
        tech = []
        for k in sorted(m['layers'], key=int):
            for c in m['layers'][k]:
                if c.get('state', 'station') == 'station' and c['role'] == 'primary' and c['node'] not in tech: tech.append(c['node'])
        e2 = p.get('err_2q_median_num'); txt = str(p.get('err_2q_median') or '')
        claim = 1 if e2 and ((set(p.get('flags') or []) & CLAIM_FLAGS) or 'claim' in txt.lower()) else 0
        ec = m.get('evidence_counts') or {}; u = m.get('units') or {}
        rows.append([m['id'], m['name'], made] + who + [parties.has_it(m['id']), parties.has_it(m['id'], True)] + places + [m['family'], m['map_path'], STATUS.index(status_class(m['status'])),
                     m['status'], y * 10000 + mo * 100 + da, m.get('status_date') or '', m.get('physical_qubits_num'), e2, claim,
                     access_classes(m.get('access')), m.get('access') or '', country_codes(m['country']), tech, [code_name(c) for c in m.get('codes_run') or []],
                     p.get('decoder_mode') or 'none', [ec.get('verified', 0), ec.get('total', 0)], str(u.get('built') or ''), len(m.get('records') or [])])
    return rows


def _num(f):
    """[the figure, its currency or '', the date it is of, 1 where the source says «more than»] of a researched fact, or None"""
    import org_card
    return [f['n'], f.get('cur', ''), f.get('asof', ''), 1 if org_card.more(f) else 0] if f and isinstance(f.get('n'), (int, float)) else None


def _tri(v): return [pick(L, v) for L in LANGS] if isinstance(v, dict) else [str(v)] * len(LANGS)


JOINT = re.compile(r'\bwith\b| \+ |\(\+| / |\bconsortium\b|, for ')


def own_names(o):
    """the other names of an organisation, for the search; an alias that is the register's line for a joint machine («X with Y») names the partners too and is left out"""
    return [a for a in o.get('aliases', []) if a != o['name'] and not JOINT.search(a)][:12]


def org_rows():
    import org_card
    P = profiles()['profiles']; rows = []
    for o in everyone():
        p = P.get(o['slug']) or {}; f = p.get('facts') or {}
        city, cc = where(o)
        last = max(p['events'], key=lambda e: e['date']) if p.get('events') else None
        rows.append([o['slug'], o['name'], own_names(o), kind_of(o), city, cc, o.get('families', []), o.get('architectures', []),
                     len(o.get('mentions', {}).get('briefs', [])) if isinstance(o.get('mentions'), dict) else 0,
                     int(str(f['founded']['v'])[:4]) if f.get('founded') else None, list((f.get('founders') or {}).get('v') or []), (f.get('ceo') or {}).get('v') or '',
                     _num(f.get('employees')), _num(f.get('funding_total')), _num(f.get('revenue')),
                     ['%s: %s' % (x['exchange'], x['ticker']) for x in (f.get('listing') or {}).get('v') or []], _tri(f['parent']['v']) if f.get('parent') else '',
                     [last['date'], [org_card.event_text(L, last) for L in LANGS]] if last else None, _tri(p['about']) if p.get('about') else None, [len(f), sum(1 for x in f.values() if x.get('chk', 0) >= 2)], o.get('url') or ''])
    return rows


FAM_S = {   # the qubit types in a word or two, for a table's cell; the full names are machines_chapter.FAMN
    'SC': ('superconducting', 'сверхпроводники', 'מוליכי-על'), 'ION': ('trapped ions', 'ионы', 'יונים'), 'ATOM': ('neutral atoms', 'атомы', 'אטומים'), 'PHOTON': ('photons', 'фотоны', 'פוטונים'),
    'SPIN': ('dot spins', 'спины', 'ספינים'), 'DEFECT': ('defect spins', 'дефекты', 'פגמים'), 'TOPO': ('topological', 'топологические', 'טופולוגיים'), 'ANNEAL': ('annealers', 'отжиг', 'חישול')}


def names():
    """the names the lists print for the codes of the rows: a [en, ru, he] triple each"""
    import parties
    G = json.load(open(os.path.join(ROOT, 'data', 'graph.json'), encoding='utf-8'))
    tri = lambda x: [pick(L, x) for L in LANGS]; nums = [l['n'] for l in G['layers']]; layer = {n['id']: nums.index(n['layer']) + 1 for n in G['nodes']}
    return {'fam': {k: list(FAMN[k]) for k in FAM_ORDER}, 'famS': {k: list(FAM_S[k]) for k in FAM_ORDER}, 'arch': {p['id']: [p['family'], tri(p.get('short') or p), tri(p)] for p in G['paths']},
            'st': [list(STATUS_N[s]) for s in STATUS], 'acc': {k: [list(v), list(ACCESS_DEF[k])] for k, v in ACCESS_CLASSES.items()},
            'role': {c: list(parties.ROLE_S[k]) for c, k in zip(('mk', 'pa', 'su', 'ow', 'op', 'si'), parties.ROLES)},
            'cc': {k: list(v) for k, v in COUNTRIES.items()}, 'kind': {k: list(v) for k, v in KINDS.items()},
            'tech': {n['id']: tri(n) + [layer[n['id']]] for n in G['nodes']}, 'layer': [tri(l) for l in G['layers']],   # a technology's fourth value: its layer, 1…
            'code': {code_name(c): code_names(c) for m in _machines() for c in m.get('codes_run') or []}, 'state': [W.STATE.get(s, '') for s in STATUS], 'usd': usd()}


def usd():
    """dollars for one unit of a currency, by the rates of the profiles' file: the lists put sums of different currencies in order by them and print none of them"""
    r = (profiles().get('usd') or {}).get('per_eur') or {}
    return {c: float('%.4g' % (r['USD'] / x)) for c, x in dict(r, EUR=1).items()} if r.get('USD') else {}


def data():
    import editions
    mr = machine_rows(); orr = org_rows(); n = names()
    n['city'] = {c: [c] + list(W.CITY.get(c) or (c, c)) for c in sorted({c for r in mr for c in r[M_COLS.index('pl')]})}
    used = {c for r in mr for c in r[M_COLS.index('cc')]} | {c for r in orr for c in r[O_COLS.index('cc')]}
    n['cc'] = {k: v for k, v in n['cc'].items() if k in used}
    # the words of search (build/list_words.py)
    n['said'] = {r[0]: W.SAID[r[0]] for r in orr if r[0] in W.SAID}; n['typed'] = W.TYPED; n['famx'] = W.FAM; n['skip'] = W.SKIP
    n['ccx'] = {k: ' '.join([W.OF.get(k, '')] + [w for w, cs in W.REGION.items() if k in cs.split()]).strip() for k in n['cc']}
    asof = getattr(editions, 'data_cutoff', lambda: '')()
    return {'asof': str(asof), 'edition': editions.EDITIONS[0]['edition'], 'mc': list(M_COLS), 'm': mr, 'oc': list(O_COLS), 'o': orr, 'n': n}


def counts():
    """(machines, companies that made one of them, organisations) — the figures on the buttons"""
    O = everyone()
    return len(_machines()), sum(1 for o in O if is_company(o) and machines_of(o)[0]), len(O)


def scoped(css, pre):
    """the same rules, valid only inside `pre`: the styles of the record pages (cards.css, record.css) for a card read into the list's panel.
    Rules about the page around the card (the bar on top, the foot, the map's frame, the body) are left out."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S); out = []; i = 0
    while i < len(css):
        j = css.find('{', i)
        if j < 0: break
        depth, k = 1, j + 1
        while k < len(css) and depth: depth += {'{': 1, '}': -1}.get(css[k], 0); k += 1
        head, body = css[i:j].strip(), css[j + 1:k - 1].strip(); i = k
        if head.startswith(('@media', '@container')):
            inner = scoped(body, pre)
            if inner: out.append('%s{%s}' % (head, inner))
            continue
        if head.startswith('@') or not body: continue
        sel = []
        for x in (y.strip() for y in head.split('\n')[-1].split(',') if y.strip()):
            m = re.match(r'(html:lang\(\w+\)\s+)(.*)', x); lang, x = (m.group(1), m.group(2)) if m else ('', x)
            x = re.sub(r'^body\.record\s+', '', x)
            if re.match(r'body|html|\.recbar|\.recfoot|\.recmain|\.mapgrid|\.insp', x): continue
            sel.append('%s%s %s' % (lang, pre, x))
        if sel: out.append('%s{%s}' % (','.join(sel), body))
    return '\n'.join(out)


def _js(x): return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def version(css=''):
    """ten hex digits of everything the two files are made of: the pages ask for the files by it, so a browser that kept an older copy
    reads the new one (css: the page's own styles, from which the card's styles in lists.js come)"""
    import org_card, parties
    h = hashlib.sha256()
    for f in ('lists.css', 'lists.js'): h.update(open(os.path.join(HERE, f), 'rb').read())
    for x in (css, org_card.ORG_CSS, parties.PARTY_CSS, _js(data())): h.update(x.encode('utf-8'))
    return h.hexdigest()[:10]


def _three(t): return ''.join('<span class="lang-%s">%s</span>' % (L, x) for L, x in zip(LANGS, t))


# ---------- the stage of the main page (build_html.MAPUI): the two buttons, the place of the list, the script that opens it
LIST_N = {'machines': ('Machines', 'Машины', 'מכונות'), 'companies': ('Companies', 'Компании', 'חברות')}


def stage_buttons():
    n = dict(zip(('machines', 'companies'), counts()))
    return '<div class="viewsw listsw" id="listsw" role="group" aria-label="lists">%s</div>' % ''.join(
        '<button type="button" class="vsb" data-list="%s" aria-pressed="false">%s <small>%d</small></button>' % (k, _three(LIST_N[k]), n[k]) for k in ('machines', 'companies'))


def stage_js(up, css=''):
    js = re.sub(r'/\*.*?\*/\s*', '', open(os.path.join(HERE, 'stage.js'), encoding='utf-8').read(), flags=re.S)
    js = re.sub(r'^//[^\n]*\n', '', js, flags=re.M)
    return js.replace('@@UP@@', up).replace('@@V@@', version(css))


def page(kind, root, up, static, css=''):
    """an index of the record pages: the list over the whole page; the static rows stay where no script runs"""
    v = version(css)
    return '<div data-lists="%s" data-up="%s">%s</div><script src="%sassets/lists-data.js?v=%s"></script><script src="%sassets/lists.js?v=%s"></script>' % (kind, up, static, root, v, root, v)


def write(dist):
    d = os.path.join(dist, 'assets'); os.makedirs(d, exist_ok=True)
    css = open(os.path.join(HERE, 'lists.css'), encoding='utf-8').read(); js = open(os.path.join(HERE, 'lists.js'), encoding='utf-8').read()
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    for f in ('cards.css', 'record.css'):   # written by pages.Pages.assets() before this
        css += '\n' + scoped(open(os.path.join(d, f), encoding='utf-8').read(), '.lx-cb')
    css = re.sub(r'\s*\n\s*', '\n', css).strip()
    out = {'lists.js': js.replace('/*@@CSS@@*/""', _js(css)), 'lists-data.js': 'window.__LISTS=%s;\n' % _js(data())}
    for k, v in out.items(): open(os.path.join(d, k), 'w', encoding='utf-8', newline='\n').write(v)
    return {k: len(v.encode('utf-8')) for k, v in out.items()}


if __name__ == '__main__':
    D = data(); print(len(D['m']), 'machines', len(D['o']), 'organisations', counts(), len(_js(D).encode()), 'bytes')
