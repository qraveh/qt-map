#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The organisations of the machines and their roles (data/register/machine-parties.csv, data/orgs/parties.json; definitions in
machine-parties.md beside the first): the form of the two files, what they say about each other and about the register.

    python3 build/audit/parties_check.py            the data
    python3 build/audit/parties_check.py --pages    and the built pages: each machine's page names its organisations, each organisation's its machines

Exit code 1 when something failed."""
import argparse, collections, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import lists, orgs, parties
from langs import LANGS, FOLDER
bad = []


def need(ok, *what):
    if not ok: bad.append(' '.join(str(x) for x in what))


def data():
    raw = list(csv.DictReader(open(parties.CSV, encoding='utf-8'))); rows = parties.rows(); mach = parties._mach(); base = {o['slug']: o for o in orgs.load()['organisations']}; more = parties.extra(); seen = collections.Counter()
    need(list(raw[0]) == list(parties.FIELDS), 'the columns are not those of parties.FIELDS:', list(raw[0]))
    need(not set(base) & set(more), 'an organisation stands in both files:', sorted(set(base) & set(more)))
    for i, r in enumerate(rows, 2):
        at = 'line %d, %s/%s %s %s:' % (i, r['machine_id'], r['unit'] or '–', r['role'], r['org']); own = r['unit'] == parties.OWN
        need(r['machine_id'] in mach, at, 'no such machine'); need(r['org'] in base or r['org'] in more, at, 'no such organisation'); need(r['role'] in parties.ROLES, at, 'no such role')
        need(not (r['role'] in parties.OF_MACHINE and (r['unit'] or r['city'] or r['state'])), at, 'a role of the machine carries a unit, a place or a state')
        need(bool(r['part']) == (r['role'] == 'supplier') and all(p.strip() in parties.PARTS for p in r['part'].split(';') if p.strip()), at, 'a supplier names its part, and only a supplier:', r['part'])
        need(not r['city'] or r['city'] in lists.W.CITY, at, 'the city has no Russian and Hebrew name:', r['city']); need(not r['cc'] or r['cc'] in lists.COUNTRIES, at, 'no such country:', r['cc']); need(not r['city'] or r['cc'], at, 'a city without its country')
        need(not r['state'] or r['state'] in parties.STATES, at, 'no such state:', r['state']); need(not r['since'] or (r['state'] and re.fullmatch(r'20\d\d(-\d\d){0,2}', r['since'])), at, 'a date needs a state and the form 2026, 2026-05 or 2026-05-17:', r['since'])
        need(bool(r['url']) == bool(r['quote']), at, 'a page needs its words, and words their page'); need(not r['url'] or re.match(r'https?://[^\s]+$', r['url']), at, 'not an address:', r['url'])
        need(r['url'] or own, at, 'no source'); need(r['chk'] in (('1', '2') if r['url'] else ('',)), at, 'chk is 1 or 2, and empty without a source:', r['chk'])
        need(r['as'] != parties.name(r['org']), at, '`as` repeats the name'); seen[r['machine_id'], r['unit'], r['role'], r['org'], r['as']] += 1
    need(not [k for k, n in seen.items() if n > 1], 'a statement stands twice:', [k for k, n in seen.items() if n > 1][:5])
    unit = collections.defaultdict(lambda: collections.defaultdict(set)); roles = collections.defaultdict(set)
    for r in rows:
        if r['role'] in parties.OF_UNIT:
            k = (r['machine_id'], r['unit']); roles[k].add(r['role'])
            if r['city'] or r['cc']: unit[k]['place'].add((r['city'], r['cc']))
            if r['state']: unit[k]['state'].add((r['state'], r['since']))
            if r['role'] == 'site': need(not any(x['org'] == r['org'] and x['role'] in ('owner', 'operator') for x in rows if (x['machine_id'], x['unit']) == k), k, r['org'], 'is a site and the owner or the operator of the same unit')
    for k, x in unit.items():
        for w in ('place', 'state'): need(len(x[w]) < 2, k, 'two values of', w + ':', sorted(x[w]))
    for (m, u) in roles:
        if u != parties.OWN: need(unit[m, u]['state'], (m, u), 'a unit without a state')
    many = collections.Counter(m for m, u in roles); need(not [m for m, n in many.items() if n > 1 and (m, '') in roles], 'a unit without a name beside others:', [m for m, n in many.items() if n > 1 and (m, '') in roles])
    for s, o in more.items():
        need(any(r['org'] == s for r in rows), 'parties.json:', s, 'stands in no row'); need(o['kind'] in lists.KINDS, 'parties.json:', s, 'kind', o['kind']); need(o['cc'] in lists.COUNTRIES, 'parties.json:', s, 'country', o['cc']); need(not o['city'] or o['city'] in lists.W.CITY, 'parties.json:', s, 'city', o['city'])
    called = collections.defaultdict(set)
    for o in list(base.values()) + list(more.values()):
        for n in [o['name']] + list(o.get('aliases') or []): called[n.lower()].add(o['slug'])
    need(not [n for n, s in called.items() if len(s) > 1 and s & set(more)], 'one name for two organisations:', [(n, sorted(s)) for n, s in called.items() if len(s) > 1 and s & set(more)])
    for mid, m in mach.items():
        p = parties.of(mid); need(p['maker'] and all(e['org'] in base or e['org'] in more for e in p['maker']), mid, 'has no maker')
        n = [u for u in p['units'] if not u['own'] and u['state'] in ('in operation', 'installed', 'delivered')]; b = re.fullmatch(r'\s*(\d+)\s*', str(m.get('units_built') or ''))
        need(not b or len(n) <= int(b.group(1)), mid, 'more units stand at customers than the register says were built:', len(n), '>', b and b.group(1))
    print('%d statements about %d machines; %d organisations that make none; %d read twice' % (len(rows), len({r['machine_id'] for r in rows}), len(more), sum(1 for r in rows if r['chk'] == '2')))


def pages():
    d = os.path.join(ROOT, 'dist'); n = 0
    for L in LANGS:
        for mid in parties._mach():
            s = open(os.path.join(d, FOLDER[L], 'machine', mid + '.html'), encoding='utf-8').read(); i = s.find('<section class="oc pp">'); sec = s[i:s.find('</section>', i)] if i >= 0 else ''
            p = parties.of(mid); want = {e['org'] for k in parties.OF_MACHINE for e in p[k]} | {e['org'] for u in p['units'] for k in parties.OF_UNIT for e in u[k]}
            miss = [o for o in want if '/organisation/%s.html"' % o not in sec]; need(not miss, L, mid, 'its page does not name', miss); n += len(want)
        for o in lists.everyone():
            f = os.path.join(d, FOLDER[L], 'organisation', o['slug'] + '.html'); s = open(f, encoding='utf-8').read() if os.path.exists(f) else ''; R = parties.roles(o['slug'])
            miss = [m for k in parties.ROLES for m in R[k] if '/machine/%s.html"' % m not in s]; need(not miss, L, o['slug'], 'its card does not name', miss[:5]); n += sum(len(R[k]) for k in parties.ROLES)
    print('%d names looked for on the pages' % n)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--pages', action='store_true'); a = a.parse_args()
    data()
    if a.pages: pages()
    for x in bad[:60]: print('  [FAIL]', x)
    print('%d problem%s' % (len(bad), '' if len(bad) == 1 else 's')); sys.exit(1 if bad else 0)
