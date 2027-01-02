# -*- coding: utf-8 -*-
"""The organisations of a machine and the role of each (3 Jan 2027): who made it, who took part, who supplied which part, and who owns,
runs and hosts each installed unit.

    parties.of(mid)             → {'maker': [e…], 'partner': [e…], 'supplier': [e…], 'units': [u…], 'kept': 'access class' or ''}
                                  e = {'org', 'as', 'part', 'url', 'quote', 'chk'}   u = {'key', 'own', 'city', 'cc', 'state', 'since', 'owner', 'operator', 'site'}
    parties.holders(mid, role)  → the organisations that own / run / host it, the maker itself where the rule says so
    parties.roles(slug)         → {role: {machine id: [unit keys]}} of an organisation
    parties.organisation(slug)  → its entry: data/orgs/organisations.json (the builders) or data/orgs/parties.json (the others)
    parties.html(L, mid, base)  → the section of the machine's page
    parties.units_table(…)      → the units of several machines, for an organisation's card

The statements come from data/register/machine-parties.csv; what the roles mean, when a row is needed and what follows from no row is
written in data/register/machine-parties.md. This module invents nothing: a role without a row is printed as not stated, except the two
rules of that file (the maker is the organisation the register files the machine under; a machine that only its builders use, or that they
open through their own cloud, is kept and run by them)."""
import collections, csv, functools, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
CSV = os.path.join(ROOT, 'data', 'register', 'machine-parties.csv')
ORGS = os.path.join(ROOT, 'data', 'orgs', 'parties.json')
FIELDS = ('machine_id', 'unit', 'role', 'org', 'as', 'part', 'city', 'cc', 'state', 'since', 'url', 'quote', 'chk')
ROLES = ('maker', 'partner', 'supplier', 'owner', 'operator', 'site')
OF_MACHINE, OF_UNIT = ROLES[:3], ROLES[3:]
ROLE_N = {'maker': ('Maker', 'Изготовитель', 'יצרן'), 'partner': ('Took part in the work', 'Участвовали в разработке', 'השתתפו בפיתוח'), 'supplier': ('Supplied parts', 'Поставили части', 'סיפקו רכיבים'),
          'owner': ('Owner', 'Владелец', 'בעלים'), 'operator': ('Runs it', 'Эксплуатирует', 'מפעיל'), 'site': ('Where it stands', 'Где стоит', 'היכן היא עומדת')}
ROLE_S = {'maker': ('maker', 'изготовитель', 'יצרן'), 'partner': ('development partner', 'участник разработки', 'שותף לפיתוח'), 'supplier': ('supplier', 'поставщик', 'ספק'),
          'owner': ('owner', 'владелец', 'בעלים'), 'operator': ('operator', 'оператор', 'מפעיל'), 'site': ('site', 'площадка', 'אתר')}
STATES = {   # of a unit, in the order the table prints them; the second triple goes before a date
    'in operation': (('in operation', 'работает', 'בהפעלה'), ('in operation since ', 'работает с ', 'בהפעלה מאז ')),
    'installed': (('installed', 'установлена', 'מותקנת'), ('installed ', 'установлена, ', 'הותקנה, ')),
    'delivered': (('delivered', 'поставлена', 'סופקה'), ('delivered ', 'поставлена, ', 'סופקה, ')),
    'under construction': (('under construction', 'строится', 'בבנייה'), ('under construction, ', 'строится, ', 'בבנייה, ')),
    'ordered': (('ordered', 'заказана', 'הוזמנה'), ('ordered ', 'заказана, ', 'הוזמנה, ')),
    'planned': (('planned', 'запланирована', 'מתוכננת'), ('planned for ', 'запланирована на ', 'מתוכננת ל-')),
    'retired': (('retired', 'выведена из эксплуатации', 'הוצאה משימוש'), ('retired ', 'выведена из эксплуатации, ', 'הוצאה משימוש, '))}
PARTS = {   # the named parts of a supplier
    'processor': ('processor', 'процессор', 'מעבד'), 'chip fabrication': ('chip fabrication', 'изготовление чипов', 'ייצור השבבים'), 'control': ('control electronics', 'управляющая электроника', 'אלקטרוניקת בקרה'),
    'software': ('software', 'программное обеспечение', 'תוכנה'), 'traps': ('ion traps', 'ионные ловушки', 'מלכודות יונים'), 'cryogenics': ('cryogenics', 'криогенная техника', 'קריוגניקה'), 'optics': ('optics and lasers', 'оптика и лазеры', 'אופטיקה ולייזרים'),
    'photonic chips': ('photonic chips', 'фотонные чипы', 'שבבים פוטוניים'), 'photon sources': ('photon sources', 'источники фотонов', 'מקורות פוטונים'), 'detectors': ('detectors', 'детекторы', 'גלאים'),
    'integration': ('integration', 'сборка системы', 'אינטגרציה'), 'architecture': ('architecture and compiler', 'архитектура и компилятор', 'ארכיטקטורה ומהדר'), 'hosting': ('data centre', 'центр обработки данных', 'מרכז נתונים'),
    'classical computing': ('classical computers', 'классические вычислители', 'מחשוב קלאסי')}
TO_COME = ('under construction', 'ordered', 'planned')   # the states of a unit that nobody has yet
OWN = '*'   # the key of the maker's own units beside those of its customers


def _rows(path=CSV):
    if not os.path.exists(path): return []
    return [{k: (r.get(k) or '').strip() for k in FIELDS} for r in csv.DictReader(open(path, encoding='utf-8'))]


@functools.lru_cache(None)
def rows(): return tuple(_rows())


@functools.lru_cache(None)
def extra():
    """the organisations that build no machine of the register under their own name: {slug: entry}"""
    return {o['slug']: o for o in json.load(open(ORGS, encoding='utf-8'))['organisations']} if os.path.exists(ORGS) else {}


@functools.lru_cache(None)
def _by():
    import orgs
    return dict({o['slug']: o for o in orgs.load()['organisations']}, **extra())


def organisation(slug): return _by()[slug]


def name(slug): return _by()[slug]['name'] if slug in _by() else slug


@functools.lru_cache(None)
def _mach():
    return {m['id']: m for m in json.load(open(os.path.join(ROOT, 'data', 'machines.json'), encoding='utf-8'))['machines']}


def _entry(r): return {'org': r['org'], 'as': r['as'], 'part': [p.strip() for p in r['part'].split(';') if p.strip()], 'url': r['url'], 'quote': r['quote'], 'chk': int(r['chk'] or 0)}


@functools.lru_cache(None)
def _table():
    t = collections.defaultdict(list)
    for r in rows(): t[r['machine_id']].append(r)
    return t


KEPT = ('lab', 'cloud', 'program', 'past')   # the classes of access (lists.ACCESS_CLASSES) that only the builders of a machine, or whoever runs it for them, can give


@functools.lru_cache(None)
def of(mid):
    import lists, orgs
    from machines_chapter import status_class
    rr = _table().get(mid, []); m = _mach()[mid]; out = {k: [_entry(r) for r in rr if r['role'] == k] for k in OF_MACHINE}
    if not out['maker']: out['maker'] = [{'org': orgs.slug_for_machine(mid) or '', 'as': '', 'part': [], 'url': '', 'quote': '', 'chk': 0}]
    units = collections.OrderedDict()
    for r in rr:
        if r['role'] not in OF_UNIT: continue
        u = units.setdefault(r['unit'], {'key': r['unit'], 'own': r['unit'] == OWN, 'city': '', 'cc': '', 'state': '', 'since': '', 'owner': [], 'operator': [], 'site': []})
        for k in ('city', 'cc', 'state', 'since'): u[k] = u[k] or r[k]
        if not any(e['org'] == r['org'] and e['as'] == r['as'] for e in u[r['role']]): u[r['role']].append(_entry(r))
    for u in units.values():
        if u['own']:
            for k in ('owner', 'operator'): u[k] = u[k] or [dict(e, url='', quote='') for e in out['maker'][:1]]
    st = list(STATES); out['units'] = sorted(units.values(), key=lambda u: (not u['own'], st.index(u['state']) if u['state'] in STATES else len(st), [-int(x) for x in re.findall(r'\d+', u['since'])[:3]], u['key'].lower()))
    acc = [a for a in lists.access_classes(m.get('access')) if a in KEPT]
    mine = not rr or (orgs.slug_for_machine(mid) or '') in [e['org'] for e in out['maker'] + out['partner']]   # a machine filed under the centre that runs it is not kept by its maker
    out['kept'] = acc[0] if acc and mine and not out['units'] and status_class(m['status']) in ('DEPLOYED', 'DEMONSTRATED', 'RETIRED', 'OTHER') else ''
    return out


def has_it(mid, to_come=False):
    """who has a unit beside its makers: owners, then operators, then hosts; to_come: who has ordered one or is to get it"""
    p = of(mid); mk = {e['org'] for e in p['maker']}
    return list(dict.fromkeys(e['org'] for k in OF_UNIT for u in p['units'] if (u['state'] in TO_COME) == to_come for e in u[k] if e['org'] not in mk))


def holders(mid, role):
    """the slugs of the organisations in this role, in the order of the units; for a machine its makers keep, the makers"""
    p = of(mid)
    if role in OF_MACHINE: return list(dict.fromkeys(e['org'] for e in p[role]))
    if p['kept'] and role != 'site': return [e['org'] for e in p['maker']]
    return list(dict.fromkeys(e['org'] for u in p['units'] for e in u[role]))


@functools.lru_cache(None)
def _roles():
    t = collections.defaultdict(lambda: {k: collections.OrderedDict() for k in ROLES})
    for mid in _mach():
        p = of(mid)
        for k in OF_MACHINE:
            for e in p[k]: t[e['org']][k].setdefault(mid, [])
        for u in p['units']:
            for k in OF_UNIT:
                for e in u[k]: t[e['org']][k].setdefault(mid, []).append(u['key'])
    return t


def roles(slug): return _roles()[slug]


def others(slug):
    """the machines of other makers that it owns, runs or hosts: {machine id: {unit key: [roles]}}"""
    R = roles(slug); out = collections.OrderedDict()
    for k in OF_UNIT:
        for mid, us in R[k].items():
            if mid in R['maker']: continue
            for u in us: out.setdefault(mid, collections.OrderedDict()).setdefault(u, []).append(k)
    return out


# ---------- what the pages print
def _T():
    import cards, org_card
    return cards.T, cards.esc, cards.ea, org_card.day, org_card.host


def _org(L, base, e):
    """the name as a link to its card, and the name it acts under here: «CEA (TGCC)»"""
    T, esc, ea, day, host = _T(); n = name(e['org'])
    return '<a href="%sorganisation/%s.html"><bdi>%s</bdi></a>%s' % (base, ea(e['org']), esc(n), ' (<bdi>%s</bdi>)' % esc(e['as']) if e['as'] and e['as'] != n else '')


def _src(L, es):
    """the pages the statements stand on, each once: the site's name, the words of the page as its hint"""
    T, esc, ea, day, host = _T(); out = collections.OrderedDict()
    for e in es:
        if e['url'] and e['quote'] not in out.setdefault(e['url'], []) and e['quote']: out[e['url']].append(e['quote'])
    seen = collections.Counter(); h = []
    for u, q in out.items():
        n = host(u); seen[n] += 1
        h.append('<a href="%s" target="_blank" rel="noopener"%s>%s</a>' % (ea(u), ' title="%s"' % ea(' … '.join('«%s»' % x for x in q)) if q else '', esc(n) if seen[n] == 1 else '[%d]' % seen[n]))
    once = any(e['url'] and e['chk'] < 2 for e in es)
    return ' <span class="oc-src">%s%s</span>' % (', '.join(h), ' · ' + esc(T(L, 'read once', 'прочитано один раз', 'נקרא פעם אחת')) if once else '') if h else ''


def place(L, u):
    """«Гархинг, Германия»"""
    import lists
    T, esc, ea, day, host = _T(); c = [u['city']] + list(lists.W.CITY.get(u['city']) or (u['city'],) * 2)
    return ', '.join(esc(x) for x in dict.fromkeys((T(L, *c), T(L, *lists.COUNTRIES[u['cc']]) if u['cc'] else '')) if x)   # «Singapore» once


def state(L, u):
    T, esc, ea, day, host = _T()
    if not u['state']: return ''
    w, d = STATES[u['state']]; return esc(T(L, *d) + day(L, u['since']) if u['since'] else T(L, *w))


def _unit_es(u): return u['owner'] + u['operator'] + u['site']


def _none(L, *t):
    T, esc, ea, day, host = _T(); return '<span class="oc-none">%s</span>' % esc(T(L, *(t or ('not named', 'не назван', 'לא צוין'))))


def _names(L, base, es): return ', '.join(_org(L, base, e) for e in es)


def label(u):
    """the unit's own name («Euro-Q-Exa», «Ruby»); '' where its key is only the name of an organisation beside it or of the city"""
    k = u['key'].lower()
    return '' if u['own'] or k == u['city'].lower() or any(k in {str(x).lower() for x in [name(e['org']), e['as']] + list((_by().get(e['org']) or {}).get('aliases') or [])} for e in _unit_es(u)) else u['key']


def _where(L, base, u):
    """a unit and its place: its own name; the host, where it is not the owner or the operator; the city and the country"""
    T, esc, ea, day, host = _T(); n = label(u)
    site = [e for e in u['site'] if not any(e['org'] == x['org'] for x in u['owner'] + u['operator'])]
    head = esc(T(L, 'the maker’s own', 'у самого изготовителя', 'אצל היצרן עצמו')) if u['own'] else '<b><bdi>%s</bdi></b>' % esc(n) if n else ''
    return ', '.join(x for x in (head, _names(L, base, site), place(L, u)) if x)


def html(L, mid, base):
    """the section of the machine's page: its organisations by role; a table where the register names two installed units or more"""
    T, esc, ea, day, host = _T(); p = of(mid); out = []
    line = lambda t, body, es=(), note='': out.append('<div class="oc-f"><dt>%s</dt><dd>%s%s%s</dd></div>' % (esc(T(L, *t)), body, '<small>%s</small>' % esc(T(L, *note)) if note else '', _src(L, es)))
    mk = p['maker']; line(ROLE_N['maker'] if len(mk) == 1 else ('Makers, together', 'Изготовители, вместе', 'יצרנים, יחד'), _names(L, base, mk), mk)
    if p['partner']: line(ROLE_N['partner'], _names(L, base, p['partner']), p['partner'])
    if p['supplier']:
        line(ROLE_N['supplier'], '<br>'.join('%s: %s%s' % (_org(L, base, e), esc(', '.join(T(L, *PARTS[x]) for x in e['part'])), _src(L, [e])) for e in p['supplier']))
    us = p['units']
    if p['kept']:
        line(('Owner and operator', 'Владелец и оператор', 'בעלים ומפעיל'), esc(T(L, 'the maker itself', 'сам изготовитель', 'היצרן עצמו') if len(mk) == 1 else T(L, 'the makers themselves', 'сами изготовители', 'היצרנים עצמם')), note=KEPT_WHY[p['kept']])
    elif len(us) == 1 and not us[0]['own']:
        u = us[0]; same = [e['org'] for e in u['owner']] == [e['org'] for e in u['operator']] and u['owner']
        if same: line(('Owner and operator', 'Владелец и оператор', 'בעלים ומפעיל'), _names(L, base, [a if a['as'] else b for a, b in zip(u['owner'], u['operator'])]), u['owner'] + u['operator'])
        else:
            line(ROLE_N['owner'], _names(L, base, u['owner']) or _none(L, 'not named in the sources read', 'в прочитанных источниках не назван', 'לא צוין במקורות שנקראו'), u['owner'])
            line(ROLE_N['operator'], _names(L, base, u['operator']) or _none(L, 'not named in the sources read', 'в прочитанных источниках не назван', 'לא צוין במקורות שנקראו'), u['operator'])
        w = _where(L, base, u); s = state(L, u)
        if w: line(ROLE_N['site'], w, u['site'])
        if s: line(('State', 'Состояние', 'מצב'), s)
    elif not us:
        from machines_chapter import status_class
        none = status_class(_mach()[mid]['status']) in ('PLANNED', 'ANNOUNCED')
        line(('Owner and operator', 'Владелец и оператор', 'בעלים ומפעיל'), _none(L, 'none yet: the machine is announced or planned', 'пока нет: машина объявлена или только запланирована', 'עדיין אין: המכונה הוכרזה או רק מתוכננת') if none else
             _none(L, 'not named in the sources read', 'в прочитанных источниках не названы', 'לא צוינו במקורות שנקראו'))
    h = '<dl class="oc-facts">%s</dl>' % ''.join(out)
    if us and not (len(us) == 1 and not us[0]['own']):
        h += '<h3>%s</h3>%s' % (esc(T(L, 'Its units and orders', 'Её экземпляры и заказы', 'היחידות וההזמנות שלה')), units_table(L, base, [(mid, u) for u in us], ('where', 'owner', 'operator', 'state')))
    return '<section class="oc pp"><h2 class="oc-h">%s</h2>%s</section>' % (esc(T(L, 'Who made it, who owns it, who runs it', 'Кто изготовил, кто владеет, кто эксплуатирует', 'מי ייצר, מי הבעלים, מי מפעיל')), h)


KEPT_WHY = {'lab': ('by the register’s access entry: laboratory only', 'по записи реестра о доступе: только в лаборатории', 'לפי רישום הגישה במרשם: במעבדה בלבד'),
            'cloud': ('by the register’s access entry: through its maker’s cloud', 'по записи реестра о доступе: через облако', 'לפי רישום הגישה במרשם: דרך הענן'),
            'program': ('by the register’s access entry: open by application or to partners', 'по записи реестра о доступе: по заявке или для партнёров', 'לפי רישום הגישה במרשם: לפי בקשה או לשותפים'),
            'past': ('by the register’s access entry: it was open and is closed now', 'по записи реестра о доступе: была открыта, теперь закрыта', 'לפי רישום הגישה במרשם: הייתה פתוחה וכעת סגורה')}
COL_T = {'machine': ('Machine', 'Машина', 'מכונה'), 'owner': ('Owner', 'Владелец', 'בעלים'), 'operator': ('Operator', 'Оператор', 'מפעיל'), 'where': ('Place', 'Где стоит', 'מיקום'),
         'state': ('State', 'Состояние', 'מצב'), 'role': ('Role', 'Роль', 'תפקיד'), 'part': ('What exactly', 'Что именно', 'מה בדיוק')}


def units_table(L, base, items, cols, slug=''):
    """items: (machine id, unit, …); the first column is a row's heading, the sources stand under the last one. role: what the organisation `slug` is at this unit"""
    T, esc, ea, day, host = _T(); out = []
    for mid, u in items:
        m = _mach()[mid]; c = []
        for k in cols:
            if k == 'machine':
                mk = [e for e in of(mid)['maker'] if e['org'] != slug]
                x = '<a href="%smachine/%s.html"><bdi>%s</bdi></a>%s' % (base, ea(mid), esc(m['name']), '<small>%s</small>' % ', '.join('<bdi>%s</bdi>' % esc(name(e['org'])) for e in mk) if mk else '')
            elif k in ('owner', 'operator'): x = _names(L, base, u[k]) or _none(L)
            elif k == 'where': x = _where(L, base, u) or _none(L, 'place not named', 'место не названо', 'המיקום לא צוין')
            elif k == 'state': x = state(L, u) + _src(L, _unit_es(u))
            elif k == 'role':
                r = [q for q in OF_UNIT if any(e['org'] == slug for e in u[q])]; r = r if r == ['site'] else [q for q in r if q != 'site']
                x = esc(T(L, ' and ', ' и ', ' ו').join(T(L, *ROLE_S[q]) for q in r))
            c.append('<td%s>%s</td>' % (' data-l="%s"' % ea(T(L, *COL_T[k])) if k in ('owner', 'operator') else '' if x else ' class="pp-na"', x or '—') if c else '<th scope="row">%s</th>' % x)
        out.append('<tr>%s</tr>' % ''.join(c))
    return '<div class="oc-tw"><table class="oc-t pp-t"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (''.join('<th scope="col">%s</th>' % esc(T(L, *COL_T[k])) for k in cols), ''.join(out))


def parts_table(L, base, slug):
    """the machines for which the organisation supplied a part"""
    T, esc, ea, day, host = _T(); out = []
    for mid in roles(slug)['supplier']:
        es = [e for e in of(mid)['supplier'] if e['org'] == slug]; m = _mach()[mid]
        out.append('<tr><th scope="row"><a href="%smachine/%s.html"><bdi>%s</bdi></a><small>%s</small></th><td>%s%s</td></tr>' % (base, ea(mid), esc(m['name']), ', '.join('<bdi>%s</bdi>' % esc(name(e['org'])) for e in of(mid)['maker'] if e['org'] != slug),
                                                                                              esc(', '.join(T(L, *PARTS[x]) for e in es for x in e['part'])), _src(L, es)))
    return '<div class="oc-tw"><table class="oc-t pp-t"><thead><tr><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table></div>' % (esc(T(L, *COL_T['machine'])), esc(T(L, *COL_T['part'])), ''.join(out)) if out else ''


PARTY_CSS = """
/* the organisations of a machine, by role (3 Jan 2027, build/parties.py); the tables and lines are those of the organisation's card */
.pp{margin:0 0 22px} .oc .oc-none{color:var(--ink2)} .oc .pp-t td,.oc .pp-t th{min-width:96px} .oc .pp-t .oc-src{display:block} .oc.pp .oc-facts+h3{margin-top:20px}
@container (max-width:640px){.oc .pp-t td.pp-na{display:none}}
"""
