#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Release checklist for the Quantum Technology Atlas — one command, one PASS/FAIL per item.

    python3 build/audit/release_check.py            # static checks (≈ 3 min: builds twice)
    python3 build/audit/release_check.py --smoke    # + the Playwright smoke suite (≈ 6 min)
    python3 build/audit/release_check.py --vv       # + the V&V single suite against the oracle (≈ 3 min)

The static checks encode the bug classes that came back during September 2026 so they cannot come back silently:
  markdown tables emitted as text (rows without a blank line before them), mis-targeted table tags, headings whose ids
  drifted, hard-coded labels in tests, internal anchors that resolve nowhere, "§x.y" references to sections that do not
  exist, editor/AI/session/revision remnants in reader-facing text, family labels that differ between the map, §7 and §8,
  a build that is not byte-reproducible, a dist that is not committed. Exit code 1 when any item fails."""
import hashlib, html, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIST = os.path.join(ROOT, 'dist', 'Quantum-Technology-Atlas-2026.09.html')
R = []


def item(name, ok, detail=''):
    R.append((name, bool(ok), detail))
    print(('  [ok]   ' if ok else '  [FAIL] ') + name + (('' if ok else ' — ' + str(detail)[:300])))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(cmd, timeout=300):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def text_of(h):
    t = re.sub(r'<script.*?</script>', '', h, flags=re.S); t = re.sub(r'<style.*?</style>', '', t, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', t))


def main():
    print('release check —', ROOT)
    # 1. determinism: two builds, one hash; the tree clean afterwards
    r1 = run([sys.executable, 'build/build.py']); s1 = sha(DIST) if r1.returncode == 0 else None
    r2 = run([sys.executable, 'build/build.py']); s2 = sha(DIST) if r2.returncode == 0 else None
    item('build runs', r1.returncode == 0 and r2.returncode == 0, (r1.stderr or r2.stderr)[-300:])
    item('build is byte-reproducible (two runs, one sha256)', s1 and s1 == s2, (s1, s2))
    st = run(['git', 'status', '--porcelain']).stdout.strip()
    item('working tree clean after the build (dist committed)', st == '', st[:300])
    h = open(DIST, encoding='utf-8').read()
    sys.path.insert(0, os.path.join(ROOT, 'build')); import briefs as _BFX; h = _BFX.expand_page(h, DIST)   # as the browser shows it: RU Sources lists, key-reference chips, [G] tooltips filled at load
    t = text_of(h)
    # 2. rendered-markdown integrity
    raw_rows = re.findall(r'<p>\|[^<]{0,200}', h)
    item('no markdown table rows rendered as paragraphs', not raw_rows, raw_rows[:2])
    stray = re.findall(r'<p>[^<]*\*\*[^<]*</p>', h)
    item('no unrendered ** emphasis in paragraphs', not stray, [x[:120] for x in stray[:2]])
    item('no escaped pipes (\\|) in the rendered text', '\\|' not in t)
    # 3. headings and ids: numbered, unique, in the TOC; §x.y references resolve
    ids = re.findall(r'<h[23] id="([^"]+)"', h)
    item('heading ids unique', len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1][:5])
    item('heading ids follow section numbers (en-s7-2 style)', all(re.match(r'(en|ru|he)-s(-about|\d+(-\d+){0,2})$|(?:editions|changelog)-(en|ru|he)$', i) for i in ids), [i for i in ids if not re.match(r'(en|ru|he)-s(-about|\d+(-\d+){0,2})$|(?:editions|changelog)-(en|ru|he)$', i)][:5])
    nav = re.findall(r'<nav class="toc".*?</nav>', h, flags=re.S)[0]; toc_hrefs = set(re.findall(r'href="#((?:en|ru)-s[^"]*)"', nav))
    # the TOC lists every h2 and the h3 of the graph and machines chapters (7.x, 8.x) by design
    must = [i for i in ids if re.match(r'(en|ru)-s\d+$', i) or re.match(r'(en|ru)-s[78]-\d+$', i)]
    missing_toc = [i for i in must if i not in toc_hrefs]
    item('every h2 and every 7.x/8.x h3 is in the TOC', not missing_toc, missing_toc[:6])
    secs = set(re.findall(r'<h3 id="en-s(\d+)-(\d+)"', h)); secs = {a + '.' + b for a, b in secs} | set(re.findall(r'<h2 id="en-s(\d+)"', h))
    refs = set(re.findall(r'(?<!CFR )§\s?(\d+(?:\.\d+)?)', t))   # "15 CFR §734.7" is a legal citation, not a section
    bad_refs = sorted(x for x in refs if x not in secs and not re.match(r'\d+\.\d+\.\d+', x))
    item('every §x.y reference names an existing section', not bad_refs, bad_refs[:8])
    # 4. sortable-table tags sit on the intended tables (a numeric column exists; the heading before the table matches the tag list)
    from importlib import import_module
    sys.path.insert(0, os.path.join(ROOT, 'build'))
    bh = import_module('build_html')
    problems = []
    for num, kind, nth in bh.SORT_TABLES:
        m = re.search(r'<h3 id="en-s' + num.replace('.', '-') + r'">', h)   # ids follow the section number
        if not m: problems.append((num, 'heading not found')); continue
        seg = h[m.end():]; nx = re.search(r'<h[23] id=', seg); seg = seg[:nx.start()] if nx else seg
        tbls = re.findall(r'<div class="tbl"[^>]*>', seg)
        if len(tbls) < nth or 'data-sort' not in tbls[nth - 1]: problems.append((num, 'tag not on table %d of %d' % (nth, len(tbls))))
    item('sortable-table tags land on the intended tables (by heading number)', not problems, problems)
    # 5. reader-facing text: no editor / AI / session / revision remnants (the Provenance line and Nature's "editor's note" are content)
    pats = [r"\beditor'?s? (?:review|decision|word|request|ruling)", r'\bbrief [A-F]\b', r'\bthis session\b', r'\bsubagent', r'\badjudication \d', r'\bRULES\.md', r'\bsince 1[0-9] Sep', r'\bbeta revision', r'\bБета-ревизи', r'рецензи[яи] редактора', r'\bTODO\b', r'\bTBD\b', r'\(brief ', r'\bV&V harness']
    hits = [(p, t[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')) for p in pats for m in re.finditer(p, t)]
    item('no editor/AI/session/revision remnants in the rendered text', not hits, hits[:3])
    # 6. internal anchors resolve; family labels agree across the map, §7 and §8
    all_ids = set(re.findall(r' id="([^"]+)"', h))
    hrefs = [x for x in re.findall(r'href="#([^"]+)"', h) if x and x != '!']
    dangling = sorted({x for x in hrefs if x not in all_ids and not x.startswith('n-') and not x.startswith('b-')})[:10]
    item('internal anchors resolve (static targets)', not dangling, dangling)
    mj = open(os.path.join(ROOT, 'build', 'map_js.py'), encoding='utf-8').read(); ms = open(os.path.join(ROOT, 'build', 'make_sections.py'), encoding='utf-8').read(); mc = open(os.path.join(ROOT, 'build', 'machines_chapter.py'), encoding='utf-8').read()
    f1 = dict(re.findall(r"(SC|ION|ATOM|PHOTON|SPIN|DEFECT|TOPO|ANNEAL):\['([^']+)'", mj)); f2 = dict(re.findall(r"'(SC|ION|ATOM|PHOTON|SPIN|DEFECT|TOPO|ANNEAL)':\('([^']+)'", ms)); f3 = dict(re.findall(r"'(SC|ION|ATOM|PHOTON|SPIN|DEFECT|TOPO|ANNEAL)': \('([^']+)'", mc))
    item('family labels agree across the map, §7 and §8', f1 == f2 == f3 and len(f1) == 8, (f1, f2, f3))
    # 6b. references and tooltips (21 Sep 2026): every citation code in the text has a source anchor; every cross-reference link
    #     resolves; no TeX remnant or currency-swallowed formula survives; every tooltip key has a text in every language
    import html as _html, json as _json
    # 23 Sep 2026: citations are IEEE numbers; a code left in the text means it has no entry in the register
    cited=set(re.findall(r'(?<![\w\-\[])\[([A-Z]{1,2}\d{1,3})\](?!\])', t))
    item('every citation code was numbered (no [CODE] token left in the rendered text)', not cited, sorted(cited)[:8])
    sys.path.insert(0, os.path.join(ROOT, 'build')); from langs import LANGS as _LANGS   # every language's §9 and citations (30 Sep 2026: the loop still named en and ru)
    for lang in _LANGS:
        ol=re.search(r'<ol class="refs"[^>]*>(.*?)</ol>', h[h.find(f'<h2 id="{lang}-s9">'):], flags=re.S)
        nums=[int(x) for x in re.findall(r' value="(\d+)"', ol.group(1))] if ol else []
        # 26 Sep 2026: numbers are permanent Map-wide (worknum) — a work added to §9 after the briefs took theirs keeps the next free number,
        # so the list is strictly increasing and unique, not 1..N
        item(f'§9 is one IEEE list in strictly increasing unique numbers ({lang})', bool(nums) and nums == sorted(set(nums)), (nums[:3], nums[-3:], len(nums)))
        cites=re.findall(r'<a class="cite" href="#('+lang+r'-src-[^"]+)"', h)
        item(f'every in-text citation links to an entry ({lang})', bool(cites) and all(f' id="{c}"' in h for c in set(cites)), [c for c in set(cites) if f' id="{c}"' not in h][:6])
    sys.path.insert(0, os.path.join(ROOT, 'build')); import sources as _sources
    probs=[p for p in _sources.check() if not p.startswith('no date')]
    item('bibliography (data/sources.json) agrees with the register and every record is verified', not probs, probs[:6])
    # 24 Sep 2026: the briefs' references on the same canon (build/brief_refs.py): lists == data, every citation resolves,
    # every entry cited, numbered by first citation, RU == EN; and on the page every brief citation link resolves
    brc = run([sys.executable, 'build/brief_refs.py', '--check'])
    item('brief references agree with data/brief-sources.json (brief_refs.py --check)', brc.returncode == 0, (brc.stdout + brc.stderr)[-300:])
    bc = set(re.findall(r'<a class="cite" href="#(brief-[^"]+-src-\d+)"', h))
    item('every brief citation links to an entry of its list', bool(bc) and all(f' id="{c}"' in h for c in bc), [c for c in bc if f' id="{c}"' not in h][:6])
    remn=re.findall(r'\\(?:%|[A-Za-z]{2,})', t)
    item('no TeX remnants in the rendered text', not remn, remn[:6])
    item('no formula span longer than 60 characters (currency signs never open a formula)', 'class="m long"' not in h)
    def _page_tips(html):   # window.__TIPS as a main page carries it: its own language's hints (29 Dec 2026; the others travel with dist/lang/<L>.js)
        i=html.find('window.__TIPS='); j=html.find('</script>', i)
        return _json.loads(html[i+len('window.__TIPS='):j].rstrip(';')) if i>0 else {}
    tk=set(re.findall(r'data-t="([^"]+)"', h)); tips={L:{} for L in _LANGS}; frag_ok={}
    for L in _LANGS:   # the keys every main page uses (each language's page carries its own static text and its own hints)
        pg=os.path.join(os.path.dirname(DIST), *( [L] if L!='en' else [] ), os.path.basename(DIST))
        if os.path.exists(pg):
            s=open(pg, encoding='utf-8').read(); tk|=set(re.findall(r'data-t="([^"]+)"', s)); tips[L]=_page_tips(s).get(L,{})
        fj=os.path.join(os.path.dirname(DIST), 'lang', L+'.js')   # the fragment brings the same hints to the other languages' pages
        if os.path.exists(fj):
            ft=open(fj, encoding='utf-8').read(); a='window.__TIPS[%s]='%_json.dumps(L); x=ft.find(a); y=ft.find('\n', x)
            frag_ok[L]=bool(x>=0 and tips[L] and _json.loads(ft[x+len(a):y].rstrip(';'))==tips[L])
    miss={L: sorted(tk-set(tips.get(L,{})))[:5] for L in _LANGS}
    item('every tooltip key has a text in every language (%s)' % ', '.join(_LANGS), not any(miss.values()), {L:m for L,m in miss.items() if m})
    item("each language's fragment carries the hints of its own page (dist/lang/<L>.js)", bool(frag_ok) and all(frag_ok.values()), frag_ok)
    xr=[x for x in re.findall(r'<a class="xref" href="#([^"]+)"', h) if f' id="{x}"' not in h]
    item('every cross-reference (§, Figure, Table, H, F) resolves', not xr, xr[:6])
    # 6c. 24 Sep 2026: every reference list on the rendered page — numbering, own-list citations, RU = EN, one work = one entry, forms, anchors
    rc = run([sys.executable, 'build/audit/refs_check.py', DIST])
    item('reference lists on the rendered page (refs_check.py): no problems', rc.returncode == 0 and 'problems by class: none' in rc.stdout, (rc.stdout + rc.stderr)[-300:])
    # 7. the harness's own self-test and the chapter's classifiers still import
    to = run([sys.executable, 'build/audit/vv/test_oracle.py'])
    item('oracle self-test', to.returncode == 0 and 'OK' in (to.stdout + to.stderr), (to.stdout + to.stderr)[-200:])
    # 7b. every fact of the change ledgers reached the hand-written corners (build/audit/propagate.py, 29 Sep 2026): no old name after a
    #     rename, no removed row still named as a machine
    pr = run([sys.executable, 'build/audit/propagate.py', '--check'])
    item('change ledgers propagated to the hand-written corners (propagate.py --check)', pr.returncode == 0, (pr.stdout + pr.stderr)[-400:])
    # 7c. §7.2 and the map's Table view read one row builder (build/node_table.py; ticket 20261106-1, 6 Nov 2026): the printed cells, the
    #     embedded rows and the data agree in every language
    tc = run([sys.executable, 'build/audit/table_check.py'])
    item('§7.2 = the Table view\'s rows = node_table (table_check.py)', tc.returncode == 0, (tc.stdout + tc.stderr)[-400:])
    # 8. sizes
    item('dist under 12 MB', os.path.getsize(DIST) < 12 * 1024 * 1024, os.path.getsize(DIST))
    # optional: smoke, V&V single
    if '--smoke' in sys.argv:
        sm = run([sys.executable, 'build/audit/c2_smoke.py'], timeout=1200)
        item('smoke suite (Playwright)', 'RESULT: PASS' in sm.stdout, (sm.stdout + sm.stderr)[-400:])
        mc = run([sys.executable, 'build/audit/mobile_check.py'], timeout=600)   # phone and desktop: zoom control on top, sheet, picture, pinch, hand-over, find (28 Sep 2026)
        item('small-screen, touch and find checks (Playwright)', 'RESULT: PASS' in mc.stdout, (mc.stdout + mc.stderr)[-400:])
    if '--vv' in sys.argv:
        env = dict(os.environ, VV_PAGE=DIST)
        vv = subprocess.run([sys.executable, 'runner.py', 'single', '--out', 'results_release/'], cwd=os.path.join(ROOT, 'build', 'audit', 'vv'), capture_output=True, text=True, timeout=1800, env=env)
        prog = open(os.path.join(ROOT, 'build', 'audit', 'vv', 'results_release', 'progress.log'), encoding='utf-8').read().strip().splitlines()[-1] if os.path.exists(os.path.join(ROOT, 'build', 'audit', 'vv', 'results_release', 'progress.log')) else ''
        item('V&V single suite: 0 disagreements', 'DONE' in prog and 'disagreements=0' in prog, prog)
    fails = [n for n, ok, d in R if not ok]
    print('RELEASE CHECK:', 'PASS' if not fails else 'FAIL ' + str(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
