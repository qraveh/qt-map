#!/usr/bin/env python3
"""Check data/machines.json against data/graph.json, map-gaps.csv and the register CSVs. Exit 1 on any failure."""
import csv, collections, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_SNAP = os.path.join(ROOT, 'data', 'register'); _LIVE = '/home/claude/work/QT-Map/quantum-machines/data'
REG = os.environ.get('QT_MACHINES_DIR') or (_LIVE if os.path.isdir(_LIVE) else _SNAP)   # as build/machines_json.py
fails, notes = [], []


def rows(name):
    with open(os.path.join(REG, name), encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


M = json.load(open(os.path.join(ROOT, 'data', 'machines.json'), encoding='utf-8'))
G = json.load(open(os.path.join(ROOT, 'data', 'graph.json'), encoding='utf-8'))
node_layer = {n['id']: n['layer'] for n in G['nodes']}
gaprows = rows('map-gaps.csv')
gaps = {'∅' + r['gap_id'] for r in gaprows}
open_gaps = {'∅' + r['gap_id'] for r in gaprows if not r.get('resolved')}   # a resolved gap (station or cell value since 26 Sep 2026) must not appear in a cell
SENTINELS = ('none', 'undisclosed')                                        # the register's cell values: not nodes, not gaps
reckeys = set(G['vocab']['RECKEYS'])

# 1. every node id exists in graph.json (and sits on the right layer), or is an open map gap, or is a cell value with the matching state
for m in M['machines']:
    for L, sts in m['layers'].items():
        for s in sts:
            nid = s['node']
            if s['gap'] != nid.startswith('∅'):
                fails.append('%s L%s %s: gap flag wrong' % (m['id'], L, nid))
            want = 'gap' if nid.startswith('∅') else (nid if nid in SENTINELS else 'station')
            if s.get('state') != want:
                fails.append('%s L%s %s: state %s, expected %s' % (m['id'], L, nid, s.get('state'), want))
            if nid.startswith('∅'):
                if nid not in gaps: fails.append('%s L%s %s: gap id not in map-gaps.csv' % (m['id'], L, nid))
                elif nid not in open_gaps: fails.append('%s L%s %s: gap resolved in map-gaps.csv but still in a cell' % (m['id'], L, nid))
            elif nid in SENTINELS:
                pass
            elif nid not in node_layer:
                fails.append('%s L%s %s: node not in graph.json' % (m['id'], L, nid))
            elif str(node_layer[nid]) != L:
                fails.append('%s L%s %s: node is on layer %s in graph.json' % (m['id'], L, nid, node_layer[nid]))
for nid in M['by_node']:
    if nid not in node_layer: fails.append('by_node %s is not a graph node (gaps and cell values are not indexed)' % nid)

# 2. every machine has 10 layers with >= 1 primary
for m in M['machines']:
    if sorted(m['layers'], key=int) != [str(i) for i in range(1, 11)]:
        fails.append('%s: layers %s' % (m['id'], sorted(m['layers'])))
    for L, sts in m['layers'].items():
        if not any(s['role'] == 'primary' for s in sts): fails.append('%s L%s: no primary' % (m['id'], L))

# 3. counts match the CSVs
mc = rows('machines.csv'); ev = rows('machine-stations-evidence.csv')
rc = rows('records-candidates.csv'); cc = rows('machine-codes.csv')
def eq(label, a, b):
    (notes if a == b else fails).append('%s: json %s vs csv %s' % (label, a, b))
eq('machines', len(M['machines']), len(mc))
eq('machine id set equal', sorted(m['id'] for m in M['machines']) == sorted(r['machine_id'] for r in mc), True)
eq('station rows', sum(len(s) for m in M['machines'] for s in m['layers'].values()), len(ev))
eq('verified rows', sum(m['evidence_counts']['verified'] for m in M['machines']), sum(r['verification'].strip() == '✅' for r in ev))
eq('evidence_counts.total', sum(m['evidence_counts']['total'] for m in M['machines']), len(ev))
eq('primary rows', sum(s['role'] == 'primary' for m in M['machines'] for L in m['layers'].values() for s in L), sum(r['role'] == 'primary' for r in ev))
eq('by_node memberships (stations only)', sum(len(v['primary']) + len(v['alternate']) for v in M['by_node'].values()),
   len({(r['node_id'], r['role'], r['machine_id']) for r in ev if not r['node_id'].startswith('∅') and r['node_id'] not in SENTINELS}))
st = collections.Counter(s['state'] for m in M['machines'] for L in m['layers'].values() for s in L)
notes.append('cell states: %s' % dict(st))
eq('map_path is a graph path', sorted({m['map_path'] for m in M['machines']} - {p['id'] for p in G['paths']}), [])
kept = [r for r in rc if r['key'] in reckeys]
eq('records (vocab keys)', sum(len(m['records']) for m in M['machines']), len(kept))
if len(kept) != len(rc): notes.append('records dropped (key not in RECKEYS): %d' % (len(rc) - len(kept)))
eq('code links', sum(len(m['codes']) for m in M['machines']), len({(r['machine_id'], r['code_id']) for r in cc}))
fam = collections.Counter(m['family'] for m in M['machines'])
notes.append('families: %s' % dict(fam))

# the count at the foot of a machine card counts the marks the card shows, in every language and in both renderings (the record page's
# card and the map's card): every cell — a technology, an Atlas gap, the value none or undisclosed — carries its ✅ / 🔎 mark, and the
# foot names its set (review R3, finding Q11, 16 Dec 2026). Fixtures: a machine with a verified gap, one with a verified undisclosed cell
# and one with a verified none — the cells whose check the map's card counted without showing it
import re as _re
sys.path.insert(0, os.path.join(ROOT, 'build'))
import cards as _cards
from langs import LANGS as _LANGS
_cards.load()
def _fixture(kind):
    for m in M['machines']:
        for sts in m['layers'].values():
            for s in sts:
                if (s['node'].startswith('∅') if kind == 'gap' else s['node'] == kind) and s['evidence']['verified']: return m['id']
_fix = {k: _fixture(k) for k in ('gap', 'undisclosed', 'none')}
_bad = []
for _extras in (True, False):
    _cards.EXTRAS = _extras
    for _L in _LANGS:
        _of = _re.escape(_cards.T(_L, *_cards.EVC_OF)); _lab = _cards.T(_L, *_cards.EVC_LABEL)
        for m in M['machines']:
            h = _cards.machine_card_html(m['id'], _L, '')
            tab = h[h.index('<table class="ptab mtab">'):h.index('</table>', h.index('<table class="ptab mtab">'))]
            marks = _re.findall(r'<span class="vf" title="[^"]*">([^<]*)</span>', tab)
            foot = _re.search(r'<div class="mfoot"><span title="[^"]+">%s: ✅ (\d+) %s (\d+)</span>' % (_re.escape(_lab), _of), h)
            ec = m['evidence_counts']
            if not foot or (int(foot.group(1)), int(foot.group(2))) != (ec['verified'], ec['total']) or len(marks) != ec['total'] or marks.count('✅') != ec['verified']:
                _bad.append((m['id'], _L, 'record page' if _extras else 'map card', len(marks), marks.count('✅'), ec))
_cards.EXTRAS = True
eq('card foot = the marks the card shows (%d machines × %d languages × 2 renderings)' % (len(M['machines']), len(_LANGS)), _bad[:5], [])
eq('card fixtures exist (gap, undisclosed, none): %s' % _fix, all(_fix.values()), True)

for n in notes: print('ok   ' + n)
for f in fails: print('FAIL ' + f)
print('%s: %d failures' % ('PASS' if not fails else 'FAIL', len(fails)))
sys.exit(1 if fails else 0)
