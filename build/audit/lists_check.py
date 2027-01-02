#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The two lists of the main page, machines and companies (2 Jan 2027: build/lists.py, build/lists/), checked on the built site.

    python3 build/audit/lists_check.py                     the data: every machine and organisation has its row and its page, every name
                                                           stands in every language, the counts on the buttons are those of the rows
    python3 build/audit/lists_check.py --browser [part …]  the behaviour, in a browser (Playwright): search, filters, order, comparison,
                                                           export, addresses, the card, the change of language, the phone, the index pages
                                                           parts: search desktop phone pages; --lang ru narrows desktop, phone and pages

What a search must find is written as a condition on the rows (Israel's ion machines), not as a list of names, so that a new machine
does not break the check. Exit code 1 when something failed.
"""
import argparse, functools, html, http.server, json, os, re, sys, threading, time
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
from langs import LANGS, FOLDER
DIST = os.path.join(ROOT, 'dist')
FAILS = []; OKS = [0]; QUIET = [False]


def check(name, ok, info=None):
    if ok: OKS[0] += 1
    if not ok: FAILS.append(name)
    if not ok or not QUIET[0]: print(('  [ok]   ' if ok else '  [FAIL] ') + name + ('' if ok else ' — ' + str(info)[:600]))


def rows():
    s = open(os.path.join(DIST, 'assets', 'lists-data.js'), encoding='utf-8').read()
    d = json.loads(s[s.index('=') + 1:].strip().rstrip(';').strip())
    return d, [dict(zip(d['mc'], r)) for r in d['m']], [dict(zip(d['oc'], r)) for r in d['o']]


# ---------- the data
def data_checks():
    d, M, O = rows(); n = d['n']
    reg = json.load(open(os.path.join(ROOT, 'data', 'machines.json'), encoding='utf-8'))['machines']
    org = json.load(open(os.path.join(ROOT, 'data', 'orgs', 'organisations.json'), encoding='utf-8'))
    org = org.get('organisations', org); slugs = {o['slug'] for o in (org if isinstance(org, list) else org.values()) if isinstance(o, dict) and o.get('slug')}
    ids = {r['id'] for r in M}
    check('every machine of the register has one row', ids == {m['id'] for m in reg} and len(ids) == len(M), sorted(ids ^ {m['id'] for m in reg})[:8])
    oids = {r['id'] for r in O}
    check('every organisation has one row', len(oids) == len(O) and slugs <= oids, sorted(slugs - oids)[:8])
    who = ('mk', 'pa', 'su', 'ow', 'op', 'si', 'hd', 'hw')
    check('every machine names its maker, and every organisation it names is in the list', all(r['mk'] for r in M) and all(i in oids for r in M for k in who for i in r[k]), [(r['id'], i) for r in M for k in who for i in r[k] or ['–'] if i not in oids and (i != '–' or k == 'mk')][:8])
    for L in LANGS:
        miss = [r['id'] for r in M if not os.path.exists(os.path.join(DIST, FOLDER[L], 'machine', r['id'] + '.html'))]
        miss += [r['id'] for r in O if not os.path.exists(os.path.join(DIST, FOLDER[L], 'organisation', r['id'] + '.html'))]
        check('%s: every row has its page' % L, not miss, miss[:8])
    # every name list of the data holds one non-empty string per language
    bad = []
    def walk(x, at):
        if isinstance(x, dict):
            for k, v in x.items(): walk(v, at + '.' + str(k))
        elif isinstance(x, list):
            if x and all(isinstance(v, str) for v in x):
                if len(x) != len(LANGS) or not all(v.strip() for v in x): bad.append(at)
            else:
                for i, v in enumerate(x): walk(v, at + '.%d' % i)
    for k, v in n.items():
        if k not in ('said', 'typed', 'famx', 'skip', 'ccx', 'usd', 'state'): walk(v, k)       # words for the search, not labels
    check('every label of the lists stands in every language', not bad, bad[:10])
    import lists, list_words as W, orgs
    run = {c for m in reg for c in m.get('codes_run') or []}; bare = sorted(c for c in run if '[[' not in lists.code_name(c) and c not in W.CODE)
    check('every error-correcting code has its Russian and its Hebrew name, or is written [[n,k,d]]', not bare, bare[:12])
    # a machine filed under the centre that runs it: a company that the register's own text names stands at the machine in some role (data/register/machine-parties.csv)
    import parties
    mt = orgs.Matcher(orgs.load()['organisations']); kinds = {r['id']: r['kind'] for r in O}; miss = []
    for m in reg:
        p = parties.of(m['id']); have = {e['org'] for k in parties.OF_MACHINE for e in p[k]} | {e['org'] for u in p['units'] for k in parties.OF_UNIT for e in u[k]}
        if any(kinds.get(e['org']) in lists.COMPANY_KINDS for e in p['maker']) or m['id'] in RUN_ONLY: continue
        txt = ' · '.join(str(x) for x in (m['name'], m.get('physical_qubits'), m['status'], m.get('access')) if x)
        who = {sl for _, _, sl in mt.spans(txt) if sl not in have and kinds.get(sl) in lists.COMPANY_KINDS}
        if who: miss.append((m['id'], sorted(who)))
    check('a company that the register names at a laboratory\'s or a centre\'s machine has its role there', not miss, miss[:8])
    two = []
    for o in lists.everyone():
        own, co, hosted = (set(x) for x in lists.machines_of(o)); two += [(o['slug'], i) for i in own & co | own & hosted]
        if own != {r['id'] for r in M if o['slug'] in r['mk']}: two.append((o['slug'], 'its machines differ from the rows that name it as the maker'))
    check('a machine that an organisation made stands among its own, and not among those of others', not two, two[:6])
    import org_card
    flat = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).translate({0x2066: None, 0x2069: None, 0x200e: None}).lower()
    def said(x, at=''):         # the words of a profile: in three languages, or a name that is the same in each
        if isinstance(x, dict):
            if {'en', 'ru', 'he'} <= set(x): yield at, x
            else:
                for k, v in x.items():
                    if not (k == 'v' and 'n' in x) and k not in ('q', 'src', 'conflict_src', 'date', 'asof', 'since', 'kind', 'city', 'cc', 'cur', 'round', 'links', 'gaps', 'checked'): yield from said(v, at + '.' + k)
        elif isinstance(x, list):
            for v in x: yield from said(v, at)
        elif isinstance(x, str): yield at, x
    lost = []
    for slug, p in lists.profiles()['profiles'].items():
        for L in LANGS:
            page = open(os.path.join(DIST, FOLDER[L], 'organisation', slug + '.html'), encoding='utf-8').read(); card = flat(page[page.index('class="orgcard'):])
            lost += [(L, slug + at, w[:60]) for at, x in said(p) for w in [org_card.words(x, L)] if at not in ('.facts.founded.v', '.facts.kind.v') and flat(w) not in card]
    check('a card prints every word of its company\'s profile, in every language', not lost, lost[:8])
    import org_knowledge
    K = org_knowledge.Knowledge(lists.everyone(), LANGS); lost = []
    for o in lists.everyone():
        want = K.who(o['slug'])
        for L in LANGS:
            page = open(os.path.join(DIST, FOLDER[L], 'organisation', o['slug'] + '.html'), encoding='utf-8').read(); tabs = ''.join(re.findall(r'<table class="oc-t oc-who">.*?</table>', page, re.S))
            lost += [(L, o['slug'], x['brief']) for x in want if flat(x['what'][L]) not in flat(tabs)] + ([(L, o['slug'], tabs.count('scope="row"'), len(want))] if tabs.count('scope="row"') != len(want) else [])
    check('every row of the briefs\' tables of actors stands on the card of its organisation, in every language', not lost, lost[:8])
    lost = []; seen = 0
    for L in LANGS:
        ids = set(re.findall(r'\bid="(%s-s[\w-]+)"' % L, open(os.path.join(DIST, FOLDER[L], 'index.html'), encoding='utf-8').read()))
        for o in lists.everyone():
            at = re.findall(r'href="[^"#]*index\.html#([^"]+)"', open(os.path.join(DIST, FOLDER[L], 'organisation', o['slug'] + '.html'), encoding='utf-8').read()); seen += len(at)
            lost += [(L, o['slug'], x) for x in at if x not in ids] + ([(L, o['slug'], len(at), len(K.chapters(o['slug'])))] if len(at) != len(K.chapters(o['slug'])) else [])
    check('a card leads to every chapter of the report that names its organisation, and each of these places exists', not lost and seen, lost[:8] or seen)
    by = orgs.by_slug(); lost = []
    for u, owner in W.UNIT_OF.items():      # a subsidiary's machines: on its own card, and apart on the owner's
        ms = lists.machines_of(by[u])[0]; mixed = set(ms) & {i for x in lists.machines_of(by[owner]) for i in x}
        if not ms or mixed or not set(ms) <= set(lists.unit_machines(by[owner])): lost.append((u, owner, sorted(mixed)))
        for L in LANGS:
            page = open(os.path.join(DIST, FOLDER[L], 'organisation', owner + '.html'), encoding='utf-8').read(); card = page[page.index('class="orgcard'):]
            lost += [(L, owner, i) for i in ms if card.count('/machine/%s.html"' % i) != 1]
    check('a subsidiary\'s machines are its own, and its owner\'s card names them apart, once', not lost, lost[:8])
    check('every country, qubit type and architecture of a row has its name', all(c in n['cc'] for r in M + O for c in r['cc']) and all(r['fam'] in n['fam'] for r in M)
          and all(f in n['fam'] for r in O for f in r.get('fam', [])), [r['id'] for r in M if r['fam'] not in n['fam'] or any(c not in n['cc'] for c in r['cc'])][:8])
    nm, nc, no = lists.counts()
    check('the counts on the buttons are those of the rows', nm == len(M) and no == len(O) and nc == len(firms(O, M)), (nm, nc, no, len(M), len(firms(O, M)), len(O)))
    for L in LANGS:
        s = open(os.path.join(DIST, FOLDER[L], 'index.html'), encoding='utf-8').read()
        b = re.search(r'id="listsw".*?</div>', s, re.S).group(0)
        check('%s: the main page carries the two buttons with their counts' % L, re.findall(r'data-list="(\w+)"', b) == ['machines', 'companies'] and re.findall(r'<small>(\d+)</small>', b) == [str(nm), str(nc)], b[:300])
        check('%s: the contents lead to both lists' % L, s.count('href="#machines"') >= 2 and s.count('href="#companies"') >= 2, (s.count('href="#machines"'), s.count('href="#companies"')))
        for kind, rr in (('machine', M), ('organisation', O)):
            t = open(os.path.join(DIST, FOLDER[L], kind, 'index.html'), encoding='utf-8').read(); i = t.index('data-lists='); body = t[i:]
            lost = [r['id'] for r in rr if '/%s.html"' % r['id'] not in body]
            check('%s: the index page of %ss names every one without scripts' % (L, kind), not lost, lost[:8])


def firms(O, M):
    """the companies of the first scope: those that made a machine of the register"""
    import lists
    made = {i for r in M for i in r['mk']}
    return [r for r in O if r['kind'] in lists.COMPANY_KINDS and r['id'] in made]


# machines of a laboratory or centre whose register text names a company that has no role at them
RUN_ONLY = {'ustc-zuchongzhi-3.2': 'the company runs the cloud through which it is opened', 'lbnl-aqt': 'AQT is the testbed\'s own abbreviation'}


# ---------- what a search must find: (list, language, query, rule, condition on a row)
# rule: 'all' — exactly the rows that meet the condition; 'few' — all of them and not half as many again; 'top' — the best hits meet it (as many as meet it, at most five); 'some' — every hit meets it
IL = lambda r: 'IL' in r['cc'] + r.get('pc', [])            # the country of its maker, or one where a unit of it stands
DE = lambda r: 'DE' in r['cc'] + r.get('pc', [])
SEARCH = [
    ('machines', 'en', 'heron', 'top', lambda r: 'heron' in r['name'].lower()),
    ('machines', 'en', 'ibm heron r2', 'top1', lambda r: r['id'] == 'ibm-heron-r2'),
    ('machines', 'ru', 'херон', 'top', lambda r: 'heron' in r['name'].lower()),
    ('machines', 'ru', 'виллоу', 'top1', lambda r: r['id'] == 'google-willow'),
    ('machines', 'ru', 'шиь рукщт', 'top', lambda r: 'heron' in r['name'].lower()),          # «ibm heron» typed in the Russian layout
    ('machines', 'en', 'sycamor', 'top', lambda r: 'sycamore' in r['name'].lower()),
    ('machines', 'en', 'quantiniuum', 'top', lambda r: 'quantinuum' in r['mk']),                # a slip of the finger
    ('machines', 'ru', '>100 кубитов ионы', 'all', lambda r: (r['q'] or 0) > 100 and r['fam'] == 'ION'),
    ('machines', 'ru', 'айбиэм 156', 'all', lambda r: r['q'] == 156 and 'ibm' in r['mk']),
    ('machines', 'ru', 'израильские машины', 'all', IL),
    ('machines', 'ru', 'ионы израиль', 'all', lambda r: IL(r) and r['fam'] == 'ION'),
    ('machines', 'ru', 'машины из германии', 'all', DE),
    ('machines', 'he', 'מכונות בישראל', 'all', IL),
    ('machines', 'en', 'germany', 'all', DE),
    ('machines', 'en', 'ionq -forte', 'none', lambda r: 'forte' in r['name'].lower()),
    # a figure as people write it, in each language: how many qubits, which years, which month
    ('machines', 'en', 'more than 100 qubits', 'all', lambda r: (r['q'] or 0) > 100), ('machines', 'ru', 'больше 100 кубитов', 'all', lambda r: (r['q'] or 0) > 100), ('machines', 'he', 'יותר מ-100 קיוביטים', 'all', lambda r: (r['q'] or 0) > 100),
    ('machines', 'en', '100+', 'all', lambda r: (r['q'] or 0) >= 100), ('machines', 'ru', 'не менее 1000 кубитов', 'all', lambda r: (r['q'] or 0) >= 1000), ('machines', 'he', 'לפחות 1000 קיוביטים', 'all', lambda r: (r['q'] or 0) >= 1000),
    ('machines', 'en', '50-200', 'all', lambda r: 50 <= (r['q'] or 0) <= 200), ('machines', 'ru', 'от 50 до 200 кубитов', 'all', lambda r: 50 <= (r['q'] or 0) <= 200), ('machines', 'he', 'בין 50 ל-200 קיוביטים', 'all', lambda r: 50 <= (r['q'] or 0) <= 200),
    ('machines', 'en', '20-qubit', 'all', lambda r: r['q'] == 20), ('machines', 'ru', '20-кубитный', 'all', lambda r: r['q'] == 20), ('machines', 'en', 'less than 20 qubits', 'all', lambda r: r['q'] is not None and r['q'] < 20),
    ('machines', 'en', 'since 2026', 'all', lambda r: r['d'] >= 20260000), ('machines', 'ru', 'после 2025', 'all', lambda r: r['d'] >= 20260000), ('machines', 'he', 'מאז 2026', 'all', lambda r: r['d'] >= 20260000), ('machines', 'en', '2024-2026', 'all', lambda r: 2024 <= r['d'] // 10000 <= 2026),
    ('machines', 'en', 'Mar 2025', 'all', lambda r: r['d'] // 100 == 202503 or 'Mar 2025' in r['dt']), ('machines', 'ru', 'март 2025', 'all', lambda r: r['d'] // 100 == 202503 or 'Mar 2025' in r['dt']),
    ('machines', 'ru', 'запланированные', 'all', lambda r: r['st'] == 3), ('machines', 'en', 'color code', 'few', lambda r: any('colour' in c for c in r['codes'])), ('machines', 'en', 'colour code', 'few', lambda r: any('colour' in c for c in r['codes'])),
    ('machines', 'en', 'ion', 'few', lambda r: r['fam'] == 'ION'),                              # not «demonstration», «station»
    ('companies', 'en', 'more than 5 machines', 'all', lambda r: r['_ms'] > 5), ('companies', 'ru', 'больше 5 машин', 'all', lambda r: r['_ms'] > 5),
    ('companies', 'ru', 'более 1000 кубитов', 'all', lambda r: r['_q'] > 1000),
    ('companies', 'en', 'ibm', 'top1', lambda r: r['id'] == 'ibm'),
    ('companies', 'ru', 'майкрософт', 'top1', lambda r: r['id'] == 'microsoft'),
    ('companies', 'ru', 'гугл', 'top1', lambda r: r['id'] == 'google-quantum-ai'),
    ('companies', 'he', 'גוגל', 'top1', lambda r: r['id'] == 'google-quantum-ai'),
    ('companies', 'en', 'microsft', 'top1', lambda r: r['id'] == 'microsoft'),
    ('companies', 'ru', 'квантинуум', 'top1', lambda r: r['id'] == 'quantinuum'),
    ('companies', 'ru', 'израильские компании', 'all', IL),
    ('companies', 'he', 'חברות ישראליות', 'all', IL),
    ('companies', 'ru', 'мит', 'top1', lambda r: r['id'] == 'massachusetts-institute-of-technology'),
    ('companies', 'ru', 'делфт', 'all', lambda r: 'Delft' in str(r['city']) + r['name']),
    ('companies', 'en', 'willow', 'top1', lambda r: r['id'] == 'google-quantum-ai'),          # a company by the name of its machine
]


def search_part(br, base):
    d, M, O = rows()
    for o in O: o['_ms'] = sum(1 for m in M if o['id'] in m['mk']); o['_q'] = max([m['q'] or 0 for m in M if o['id'] in m['mk'] and m['st'] not in (2, 3)] or [0])
    p = br.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(base + 'machine/index.html', wait_until='load'); p.wait_for_function("window.__Lists&&window.__Lists._")
    for kind, L, q, rule, cond in SEARCH:
        rr = M if kind == 'machines' else O; by = {r['id']: r for r in rr}
        h = p.evaluate("([k,L,q])=>{const A=window.__Lists._; A.setLang(L); return A.answer(k,q).hit}", [kind, L, q])
        best = sorted(h, key=lambda i: -h[i]); want = {r['id'] for r in rr if cond(r)}; name = 'search %s «%s» (%s)' % (kind, q, rule)
        assert want, 'no row of the data meets the condition of ' + name
        if rule == 'few': check(name, want <= set(best) and len(best) < 1.5 * len(want), (len(best), sorted(want - set(best))[:6]))
        elif rule == 'all': check(name, set(best) == want, 'lost %s, extra %s' % (sorted(want - set(best))[:6], sorted(set(best) - want)[:6]))
        elif rule == 'top1': check(name, best[:1] and best[0] in want, best[:5])
        elif rule == 'top': check(name, len(best) >= min(len(want), 5) and all(i in want for i in best[:min(len(want), 5)]), best[:6])
        elif rule == 'none': check(name, best and not want & set(best), sorted(want & set(best))[:6])
    # every row is found by its own name, and stands first or beside rows of the same name
    for kind, rr in (('machines', M), ('companies', O)):
        lost = p.evaluate("""([k,names])=>{const A=window.__Lists._; A.setLang('en'); return names.filter(([id,n])=>{const h=A.answer(k,n).hit; const m=Math.max(...Object.values(h)); return !(id in h)||Object.keys(h).filter(i=>h[i]>h[id]).length>0;}).map(x=>x[0]);}""", [kind, [[r['id'], r['name']] for r in rr]])
        check('%s: every name typed in full puts its row first' % kind, not lost, lost[:12])
    t = p.evaluate("""()=>{const A=window.__Lists._; const t=performance.now(); let n=0; for(const q of ['h','he','her','hero','heron','ионы германия','quantum computing company','zzzz']){A.answer('machines',q);A.answer('companies',q);n+=2;} return (performance.now()-t)/n;}""")
    check('a search takes less than 50 ms', t < 50, '%.1f ms' % t)
    check('search: no script errors', not errs, errs[:3]); p.close()


# ---------- the lists on the main page
STATE = """()=>{const q=s=>document.querySelector(s), v=e=>!!e&&e.offsetParent!==null, X=window.__lists, l=X&&X.list(), b=q('#mapbar').getBoundingClientRect(), c=q('#lists .lx-card');
 return {on:X?X.on():null, map:v(q('#mapwrap')), lists:v(q('#lists')), hash:decodeURIComponent(location.hash), n:l?l.rows().length:null, bar:Math.round(b.top), y:Math.round(scrollY), lang:document.documentElement.lang,
  sum:(q('#lists .lx-sum p')||{}).innerText||'', press:[...document.querySelectorAll('#listsw [aria-pressed]')].map(x=>x.getAttribute('aria-pressed')).join(), card:c&&!c.hidden?((c.querySelector('h2')||{}).innerText||''):'',
  wide:document.documentElement.scrollWidth-document.documentElement.clientWidth}}"""
# every value of every filter: the count printed beside it is the number of rows it leaves
FACETS = """()=>{const X=window.__lists.list(), bad=[]; let n=0; const q=s=>[...document.querySelectorAll('#lists .lx-fac '+s)];
 q('button[data-long]').forEach(b=>b.click());
 const vals=q('input[data-fv]').map(i=>[i.dataset.fv,i.dataset.v,+(i.closest('label').querySelector('i')||{}).textContent.replace(/\\D/g,'')]);
 for(const [f,v,c] of vals){ const pick=()=>q('input[data-fv="'+f+'"]').find(i=>i.dataset.v===v); const a=pick(); if(!a){bad.push([f,v,'gone']);continue;} a.click(); const r=X.rows().length; if(r!==c)bad.push([f,v,c,r]); n++; const b=pick(); if(b&&b.checked)b.click(); else {const s=document.querySelector('#lists [data-act=reset]'); if(s)s.click();} }
 return {n,bad,left:X.rows().length};}"""
ORDER = {'machines': {'q': lambda r: r['q'], 'd': lambda r: r['d'] or None, 'e2': lambda r: r['e2'], 'rec': lambda r: r['rec'] or None},
         'companies': {'ms': lambda r: r['_ms'] or None, 'fy': lambda r: r['fy'], 'emp': lambda r: (r['emp'] or [None])[0]}}


def order_ok(vals, neg):
    """values in order, the rows without a value at the end"""
    k = next((i for i, v in enumerate(vals) if v is None), len(vals))
    return all(v is None for v in vals[k:]) and vals[:k] == sorted(vals[:k], reverse=neg)


def chapter_link(p, L, T, phone):
    """a chapter of the report named on a card in the panel: the link goes to the chapter on this very page, «back» brings the card again"""
    a = '#%s-s2-3' % L; p.evaluate("()=>window.__lists.list().restore('companies','')"); p.evaluate("()=>{const r=document.querySelector('#lists'); if(r)r.scrollIntoView()}")
    p.evaluate("()=>{const l=[...document.querySelectorAll('#lists .lx-row')].find(x=>x.dataset.id==='ionq'); l.scrollIntoView({block:'center'}); l.querySelector('.lx-n').click();}"); p.wait_for_selector('#lists .lx-card a[href="%s"]' % a, state='attached')
    p.evaluate("(a)=>document.querySelector('#lists .lx-card a[href=\"'+a+'\"]').click()", a); time.sleep(0.7)
    r = p.evaluate("(a)=>{const e=document.querySelector(a), b=e.getBoundingClientRect(); return {hash:location.hash, top:Math.round(b.top), high:innerHeight, shown:e.checkVisibility(), lock:document.documentElement.classList.contains('lx-lock'), card:!!document.querySelector('#lists .lx-card .lx-cb')}}", a)
    check(T + 'a chapter named on a card opens on this page%s' % (', and the card no longer covers it' if phone else ''), r['hash'] == a and r['shown'] and -5 <= r['top'] < r['high'] / 2 and not r['lock'] and r['card'] != phone, r)
    p.go_back(); time.sleep(0.7); r = p.evaluate("()=>({hash:location.hash, card:(document.querySelector('#lists .lx-card .rectitle')||{}).textContent||''})")
    check(T + '«back» from the chapter brings the card again', r['hash'] == '#companies:open=ionq' and 'IonQ' in r['card'], r); p.evaluate("()=>window.__lists.list().restore('companies','')")


def desktop_part(br, base, L):
    d, M, O = rows(); nm, nf = len(M), len(firms(O, M))
    for o in O: o['_ms'] = sum(1 for m in M if o['id'] in m['mk'])
    by = {'machines': {r['id']: r for r in M}, 'companies': {r['id']: r for r in O}}
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}, locale={'ru': 'ru-RU', 'he': 'he-IL'}.get(L, 'en-US'), accept_downloads=True); ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=base.rstrip('/'))
    p = ctx.new_page(); p.set_default_timeout(15000); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); url = base + FOLDER[L] + 'index.html'; T = 'desktop %s: ' % L
    st = lambda: p.evaluate(STATE); wait = lambda s=0.25: time.sleep(s)
    p.goto(url, wait_until='load'); wait(0.8); s = st()
    check(T + 'the page opens on the map, no list loaded', s['on'] == '' and s['map'] and not s['lists'] and not p.evaluate("!!window.__Lists"), s); zoom = p.evaluate("(document.querySelector('#zoomlvl')||{}).value")
    p.click('#listsw [data-list=machines]'); p.wait_for_selector('#lists .lx-row'); wait(0.6); s = st()
    check(T + 'the button «machines» shows the list in the map\'s place', s['on'] == 'machines' and s['lists'] and not s['map'] and s['n'] == nm and s['hash'] == '#machines' and s['press'] == 'true,false' and -2 <= s['bar'] < 120, s)
    over = p.evaluate("""async () => { const y0 = scrollY, bad = []; let shown = 0;
        for (let y = y0; y < y0 + innerHeight + 500; y += 45) { scrollTo(0, y); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const f = document.querySelector('#floatlang.show'); if (!f) continue; shown++; const r = f.getBoundingClientRect();
            for (const e of document.querySelectorAll('#lists button, #lists input, #lists select, #lists a, #mapbar button')) { const q = e.getBoundingClientRect();
                if (q.width && q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top && e.checkVisibility()) { bad.push([y - y0, (e.textContent || e.placeholder || '').trim().slice(0, 20)]); break; } } }
        scrollTo(0, y0); return { bad, shown }; }""")
    check(T + 'the floating language switch never lies over a control of the lists, and shows again below them', not over['bad'] and over['shown'], over); wait(0.3)
    p.keyboard.type('ibm heron'); wait(); s = st()
    check(T + 'typing searches at once, without a click into the field', s['n'] == p.evaluate("Object.keys(window.__Lists._.answer('machines','ibm heron').hit).length") and 2 < s['n'] < 9 and s['hash'] == '#machines:q=ibm heron', s)
    p.click('#listsw [data-list=companies]'); wait(0.4); s = st(); check(T + 'the button «companies»', s['on'] == 'companies' and s['n'] == nf and s['press'] == 'false,true', s)
    p.go_back(); wait(0.4); s = st(); check(T + 'Back returns to the machines and the query', s['on'] == 'machines' and 'ibm heron' in s['hash'] and s['n'] < nm, s)
    p.go_back(); wait(0.4); s = st(); check(T + 'Back again returns to the map', s['on'] == '' and s['map'], s)
    p.go_forward(); wait(0.4); s = st(); check(T + 'Forward returns to the list', s['on'] == 'machines', s)
    p.click('#viewsw [data-view=map]'); wait(0.5); s = st(); check(T + 'the button «map» shows the map as it was', s['map'] and s['on'] == '' and p.evaluate("(document.querySelector('#zoomlvl')||{}).value") == zoom, s)
    # the filters, the order, the groups, the columns
    for kind, rr in (('machines', M), ('companies', O)):
        p.evaluate("k=>window.__lists.open(k,'')", kind); p.wait_for_selector('#lists .lx-row'); wait(); total = nm if kind == 'machines' else nf
        if kind == 'companies': p.evaluate("()=>window.__lists.list().restore('companies','scope=all')"); total = len(O)
        if not p.evaluate("()=>{const f=document.querySelector('#lists .lx-fac');return !!f&&f.offsetParent!==null}"): p.click('#lists [data-act=facets]'); wait()
        f = p.evaluate(FACETS); check(T + '%s: %d filter values leave as many rows as they say' % (kind, f['n']), f['n'] > 20 and not f['bad'] and f['left'] == total, f)
        for c, key in ORDER[kind].items():
            for neg in (False, True):
                ids = p.evaluate("([k,s])=>{const X=window.__lists.list(); X.restore(k,s); return X.rows();}", [kind, ('scope=all&' if kind == 'companies' else '') + 'sort=' + ('-' if neg else '') + c])
                check(T + '%s in the order of %s%s, empty ones last' % (kind, '-' if neg else '', c), len(ids) == total and order_ok([key(by[kind][i]) for i in ids], neg), [key(by[kind][i]) for i in ids][:12])
        g = p.evaluate("""([k,t])=>{const X=window.__lists.list(), out=[]; const all=[...document.querySelectorAll('#lists select[data-set=group] option')].map(x=>x.value).filter(Boolean); for(const v of all){ X.restore(k,(k==='companies'?'scope=all&':'')+'group='+v); const rows=document.querySelectorAll('#lists .lx-body .lx-row').length, sum=[...document.querySelectorAll('#lists .lx-g b')].reduce((a,x)=>a+(+x.textContent.replace(/\\D/g,'')),0), ids=new Set([...document.querySelectorAll('#lists .lx-body .lx-row')].map(x=>x.dataset.id)).size; out.push([v,rows,sum,ids]); } return out;}""", [kind, total])
        check(T + '%s: every grouping shows every row' % kind, len(g) >= 3 and all(r == s_ and i == total for _, r, s_, i in g), g)
        w = p.evaluate("""k=>{const X=window.__lists.list(); const cs=[...document.querySelectorAll('#lists [data-col]')].map(x=>x.dataset.col); X.restore(k,'cols='+cs.join()); const hd=document.querySelectorAll('#lists .lx-t thead th').length, tr=document.querySelector('#lists .lx-t tbody .lx-row'); const r=[cs.length,hd,tr?tr.children.length-1:0,document.documentElement.scrollWidth-document.documentElement.clientWidth]; X.restore(k,''); return r;}""", kind)
        check(T + '%s: all columns at once scroll inside the list' % kind, w[0] >= (10 if kind == 'machines' else 8) and w[0] == w[1] == w[2] and w[3] <= 0, w)
    # who stands at a machine and as what, and the same from the side of an organisation: every line of the two columns against the table of roles
    i3 = LANGS.index(L); role = lambda k: d['n']['role'][k][i3]; both = ('owner and operator', 'владелец и оператор', 'בעלים ומפעיל')[i3]; later = (' (to come)', ' (ожидается)', ' (צפויה)')[i3]
    def at(m, o):
        t = both if o in m['ow'] and o in m['op'] else role('ow') if o in m['ow'] else role('op') if o in m['op'] else role('si') if o in m['si'] else ''
        return t + (later if t and o not in m['mk'] and o not in m['hd'] else '')
    CELL = """([k,s,c])=>{const X=window.__lists.list(); X.restore(k,s); return [...document.querySelectorAll('#lists .lx-t tbody .lx-row')].map(tr=>[tr.dataset.id,[...tr.querySelectorAll('.c-'+c+' li')].map(li=>{const a=li.querySelector('a[data-open]'); return a?[a.dataset.open,li.querySelector('small').textContent]:['',(li.textContent.match(/\\d+/)||['0'])[0]];})]);}"""
    def column(kind, st_, c, want):   # want(row) → {id: text}
        bad = []; n = 0
        for i, li in p.evaluate(CELL, [kind, st_, c]):
            w = want(by[kind][i]); got = {x: t for x, t in li if x}; more = sum(int(t) for x, t in li if not x); n += bool(w)
            if any(w.get(x) != t for x, t in got.items()) or len(got) + more != len(w): bad.append((i, li[:4], w))
        return n, bad
    n, bad = column('machines', 'cols=name,wh', 'wh', lambda m: {o: at(m, o) for o in dict.fromkeys(m['hd'] + m['hw'] + [o for o in m['ow'] + m['op'] if o in m['mk']])})
    check(T + 'the column of owners, operators and sites names all of them and the role of each, %d machines' % n, n > 100 and not bad, bad[:3])
    mine = lambda o: {m['id']: ', '.join(x for x in [at(m, o['id'])] + [role(k) for k in ('pa', 'su') if o['id'] in m[k]] if x) for m in M if o['id'] not in m['mk'] and any(o['id'] in m[k] for k in ('ow', 'op', 'si', 'pa', 'su'))}
    n, bad = column('companies', 'scope=all&cols=name,at', 'at', mine)
    check(T + 'the column of machines of other makers names all of them and the role at each, %d organisations' % n, n > 80 and not bad, bad[:3])
    # comparison
    p.evaluate("()=>window.__lists.list().restore('machines','q=heron')"); wait()
    for b in p.query_selector_all('#lists .lx-row .lx-pk')[:3]: b.click()
    p.click('#lists [data-act=cmpon]'); wait(); c = p.evaluate("()=>({th:document.querySelectorAll('#lists .lx-ct thead .lx-n').length, tr:document.querySelectorAll('#lists .lx-ct tbody tr').length, hash:location.hash})")
    check(T + 'three machines side by side', c['th'] == 3 and c['tr'] >= 8 and 'compare=' in c['hash'] and 'show=compare' in c['hash'], c)
    h = p.evaluate("location.hash"); p.evaluate("()=>window.__lists.leave()"); p.evaluate("h=>{location.hash=h}", h); wait(0.5); c2 = p.evaluate("document.querySelectorAll('#lists .lx-ct thead .lx-n').length"); check(T + 'the address of a comparison opens it', c2 == 3, c2)
    # what lies over the list has its own entry in the history: Back takes it off and keeps what was chosen meanwhile
    cmp3 = lambda: p.evaluate("document.querySelectorAll('#lists .lx-ct thead .lx-n').length"); ion = len([r for r in M if r['fam'] == 'ION'])
    p.evaluate("()=>window.__lists.open('machines','q=heron')"); wait(0.4)
    for b in p.query_selector_all('#lists .lx-row .lx-pk')[:2]: b.click()
    p.click('#lists [data-act=cmpon]'); wait(0.4); a1 = cmp3(); p.go_back(); wait(0.5); s = st(); check(T + 'Back from a comparison returns to the rows', a1 == 2 and cmp3() == 0 and s['on'] == 'machines' and 'q=heron' in s['hash'] and 'show=compare' not in s['hash'], (a1, s))
    p.evaluate("()=>window.__lists.open('machines','type=ION')"); wait(0.4); p.click('#lists .lx-row .lx-n'); wait(0.5); a1 = st()['card']; p.fill('#lists .lx-q input', 'ionq'); wait(0.4); n1 = st()['n']; p.go_back(); wait(0.5); s = st()
    check(T + 'Back closes a card and keeps the words typed beside it', a1 and s['card'] == '' and s['on'] == 'machines' and s['n'] == n1 < ion and 'q=ionq' in s['hash'], (a1, n1, s))
    p.evaluate("()=>window.__lists.open('machines','type=ION')"); wait(0.4); p.click('#lists .lx-row .lx-n'); wait(0.5); p.click('#listsw [data-list=companies]'); wait(0.4); p.click('#listsw [data-list=machines]'); wait(0.5); a1 = st()['card']; x = p.query_selector('#lists [data-act=close]')
    if x and x.is_visible(): x.click(); wait(0.5)
    s = st(); check(T + 'the cross closes a card after a look at the other list', s['on'] == 'machines' and s['card'] == '' and s['n'] == ion, (a1, s))
    p.click('#lists .lx-row .lx-n'); wait(0.5); p.evaluate("()=>{location.hash='#machines:type=ATOM'}"); wait(0.5); s = st(); check(T + 'an address entered over an open card is taken as it stands', s['card'] == '' and s['n'] == len([r for r in M if r['fam'] == 'ATOM']), s)
    # the files
    p.evaluate("()=>window.__lists.list().restore('machines','type=ION')"); wait(); n = len([r for r in M if r['fam'] == 'ION'])
    p.click('#lists .lx-more>summary' if p.query_selector('#lists .lx-more>summary') else '#lists details.lx-menu:has([data-act=csv])>summary')
    with p.expect_download() as dl: p.click('#lists [data-act=csv]')
    import csv, io
    t = open(dl.value.path(), encoding='utf-8-sig').read(); rr = list(csv.DictReader(io.StringIO(t)))
    check(T + 'the CSV file holds the rows shown', len(rr) == n and all(r['id'] in by['machines'] and by['machines'][r['id']]['name'] == r['name'].lstrip("'") and r['page'].startswith('http') for r in rr), (len(rr), n, rr[:1]))
    nn = lambda i, k: '; '.join(by['companies'][x]['name'] for x in by['machines'][i][k])
    check(T + 'it says which error figures are the maker\'s own, and names owners and operators', all((r['2q_error_is_makers_own_figure'] == ('' if by['machines'][r['id']]['e2'] is None else 'yes' if by['machines'][r['id']]['e2c'] else 'no')) and r['owner'] == nn(r['id'], 'ow') and r['operator'] == nn(r['id'], 'op') for r in rr) and any(r['owner'] for r in rr), rr[:1])
    p.click('#lists details.lx-menu:has([data-act=json])>summary')
    with p.expect_download() as dl: p.click('#lists [data-act=json]')
    j = json.load(open(dl.value.path(), encoding='utf-8')); check(T + 'the JSON file holds them too, with its source and licence', len(j['rows']) == n and j['licence'] == 'CC BY 4.0' and j['data_as_of'] == d['asof'], {k: v for k, v in j.items() if k != 'rows'})
    # the card
    p.evaluate("()=>window.__lists.open('companies','q=quantinuum')"); wait(); p.click('#lists .lx-row .lx-n'); p.wait_for_selector('#lists .lx-card .recmain, #lists .lx-card .rectitle, #lists .lx-card h2'); p.wait_for_function("()=>!document.querySelector('#lists .lx-card .lx-wait')"); s = st()
    check(T + 'a row opens its card beside the list', 'Quantinuum' in s['card'] and 'open=quantinuum' in s['hash'], s)
    k = p.evaluate("()=>{const a=[...document.querySelectorAll('#lists .lx-cb a[href*=\"/machine/\"]')].find(x=>x.offsetParent); if(!a)return null; const id=a.href.split('/machine/')[1].split('.html')[0]; a.click(); return id;}"); wait(0.7); s = st()
    check(T + 'a machine named in the card opens in the same panel', k in by['machines'] and by['machines'][k]['name'] in s['card'].replace('\u2068', '').replace('\u2069', '') and s['on'] == 'companies', (k, s))
    p.click('#lists [data-act=back]'); wait(0.6); s = st(); check(T + 'and the arrow leads back to the company', 'Quantinuum' in s['card'], s)
    p.click('#lists [data-act=close]'); wait(0.6); s = st(); check(T + 'the cross closes the card', s['card'] == '' and 'open=' not in s['hash'], s)
    # an address, opened anew; another language
    q = ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e))); q.goto(url + '#companies:country=DE&open=eleqtron', wait_until='load'); q.wait_for_selector('#lists .lx-row'); q.wait_for_function("()=>!document.querySelector('#lists .lx-card .lx-wait')"); wait(0.8); s = q.evaluate(STATE)
    want = len([r for r in firms(O, M) if 'DE' in r['cc']]); check(T + 'an address opens its list, filter and card, in the language of the page, at the top of the window', s['on'] == 'companies' and s['n'] == want and 'eleqtron' in s['card'].lower() and -2 <= s['bar'] < 120 and s['lang'] == L and (L == 'en') == ('companies' in s['sum']), s)
    for L2 in [x for x in LANGS if x != L] + [L]:
        q.evaluate("l=>{[...document.querySelectorAll('[data-setlang=\"'+l+'\"]')].find(x=>x.offsetParent).click()}", L2); q.wait_for_function("l=>document.documentElement.lang===l&&!document.documentElement.classList.contains('lang-loading')", arg=L2); wait(0.6); s2 = q.evaluate(STATE)
        check(T + 'switched to %s: the same list, filter, card and place' % L2, s2['n'] == want and s2['on'] == 'companies' and 'eleqtron' in s2['card'].lower() and abs(s2['bar'] - s['bar']) < 30 and (L2 == 'en') == ('companies' in s2['sum']), s2)
    q.close()
    # from the list to the map and to the parts of the page
    p.evaluate("()=>window.__lists.open('machines','open=ibm-heron-r2')"); p.wait_for_selector('#lists .lx-card [data-act=map]'); p.click('#lists .lx-card [data-act=map]'); wait(0.9); s = st(); t = p.evaluate("(document.querySelector('#insp h3')||{}).innerText||''")
    check(T + 'a machine\'s card leads to the map with that machine', s['on'] == '' and s['map'] and 'Heron r2' in t, (s, t))
    p.evaluate("()=>window.__lists.open('companies','')"); wait(0.3); p.evaluate("()=>{const a=[...document.querySelectorAll('nav.toc a[href$=\"s3\"]')].find(x=>x.offsetParent); a.click();}"); wait(0.8); s = st()
    check(T + 'a chapter chosen in the contents keeps the list on the stage', s['on'] == 'companies' and s['y'] > 2000, s)
    chapter_link(p, L, T, False)
    check(T + 'no script errors', not errs, errs[:4]); ctx.close()


def phone_part(br, base, L):
    d, M, O = rows(); nm = len(M); T = 'phone %s: ' % L
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale={'ru': 'ru-RU', 'he': 'he-IL'}.get(L, 'en-US')); p = ctx.new_page(); p.set_default_timeout(15000); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    st = lambda: p.evaluate(STATE); wait = lambda s=0.3: time.sleep(s)
    p.goto(base + FOLDER[L] + 'index.html', wait_until='load'); wait(0.8); p.tap('#listsw [data-list=machines]'); p.wait_for_selector('#lists .lx-row'); wait(0.9); s = st()
    check(T + 'the list opens at the top of the window, nothing wider than the screen', s['on'] == 'machines' and s['n'] == nm and 0 <= s['bar'] < 140 and s['wide'] <= 0, s)
    r = p.evaluate("()=>{const a=document.querySelector('#viewsw').getBoundingClientRect(), b=document.querySelector('#listsw').getBoundingClientRect(); return [a.top,b.top,a.bottom,b.bottom,Math.min(a.left,b.left),Math.max(a.right,b.right)]}"); check(T + 'the four buttons stand on one line inside the screen', abs(r[0] - r[1]) < 3 and r[4] >= 0 and r[5] <= 390, r)
    i = p.evaluate("()=>{const q=document.querySelector('#lists .lx-q').getBoundingClientRect(), s=document.querySelector('#lists .lx-q>.lx-i').getBoundingClientRect(); return [q.left,q.right,s.left,s.right]}"); check(T + 'the glass of the search field stands where the text begins', (i[1] - i[3] < 30) if L == 'he' else (i[2] - i[0] < 30), i)
    p.evaluate("window.scrollBy(0,1500)"); wait(); q = p.evaluate("document.querySelector('#lists .lx-q').getBoundingClientRect().top"); check(T + 'the search field stays in view while the list scrolls', 0 <= q < 120, q)
    y = st()['y']; p.evaluate("()=>{const l=[...document.querySelectorAll('#lists .lx-row')].find(x=>x.getBoundingClientRect().top>200); l.querySelector('.lx-n').click();}"); p.wait_for_function("()=>!document.querySelector('#lists .lx-card .lx-wait')"); wait(); s = st(); c = p.evaluate("()=>{const r=document.querySelector('#lists .lx-card').getBoundingClientRect(); return [r.left,r.top,r.width,r.height]}")
    check(T + 'a card fills the screen', s['card'] and c == [0, 0, 390, 844], (s['card'], c)); w = p.evaluate("()=>{const b=document.querySelector('#lists .lx-cb'); return b.scrollWidth-b.clientWidth}"); check(T + 'nothing in the card is wider than the screen', w <= 0, w)
    p.go_back(); wait(0.5); s = st(); check(T + 'Back closes the card and keeps the place in the list', s['card'] == '' and s['on'] == 'machines' and abs(s['y'] - y) < 60, (y, s))
    p.tap('#lists [data-act=facets]'); wait(0.4); v = p.evaluate("()=>{const f=document.querySelector('#lists .lx-fac').getBoundingClientRect(); return [f.width>200, document.documentElement.scrollWidth-document.documentElement.clientWidth]}"); check(T + 'the filters open over the list', v[0] and v[1] <= 0, v)
    p.evaluate("()=>{document.querySelector('#lists .lx-fac input[data-fv=status]').click()}"); p.tap('#lists .lx-ff [data-act=facets]'); wait(0.4); s = st(); check(T + 'and close on their button with the filter applied', 0 < s['n'] < nm, s)
    p.evaluate("()=>window.__lists.list().restore('machines','')"); wait(); p.tap('#lists [data-act=facets]'); wait(0.4); p.evaluate("()=>{document.querySelector('#lists .lx-fac input[data-fv=type][data-v=ION]').click()}"); wait(); p.go_back(); wait(0.5); s = st(); f = p.evaluate("()=>document.querySelector('#lists').classList.contains('lx-facon')||!!document.querySelector('#lists .lx-facon')")
    check(T + 'Back closes the sheet of the filters and keeps the one chosen in it', not f and s['on'] == 'machines' and s['n'] == len([r for r in M if r['fam'] == 'ION']) and p.evaluate("!document.documentElement.classList.contains('lx-lock')"), (f, s))
    p.evaluate("()=>window.__lists.list().restore('machines','')"); wait(); p.tap('#lists .lx-q input'); p.keyboard.type('heron'); wait(); p.keyboard.press('Enter'); wait(0.4); s = st(); f = p.evaluate("document.activeElement&&document.activeElement.tagName")
    check(T + 'the search key of the keyboard shows the rows, not a card', s['card'] == '' and 0 < s['n'] < 20 and f != 'INPUT', (f, s))
    p.tap('#listsw [data-list=companies]'); wait(0.7); s = st(); check(T + 'the companies', s['on'] == 'companies' and s['wide'] <= 0, s)
    # every company's card, its width on a phone
    wide = p.evaluate("""async()=>{const X=window.__lists.list(), out=[]; for(const id of X.rows().slice(0,12)){ X.restore('companies','open='+id); for(let i=0;i<60&&document.querySelector('#lists .lx-card .lx-wait');i++)await new Promise(r=>setTimeout(r,25)); const b=document.querySelector('#lists .lx-cb'); if(b.scrollWidth>b.clientWidth)out.push([id,b.scrollWidth-b.clientWidth]); } X.restore('companies',''); return out;}""")
    check(T + 'twelve company cards fit the screen', not wide, wide); chapter_link(p, L, T, True); check(T + 'no script errors', not errs, errs[:4]); ctx.close()


def pages_part(br, base, L):
    """the two index pages, with scripts and without, and the card of every organisation as a page"""
    d, M, O = rows(); T = 'pages %s: ' % L; ctx = br.new_context(viewport={'width': 1280, 'height': 850}); p = ctx.new_page(); p.set_default_timeout(15000); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    for kind, folder, n in (('machines', 'machine', len(M)), ('companies', 'organisation', len(firms(O, M)))):
        p.goto(base + FOLDER[L] + folder + '/index.html', wait_until='load'); p.wait_for_selector('[data-lists] .lx-row'); r = p.evaluate("()=>({n:window.__Lists.page.rows().length, wide:document.documentElement.scrollWidth-document.documentElement.clientWidth, lang:(document.querySelector('[data-lists] .lx-sum p')||{}).innerText})")
        check(T + 'the index page of %s carries the list' % kind, r['n'] == n and r['wide'] <= 0, r)
        p.goto(base + FOLDER[L] + folder + '/index.html#q=ibm', wait_until='load'); p.wait_for_selector('[data-lists] .lx-row'); k = p.evaluate("window.__Lists.page.rows().length"); check(T + '%s: a query in the address of the index page' % kind, 0 < k < n, k)
    bare = br.new_context(java_script_enabled=False, viewport={'width': 1280, 'height': 850}); q = bare.new_page(); q.goto(base + FOLDER[L] + 'organisation/index.html', wait_until='load'); k = q.locator('[data-lists] a[href$=".html"]:visible').count(); check(T + 'without scripts the index page shows every organisation', k >= len(O), k); bare.close()
    small = br.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); q = small.new_page(); bad = []
    for i, o in enumerate(O):
        if i % 3 != LANGS.index(L) % 3: continue       # a third of the cards in each language
        q.goto(base + FOLDER[L] + 'organisation/' + o['id'] + '.html', wait_until='domcontentloaded'); w = q.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        if w > 0: bad.append((o['id'], w))
    check(T + 'the organisations\' cards fit a phone', not bad, bad); small.close(); check(T + 'no script errors', not errs, errs[:4]); ctx.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--browser', nargs='*', metavar='part'); ap.add_argument('--lang', action='append'); ap.add_argument('--quiet', action='store_true'); a = ap.parse_args(); QUIET[0] = a.quiet
    if a.browser is None:
        data_checks()
    else:
        from playwright.sync_api import sync_playwright
        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *x): pass
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start(); base = 'http://127.0.0.1:%d/' % srv.server_port
        parts = a.browser or ['search', 'desktop', 'phone', 'pages']; langs = [L for L in LANGS if not a.lang or L in a.lang]
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            if 'search' in parts: search_part(br, base)
            for name, f in (('desktop', desktop_part), ('phone', phone_part), ('pages', pages_part)):
                if name in parts:
                    for L in langs: f(br, base, L)
            br.close()
        srv.shutdown()
    print('lists: %d ok, %d failed' % (OKS[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__': sys.exit(main())
