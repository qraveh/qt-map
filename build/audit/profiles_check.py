#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The form of data/orgs/profiles.json, the researched facts of the companies (2 Jan 2027; the rules: data/orgs/README.md).

    python3 build/audit/profiles_check.py            every problem, one a line; exit code 1 when there is one
    python3 build/audit/profiles_check.py --table    what each card has: facts, events, gaps, readings

It cannot tell whether a fact is true. It checks what can be checked without the web: every fact and event has a page, the page's words
and a date; no page is of a kind that the rules refuse; every text stands in every language with the same figures; the figure of a fact
stands in the words quoted for it; the codes are known ones.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
from langs import LANGS
import lists, org_card

REFUSED = re.compile(r'(?:^|\.)(?:wikipedia\.org|crunchbase\.com|pitchbook\.com|cbinsights\.com|tracxn\.com|dealroom\.co|linkedin\.com|owler\.com|zoominfo\.com|craft\.co|golden\.com|rocketreach\.co|leadiq\.com|growjo\.com|stockanalysis\.com|getlatka\.com)$')
DATE = re.compile(r'^(?:18|19|20)\d\d(?:-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?)?$')
KEYS = [k for k, _ in org_card.FACT_T]
MONEY = ('funding_total', 'valuation', 'revenue')
ADVERT = re.compile(r'\b(?:leading|leader|world-class|pioneer\w*|unique|cutting-edge|state-of-the-art|revolutionary|groundbreaking|best-in-class)\b', re.I)
WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'elf': 11, 'twelve': 12, 'twenty': 20, 'thirty': 30}


def figures(s):
    """the numbers of a text, in one form for the three languages: 1,040 and 1 040 and 1040; 17.5 and 17,5"""
    s = re.sub(r'[\u2066-\u2069\u200e\u200f]', '', str(s))
    s = re.sub(r'(?<=\d)[\u00a0\u202f ,](?=\d{3}(?!\d))', '', s)
    return sorted(x.replace(',', '.') for x in re.findall(r'\d+(?:[.,]\d+)?', s))


UNIT = {'trillion': 1e12, '兆': 1e12, 'billion': 1e9, 'bn': 1e9, 'b': 1e9, 'mrd': 1e9, 'milliard': 1e9, 'miljard': 1e9, 'million': 1e6, 'miljoen': 1e6, 'millon': 1e6, 'mn': 1e6, 'mio': 1e6, 'm': 1e6, 'thousand': 1e3, 'k': 1e3,
        '億': 1e8, '亿': 1e8, '万': 1e4, '萬': 1e4, '百万': 1e6, '千万': 1e7}


def quoted(n, qs):
    """does the figure n stand in the quoted words: 320000000 as «320 million», «$320M», «320,000,000», «0.32 billion», «320 miljoen»;
    24018 as «24.018,00»; 85100 as «85.1» in a table whose quoted heading says «in thousands»"""
    t = ' '.join(qs).replace('\u00a0', ' ').replace('\u202f', ' '); vals, exact = set(), set()
    table = 1e3 if re.search(r'\bin thousands\b', t, re.I) else 1e6 if re.search(r'\bin millions\b', t, re.I) else None
    for m in re.finditer(r'(\d{1,3}(?: \d{3})+(?:[.,]\d+)?(?!\d)|\d[\d,.]*\d|\d)\s*(百万|千万|trillion|billion|bn|milliard|miljard|mrd|million|miljoen|mill[oó]n|mio|mn|thousand|[兆億亿万萬]|[bmk]\b)?', t, re.I):
        a = m.group(1).replace(' ', ''); u = (m.group(2) or '').lower().replace('ó', 'o')
        for x in {a.replace(',', ''), a.replace('.', '').replace(',', '.'), a.replace(',', '.')}:
            try: v = float(x)
            except ValueError: continue
            vals.add(v * UNIT.get(u, 1))
            if table and not u: vals.add(v * table)
            if not u and v >= 1e5: exact.add(v)      # a cell of a table in thousands or millions whose heading is not quoted: all its figures must agree
    for a, b in re.findall(r'(\d[\d,.]*)億([\d,]+)万', t): vals.add(float(a.replace(',', '')) * 1e8 + float(b.replace(',', '')) * 1e4)      # 91億5,000万円: two parts of one sum
    for w, v in (('千万元', 1e7), ('亿元', 1e8)):        # «突破千万元»: more than ten million yuan, without a figure
        if re.search('(?:突破|超过?|近)' + w, t): vals.add(v)
    for w, v in WORDNUM.items():
        if re.search(r'\b%s\b' % w, t, re.I): vals.add(float(v)); vals.add(v * 1e6) if re.search(r'\b%s million' % w, t, re.I) else None
    return any(abs(v - n) <= abs(n) * 0.005 for v in vals) or any(v * k == n for v in exact for k in (1e3, 1e6))


def check(data):
    out = []; P = data.get('profiles') or {}
    slugs = {o['slug'] for o in __import__('orgs').load()['organisations']}
    for s, p in P.items():
        say = lambda at, what: out.append('%s: %s: %s' % (s, at, what))
        own = [x for x in ((p.get('facts') or {}).get('products') or {}).get('v') or [] if isinstance(x, str)]

        def text(at, v, need=True):
            """a text of the card: one string, or the same sentence in every language"""
            if isinstance(v, str):
                if need and re.search(r'[a-z]{3,} [a-z]{3,} [a-z]{3,}', v): say(at, 'words in one language only: %r' % v[:80])
                vs = [v]
            elif isinstance(v, dict):
                if sorted(v) != sorted(LANGS) or not all(isinstance(x, str) and x.strip() for x in v.values()): say(at, 'needs %s, has %s' % ('/'.join(LANGS), '/'.join(v))); return
                f = {L: figures(v[L]) for L in LANGS}
                for L in LANGS:
                    if f[L] != f['en']: say(at, 'figures differ: en %s, %s %s' % (f['en'], L, f[L]))
                if not re.search('[а-яё]', v['ru'], re.I) and re.search(r'[a-z]{4,} [a-z]{3,}', v['en']): say(at, 'the Russian text has no Russian')
                if not re.search('[א-ת]', v['he']) and re.search(r'[a-z]{4,} [a-z]{3,}', v['en']): say(at, 'the Hebrew text has no Hebrew')
                vs = list(v.values())
            else: say(at, 'not a text: %r' % (v,)); return
            for x in vs:
                y = x
                for w in own: y = y.replace(w, '')   # a product may be called «Alloy Pioneer»
                if ADVERT.search(y): say(at, 'an advertising word: %r' % ADVERT.search(y).group(0))
                if '—' in x or ' - ' in x: say(at, 'a dash inside the text: %r' % x[:80])
                if x != x.strip() or '  ' in x: say(at, 'stray spaces')

        def source(at, f):
            src = f.get('src') or []; q = f.get('q') or []; q = [q] if isinstance(q, str) else q
            if not src: say(at, 'no source')
            for u in src + (f.get('conflict_src') or []):
                m = re.match(r'https?://(?:www\.)?([^/?#]+)', u)
                if not m: say(at, 'not an address: %r' % u)
                elif REFUSED.search(m.group(1)): say(at, 'a source the rules refuse: ' + m.group(1))
            if not q or not all(isinstance(x, str) and x.strip() for x in q[:1]): say(at, 'no words of the source')
            if any(len(x) > 340 for x in q): say(at, 'a quotation longer than 340 characters')
            if f.get('chk') not in (1, 2): say(at, 'chk is %r' % f.get('chk'))
            if f.get('conflict') and not f.get('conflict_src'): say(at, 'a conflict without its source')
            return q
        if s not in slugs and not p.get('name'): say('slug', 'not in organisations.json and without a name of its own')
        if p.get('kind') not in lists.KINDS: say('kind', repr(p.get('kind')))
        if p.get('cc') not in lists.COUNTRIES: say('cc', repr(p.get('cc')))
        if p.get('city'): text('city', p['city'])
        elif 'hq' not in (p.get('gaps') or []): say('city', 'empty, and the head office is not named as not found')
        text('about', p.get('about'))
        if not DATE.match(str(p.get('checked'))): say('checked', repr(p.get('checked')))
        for k in p.get('links') or {}:
            if k not in org_card.LINK_T and k != 'site': say('links', k)
        for k, f in (p.get('facts') or {}).items():
            if k not in KEYS: say(k, 'an unknown fact'); continue
            q = source(k, f)
            if f.get('asof') and not DATE.match(f['asof']): say(k, 'asof %r' % f['asof'])
            if f.get('asof', '') > data.get('checked', '9999'): say(k, 'dated after the day of reading')
            v = f.get('v')
            if k == 'kind':
                if v != p.get('kind'): say(k, 'differs from the card\'s kind')
            elif k == 'founded':
                if not DATE.match(str(v)): say(k, repr(v))
                elif str(v)[:4] not in ' '.join(q): say(k, 'the year does not stand in the quotation')
            elif k == 'listing':
                for x in v:
                    if not x.get('exchange') or not x.get('ticker') or (x.get('since') and not DATE.match(x['since'])): say(k, repr(x))
            elif k in MONEY:
                if not isinstance(f.get('n'), (int, float)) or f.get('cur') not in org_card.CUR: say(k, 'n %r, cur %r' % (f.get('n'), f.get('cur')))
                elif not quoted(f['n'], q): say(k, 'the sum %s does not stand in the quotation %r' % (f['n'], ' | '.join(q)[:160]))
                if k == 'revenue' and not f.get('period'): say(k, 'no period')
                if k == 'funding_total' and not f.get('covers'): say(k, 'does not say what it covers')
            elif k == 'employees':
                if not isinstance(f.get('n'), int): say(k, 'n %r' % f.get('n'))
                elif not quoted(f['n'], q): say(k, 'the number %s does not stand in the quotation %r' % (f['n'], ' | '.join(q)[:160]))
            elif k == 'ceo':
                m = re.match(r'(.*?)\s*(?:\(([^()]+)\))?$', str(v)); script = m.group(2)     # «Zhang Hui (张辉)»: the name in its own script, or the Latin one
                if not (script and script in ' '.join(q)) and m.group(1).split()[-1].lower() not in ' '.join(q).lower(): say(k, 'the name does not stand in the quotation')
                text('ceo.title', f.get('title') or {})
            elif k == 'sites':
                for x in v:
                    text('sites.place', x.get('place'));
                    if x.get('what'): text('sites.what', x['what'])
            elif isinstance(v, list):
                for x in v: text(k, x, need=k != 'founders')
            else: text(k, v, need=k != 'legal_name')
            for x in ('title', 'note', 'conflict', 'covers', 'period'):
                if f.get(x) and not (k == 'ceo' and x == 'title'): text(k + '.' + x, f[x])
        last = ''
        for e in p.get('events') or []:
            at = 'event %s %s' % (e.get('date'), e.get('kind'))
            if not DATE.match(str(e.get('date'))): say(at, 'date')
            if e.get('kind') not in org_card.EVENT_T: say(at, 'an unknown kind')
            if str(e.get('date')) > data.get('checked', '9999'): say(at, 'after the day of reading')
            if str(e.get('date'))[:len(last)] < last[:len(str(e.get('date')))]: say(at, 'out of order')
            last = str(e.get('date')); q = source(at, e)
            if e.get('text'): text(at, e['text'])
            elif e.get('kind') != 'funding' or not e.get('n'): say(at, 'no text')
            if e.get('note'): text(at + ' note', e['note'])
            if e.get('round') and not org_card.round_name('en', e['round']): say(at, 'a round that org_card.round_name does not know: %r' % e['round'])
            if e.get('n') and not quoted(e['n'], q): say(at, 'the sum %s does not stand in the quotation %r' % (e['n'], ' | '.join(q)[:160]))
            if e.get('n') and e.get('cur') not in org_card.CUR: say(at, 'cur %r' % e.get('cur'))
        for k in p.get('gaps') or []:
            if k not in KEYS: say('gaps', k)
            if k in (p.get('facts') or {}): say('gaps', '%s is both found and not found' % k)
        for k in ('kind', 'hq'):
            if k not in (p.get('facts') or {}) and k not in (p.get('gaps') or []): say(k, 'neither found nor named as not found')
    return out


def main():
    data = org_card.profiles(); P = data.get('profiles') or {}
    if '--table' in sys.argv:
        for s, p in P.items():
            F = p.get('facts') or {}; E = p.get('events') or []; one = sum(1 for x in list(F.values()) + E if x.get('chk') != 2)
            print('%-34s %-11s facts %2d  events %2d  read once %2d  gaps %s' % (s, p.get('kind'), len(F), len(E), one, ', '.join(p.get('gaps') or []) or '-'))
    bad = check(data)
    for x in bad: print('  ' + x)
    print('profiles_check: %d profile(s), %d fact(s), %d event(s), %d problem(s)' % (len(P), sum(len(p.get('facts') or {}) for p in P.values()), sum(len(p.get('events') or []) for p in P.values()), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
