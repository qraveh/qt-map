# -*- coding: utf-8 -*-
"""The card of an organisation (2 Jan 2027): who it is, its quantum computers, its history and everything the Atlas says about it.

    Card(...).html(o, lang, base)   → the body of dist/<lang>/organisation/<slug>.html under the title; the lists of the main page
                                      (build/lists) read the same page into the panel beside the list

What it prints and where each part comes from:
  identity, summary, facts, events   data/orgs/profiles.json — researched facts, each with the page it was read on, the date it is of and
                                     the words of the source (format and rules: data/orgs/README.md)
  its machines, by role              build/parties.py (data/register/machine-parties.csv): those it made, alone or with others, and where their units
                                     stand; those it took part in; those of other makers that it owns, runs or hosts; those it supplied parts for
  what the Atlas says                org_knowledge (the briefs' participants and money lines, the dated facts, the roadmaps of §8.4), the
                                     technologies, codes and records of its machines
An organisation without a profile prints the parts the Atlas has; one that makes no machine (data/orgs/parties.json) has the same card, which is
then short. Headings stand one level under the page's title; the class names
begin with `oc-`, their styles are ORG_CSS, a part of record.css.
"""
import collections, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import regvocab
from cards import T, esc, ea, FAMN, FAMC, _records, to_exponential
from langs import LANGS, pick

PROFILES = os.path.join(ROOT, 'data', 'orgs', 'profiles.json')
FACT_T = [   # the order of the facts on the card, and their names
    ('legal_name', ('Registered name', 'Зарегистрирована как', 'שם רשום')), ('kind', ('Form', 'Форма', 'צורה')), ('parent', ('Owner', 'Владелец', 'בעלים')),
    ('listing', ('Exchange', 'Биржа', 'בורסה')), ('founded', ('Founded', 'Основана', 'הוקמה')), ('founders', ('Founders', 'Основатели', 'מייסדים')), ('origin', ('Origin', 'Происхождение', 'מוצא')),
    ('hq', ('Head office', 'Штаб-квартира', 'מטה')), ('sites', ('Other sites', 'Другие площадки', 'אתרים נוספים')), ('ceo', ('Head', 'Руководитель', 'בראשה')), ('employees', ('Staff', 'Сотрудники', 'עובדים')),
    ('funding_total', ('Raised in total', 'Привлекла всего', 'גייסה בסך הכול')), ('valuation', ('Valuation', 'Оценка компании', 'הערכת שווי')), ('revenue', ('Revenue', 'Выручка', 'הכנסות')),
    ('systems', ('Sold and delivered', 'Продано и поставлено', 'נמכר וסופק')), ('products', ('Products', 'Продукты', 'מוצרים')), ('access', ('Access to its machines', 'Доступ к её машинам', 'גישה למכונותיה')),
    ('fab', ('Where the processors are made', 'Где делают процессоры', 'היכן מיוצרים המעבדים')), ('customers', ('Customers', 'Заказчики', 'לקוחות')), ('partners', ('Partners', 'Партнёры', 'שותפים')), ('roadmap', ('Plans', 'Планы', 'תוכניות'))]
FACT_G = [(('Who it is', 'Кто это', 'מי היא'), ('legal_name', 'kind', 'parent', 'listing', 'founded', 'founders', 'origin', 'hq', 'sites', 'ceo', 'employees')),
          (('Money', 'Деньги', 'כסף'), ('funding_total', 'valuation', 'revenue')),
          (('What it makes and for whom', 'Что делает и для кого', 'מה היא מייצרת ולמי'), ('systems', 'products', 'access', 'fab', 'customers', 'partners', 'roadmap'))]
EVENT_T = {'founding': ('founding', 'основание', 'ייסוד'), 'funding': ('funding', 'инвестиции', 'גיוס'), 'grant': ('grant', 'грант', 'מענק'), 'contract': ('contract', 'контракт', 'חוזה'), 'listing': ('listing', 'биржа', 'בורסה'),
           'merger': ('merger', 'слияние', 'מיזוג'), 'acquisition': ('acquisition', 'покупка', 'רכישה'), 'product': ('machine', 'машина', 'מכונה'), 'delivery': ('delivery', 'поставка', 'אספקה'), 'facility': ('site', 'площадка', 'אתר'),
           'leadership': ('management', 'руководство', 'הנהלה'), 'partnership': ('partnership', 'партнёрство', 'שותפות'), 'record': ('result', 'результат', 'תוצאה'), 'programme': ('programme', 'программа', 'תוכנית')}
LINK_T = {'news': ('news', 'новости', 'חדשות'), 'investors': ('investors', 'инвесторам', 'למשקיעים'), 'docs': ('documentation', 'документация', 'תיעוד'), 'roadmap': ('roadmap', 'дорожная карта', 'מפת דרכים')}
MON = {'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 'ru': 'янв фев мар апр мая июн июл авг сен окт ноя дек'.split(), 'he': 'ינו׳ פבר׳ מרץ אפר׳ מאי יוני יולי אוג׳ ספט׳ אוק׳ נוב׳ דצמ׳'.split()}
CUR = {'USD': '$', 'EUR': '€', 'GBP': '£', 'JPY': '¥', 'CAD': 'CA$', 'AUD': 'A$', 'CNY': 'CN¥', 'INR': '₹', 'ILS': '₪', 'KRW': '₩', 'DKK': 'DKK ', 'CHF': 'CHF '}
ALGO = {'hubbard-lattice': ('Hubbard model', 'модель Хаббарда', 'מודל האברד'), 'dynamics-trotter': ('dynamics of a spin system', 'динамика спиновой системы', 'דינמיקה של מערכת ספינים'), 'cuprate-pnictide': ('cuprates and pnictides', 'купраты и пниктиды', 'קופרטים ופניקטידים'),
        'shor-ecdlp256': ('breaking ECC-256', 'взлом ECC-256', 'פריצת ECC-256'), 'qpe-femoco': ('FeMoco', 'FeMoco', 'FeMoco'), 'qpe-p450': ('P450', 'P450', 'P450'), 'shor-rsa2048': ('breaking RSA-2048', 'взлом RSA-2048', 'פריצת RSA-2048'), 'qpe-catalyst': ('catalyst chemistry', 'химия катализаторов', 'כימיה של זרזים')}
_P = {}


def profiles():
    """data/orgs/profiles.json, or an empty file's form where there is none yet"""
    if 'p' not in _P: _P['p'] = json.load(open(PROFILES, encoding='utf-8')) if os.path.exists(PROFILES) else {'profiles': {}}
    return _P['p']


def words(v, L):
    """a value of the profile in the page's language: a {en, ru, he} text, or a name that is the same in all of them"""
    return pick(L, v) if isinstance(v, dict) and 'en' in v else str(v)


def money(L, n, cur, short=False):
    """«EUR 545000000» → €545 million, €545 млн, €545 מיליון; short: €545M, for a tile or a table's cell. Four significant digits, the decimal point in
    every language (as in the briefs), an amount under a million in full; kept left to right inside Hebrew"""
    u, x = '', float(n); c = CUR.get(cur, cur + ' ')
    for lim, a, w in ((1e12, ('T', '\u00a0трлн', 'T'), ('trillion', 'трлн', 'טריליון')), (1e9, ('B', '\u00a0млрд', 'B'), ('billion', 'млрд', 'מיליארד')), (1e6, ('M', '\u00a0млн', 'M'), ('million', 'млн', 'מיליון'))) + (((1e3, ('K', '\u00a0тыс.', 'K'), None),) if short else ()):
        if x >= lim: x /= lim; u = T(L, *a) if short else '\u00a0' + T(L, *w); break
    s = '{:,}'.format(int(x)) if x >= 1000 else '%g' % float('%.4g' % x)
    return '\u2066%s%s%s\u2069' % (c, s, u) if short or L != 'he' or not u else '\u2066%s%s\u2069%s' % (c, s, u)


ROUND_REST = {'extension': ('расширение', 'הרחבה'), 'first close': ('первое закрытие', 'סגירה ראשונה'), 'second close': ('второе закрытие', 'סגירה שנייה')}


def round_name(L, r):
    """«Series A, extension» → Раунд A, расширение / סבב A, הרחבה; None for a name that this function does not know (profiles_check.py asks for such names)"""
    base, _, rest = r.partition(', '); m = re.fullmatch(r'Series ([A-H]\d?\+?)', base)
    if not (m or base in ('Seed', 'Pre-seed')) or (rest and rest not in ROUND_REST): return None
    head = T(L, base, 'Раунд ' + m.group(1), 'סבב ' + m.group(1)) if m else T(L, base + ' round', {'Seed': 'Посевной раунд', 'Pre-seed': 'Предпосевной раунд'}[base], 'סבב ' + base)
    return head + (', ' + T(L, rest, *ROUND_REST[rest]) if rest else '')


def event_text(L, e):
    """the line of an event: its own text, or, for money raised, the line made of its fields, so that the three languages cannot differ; then its note"""
    note = '; ' + words(e['note'], L) if e.get('note') else ''
    if e.get('text'): return words(e['text'], L) + note
    r = e.get('round') or ''; who = ', '.join(e.get('lead') or [])
    head = round_name(L, r) or r if r else T(L, 'Raised', 'Привлечено', 'גויסו')
    s = head + (': ' if r else ' ') + (T(L, 'over ', 'более ', 'מעל ') if e.get('over') else '') + money(L, e['n'], e['cur'])
    return s + (T(L, ', led by ', ', ведущий инвестор ' if len(e['lead']) == 1 else ', ведущие инвесторы ', ', בהובלת ') + who if who else '') + note


def day(L, d):
    """2026-12-15 → 15 Dec 2026; 2026-12 → Dec 2026; a year stays a year"""
    p = str(d).split('-')
    if not all(x.isdigit() for x in p): return ' '.join(reversed(p)) if re.match(r'\d{4}-(Q|H)\d$', str(d)) else str(d)   # 2025-Q4 → Q4 2025
    if len(p) == 1: return p[0]
    m = MON[L][int(p[1]) - 1]
    if L == 'ru' and len(p) == 2: m = {'мая': 'май'}.get(m, m)
    return ' '.join(x for x in ((str(int(p[2])) if len(p) > 2 else ''), ('ב' if L == 'he' and len(p) > 2 else '') + m, p[0]) if x)


def name(s): return '<bdi>%s</bdi>' % esc(s)   # a name of a machine, a company or a person keeps its own direction inside Hebrew


def more(f): return bool(f.get('over')) or str(words(f.get('v', ''), 'en')).strip().endswith('+')   # the source says "more than"


def staff(L, f): return qn(L, f['n']) + ('+' if more(f) else '')


def dates(L, s):
    """a brief's line as the card prints it: its ISO dates in words (2026-06-17 → 17 Jun 2026, 2026-01-19/20 → 19–20 Jan 2026, 2026-Q2 → Q2 2026), its empty cells (« · — · ») left out"""
    s = re.sub(r'(?: · [—–-](?= · |$))+', '', s); s = re.sub(r'\b((?:19|20)\d\d)-([QH]\d)\b', r'\2 \1', s)
    s = re.sub(r'\b((?:19|20)\d\d-\d\d-)(\d\d)/(\d\d)\b', lambda m: '%d–%s' % (int(m.group(2)), day(L, m.group(1) + m.group(3))), s)
    return re.sub(r'\b(?:19|20)\d\d-\d\d(?:-\d\d)?\b', lambda m: day(L, m.group(0)), s)


def host(u):
    m = re.match(r'https?://(?:www\.)?([^/]+)', u); return m.group(1) if m else u


def qn(L, q): return '{:,}'.format(int(q))   # «1,121» in every language, as the Atlas writes its numbers


def qubits(L, q):
    return T(L, '%s qubit%s' % (qn(L, q), '' if int(q) == 1 else 's'), '%s %s' % (qn(L, q), regvocab.ru_plural(q, regvocab.PLURAL['qubits'])), regvocab.he_count(qn(L, q), regvocab.PLURAL_HE['qubits']))


ROAD_Y = {'no date': ('no date given', 'срок не назван', 'ללא תאריך'), 'within the decade': ('within the decade', 'до конца десятилетия', 'עד סוף העשור')}


def promised(q):
    """the logical qubits a roadmap promises, as the register's text gives them before its remark: «10 / 100», «40,000–80,000», «1,000+»; '' where none are published"""
    m = re.match(r'hundreds \(([\d,]+-[\d,]+)\)', q); q = m.group(1) if m else re.sub(r'\s*(?:\(.*|logical.*)$', '', q)
    return q.replace('-', '–') if re.match(r'\d', q) else ''


def about(o, L):
    """the opening sentences of the card, for the page's description in search engines; '' without a profile"""
    return words((profiles()['profiles'].get(o['slug']) or {}).get('about') or '', L)


class Card:
    def __init__(self, organisations, machines, nodes, paths, layers):
        import lists, org_knowledge
        self.lists, self.mach, self.node, self.path, self.layers = lists, machines, nodes, paths, layers
        self.by = {o['slug']: o for o in organisations}; self.K = org_knowledge.Knowledge(organisations, LANGS)
        self.row = {r[0]: dict(zip(lists.M_COLS, r)) for r in lists.machine_rows()}; self.code = {lists.code_name(c): lists.code_names(c) for m in machines.values() for c in m.get('codes_run') or []}

    # ---------- parts
    def src(self, L, f):
        """the sources of a fact: the site's name as a link, the words of the page as its hint"""
        q = f.get('q') or []; q = [q] if isinstance(q, str) else q; out = []; seen = {}
        for i, u in enumerate(f.get('src') or []):
            w = q[i] if i < len(q) else ''; h = host(u); n = seen[h] = seen.get(h, 0) + 1
            out.append('%s<a href="%s" target="_blank" rel="noopener"%s>%s</a>' % (', ' if out and n == 1 else ' ' if out else '', ea(u), ' title="«%s»"' % ea(w) if w else '', esc(h) if n == 1 else '[%d]' % n))
        return ''.join(out)

    def value(self, L, k, f, p):
        v = f.get('v')
        if k == 'kind':
            s = esc(T(L, *self.lists.KINDS[v])); return s
        if k == 'founded': return esc(day(L, v))
        if k == 'listing': return '<br>'.join('%s: <b>%s</b>%s' % (esc(x['exchange']), esc(x['ticker']), (', ' + esc(T(L, 'since ', 'с ', 'מאז ') + day(L, x['since']))) if x.get('since') else '') for x in v)
        if k in ('funding_total', 'valuation', 'revenue') and f.get('n'):
            s = '<b>%s</b>' % esc(money(L, f['n'], f['cur']))
            if f.get('over'): s = esc(T(L, 'over ', 'более ', 'מעל ')) + s
            if f.get('period'): w = words(f['period'], L); s += ' ' + esc(T(L, 'in ', 'за ', 'ב' if re.match('[א-ת]', w) else 'ב-') + w)
            return s + ('<small>%s</small>' % esc(words(f['covers'], L)) if f.get('covers') else '')
        if k == 'employees': return '<b>%s</b>%s' % (esc(staff(L, f) if f.get('n') else words(v, L)), '<small>%s</small>' % esc(words(f['covers'], L)) if f.get('covers') else '')
        if k == 'ceo': return name(v) + (', ' + esc(words(f['title'], L)) if f.get('title') else '') + (', ' + esc(T(L, 'since ', 'с ', 'מאז ') + day(L, f['since'])) if f.get('since') else '')
        if k == 'parent': return esc(words(v, L)) + (', ' + esc(T(L, 'since ', 'с ', 'מאז ') + day(L, f['since'])) if f.get('since') else '')
        if k == 'sites': return '<br>'.join(esc(words(x['place'], L)) + (': ' + esc(words(x['what'], L)) if x.get('what') else '') for x in v)
        if isinstance(v, list): return (', ' if k == 'founders' else '; ').join(name(words(x, L)) if isinstance(x, str) else esc(words(x, L)) for x in v)
        return name(v) if isinstance(v, str) else esc(words(v, L))

    def facts(self, L, p):
        F = p.get('facts') or {}; out = []; group = None
        for k, t in FACT_T:
            f = F.get(k)
            if not f or f.get('v') in (None, '', []): continue
            g = next(g for g in FACT_G if k in g[1])
            if g is not group: out.append('%s<h3>%s</h3><dl class="oc-facts">' % ('</dl>' if group else '', esc(T(L, *g[0])))); group = g
            note = ('<small class="oc-not">%s</small>' % esc(words(f['note'], L)) if f.get('note') else '') + (
                '<small class="oc-not">%s: %s <span class="oc-src">%s</span></small>' % (esc(T(L, 'Elsewhere', 'В другом источнике', 'במקור אחר')), esc(words(f['conflict'], L)), self.src(L, {'src': f.get('conflict_src')})) if f.get('conflict') else '')
            meta = ' · '.join(x for x in (esc(T(L, 'as of ', 'на ', 'נכון ל-') + day(L, f['asof'])) if f.get('asof') and k not in ('founded', 'founders', 'origin') else '', self.src(L, f)) if x)
            out.append('<div class="oc-f"><dt>%s</dt><dd>%s%s<span class="oc-src">%s%s</span></dd></div>' % (esc(T(L, *t)), self.value(L, k, f, p), note, meta,
                       '' if f.get('chk', 2) >= 2 else ' · ' + esc(T(L, 'read once', 'прочитано один раз', 'נקרא פעם אחת'))))
        return ''.join(out) + '</dl>' if out else ''

    def events(self, L, p):
        ev = sorted(p.get('events') or [], key=lambda e: e['date'], reverse=True)
        if not ev: return ''
        return '<ol class="oc-ev">%s</ol>' % ''.join('<li><time datetime="%s">%s</time><span class="oc-k">%s</span><div>%s <span class="oc-src">%s</span></div></li>' % (
            ea(e['date']), esc(day(L, e['date'])), esc(T(L, *EVENT_T[e['kind']])), esc(event_text(L, e)), self.src(L, e)) for e in ev)

    def beside(self, L, r, me, org):
        """the small line under a machine's name: its makers in a table of other makers' machines, its other makers in a table of one's own"""
        mk = [x for x in r['mk'] if x != me]
        if not mk: return ''
        w = name(r['org']) if org and len(r['mk']) == 1 else ', '.join(name(self.lists.org_name(x)) for x in mk)
        return ' · ' + (w if org else esc(T(L, 'with ', 'вместе с ', 'יחד עם ')) + w)

    def mtable(self, L, b, ids, org=False, me=''):
        rows = sorted((self.row[i] for i in ids if i in self.row), key=lambda r: (r['st'], -r['d'], r['name']))
        h = '<tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col" class="num">%s</th><th scope="col" class="num">%s</th><th scope="col">%s</th><th scope="col" class="num">%s</th></tr>' % tuple(esc(T(L, *t)) for t in (
            ('Machine', 'Машина', 'מכונה'), ('Status', 'Статус', 'סטטוס'), ('Qubits', 'Кубиты', 'קיוביטים'), ('2Q error', 'Ошибка 2Q', 'שגיאת 2Q'), ('Access', 'Доступ', 'גישה'), ('Date', 'Дата', 'תאריך')))
        out = []
        for r in rows:
            y, m = r['d'] // 10000, r['d'] // 100 % 100
            out.append('<tr><th scope="row"><a href="%smachine/%s.html">%s</a><small>%s%s</small></th><td class="oc-st"><span class="oc-dot oc-s%d"></span>%s</td><td class="num%s" data-l="%s">%s</td><td class="num%s" data-l="%s"><span dir="ltr">%s</span></td><td>%s</td><td class="num%s">%s</td></tr>' % (
                b, ea(r['id']), name(r['name']), esc(T(L, *FAMN[r['fam']])), self.beside(L, r, me, org), r['st'], esc(T(L, *self.lists.STATUS_N[self.lists.STATUS[r['st']]])),
                '' if r['q'] else ' oc-no', ea(T(L, 'qubits', 'кубиты', 'קיוביטים')), esc(qn(L, r['q'])) if r['q'] else '—', '' if r['e2'] else ' oc-no', ea(T(L, '2Q error', 'ошибка 2Q', 'שגיאת 2Q')), (self.err(r['e2']) + ('*' if r['e2c'] else '')) if r['e2'] else '—', esc(', '.join(T(L, *self.lists.ACCESS_CLASSES[a]) for a in r['acc'])),
                '' if y else ' oc-no', esc(day(L, '%d-%02d' % (y, m) if m else str(y))) if y else '—'))
        star = any(r['e2c'] for r in rows)
        return '<div class="oc-tw"><table class="oc-t"><thead>%s</thead><tbody>%s</tbody></table></div>%s' % (h, ''.join(out), '<p class="oc-src">* %s</p>' % esc(T(L, 'the company’s own figure', 'цифра самой компании', 'נתון של החברה עצמה')) if star else '')

    @staticmethod
    def err(x):
        m, e = ('%.1e' % x).split('e'); return '%s×10%s' % (m, ('⁻' if int(e) < 0 else '') + ''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] for c in str(abs(int(e)))))

    def kpi(self, L, o, p):
        F = p.get('facts') or {}; ms = [self.row[i] for i in self.lists.machines_of(o)[0] if i in self.row]; out = []
        if ms:
            on = sum(1 for m in ms if m['st'] == 0)
            out.append((T(L, 'machine%s in the Atlas' % ('' if len(ms) == 1 else 's'), regvocab.ru_plural(len(ms), regvocab.PLURAL['machines']) + ' в Атласе', ('מכונה' if len(ms) == 1 else 'מכונות') + ' באטלס'), str(len(ms)), T(L, '%d in operation' % on, '%d в эксплуатации' % on, '%d בהפעלה' % on) if on else ''))
            big = [m for m in ms if m['st'] < 2 and m['q']]
            if big: x = max(big, key=lambda m: m['q']); out.append((T(L, 'qubits in the largest built', 'кубитов в крупнейшей построенной', 'קיוביטים בגדולה שנבנתה'), qn(L, x['q']), x['name']))
        cov = lambda f: words(f['covers'], L) if (f.get('covers') or {}) and len(words(f['covers'], 'en')) <= 24 else ''   # «the whole corporation» stands on the tile, a longer note in the table below
        when = lambda f: ', '.join(x for x in (cov(f), T(L, 'as of ', 'на ', 'נכון ל-') + day(L, f['asof']) if f.get('asof') else '') if x)
        if F.get('employees') and F['employees'].get('n'): out.append((T(L, 'staff', 'сотрудников', 'עובדים'), staff(L, F['employees']), when(F['employees'])))
        if F.get('funding_total') and F['funding_total'].get('n'): out.append((T(L, 'raised', 'привлечено', 'גויסו'), money(L, F['funding_total']['n'], F['funding_total']['cur'], True) + ('+' if F['funding_total'].get('over') else ''), when(F['funding_total'])))
        if F.get('revenue') and F['revenue'].get('n', 0) >= 1e6: out.append((T(L, 'revenue', 'выручка', 'הכנסות'), money(L, F['revenue']['n'], F['revenue']['cur'], True), ', '.join(x for x in (words(F['revenue'].get('period', ''), L), cov(F['revenue'])) if x)))   # a smaller sum needs the words beside it
        return '<dl class="oc-kpi">%s</dl>' % ''.join('<div><dd>%s</dd><dt>%s%s</dt></div>' % (esc(v), esc(t), '<small>%s</small>' % name(s) if s else '') for t, v, s in out) if len(out) > 1 else ''

    def atlas(self, L, o, b, p):
        """everything the Atlas says about it, each line with a link to where it stands"""
        out = []; sl = o['slug']; own, co, hosted = ([i for i in x if i in self.row] for x in self.lists.machines_of(o))
        tech = lambda i: '<a href="%stechnology/%s.html">%s</a>' % (b, ea(i), esc(pick(L, self.node[i]) if i in self.node else i))
        sec = lambda t, body: out.append('<h3>%s</h3>%s' % (esc(T(L, *t)), body))
        st, use = {}, collections.Counter(n for i in own or co or hosted for n in {c['node'] for cs in self.mach[i]['layers'].values() for c in cs if c.get('state', 'station') == 'station'} if n in self.node)
        who = self.K.who(sl, use, {n: v['layer'] for n, v in self.node.items()})
        if who:
            head = '<thead><tr>%s</tr></thead>' % ''.join('<th scope="col">%s</th>' % esc(T(L, *t)) for t in (('Technology', 'Технология', 'טכנולוגיה'), ('Role', 'Роль', 'תפקיד'), ('What exactly', 'Что именно', 'מה בדיוק')))
            link = lambda x: tech(x['brief']) if x['brief'] in self.node else '<a href="%sarchitecture/%s.html">%s</a>' % (b, ea(x['brief']), esc(pick(L, self.path.get(x['brief'], {})) or x['brief']))
            rows = ['<tr><th scope="row">%s%s</th><td>%s</td><td>%s</td></tr>' % (link(x), '<small>%s</small>' % name(x['as'][L]) if x['as'] else '', esc(x['role'][L].lower()), esc(x['what'][L])) for x in who]
            tab = lambda rr: '<div class="oc-tw"><table class="oc-t oc-who">%s<tbody>%s</tbody></table></div>' % (head, ''.join(rr))
            cut = 10 if len(rows) > 14 else len(rows)      # the technologies of its own machines stand first; a long rest opens at a click
            sec(('Work by technology', 'Работы по технологиям', 'עבודה לפי טכנולוגיה'), tab(rows[:cut]) + ('<details class="oc-d"><summary>%s <small>%d</small></summary>%s</details>' % (esc(T(L, 'Show the others', 'Показать остальные', 'להציג את השאר')), len(rows) - cut, tab(rows[cut:])) if rows[cut:] else ''))
        mon = self.K.money(sl, [(e['date'], event_text('en', e)) for e in p.get('events') or []])
        if mon: sec(('Money and promises named in the briefs', 'Деньги и обещания, названные в обзорах', 'כסף והבטחות שנזכרו בסקירות'), '<ul class="oc-l">%s</ul>' % ''.join('<li>%s <span class="oc-src">%s</span></li>' % (esc(dates(L, x['text'][L])), tech(x['brief']) if x['brief'] in self.node else '') for x in mon))
        for n, k in sorted(use.items(), key=lambda x: (-x[1], x[0])): st.setdefault(self.node[n]['layer'], []).append({'id': n, 'machines': k})
        if st and (own or co): sec(('Technologies of these machines, by layer', 'Технологии этих машин, по слоям', 'הטכנולוגיות של המכונות האלה, לפי שכבה'), '<dl class="oc-lay">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(pick(L, l)), ', '.join('%s\u00a0<small>%d</small>' % (tech(s['id']), s['machines']) for s in st[l['n']])) for l in self.layers if l['n'] in st))
        if o.get('architectures'): sec(('Architectures', 'Архитектуры', 'ארכיטקטורות'), '<ul class="oc-l">%s</ul>' % ''.join('<li><a href="%sarchitecture/%s.html">%s</a></li>' % (b, ea(a), esc(pick(L, self.path.get(a, {})) or a)) for a in o['architectures']))
        codes = {}
        for i in own:
            for c in (self.row.get(i) or {}).get('codes') or []: codes.setdefault(c, []).append(i)
        if codes: sec(('Error-correcting codes run on these machines', 'Коды коррекции ошибок, запущенные на этих машинах', 'קודים לתיקון שגיאות שהורצו על המכונות האלה'), '<ul class="oc-l">%s</ul>' % ''.join('<li><bdi>%s</bdi> <span class="oc-src">%s</span></li>' % (esc(T(L, *self.code.get(c, (c, c, c)))), ', '.join('<a href="%smachine/%s.html">%s</a>' % (b, ea(i), esc(self.mach[i]['name'])) for i in ids)) for c, ids in sorted(codes.items(), key=lambda kv: (-len(kv[1]), kv[0].lower()))))
        roads = self.K.roads(own)
        if roads:
            li = []
            for r in roads:
                R = r['rows']; ok = [x for x in R if x['verdict'] == 'FEASIBLE']; no = [x for x in R if x['verdict'] == 'SHORT']; nm = lambda xs: ', '.join(T(L, *ALGO[x['algorithm_id']]) for x in xs)
                num = promised(R[0]['q_r']); s = '<a href="%smachine/%s.html">%s</a>, %s' % (b, ea(r['machine']), esc(self.mach[r['machine']]['name']), esc(T(L, *ROAD_Y[R[0]['year']]) if R[0]['year'] in ROAD_Y else '\u2066%s\u2069' % R[0]['year'].replace('-', '–').replace('~', '≈')))
                if num: s += ': ' + esc(T(L, '%s logical qubits promised', 'обещано логических кубитов: %s', 'הובטחו \u2066%s\u2069 קיוביטים לוגיים') % num)
                s += '. ' + (esc(T(L, 'Enough for: %s.', 'Хватит для: %s.', 'מספיק עבור: %s.') % nm(ok)) + ' ' if ok else '') + (esc(T(L, 'Short for: %s.', 'Не хватит для: %s.', 'לא מספיק עבור: %s.') % nm(no)) if no else '') + (esc(T(L, 'The published plan gives too little to compute.', 'Опубликованный план даёт слишком мало, чтобы посчитать.', 'התוכנית שפורסמה נותנת מעט מכדי לחשב.')) if not ok and not no else '')
                li.append('<li>%s</li>' % s)
            sec(('The roadmap against the target algorithms', 'Дорожная карта и целевые алгоритмы', 'מפת הדרכים מול אלגוריתמי היעד'), '<ul class="oc-l">%s</ul>' % ''.join(li))
        recs = [(i, self.mach[i]['records']) for i in own if self.mach.get(i, {}).get('records')]
        if recs: sec(('Records of these machines', 'Рекорды этих машин', 'שיאי המכונות האלה'), ''.join('<details class="oc-d"><summary>%s <small>%d</small></summary><div class="card oc-rec">%s</div></details>' % (esc(self.mach[i]['name']), len(rs), re.sub(r'<h4>.*?</h4>', '', _records(L, rs, True))) for i, rs in recs))
        fs = self.K.facts(sl)
        if fs: sec(('Dated facts of the Atlas', 'Датированные факты Атласа', 'עובדות מתוארכות באטלס'), '<details class="oc-d"><summary>%s <small>%d</small></summary><ul class="oc-l" lang="en" dir="ltr">%s</ul></details>' % (esc(T(L, 'Show all', 'Показать все, на английском', 'הצגת הכול, באנגלית')), len(fs), ''.join('<li>%s%s <span class="oc-src"><a href="%s" target="_blank" rel="noopener">%s</a></span></li>' % ('<b>%s</b> ' % esc(day('en', f['date'])) if f['date'] else '', esc(f['text']), ea(f['url']), esc(host(f['url']))) for f in fs)))
        named = [i for i in (o.get('mentions') or {}).get('briefs') or [] if i not in {x['brief'] for x in who}]
        if named: sec(('Also named in the briefs', 'Ещё названа в обзорах', 'נזכרת גם בסקירות'), '<p class="oc-in">%s</p>' % ', '.join(tech(i) for i in named))
        more = [a for a in self.K.narratives(sl) if a not in (o.get('architectures') or [])]
        if more: sec(('Named in the descriptions of other architectures', 'Названа в описаниях других архитектур', 'נזכרת בתיאורי ארכיטקטורות אחרות'), '<p class="oc-in">%s</p>' % ', '.join('<a href="%sarchitecture/%s.html">%s</a>' % (b, ea(a), esc(pick(L, self.path.get(a, {})) or a)) for a in more))
        chap = self.K.chapters(sl)
        if chap: sec(('Named in the chapters of the report', 'Названа в главах отчёта', 'נזכרת בפרקי הדוח'), '<ul class="oc-l oc-2">%s</ul>' % ''.join('<li><a href="%sindex.html#%s-s%s">%s %s</a>\u00a0<small>%d</small></li>' % (b, L, c['n'].replace('.', '-'), c['n'], esc(c['title'][L]), c['times']) for c in chap))
        return ''.join(out)

    # ---------- the card
    def html(self, o, L, b):
        import parties
        p = profiles()['profiles'].get(o['slug']) or {}; F = p.get('facts') or {}; lists = self.lists; out = []
        kind = lists.kind_of(o); ident = [T(L, *lists.KINDS[kind])]
        if F.get('parent') and kind in ('division', 'subsidiary'): ident[0] += ' (%s)' % words(F['parent']['v'], L)
        if F.get('listing'):
            by = {}
            for x in F['listing']['v']: by.setdefault(x['ticker'], []).append(x['exchange'])
            ident.append('; '.join('%s: %s' % (', '.join(v), k) for k, v in by.items()))
        ident.append(lists.place_of(o, L)); ident += ([T(L, 'founded in %s', 'основана в %s', 'הוקמה ב-%s') % str(F['founded']['v'])[:4]] if F.get('founded') else [])
        out.append('<p class="oc-id">%s</p>' % ' · '.join(esc(x) for x in ident if x))
        ln = p.get('links') or {}; site = ln.get('site') or o.get('url')
        links = (['<a href="%s" target="_blank" rel="noopener">%s</a>' % (ea(site if re.match('https?://', site) else 'https://' + site), esc(host(site if re.match('https?://', site) else 'https://' + site)))] if site else []) + ['<a href="%s" target="_blank" rel="noopener">%s</a>' % (ea(ln[k]), esc(T(L, *t))) for k, t in LINK_T.items() if ln.get(k)]
        if links: out.append('<p class="oc-links">%s</p>' % ''.join(links))
        if p.get('about'): out.append('<p class="oc-about">%s</p>' % esc(words(p['about'], L)))
        out.append(self.kpi(L, o, p))
        h2 = lambda t, n=None: '<h2 class="oc-h">%s%s</h2>' % (esc(T(L, *t)), ' <small>%d</small>' % n if n else '')
        own, co, hosted = ([i for i in x if i in self.row] for x in lists.machines_of(o)); me = o['slug']
        if own: out.append(h2(('Quantum computers', 'Квантовые компьютеры', 'מחשבים קוונטיים'), len(own)) + self.mtable(L, b, own, me=me))
        away = [(i, u) for i in own for u in parties.of(i)['units'] if not u['own'] and any(e['org'] != me for k in parties.OF_UNIT for e in u[k])]
        if away: out.append('<h3>%s</h3>%s' % (esc(T(L, 'Who has them: units at customers and centres, and orders', 'У кого они стоят: экземпляры у заказчиков и в центрах, заказы', 'אצל מי הן עומדות: יחידות אצל לקוחות ובמרכזים, והזמנות')), parties.units_table(L, b, away, ('machine', 'where', 'owner', 'operator', 'state'), me)))
        sub = [i for i in lists.unit_machines(o) if i in self.row]
        if sub: out.append(h2(('Machines of its subsidiary', 'Машины её дочерней компании', 'מכונות של חברת הבת שלה'), len(sub)) + self.mtable(L, b, sub, org=True, me=me))
        if co: out.append(h2(('Machines it helped to develop', 'Машины, в разработке которых участвовала', 'מכונות שהשתתפה בפיתוחן'), len(co)) + self.mtable(L, b, co, org=True, me=me))
        if hosted: out.append(h2(('Machines of other makers', 'Машины других изготовителей', 'מכונות של יצרנים אחרים'), len(hosted)) + parties.units_table(L, b, [(i, u) for i in hosted for u in parties.of(i)['units'] if any(e['org'] == me for k in parties.OF_UNIT for e in u[k])], ('machine', 'role', 'where', 'state'), me))
        sup = parties.parts_table(L, b, me)
        if sup: out.append(h2(('Parts supplied for quantum computers', 'Части, поставленные для квантовых компьютеров', 'רכיבים שסופקו למחשבים קוונטיים'), len(parties.roles(me)['supplier'])) + sup)
        filed = [i for i in o.get('machines') or [] if i in self.row and i not in sub and not any(i in parties.roles(me)[k] for k in parties.ROLES)]   # the register's filing alone is not a role
        if filed: out.append('<p class="oc-not">%s %s</p>' % (esc(T(L, 'The register files this machine under it, and no page read names its part there:', 'Реестр записывает за ней эту машину, но ни одна прочитанная страница не называет её роли:', 'המרשם רושם תחתיו את המכונה הזאת, ואף עמוד שנקרא אינו נוקב בתפקידו בה:')), ', '.join('<a href="%smachine/%s.html">%s</a>' % (b, ea(i), name(self.row[i]['name'])) for i in filed)))
        fx = self.facts(L, p)
        if fx: out.append(h2(('About the company', 'О компании', 'על החברה') if lists.is_company(o) else ('About it', 'Об организации', 'על הארגון')) + fx)
        gaps = [T(L, *t).lower() for k, t in FACT_T if k in (p.get('gaps') or []) and k not in F]
        if p.get('checked'):
            out.append('<p class="oc-src oc-chk">%s%s</p>' % (esc(T(L, 'Every line above was read at its source twice, by two independent readings, on %s.', 'Каждая строка выше прочитана в своём источнике дважды, двумя независимыми чтениями, %s.', 'כל שורה למעלה נקראה במקורה פעמיים, בשתי קריאות בלתי תלויות, ב-%s.') % day(L, p['checked'])) if all(x.get('chk', 0) >= 2 for x in list(F.values()) + list(p.get('events') or [])) else '',
                       (' ' + esc(T(L, 'Looked for and not found: %s.', 'Искали и не нашли: %s.', 'חיפשנו ולא מצאנו: %s.') % ', '.join(gaps))) if gaps else ''))
        ev = self.events(L, p)
        if ev: out.append(h2(('History', 'История', 'היסטוריה')) + ev)
        at = self.atlas(L, o, b, p)
        if at: out.append(h2(('In the Atlas', 'В Атласе', 'באטלס')) + at)
        return '<section class="orgcard oc">%s</section>' % ''.join(out)


ORG_CSS = """
/* the card of an organisation (2 Jan 2027, build/org_card.py) */
.oc{container-type:inline-size;font-size:15px;line-height:1.5} .oc small{font-weight:400;color:var(--ink2);font-size:.86em}
.oc .oc-id{margin:2px 0 6px;color:var(--ink2);font-size:15.5px} .oc .oc-links{display:flex;flex-wrap:wrap;gap:4px 14px;margin:0 0 12px} .oc .oc-about{margin:0 0 16px;font-size:16.5px;line-height:1.5;max-width:72ch}
.oc .oc-h{margin:28px 0 8px;padding-top:12px;border-top:1px solid var(--rule);font:600 20px/1.25 "Golos Text",system-ui,sans-serif} .oc h3,.oc h4{margin:18px 0 6px;font-size:15.5px;font-weight:600}
.oc .oc-kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(128px,1fr));gap:1px;margin:0 0 6px;border:1px solid var(--rule);border-radius:10px;overflow:hidden;background:var(--rule)} .oc .oc-kpi>div{display:flex;flex-direction:column;gap:2px;padding:10px 13px;background:var(--surface)} .oc .oc-kpi dd{margin:0;font-size:21px;font-weight:600;line-height:1.15;font-variant-numeric:tabular-nums} .oc .oc-kpi dt{color:var(--ink2);font-size:13px;line-height:1.3} .oc .oc-kpi small{display:block;overflow-wrap:anywhere}
.oc .oc-tw{overflow-x:auto;margin:0 0 6px} .oc .oc-t{border-collapse:collapse;width:100%;font-size:14px} .oc .oc-t th,.oc .oc-t td{padding:7px 10px 7px 0;padding-inline:0 12px;border:0;border-bottom:1px solid var(--rule2);text-align:start;vertical-align:top;font-weight:400} .oc .oc-t th{background:none;white-space:normal} .oc .oc-st{white-space:nowrap} .oc .oc-who th:nth-child(2),.oc .oc-who td:nth-child(2){width:15%} .oc .oc-t thead th{position:static;color:var(--ink2);font-size:13px;font-weight:500;border-bottom-color:var(--rule);white-space:nowrap} .oc .oc-t tbody th a{font-weight:600} .oc .oc-t tbody th small{display:block} .oc .oc-t .num{text-align:end;white-space:nowrap;font-variant-numeric:tabular-nums} .oc .oc-who th:first-child{width:33%} .oc .oc-who tbody th a{font-weight:500}
.oc .oc-dot{display:inline-block;width:8px;height:8px;margin-inline-end:7px;border-radius:50%;background:var(--mid)} .oc .oc-s0{background:var(--atom)} .oc .oc-s1{background:var(--fab)} .oc .oc-s2{background:var(--warn)} .oc .oc-s4{background:var(--topo)} .oc .oc-s5{background:var(--photon)}
.oc .oc-facts{margin:0} .oc .oc-f{display:grid;grid-template-columns:minmax(120px,26%) minmax(0,1fr);gap:2px 16px;padding:7px 0;border-bottom:1px solid var(--rule2)} .oc .oc-f dt{color:var(--ink2)} .oc .oc-f dd{margin:0;min-width:0;overflow-wrap:anywhere} .oc .oc-f dd>small{display:block;margin-top:2px} .oc .oc-f dd>.oc-src{display:block;margin-top:1px}
.oc .oc-src{color:var(--muted);font-size:13px} .oc .oc-src a{color:var(--ink2)} .oc .oc-not{color:var(--ink2)} .oc .oc-chk{margin:10px 0 0}
.oc .oc-ev{list-style:none;margin:0;padding:0} .oc .oc-ev li{display:grid;grid-template-columns:104px 104px minmax(0,1fr);gap:2px 12px;padding:7px 0;border-bottom:1px solid var(--rule2)} .oc .oc-ev time{font-variant-numeric:tabular-nums;color:var(--ink2);white-space:nowrap} .oc .oc-k{color:var(--ink2);font-size:13.5px}
.oc .oc-l{margin:0;padding:0;list-style:none} .oc .oc-l li{padding:5px 0;border-bottom:1px solid var(--rule2);overflow-wrap:anywhere} .oc .oc-in{margin:0} .oc .oc-2{columns:2 300px;column-gap:28px} .oc .oc-2 li{break-inside:avoid}
.oc .oc-lay{margin:0} .oc .oc-lay>div{display:grid;grid-template-columns:minmax(120px,26%) minmax(0,1fr);gap:2px 16px;padding:5px 0;border-bottom:1px solid var(--rule2)} .oc .oc-lay dt{color:var(--ink2)} .oc .oc-lay dd{margin:0}
.oc .oc-d{border-bottom:1px solid var(--rule2)} .oc .oc-d>summary{padding:6px 0;cursor:pointer} .oc .oc-rec{margin:0 0 10px;padding:0;border:0} .oc .oc-rec .space{margin:0}
@container (max-width:640px){.oc .oc-f,.oc .oc-lay>div{grid-template-columns:minmax(0,1fr)} .oc .oc-ev li{grid-template-columns:auto minmax(0,1fr)} .oc .oc-ev li>div{grid-column:1/-1} .oc .oc-t thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)} .oc .oc-t tr{display:block;padding:8px 0;border-bottom:1px solid var(--rule2)} .oc .oc-t th,.oc .oc-t td{display:block;width:auto!important;padding:1px 0;border:0;text-align:start!important} .oc .oc-t:not(.oc-who) td{display:inline-block;margin-inline-end:14px;direction:inherit;unicode-bidi:isolate} .oc .oc-t td.oc-no{display:none!important} .oc .oc-t td[data-l]::before{content:attr(data-l) " ";color:var(--ink2);unicode-bidi:isolate}}
"""
