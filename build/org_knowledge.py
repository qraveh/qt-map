# -*- coding: utf-8 -*-
"""What the Atlas already says about an organisation, gathered for its card (2 Jan 2027).

Nothing new is written here: every line is a line of the Atlas, found by the organisation's name and shown with a link to where it
stands. Four sources:
  who      the participants' table of every brief («## Actors & economics», the first table): organisation, role, country, what it does
  money    the bullet lines of the same section («### Money», promises included), where the organisation is named before the third « · »
  facts    data/facts.json, the dated facts behind the briefs' chips (English only, as the register keeps them)
  roads    data/register/roadmap-feasibility.csv, the published roadmaps against the target algorithms (§8.4, H6)
An organisation is recognised by orgs.Matcher on the English text; the same row of the same table is then read in the page's language
(the three files of a brief have the same rows by rule, and a brief whose tables differ stops the build). The marks of evidence and the
reference numbers are left out: they belong to the brief, which the card links.
"""
import collections, csv, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = re.compile(r'\s*(?:\[[A-Z](?:/[A-Z])?\]\s*)?\[(?:G:[A-Z0-9-]+|\d+(?:[-–]\d+)?)\](?:\s*[,;]?\s*(?:\[[A-Z](?:/[A-Z])?\]\s*)?\[(?:G:[A-Z0-9-]+|\d+(?:[-–]\d+)?)\])*')
GRADE = re.compile(r'\s*\[[A-Z](?:/[A-Z])?\](?=[\s.,;)\[]|$)')


def plain(s):
    """a brief's cell without its marks of evidence, references and code ticks"""
    s = GRADE.sub('', REF.sub('', s)).replace('`', '').replace('**', '')
    return re.sub(r'\s+([.,;)])', r'\1', re.sub(r'\s+', ' ', s)).strip()


def _economics(text, pos):
    heads = [m.start() for m in re.finditer(r'^## ', text, re.M)]
    s = text[heads[pos]:heads[pos + 1]] if pos + 1 < len(heads) else text[heads[pos]:]
    table, lines, done = [], [], False
    for ln in s.split('\n'):
        if ln.startswith('|') and not done:
            c = [x.strip() for x in re.split(r'(?<!\\)\|', ln.strip().strip('|'))]
            if not set(''.join(c)) <= set('-: '): table.append(c)
        else:
            if table and ln.strip(): done = True
            if ln.startswith('- '): lines.append(ln[2:].strip())
    return table[1:], lines


def _chapters(slugs, langs):
    """organisation → the chapters that name it. Left out: the tables that the build makes from the register and the map (their lines stand on the card
    themselves) and §8.3, whose texts are the pages of the architectures"""
    text = {L: open(os.path.join(ROOT, 'report', 'report_%s.md' % L.upper()), encoding='utf-8').read() for L in langs}
    heads = {L: [(m.group(1).rstrip('.'), m.group(2)) for m in re.finditer(r'^#{2,3} (\d+(?:\.\d+)?\.?) (.+)$', text[L], re.M)] for L in langs}
    if len({tuple(n for n, _ in h) for h in heads.values()}) != 1: raise SystemExit('org_knowledge: the chapters of the report differ between the languages')
    title = {n: {L: plain(heads[L][i][1]) for L in langs} for i, (n, _) in enumerate(heads['en'])}
    out, n = {}, None
    for ln in text['en'].split('\n'):
        m = re.match(r'#{2,3} (?:(\d+(?:\.\d+)?)\.? )?', ln)
        if m: n = m.group(1); continue
        if not n or not ln.strip() or (n[0] not in '0123456' and n not in ('7.4', '7.5', '7.6', '8.4', '8.5', '8.7')): continue
        for sl in slugs(ln):
            c = out.setdefault(sl, []); x = next((x for x in c if x['n'] == n), None)
            if x: x['times'] += 1
            else: c.append({'n': n, 'title': title[n], 'times': 1})
    return out


class Knowledge:
    def __init__(self, organisations, langs):
        import orgs
        mt = orgs.Matcher(organisations); called = {o['slug']: {str(x).lower() for x in [o['name']] + list(o.get('aliases') or [])} for o in organisations}; self.langs = langs; self.name = {o['slug']: o['name'] for o in organisations}; self._who, self._money, self._facts = {}, {}, {}

        def slugs(s):
            out = []
            for _a, _b, sl in mt.spans(s):
                if sl not in out: out.append(sl)
            return out
        d = os.path.join(ROOT, 'briefs', 'en')
        for f in sorted(os.listdir(d)):
            if not f.endswith('.md'): continue
            bid = f[:-3]; T = {L: open(os.path.join(ROOT, 'briefs', L, f), encoding='utf-8').read() for L in langs}
            heads = re.findall(r'^## (.+)$', T['en'], re.M); pos = [i for i, h in enumerate(heads) if h.startswith('Actors')]
            if not pos: continue
            P = {L: _economics(T[L], pos[0]) for L in langs}
            if len({(len(t), len(m)) for t, m in P.values()}) != 1: raise SystemExit('org_knowledge: the economics section of %s differs between the languages' % bid)
            for i, r in enumerate(P['en'][0]):
                for sl in slugs(r[0]): self._who.setdefault(sl, []).append({'brief': bid, 'role': {L: plain(P[L][0][i][1]) for L in langs}, 'what': {L: plain(P[L][0][i][3]) for L in langs}, 'name': {L: plain(P[L][0][i][0]) for L in langs},
                                                                          'as': {L: plain(P[L][0][i][0]) for L in langs} if plain(r[0]).lower() not in called[sl] else None})   # the row's own name, where it is not the organisation's: a laboratory of it, or several together
            for i, ln in enumerate(P['en'][1]):
                for sl in slugs(' · '.join(ln.split(' · ')[:3])): self._money.setdefault(sl, []).append({'brief': bid, 'text': {L: plain(P[L][1][i]) for L in langs}})
        for k, v in json.load(open(os.path.join(ROOT, 'data', 'facts.json'), encoding='utf-8')).items():
            for sl in slugs(v['text']): self._facts.setdefault(sl, []).append({'key': k, 'date': v['date'], 'text': plain(v['text']), 'url': v['url']})
        self._chap, self._arch = _chapters(slugs, langs), {}
        d = os.path.join(ROOT, 'report', 'paths')
        for f in sorted(os.listdir(d)):
            if f.endswith('.en.md'):
                for sl in slugs(open(os.path.join(d, f), encoding='utf-8').read()): self._arch.setdefault(sl, []).append(f[:-6])
        self._roads = {}
        for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'register', 'roadmap-feasibility.csv'), encoding='utf-8')):
            self._roads.setdefault(r['machine_id'], {}).setdefault(r['roadmap_id'], []).append(r)

    def who(self, slug, use=None, layer=None):
        """its rows in the briefs' tables of actors. The technologies that most of its own machines use stand first (`use`: technology → machines), then the
        others by layer. Where one technology has several rows (a company and the one it bought), each carries the name that the brief gives it"""
        rows = self._who.get(slug, []); n = collections.Counter(x['brief'] for x in rows); use = use or {}; layer = layer or {}
        rows = [dict(x, **{'as': x['as'] or (x['name'] if n[x['brief']] > 1 and x['name']['en'].lower() != self.name[slug].lower() else None)}) for x in rows]
        return sorted(rows, key=lambda x: (-use.get(x['brief'], 0), layer.get(x['brief'], 99), x['brief']))

    def money(self, slug, told=()):
        """the money lines, newest first, one per event. The same date in several briefs is one event, its longest line is kept. `told`: (date, words)
        of each event of the card's own timeline: a line of the same date is left out, and so is a line that gives only the month or the year of an
        event told with its day, here or there, and names the same party"""
        by, told = {}, list(told); days = {d for d, _ in told}; own = set(re.findall(r'\w+', self.name[slug]))
        party = lambda t: set(re.findall(r"\b[A-Z][\w&'’-]{2,}", t)) - own - {'Series', 'Stage', 'Phase', 'Inc', 'Ltd', 'The', 'Quantum', 'Computing', 'USD', 'EUR', 'GBP', 'IPO'}
        for x in self._money.get(slug, []):
            t = x['text']['en']; m = re.match(r'(\d{4}-[QH]\d|\d{4}(?:-\d\d){0,2})\b', t); key = m.group(1) if m else re.sub(r'\W+', ' ', t.lower())[:48]
            if key in days: continue
            if key not in by or len(t) > len(by[key]['text']['en']): by[key] = dict(x, date=m.group(1) if m else '')
        known = [(d, party(w)) for d, w in told] + [(x['date'], party(x['text']['en'])) for x in by.values()]
        rows = [x for x in by.values() if not (x['date'] and any(d.startswith(x['date'] + '-') and w & party(x['text']['en']) for d, w in known))]
        when = lambda d: re.sub(r'-([QH])(\d)$', lambda m: '-%02d' % (int(m.group(2)) * (3 if m.group(1) == 'Q' else 6)), d)      # a quarter stands at its last month
        return sorted(rows, key=lambda x: (when(x['date']) or '0', x['text']['en']), reverse=True)

    def facts(self, slug):
        """its dated facts, newest first; an entry whose date field holds something else than a date is printed without one, last"""
        rows = [dict(f, date=f['date'] if re.fullmatch(r'\d{4}((-\d\d){0,2}|-[QH]\d)', str(f['date'])) else '') for f in self._facts.get(slug, [])]
        return sorted(rows, key=lambda f: (f['date'], f['key']), reverse=True)

    def chapters(self, slug):
        """the chapters of the report that name it, in the report's order: n («2.3»), title in every language, times (the paragraphs, list items and table rows)"""
        return self._chap.get(slug, [])

    def narratives(self, slug):
        """the architectures whose description in the report (§8.3) names it"""
        return self._arch.get(slug, [])

    def roads(self, machine_ids):
        out = []
        for mid in machine_ids:
            for rid, rows in sorted(self._roads.get(mid, {}).items()): out.append({'machine': mid, 'id': rid, 'rows': rows})
        return sorted(out, key=lambda x: re.sub(r'\D', '', x['rows'][0]['year'])[:4])


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'build'))
    import orgs
    from langs import LANGS
    K = Knowledge(orgs.load()['organisations'], LANGS)
    print('organisations named: in participants\' tables %d, in money lines %d, in dated facts %d' % (len(K._who), len(K._money), len(K._facts)))
    for sl in sys.argv[1:]:
        for x in K.who(sl): print('  who  ', x['brief'], '|', x['role']['ru'], '|', x['what']['ru'])
        for x in K.money(sl): print('  money', x['date'], '|', x['text']['ru'])
        for x in K.facts(sl): print('  fact ', x['date'], '|', x['text'][:120])
