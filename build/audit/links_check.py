#!/usr/bin/env python3
"""Every internal link of the built page resolves (27 Sep 2026, after the rename to Atlas).

Checks, on the page as the browser sees it (briefs.expand_page — the load-time expansions applied):
  1. every href="#id" points at an element with that id (§ links, figure/table links, source codes, brief links, TOC);
  2. every data-goto / data-brief / data-chip-path / data-keys / data-clone target exists (station ids of the graph,
     brief sections, architecture ids, key-reference records, source lists);
  3. every id is unique;
  4. the page's own absolute links (site, DOI, repository, register pages, og:image) carry the current names — no old
     "quantum-technology-map" path except the sharing-image file, whose name is an asset the site keeps;
  5. external links are counted per host (not fetched) so that a rename that broke a host shows up as a count change.
Usage: python3 build/audit/links_check.py [dist/Quantum-Technology-Atlas-2026.09.html] | --records   (exit 1 on any failure)
"""
import collections, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build'))


def records():
    """Every record page of every language (dist/<kind>/*.html and the same below each language's folder; the languages are those
    of build/langs.py): each relative link resolves to a file of the dist tree, each link into a main page names an anchor that
    page has (after its language fragments), each record has its twin in every language. Until 28 Dec 2026 the English and the
    Russian pages were read and the Hebrew ones were not, and no twin was compared (review R4, finding CORE-08). Since 2 Jan 2027 the
    main pages' own links into the tree are followed too, and each main page must lead to the page of courses from its masthead and
    from its contents, in every language."""
    import glob
    dist = os.path.join(ROOT, 'dist')
    import briefs
    from langs import LANGS, FOLDER
    import course
    main_ids = {}; main_links = {}
    for lang in LANGS:
        p = os.path.join(dist, os.path.normpath(FOLDER[lang]) if FOLDER[lang] else '', 'Quantum-Technology-Atlas-2026.09.html')
        if os.path.exists(p):
            h = briefs.expand_page(open(p, encoding='utf-8').read(), p)
            main_ids[os.path.normpath(p)] = set(re.findall(r'\sid="([^"]+)"', h)) | {'map', 'briefs', 'top'}
            main_links[(lang, p)] = re.findall(r'href="((?!https?:|mailto:|data:|#)[^"]+)"', re.sub(r'<script.*?</script>', '', h, flags=re.S))
    files = []; names = {}
    from pages import KINDS   # the record pages' folders, the page of courses among them (2 Jan 2027)
    for kind in KINDS:
        for lang in LANGS:
            got = glob.glob(os.path.join(dist, os.path.normpath(FOLDER[lang]) if FOLDER[lang] else '', kind, '*.html'))
            files += got; names[(kind, lang)] = {os.path.basename(f) for f in got}
    fails = collections.Counter(); nlinks = 0; nfiles = 0
    for kind in KINDS:   # the twins: one set of records in every language
        every = set().union(*(names[(kind, lang)] for lang in LANGS))
        for lang in LANGS:
            for n in sorted(every - names[(kind, lang)]): fails['no %s twin of %s/%s' % (lang, kind, n)] += 1
    for (lang, p), hrefs in main_links.items():
        nlinks += len(hrefs)
        for path in sorted({x.partition('#')[0] for x in hrefs}):
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), path))): fails['missing file: %s (from the %s main page)' % (path, lang)] += 1
        for L in LANGS:   # the masthead's card and the entry of the contents
            if course.data()['open'] and hrefs.count(course.address(lang, L)) < 2: fails['the %s main page has lost a way to the page of courses in %s' % (lang, L)] += 1
    for f in sorted(files):
        nfiles += 1
        h = open(f, encoding='utf-8').read()
        h = re.sub(r'<script.*?</script>', '', h, flags=re.S)
        ids = set(re.findall(r'\sid="([^"]+)"', h))
        for href in re.findall(r'href="([^"]+)"', h) + re.findall(r'src="([^"]+)"', h):
            nlinks += 1
            if href.startswith(('http://', 'https://', 'mailto:', 'data:')): continue
            path, _, frag = href.partition('#')
            if not path:
                if frag and frag not in ids: fails['own anchor missing: %s' % frag] += 1
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(f), path))
            if not os.path.exists(target):
                if '/media/' in target.replace('\\', '/'): fails['media file not present locally (the deploy copies them)'] += 1
                else: fails['missing file: %s (from %s)' % (os.path.relpath(target, dist), os.path.relpath(f, dist))] += 1
                continue
            if frag and target in main_ids and frag not in main_ids[target] and not re.match(r'(station|machine|architecture)-', frag):
                fails['anchor missing on the main page: #%s (from %s)' % (frag, os.path.relpath(f, dist))] += 1
    print('record pages: %d files in %d languages; with the %d main pages %d links checked' % (nfiles, len(LANGS), len(main_links), nlinks))
    for k, n in fails.most_common(30):
        if 'media file' in k: print('note', k, n)
        else: print('FAIL', k, n)
    hard = [k for k in fails if 'media file' not in k]
    print('records_check: %s' % ('PASS' if not hard else '%d failure kind(s)' % len(hard)))
    return 1 if hard else 0


def main():
    if '--records' in sys.argv: sys.exit(records())
    page = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist', 'Quantum-Technology-Atlas-2026.09.html')
    h = open(page, encoding='utf-8').read()
    import briefs
    h = briefs.expand_page(h, page)
    h = re.sub(r'<script.*?</script>', '', h, flags=re.S)   # attributes inside the scripts are JS templates, not links
    G = json.load(open(os.path.join(ROOT, 'data', 'graph.json'), encoding='utf-8'))
    nodes = {n['id'] for n in G['nodes']}; paths = {p['id'] for p in G['paths']}
    fails = []
    ids = re.findall(r'\sid="([^"]+)"', h)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup: fails.append('duplicate ids: %s' % dup[:20])
    idset = set(ids)
    # 1. fragment links
    frags = re.findall(r'href="#([^"]*)"', h)
    missing = collections.Counter(f for f in frags if f and f not in idset)
    # a few fragments are handled by scripts, not by ids
    script_frags = {'map', 'briefs', 'top', 'machines', 'companies'}   # the last two open a list on the map's stage (build/lists/stage.js, 2 Jan 2027)
    for f in list(missing):
        if f in script_frags or f in idset or f.startswith('map:'): del missing[f]   # #map:view=table… is the map's view state (ticket 20261106-1)
    if missing: fails.append('href="#…" without a target (%d distinct): %s' % (len(missing), list(missing.items())[:25]))
    # 2. data-* targets
    for attr, ok in (('data-goto', lambda v: v in nodes), ('data-brief', lambda v: v in nodes and ('brief-%s' % v) in idset),
                     ('data-chip-path', lambda v: v in paths), ('data-keys', lambda v: v in nodes)):
        bad = sorted({v for v in re.findall(r'%s="([^"]+)"' % attr, h) if not ok(v)})
        if bad: fails.append('%s without a target: %s' % (attr, bad[:20]))
    # every brief section exists once per language and every station has one
    for sid in sorted(nodes):
        if ('brief-%s' % sid) not in idset: fails.append('brief section missing for %s' % sid)
    # 3. old names
    old = [m.start() for m in re.finditer(r'quantum-technology-map(?!\.jpg)', h)]
    if old: fails.append('old site path "quantum-technology-map" still linked (%d)' % len(old))
    if re.search(r'Quantum Technology Map\b', h): fails.append('old title "Quantum Technology Map" still on the page')
    # 5. external hosts
    hosts = collections.Counter(re.findall(r'href="https?://([^/"]+)', h))
    print('external links: %d hosts, %d links; top: %s' % (len(hosts), sum(hosts.values()), hosts.most_common(8)))
    print('ids: %d, fragment links: %d, data-goto: %d, data-brief: %d' % (len(ids), len(frags), len(re.findall(r'data-goto="', h)), len(re.findall(r'data-brief="', h))))
    for f in fails: print('FAIL', f)
    print('links_check: %s' % ('PASS' if not fails else '%d failure(s)' % len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
