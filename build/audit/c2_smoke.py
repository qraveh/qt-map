#!/usr/bin/env python3
"""C2 smoke — machines on the Atlas (sync Playwright API). Runs the same script at 1600×1000 and 400×800:
default 96 technologies lit → select google-willow (lit = its non-gap nodes, only path `sc` lit) → requires on (edges only among lit)
→ click transmon (lit ⊆ machine ∪ {transmon}; technology card has "Used by" with ≥ 10 machines) → reset (96 lit, select empty,
no altuse) → organisation links (§2, the sc and transmon cards) → RU labels. Exit 0 iff every check passes and there are 0 console errors (Google Fonts ERR_TUNNEL ignored)."""
import json, pathlib, re as _re, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGE = ROOT / 'dist' / 'Quantum-Technology-Atlas-2026.09.html'
MACH = json.load(open(ROOT / 'data' / 'machines.json', encoding='utf-8'))
GRAPH = json.load(open(ROOT / 'data' / 'graph.json', encoding='utf-8'))
NN = len(GRAPH['nodes']); NP = len(GRAPH['paths']); NM = len(MACH['machines'])          # 110 technologies, 17 paths, 153 machines since 26 Sep 2026 — read from the data
FAM_COUNT = {f: sum(1 for m in MACH['machines'] if m['family'] == f) for f in ['SC', 'ION', 'ATOM', 'PHOTON', 'SPIN', 'DEFECT', 'TOPO', 'ANNEAL']}
def place_count(v): return sum(1 for n in GRAPH['nodes'] if v in n['e']['place'])
PLACE_4K = sorted(n['id'] for n in GRAPH['nodes'] if '4K' in n['e']['place'])
GLYPH_N = [str(len(GRAPH['empty_status']))]
WILLOW = next(m for m in MACH['machines'] if m['id'] == 'google-willow')
WILLOW_NODES = {c['node'] for cells in WILLOW['layers'].values() for c in cells if c.get('state', 'station') == 'station'}   # gaps and the cell values none / undisclosed are not nodes
WILLOW_ALT = {c['node'] for cells in WILLOW['layers'].values() for c in cells if c['role'] == 'alternate' and c.get('state', 'station') == 'station'}
WILLOW_EV = (WILLOW['evidence_counts']['verified'], WILLOW['evidence_counts']['total'])
def _badge_fixture(kind):
    """the first machine with a verified cell of that kind — an Atlas gap, the value undisclosed, the value none: the cells whose check a card
    counted at its foot without showing it (review R3, finding Q11)"""
    for m in MACH['machines']:
        for cells in m['layers'].values():
            for c in cells:
                node = str(c['node'])
                if (node.startswith('∅') if kind == 'gap' else node == kind) and (c.get('evidence') or {}).get('verified'): return m['id']
    return None
BADGE_FIX = {k: _badge_fixture(k) for k in ('gap', 'undisclosed', 'none')}
BADGE_JS = """(a)=>{const [ms,of]=a; const out=[]; for(const [id,v,t] of ms){ const d=document.createElement('div'); d.innerHTML=window.__cardHTML.machine(id);
  const vf=[...d.querySelectorAll('.mtab .vf')]; const ok=vf.filter(x=>x.textContent==='✅').length; const f=d.querySelector('.mfoot span'); const foot=f?f.textContent:'';
  if(vf.length!==t||ok!==v||!foot.includes('✅ '+v+' '+of+' '+t)||!(f&&f.title)) out.push([id,vf.length,ok,foot]); } return out;}"""
BADGE_ALL = [[m['id'], m['evidence_counts']['verified'], m['evidence_counts']['total']] for m in MACH['machines']]
# lens select (brief E, 17 Sep): the editor's order with plain labels, no coordinate letters, no reading-marks lens;
# nine lenses since 9 Oct 2026 (D6-1: control modality, destructive readout, carrier affinity, technology status are card rows only)
LENS_ORDER = ['family', 'g', 'f', 'd', 'place', 'time', 'mech', 'mid', 'det']
LENS_EN = ['Platform family', 'Manufacturing technology', 'Dominant error structure', 'Mobility / connectivity',
           'Control: placement (temperature stage)', 'Characteristic time (gate or readout)', 'Readout: mechanism', 'Readout: mid-circuit?',
           'Entangling: deterministic / heralded']
LENS_RU = ['Семейство платформ', 'Технология производства', 'Доминирующая структура ошибок', 'Подвижность / связность',
           'Управление: размещение (температурная ступень)', 'Характерное время (вентиль или считывание)', 'Считывание: механизм',
           'Считывание: внутрисхемное?', 'Запутывание: детерминированное / с оповещением (heralded)']

READ = """()=>({
  lit:[...document.querySelectorAll('#mapwrap g.station:not(.dim)')].map(g=>g.querySelector('text.id').textContent),
  altuse:[...document.querySelectorAll('#mapwrap g.station.altuse')].map(g=>g.querySelector('text.id').textContent),
  lines:[...document.querySelectorAll('#mapwrap path.pathline:not(.dim)')].map(p=>p.dataset.path),
  edges:[...document.querySelectorAll('#mapwrap g.edge')].map(g=>{const e=d3.select(g).datum(); return [e.src,e.dst,e.type];}),
  machine:document.getElementById('machine').value,
  card:document.getElementById('insp').hidden?'':document.getElementById('insp').innerText,
  usedby:document.querySelectorAll('#insp ul.useby li:not(.fam)').length,
  hscroll:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
  inspOver:(()=>{const i=document.getElementById('insp'); if(i.hidden)return false; return i.scrollWidth>i.clientWidth+2;})()
})"""


def wait_langs(p):
    """One page per language (27 Sep 2026): the other language's blocks arrive as a fragment after the first paint; the checks
    that read both languages wait for it (the page's own promise), at most 60 s."""
    try: p.evaluate("() => (window.__langReady ? Promise.all((JSON.parse(document.getElementById('app').getAttribute('data-other-langs')||'[]')).map(l => window.__langReady(l))) : true)")
    except Exception as e: print('  [!!] language fragment did not arrive:', e)


def expand_bar(p):
    """the controls bar starts collapsed (23 Sep 2026); every section works with it open, and checks the default separately"""
    p.wait_for_function("document.getElementById('bartog')!==null", timeout=60000)
    if p.evaluate("()=>document.getElementById('mapbar').classList.contains('collapsed')"):
        p.locator('#bartog').click()
        p.wait_for_function("!document.getElementById('mapbar').classList.contains('collapsed')")

def run(pw, w, h):
    fails, errors = [], []
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': h})
    p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026)
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('#machine option').length>1", timeout=60000)
    if p.locator('#mapbody').evaluate('e=>e.hidden'):
        p.locator('[data-mapcollapse]').first.click()

    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)

    def read(): return p.evaluate(READ)

    def click_station(nid):
        loc = p.locator('#mapwrap g.station').filter(has=p.locator(f'xpath=./*[local-name()="text" and contains(concat(" ",@class," ")," id ") and text()="{nid}"]'))
        try:
            loc.scroll_into_view_if_needed(timeout=3000); loc.locator('rect.box').click(timeout=3000)
        except Exception:
            loc.dispatch_event('click')   # covered by the bottom sheet (≤ 1024 px): fire the click on the technology itself
        p.wait_for_function("id=>[...document.querySelectorAll('#mapwrap g.station.sel')].some(g=>g.querySelector('text.id').textContent===id)", arg=nid)

    print(f'viewport {w}×{h}')
    r = read()
    check(f'default: {NN} technologies lit, {NP} lines, no edges, no machine', len(r['lit']) == NN and len(r['lines']) == NP and not r['edges'] and r['machine'] == '', (len(r['lit']), len(r['lines'])))
    opt = p.evaluate("()=>[...document.querySelectorAll('#machine optgroup')].map(o=>[o.label,o.children.length])")
    check(f'selector: optgroups in family order with {NM} machines', [o[0] for o in opt] == ['superconducting circuits', 'trapped ions', 'neutral atoms', 'photonics', 'semiconductor spins', 'defect spins', 'topological', 'quantum annealers'] and sum(o[1] for o in opt) == NM, opt)

    p.select_option('#machine', 'google-willow')
    r = read()
    check('willow: lit technologies == its non-gap nodes', set(r['lit']) == WILLOW_NODES, (sorted(set(r['lit']) ^ WILLOW_NODES)))
    check('willow: only path sc lit', set(r['lines']) == {'sc'}, r['lines'])
    check('willow: altuse == nodes used only as alternate', set(r['altuse']) == WILLOW_ALT, (r['altuse'], sorted(WILLOW_ALT)))
    check('willow: machine card shown (title, page link, evidence footer)', 'Willow' in r['card'] and 'page ↗' in r['card'] and 'verified cells: ✅ %d of %d' % WILLOW_EV in r['card'], r['card'][:120])
    bad = p.evaluate(BADGE_JS, [BADGE_ALL, 'of'])
    check(f'every machine card: the marks it shows are the cells its foot counts, and the foot names its set ({NM} machines; fixtures: a gap, an undisclosed cell, a cell with none)', not bad and all(BADGE_FIX.values()) and not any(b[0] in BADGE_FIX.values() for b in bad), (bad[:3], BADGE_FIX))
    check('willow: card shows the Atlas gaps', 'Atlas gap: ∅G-lru' in r['card'], '')
    check('willow: card shows the units of its type (built · in service, 6 Nov 2026)', 'units: ≥1 built · ≥1 in service' in r['card'], r['card'][:160])
    check('willow: no horizontal overflow', not r['hscroll'] and not r['inspOver'], (r['hscroll'], r['inspOver']))
    p.locator('#bartog').click()
    check('bar summary names the machine', 'machine: Willow' in p.locator('#barsum').inner_text())
    p.locator('#bartog').click()

    p.locator('#tg-req').click()
    r = read()
    check('requires on: edges drawn, all among lit technologies', len(r['edges']) > 0 and all(e[0] in set(r['lit']) and e[1] in set(r['lit']) and e[2] == 'requires' for e in r['edges']), r['edges'][:5])

    click_station('transmon')
    r = read()
    check('transmon focused: lit ⊆ machine ∪ {transmon}', set(r['lit']) <= WILLOW_NODES | {'transmon'}, sorted(set(r['lit']) - WILLOW_NODES))
    check('transmon focused: technology card wins, Used by ≥ 10 machines', 'used by' in r['card'].lower() and r['usedby'] >= 10, (r['usedby'], r['card'][:80]))
    check('transmon focused: Used-by names Willow, machine select unchanged', 'Willow' in r['card'] and r['machine'] == 'google-willow')
    check('transmon focused: edges still among lit technologies', all(e[0] in set(r['lit']) and e[1] in set(r['lit']) for e in r['edges']))
    check('no horizontal overflow with the technology card', not r['hscroll'] and not r['inspOver'], (r['hscroll'], r['inspOver']))

    p.locator('#tg-reset').click()
    r = read()
    check(f'reset: {NN} lit, {NP} lines, no edges, select empty, no altuse, card closed', len(r['lit']) == NN and len(r['lines']) == NP and not r['edges'] and r['machine'] == '' and not r['altuse'] and r['card'] == '', (len(r['lit']), r['machine'], r['altuse']))
    # organisation links (the editor, 29 Sep 2026: "links to organizations … everywhere"): §2's prose, the architecture card's Actors & goals
    # and the technology card's annotations link organisations; every link opens a built organisation page; none sits in a heading or a link
    built = lambda hs: all((ROOT / 'dist' / h).is_file() for h in hs)
    s2 = p.evaluate("()=>[...document.querySelectorAll('.secbody[data-sec=\"en-s2\"] a.org')].map(a=>a.getAttribute('href'))")
    check(f'§2 (EN) links organisations: ≥ 20 a.org, each to an existing dist/organisation page ({len(s2)})', len(s2) >= 20 and built(s2), sorted({h for h in s2 if not built([h])})[:5])
    AG = "t=>{const s=[...document.querySelectorAll('#insp .space')].find(x=>x.querySelector('h4')&&x.querySelector('h4').textContent.trim()===t); return s?[...s.querySelectorAll('a.org')].map(a=>a.getAttribute('href')):null;}"
    p.evaluate("window.__isolatePath('sc')"); ag = p.evaluate(AG, 'Actors & goals')
    check('architecture card sc: ≥ 3 organisation links in "Actors & goals", each to a built page', ag is not None and len(ag) >= 3 and built(ag), ag)
    p.evaluate("window.__selectNode('transmon')"); an = p.evaluate(AG, 'Actors & goals — annotations')
    check('technology card transmon: ≥ 1 organisation link in "Actors & goals — annotations", each to a built page', an is not None and len(an) >= 1 and built(an), an)
    nest = p.evaluate("()=>document.querySelectorAll('h1 a.org,h2 a.org,h3 a.org,h4 a.org,a a.org').length")
    check('no organisation link inside a heading (h1–h4) or inside another link', nest == 0, nest)
    p.locator('#tg-reset').click()

    # brief E (17 Sep): lens labels, reading marks as badges, static glyph keys
    opts = p.evaluate("()=>[...document.querySelectorAll('#lens option')].map(o=>[o.value,o.textContent])")
    check('lens select: 9 options in the editor\'s order, plain EN labels', [o[0] for o in opts] == LENS_ORDER and [o[1] for o in opts] == LENS_EN, opts)
    click_station('code_surface'); r = read()
    check('code_surface card: no hub badge (the category was removed on 28 Sep 2026)', 'hub' not in r['card'].lower() and '◎' not in r['card'], r['card'][:300])
    click_station('ct_sfq'); r = read()
    check('ct_sfq card: the crossing-technology line with the flag definition', 'crossing technology — fabricated carrier + control/decoding in the cold stage' in r['card'], r['card'][:300])
    p.keyboard.press('Escape')
    # brief F (17 Sep): place is a list — 4 K lights ct_cryocmos, ct_sfq, ro_spd; mK lights ct_sfq too; no 'vac' anywhere; the card joins the stages
    p.select_option('#lens', 'place'); p.wait_for_function("document.querySelectorAll('#lenslegend [data-lv]').length>0")
    lv = p.evaluate("()=>[...document.querySelectorAll('#lenslegend [data-lv]')].map(b=>[b.dataset.lv,b.querySelector('.cnt')?b.querySelector('.cnt').textContent:''])")
    check('place lens: values RT / 4K / mK / none with the graph\'s counts, no vac', lv == [['RT', str(place_count('RT'))], ['4K', str(place_count('4K'))], ['mK', str(place_count('mK'))], ['none', str(place_count('none'))]], lv)
    p.locator('#lenslegend [data-lv="4K"]').dispatch_event('click'); r = read()
    check('place = 4 K stage lights exactly the technologies whose place holds 4K (ct_cryocmos, ct_sfq, ro_spd, ic_fanout)', sorted(r['lit']) == PLACE_4K, sorted(r['lit']))
    p.locator('#lenslegend [data-lv="4K"]').dispatch_event('click')
    p.locator('#lenslegend [data-lv="mK"]').dispatch_event('click'); r = read()
    check(f'place = millikelvin stage lights ct_sfq (and ct_cryocmos), {place_count("mK")} technologies', 'ct_sfq' in r['lit'] and 'ct_cryocmos' in r['lit'] and len(r['lit']) == place_count('mK'), sorted(r['lit']))
    click_station('ct_sfq'); r = read()
    STAGES = r'microwave(?: · \d+ of \d+)? @ 4 K stage(?: · \d+ of \d+)? / millikelvin stage'   # since 6 Nov 2026 each value carries its count (decision 7 of ticket 20261106-1)
    check('ct_sfq card: (e) control shows every stage — "microwave @ 4 K stage / millikelvin stage" (each value with its count)', bool(_re.search(STAGES, r['card'])), r['card'][:300])
    click_station('ct_cryocmos'); r = read()
    check('ct_cryocmos card: "microwave @ 4 K stage / millikelvin stage" (each value with its count)', bool(_re.search(STAGES, r['card'])), r['card'][:300])
    p.keyboard.press('Escape')
    p.select_option('#lens', 'family'); r = read()   # a lens change clears the value filter
    check(f'back to the family lens: {NN} lit', len(r['lit']) == NN, len(r['lit']))
    novac = p.evaluate("()=>{const h=document.documentElement.outerHTML; return !document.querySelector('[data-lv=\"vac\"]') && h.indexOf('\"vac\"')<0 && h.indexOf(\"'vac'\")<0 && h.indexOf('@vac')<0 && h.indexOf('in-vacuum integrated')<0;}")
    check('no value "vac" anywhere in the DOM', novac)
    keys = p.evaluate("()=>[...document.querySelectorAll('#glyphlegend [data-glyph]')].map(e=>({k:e.dataset.glyph,n:e.querySelector('.cnt').textContent,title:e.title,role:e.getAttribute('role')}))")
    check('glyph legend: 1 static key with a count and a definition, no button role', [k['k'] for k in keys] == ['empty'] and [k['n'] for k in keys] == GLYPH_N and all(k['title'] and k['role'] is None for k in keys), keys)
    # every technology carries one badge per architecture that uses it — full for a primary, half-tone for an alternate (the editor, 29 Sep 2026: cx_nn "should be 7")
    exp = {}
    for pth in GRAPH['paths']:
        for L, ids in pth['slots'].items():
            for i, nid in enumerate(ids): exp.setdefault(nid, [0, 0])[0 if i == 0 else 1] += 1
    got = p.evaluate("()=>{const o={}; document.querySelectorAll('#mapwrap g.station').forEach(g=>{const id=g.querySelector('text.id').textContent; o[id]=[g.querySelectorAll('rect.badge:not(.alt)').length,g.querySelectorAll('rect.badge.alt').length];}); return o;}")
    bad = {k: (got.get(k), v) for k, v in exp.items() if got.get(k) != v}
    check(f'badges: one square per architecture on every technology ({len(exp)} technologies; cx_nn {exp.get("cx_nn")})', not bad and exp.get('cx_nn') == [7, 0], list(bad.items())[:5])
    p.locator('#glyphlegend [data-glyph="empty"]').dispatch_event('click'); r = read()
    check('glyph key click: no lens change, nothing dimmed', p.locator('#lens').evaluate('e=>e.value') == 'family' and len(r['lit']) == NN, (p.locator('#lens').evaluate('e=>e.value'), len(r['lit'])))

    p.evaluate("()=>window.__setLang('ru')")
    p.wait_for_function("document.getElementById('app').getAttribute('data-lang')==='ru'")
    vis = p.evaluate("()=>[...document.querySelectorAll('.machgrp .lbl')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.textContent)")
    og = p.evaluate("()=>[...document.querySelectorAll('#machine optgroup')].map(o=>o.label)")
    check('RU: machine label and optgroups in Russian', vis == ['машина'] and og[0] == 'сверхпроводниковые схемы', (vis, og[:2]))
    opts = p.evaluate("()=>[...document.querySelectorAll('#lens option')].map(o=>o.textContent)")
    check('RU: lens select labels', opts == LENS_RU, opts)
    p.select_option('#machine', 'google-willow')
    r = read()
    check('RU: machine card in Russian', 'страница ↗' in r['card'] and 'проверено ячеек: ✅ %d из %d' % WILLOW_EV in r['card'], r['card'][:100])
    bad = p.evaluate(BADGE_JS, [BADGE_ALL, 'из'])
    check('RU: every machine card counts the marks it shows', not bad, bad[:3])
    check('RU: units item in Russian', 'экземпляры: построено ≥1 · в работе ≥1' in r['card'], r['card'][:160])
    p.evaluate("()=>window.__setLang('en')")

    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


TZ = """()=>{
  const h3id=num=>{ const h=[...document.querySelectorAll('#app .lang-en h3')].find(x=>x.textContent.startsWith(num+' ')); return h?h.id:''; };   // h3 ids carry a running counter that shifts when a chapter is added — resolve by the printed number
  const fold=id=>{ let e=document.getElementById(id); while(e&&(e=e.nextElementSibling)){ if(e.matches('.tbl'))return e; const w=e.querySelector&&e.querySelector('.tbl'); if(w)return w; } return null; };
  const st=w=>{ const t=w&&w.querySelector('table'); if(!t)return null; const m=/scale\\(([\\d.]+)\\)/.exec(t.style.transform||'');
    return {bar:!!w.querySelector('.tblzoom:not([hidden])'),z:m?parseFloat(m[1]):1,zoomed:w.classList.contains('zoomed'),big:t.offsetWidth>w.clientWidth+8,hscroll:w.scrollWidth>w.clientWidth+1,fits:w.scrollWidth<=w.clientWidth+1}; };
  const small=[...document.querySelectorAll('#app .prose.lang-en .tbl')].find(w=>!w.closest('details.fold')&&w.clientWidth>0&&w.querySelector('table').scrollWidth<=w.clientWidth);
  return {node:st(fold(h3id('7.2'))),edge:st(fold(h3id('7.10'))),small:small?{bar:!!small.querySelector('.tblzoom:not([hidden])'),zoomed:small.classList.contains('zoomed')}:null,
    bars:document.querySelectorAll('.tbl .tblzoom:not([hidden])').length,
    vpover:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
    barover:[...document.querySelectorAll('.tblzoom:not([hidden])')].some(b=>b.getBoundingClientRect().right>document.documentElement.clientWidth+1||b.scrollWidth>b.clientWidth+1)};
}"""


def tables(pw, w, h):
    """Zoom bar for the big tables (editor's review, item 3): §7.2 node table and §7.8 edge list get a bar and are scaled to
    fit, a small table gets none, 1:1 restores scale 1, 60 + Enter gives 0.6, nothing overflows the viewport, 0 console errors."""
    fails, errors = [], []
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': h})
    p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026)
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)

    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)

    print(f'tables — viewport {w}×{h}')
    # open every EN fold (the big tables live in closed folds; the bar is measured when a fold opens)
    p.evaluate("()=>document.querySelectorAll('#app .lang-en details.fold').forEach(d=>{d.open=true;})")
    p.wait_for_function("()=>{const h=[...document.querySelectorAll('#app .lang-en h3')].find(x=>x.textContent.startsWith('7.2 ')); for(const e of ((h&&h.nextElementSibling&&h.nextElementSibling.classList.contains('secbody'))?[...h.nextElementSibling.querySelectorAll('.tbl, h3')]:[])){ if(e.matches('.tbl'))return !!e.querySelector('.tblzoom:not([hidden])'); } return false;}", timeout=20000)
    p.wait_for_timeout(300)
    r = p.evaluate(TZ)
    check('§7.2 node table: bar present, scaled < 1, fits (no horizontal scroll)', r['node'] and r['node']['bar'] and r['node']['z'] < 1 and r['node']['zoomed'] and r['node']['fits'], r['node'])
    # the edge list has 3 columns and fits its wrapper at 1280 and at 400 px (headers wrap on phones): bar iff big, scaled to fit when big
    check('§7.8 edge list: bar iff wider than its wrapper; scaled to fit when big', r['edge'] and r['edge']['bar'] == r['edge']['big'] and (not r['edge']['big'] or (r['edge']['z'] < 1 and r['edge']['fits'])), r['edge'])
    check('a small table gets no bar', r['small'] is not None and not r['small']['bar'] and not r['small']['zoomed'], r['small'])
    print(f"  bars with every EN fold open: {r['bars']}")
    nid = p.evaluate("()=>{const h=[...document.querySelectorAll('#app .lang-en h3')].find(x=>x.textContent.startsWith('7.2 ')); return h?h.id:'';}")
    node = p.locator(f'.secbody[data-sec="{nid}"] div.tbl').first   # the §7.2 node table lives inside the fold (the same element TZ measures), not among the heading's siblings
    node.locator('[data-tz="one"]').click()
    p.wait_for_timeout(100)
    r1 = p.evaluate(TZ)
    check('1:1 restores scale 1 (sticky rules back on)', r1['node']['z'] == 1 and not r1['node']['zoomed'] and r1['node']['bar'], r1['node'])
    lvl = node.locator('.zlvl')
    lvl.click(); lvl.fill('60'); lvl.press('Enter')
    p.wait_for_timeout(100)
    r2 = p.evaluate(TZ)
    check('typing 60 + Enter gives scale 0.6', abs(r2['node']['z'] - 0.6) < 1e-9 and r2['node']['zoomed'] and lvl.evaluate('e=>e.value') == '60%', (r2['node'], lvl.evaluate('e=>e.value')))
    check('bars exist and nothing overflows the viewport', r2['bars'] >= 2 and not r2['vpover'] and not r2['barover'], (r2['bars'], r2['vpover'], r2['barover']))
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


TS = """(sel)=>{ const w=typeof sel==='string'?document.querySelector(sel):sel; if(!w)return null; const t=w.querySelector('table');
  const tx=e=>(e.textContent||'').replace(/\\s+/g,' ').trim();
  const head=[...t.tHead.rows[0].cells];
  return {cols:head.map(tx),sortable:head.map(h=>!!h.querySelector('.sortbtn')),aria:head.map(h=>h.getAttribute('aria-sort')),
    rows:[...t.tBodies[0].rows].map(r=>[...r.cells].map(tx)),ncells:[...t.tBodies[0].rows].map(r=>r.cells.length),
    reset:(()=>{const b=w.querySelector('.tsreset'); return b?{vis:b.offsetParent!==null,idle:b.classList.contains('idle'),inZoom:!!b.closest('.tblzoom')}:null;})(),
    barover:[...w.querySelectorAll('.tblbar:not([hidden]),.tblzoom:not([hidden])')].some(b=>b.scrollWidth>b.clientWidth+1||b.getBoundingClientRect().right>document.documentElement.clientWidth+1),
    vpover:document.documentElement.scrollWidth>document.documentElement.clientWidth+1}; }"""


def sorting(pw, w, h):
    """Sortable tables (editor's review, second batch, brief D): §3.1 the A–D sum asc → desc, Platform restores; §7.4 a numeric
    header twice → descending, ↺ restores; §7.9 the ion T2 row has as many cells as the header, date asc, ↺ restores; the brief
    index sorts by centrality and restores in both languages; nothing overflows; 0 console errors."""
    fails, errors = [], []
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': h})
    p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026)
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('div.tbl[data-sort] .sortbtn').length>0", timeout=60000)

    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)

    def num(s):
        import re
        m = re.search(r'[-−+]?\d[\d,]*(\.\d+)?([eE][-+]?\d+)?', s or '')
        return float(m.group(0).replace(',', '').replace('−', '-')) if m else None

    def click(loc):
        try:
            loc.scroll_into_view_if_needed(timeout=3000); loc.click(timeout=3000)
        except Exception:
            loc.dispatch_event('click')
        p.wait_for_timeout(60)

    def hdr(sel, name):   # the sort button whose header text is `name` (plus an optional ▲/▼ indicator)
        import re
        return p.locator(sel).first.locator('thead th .sortbtn').filter(has_text=re.compile('^' + re.escape(name) + r'\s*[▲▼]?$')).first

    def state(sel): return p.evaluate(TS, sel)

    print(f'sorting — viewport {w}×{h}')
    p.evaluate("()=>document.querySelectorAll('#app .lang-en details.fold').forEach(d=>{d.open=true;})")
    p.wait_for_timeout(300)
    EN = '#app .prose.lang-en '
    # §3.1 — Platform restores, the other columns sort; the A–D sum twice → descending (the E–F sum is the last column)
    s31 = EN + 'div.tbl[data-sort="platform-default"]'
    o = state(s31)
    check('§3.1: tagged, Platform + 8 numeric headers sortable, build order first', o and o['sortable'] == [True] * 9 and o['rows'][0][0] == 'Superconducting' and o['reset']['idle'], o and (o['sortable'], o['rows'][0][:1]))
    click(hdr(s31, 'A–D, anchored')); a = state(s31)
    va = [num(r[-2]) for r in a['rows']]; nn = [v for v in va if v is not None]
    check('§3.1: one click → ascending by the A–D sum, n/a last (aria-sort=ascending, ▲)', nn == sorted(nn) and va[:len(nn)] == nn and a['aria'][-2] == 'ascending' and '▲' in a['cols'][-2], (va, a['aria'][-2]))
    click(hdr(s31, 'A–D, anchored')); d = state(s31)
    vd = [num(r[-2]) for r in d['rows']]; nn = [v for v in vd if v is not None]
    check('§3.1: second click → descending (15 first, n/a last)', nn == sorted(nn, reverse=True) and vd[:len(nn)] == nn and nn[0] == 15 and d['aria'][-2] == 'descending' and not d['reset']['idle'], vd)
    click(hdr(s31, 'Platform')); r = state(s31)
    check('§3.1: Platform → build order restored, indicators cleared', r['rows'] == o['rows'] and all(x in (None, 'none') for x in r['aria']) and '▲' not in ''.join(r['cols']) and '▼' not in ''.join(r['cols']) and r['reset']['idle'], [x[0] for x in r['rows']])
    # §7.4 — numeric columns; a header twice → descending; ↺ → original
    s74 = EN + 'div.tbl[data-sort="numeric"]'
    o = state(s74)
    nsort = sum(o['sortable'])
    check('§7.4: numeric headers sortable (≥ 8 of 16), Path not sortable', nsort >= 8 and not o['sortable'][0], (nsort, o['sortable']))
    col = 'T2'
    click(hdr(s74, col)); click(hdr(s74, col)); d = state(s74)
    i = next(k for k, c in enumerate(d['cols']) if c.startswith(col))
    # the time each cell states, its unit and power of ten read (4.24×10³ s above 12.6 s above 600 ms) — sort_check.py's reader;
    # the bare first number this check read until 24 Nov 2026 encoded the order QM-028 fixed
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from sort_check import reading
    vals = [(lambda x: x[0] if x else None)(reading(r[i])) for r in d['rows']]; nn = [v for v in vals if v is not None]
    check('§7.4: T2 twice → descending by the time each cell states, nulls last', nn == sorted(nn, reverse=True) and vals[:len(nn)] == nn and d['aria'][i] == 'descending', vals)
    click(p.locator(s74).locator('.tsreset').first); r = state(s74)
    check('§7.4: ↺ restores the build order', r['rows'] == o['rows'] and all(x in (None, 'none') for x in r['aria']), [x[0] for x in r['rows']][:3])
    check('§7.4: ↺ sits in the zoom bar iff the table shows one', r['reset']['vis'] and (r['reset']['inZoom'] == bool(p.locator(s74).locator('.tblzoom:not([hidden])').count())), r['reset'])
    # §7.5 / §7.10 B — tagged, each with ≥ 1 numeric column
    for k, lab in ((1, '§7.5'), (2, '§7.10 B')):
        t = p.evaluate(TS, p.locator(s74).nth(k).element_handle())
        check(f'{lab}: ≥ 1 numeric column sortable, first column not', t and sum(t['sortable']) >= 1 and not t['sortable'][0], t and (t['cols'], t['sortable']))
        if lab == '§7.10 B': check('§7.10 B: T1, T2, 1Q, feed-forward, SPAM columns sortable (sparse columns count non-null cells)', all(t['sortable'][3:8]), t['sortable'])
    # §7.9 — the ion T2 record row is whole; date asc; ↺ restores
    s711 = EN + 'div.tbl[data-sort="date"]'
    o = state(s711)
    ion = next((r for r in o['rows'] if '4,235' in ' '.join(r)), None)
    check('§7.9: the ion T2 row has as many cells as the header (|0>,|1> no longer splits it)', ion is not None and len(ion) == len(o['cols']) and '|0>,|1>' in ion[2], ion and (len(ion), len(o['cols'])))
    check('§7.9: only the Date column is sortable', o['sortable'] == [False, False, False, False, True, False], o['sortable'])
    click(hdr(s711, 'Date')); a = state(s711)
    check('§7.9: date asc → first row date ≤ last, all rows kept', a['rows'][0][4] <= a['rows'][-1][4] and len(a['rows']) == len(o['rows']) and a['aria'][4] == 'ascending', (a['rows'][0][4], a['rows'][-1][4]))
    click(p.locator(s711).locator('.tsreset').first); r = state(s711)
    check('§7.9: ↺ restores the build order', r['rows'] == o['rows'], [x[0] for x in r['rows']][:3])
    # brief index — centrality asc/desc, ↺ restores, both languages
    for lang in ('en', 'ru'):
        if lang == 'ru':
            p.evaluate("()=>window.__setLang('ru')")
            p.wait_for_function("document.getElementById('app').getAttribute('data-lang')==='ru'")
        sb = f'#app .lang-{lang} div.tbl.bidx[data-sort="centrality"]'
        o = state(sb)
        cname = 'centrality' if lang == 'en' else 'центральность'
        check(f'brief index {lang}: {NN} rows, only centrality sortable, grouped by layer at load', o and len(o['rows']) == NN and o['sortable'] == [False, False, False, True, False] and o['rows'][0][0].startswith('1 '), o and (len(o['rows']), o['sortable']))
        click(hdr(sb, cname)); d = state(sb)
        vd = [num(r[3]) for r in d['rows']]
        check(f'brief index {lang}: centrality desc on the first click (data-sort-first)', vd == sorted(vd, reverse=True), vd[:5])
        click(hdr(sb, cname)); a = state(sb)
        va = [num(r[3]) for r in a['rows']]
        check(f'brief index {lang}: centrality asc on the second click', va == sorted(va), va[:5])
        click(p.locator(sb).locator('.tsreset').first); r = state(sb)
        check(f'brief index {lang}: ↺ restores the build order', r['rows'] == o['rows'], [x[1] for x in r['rows']][:4])
    over = p.evaluate("()=>({vp:document.documentElement.scrollWidth>document.documentElement.clientWidth+1, bars:[...document.querySelectorAll('.tblbar:not([hidden]),.tblzoom:not([hidden])')].filter(b=>b.offsetParent!==null&&(b.scrollWidth>b.clientWidth+1||b.getBoundingClientRect().right>document.documentElement.clientWidth+1)).length})")
    check('nothing overflows (viewport, bars)', not over['vp'] and over['bars'] == 0, over)
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


def chapter8(pw, w, h):
    """§8 Machines (17 Sep 2026): the chapter exists in both languages between §7 and the briefs, its six subsections are in the TOC,
    tables 8.1–8.3 are sortable (numeric) and restore, the verdict lines are present, Sources is §9; 0 console errors."""
    fails, errors = [], []
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': h})
    p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026)
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('div.tbl[data-sort] .sortbtn').length>0", timeout=60000)
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print(f'chapter 8 — viewport {w}×{h}')
    r = p.evaluate(r"""()=>{
      const q=s=>[...document.querySelectorAll(s)];
      const h2=lang=>q('#app .prose.lang-'+lang+' h2').map(h=>h.textContent.trim());
      const h3=lang=>q('#app .prose.lang-'+lang+' h3').map(h=>h.textContent.trim()).filter(x=>/^8\.\d/.test(x));
      const toc=lang=>q('nav.toc .lang-'+lang+' li a .n').map(x=>x.textContent.trim()).filter(x=>/^8(\.\d)?$/.test(x));
      const en=h2('en'), ru=h2('ru');
      const idx=(arr,pre)=>arr.findIndex(x=>x.startsWith(pre));
      const tbls=q('#app .prose.lang-en h3').filter(h=>/^8\.[123] /.test(h.textContent)).map(h=>{ for(const e of ((h&&h.nextElementSibling&&h.nextElementSibling.classList.contains('secbody'))?[...h.nextElementSibling.querySelectorAll('.tbl, h3')]:[])){ if(e.matches('.tbl'))return {sort:e.getAttribute('data-sort'),btns:e.querySelectorAll('.sortbtn').length,reset:!!e.querySelector('.tsreset')}; } return null; });
      const verdicts=q('#app .prose.lang-en p').filter(p=>/Verdict:/.test(p.textContent)).length;
      const ledger=q('#app .prose.lang-en h3').filter(h=>/^8\.5 /.test(h.textContent)).map(h=>{ for(const e of ((h&&h.nextElementSibling&&h.nextElementSibling.classList.contains('secbody'))?[...h.nextElementSibling.querySelectorAll('.tbl, h3')]:[])){ if(e.matches('.tbl'))return e.querySelectorAll('tbody tr').length; if(e.matches('h3'))break; } return 0; })[0]||0;
      const verdictsRu=q('#app .prose.lang-ru p').filter(p=>/Вердикт:/.test(p.textContent)).length;
      return {en8:idx(en,'8'), en9:idx(en,'9'), en7:idx(en,'7'), ru8:idx(ru,'8'), ru9:idx(ru,'9'), h3en:h3('en'), h3ru:h3('ru'), tocEn:toc('en'), tocRu:toc('ru'), tbls, verdicts, verdictsRu, ledger,
              srcEn:en[idx(en,'9')]||'', srcRu:ru[idx(ru,'9')]||'', macEn:en[idx(en,'8')]||''};
    }""")
    check('§8 follows §7 and precedes §9 (EN and RU)', r['en7'] >= 0 and r['en8'] == r['en7'] + 1 and r['en9'] == r['en8'] + 1 and r['ru8'] == r['en8'] and r['ru9'] == r['en9'], r)
    check('§8 is the machines chapter; §9 is References', r['macEn'].startswith('8Quantum machines') and r['srcEn'].startswith('9References') and r['srcRu'].startswith('9Литература'), (r['macEn'][:30], r['srcEn'][:20], r['srcRu'][:20]))
    SUBS = ['8.1', '8.2', '8.3', '8.4', '8.5', '8.6', '8.7']
    check('seven subsections 8.1–8.7 in both languages', [x[:3] for x in r['h3en']] == SUBS and [x[:3] for x in r['h3ru']] == SUBS, (r['h3en'], r['h3ru']))
    check('TOC lists §8 with 8.1–8.7 (EN and RU)', r['tocEn'] == ['8'] + SUBS and r['tocRu'] == r['tocEn'], (r['tocEn'], r['tocRu']))
    check('tables 8.1–8.3 tagged numeric, sortable columns present, ↺ present', len(r['tbls']) == 3 and all(x and x['sort'] == 'numeric' and x['btns'] >= 2 and x['reset'] for x in r['tbls']), r['tbls'])
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import machines_chapter as _mc8   # the hypotheses in force (H7 and H8 retired to §8.1, 9 Oct 2026)
    check('one verdict line per hypothesis in each language', r['verdicts'] == len(_mc8.HYPOTHESES) and r['verdictsRu'] == len(_mc8.HYPOTHESES), (r['verdicts'], r['verdictsRu']))
    check('forecast ledger (Table 8-6) has 8 rows', r['ledger'] == 8, r['ledger'])
    # sort table 8.1 by "Machines" twice → descending; ↺ restores
    t = p.evaluate("""()=>{ const h=[...document.querySelectorAll('#app .prose.lang-en h3')].find(x=>x.textContent.startsWith('8.1 ')); for(const e of ((h&&h.nextElementSibling&&h.nextElementSibling.classList.contains('secbody'))?[...h.nextElementSibling.querySelectorAll('.tbl, h3')]:[])){ if(e.matches('.tbl')) { e.id=e.id||'smoke-t81'; return e.id; } } return ''; }""")
    sb = '#' + t
    orig = p.evaluate("id=>[...document.querySelector(id).querySelectorAll('tbody tr')].map(r=>r.cells[0].textContent.trim())", sb)
    p.locator(sb).locator('.sortbtn', has_text='Machines').first.click(); p.wait_for_timeout(80)
    p.locator(sb).locator('.sortbtn', has_text='Machines').first.click(); p.wait_for_timeout(80)   # numeric tables sort ascending first; only data-sort-first="desc" tables (the brief index) start descending
    vals = p.evaluate("id=>[...document.querySelector(id).querySelectorAll('tbody tr')].map(r=>parseInt(r.cells[1].textContent.replace(/,/g,''),10))", sb)
    check('table 8.1: Machines column descending after two clicks', vals == sorted(vals, reverse=True), vals)
    p.locator(sb).locator('.tsreset').first.click(); p.wait_for_timeout(80)
    back = p.evaluate("id=>[...document.querySelector(id).querySelectorAll('tbody tr')].map(r=>r.cells[0].textContent.trim())", sb)
    check('table 8.1: ↺ restores the build order', back == orig, back[:4])
    disc = p.evaluate("()=>({en:!![...document.querySelectorAll('footer.colophon .lang-en p')].find(x=>x.textContent.startsWith('Disclosures.')), ru:!![...document.querySelectorAll('footer.colophon .lang-ru p')].find(x=>x.textContent.startsWith('Раскрытие.'))})")
    check('Disclosures paragraph in the colophon (EN and RU)', disc['en'] and disc['ru'], disc)
    over = p.evaluate("()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
    check('nothing overflows the viewport', not over)
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


def laptop(pw):
    """Editor's screenshot of 20 Sep (laptop, OS scaling → ~1000 CSS px): a mouse laptop keeps the floating card (no bottom sheet), the card
    drags by its grip; a phone-width sheet resizes by dragging its grip and remembers the height; a machine clicked in "Used by" becomes the
    selection (machine card, its technologies lit) and the map is scrolled into view; a double click does not undo it; a fitted map stays fitted
    across a resize and the page keeps room for the sheet; 0 console errors."""
    fails, errors = [], []
    b = pw.chromium.launch()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    CLICK = "id=>{const g=[...document.querySelectorAll('#mapwrap g.station')].find(g=>g.querySelector('text.id')&&g.querySelector('text.id').textContent===id); g.dispatchEvent(new MouseEvent('click',{bubbles:true}));}"
    STATE = "()=>{const i=document.getElementById('insp'); const r=i.getBoundingClientRect(); const cs=getComputedStyle(i); const mw=document.getElementById('mapwrap').getBoundingClientRect(); return {hidden:i.hidden, sheet:cs.position==='fixed'&&Math.round(r.left)===0&&Math.round(r.right)===innerWidth, left:Math.round(r.left), top:Math.round(r.top), h:Math.round(r.height), title:(i.querySelector('h3')||{}).textContent||'', lit:[...document.querySelectorAll('#mapwrap g.station')].filter(g=>!g.classList.contains('dim')).length, machine:(document.getElementById('machine')||{}).value||'', mapTop:Math.round(mw.top), mapBottom:Math.round(mw.bottom), svgW:Math.round(document.querySelector('#mapwrap svg').getBoundingClientRect().width), wrapW:document.getElementById('mapwrap').clientWidth, hasSheet:document.body.classList.contains('has-sheet'), vh:innerHeight, vw:innerWidth};}"
    def drag(p, sel, dx, dy):
        el = p.locator(sel).first; bb = el.bounding_box()
        x0, y0 = bb['x'] + min(12, bb['width'] / 2), bb['y'] + bb['height'] / 2
        p.mouse.move(x0, y0); p.mouse.down(); p.mouse.move(x0 + dx / 2, y0 + dy / 2, steps=4); p.mouse.move(x0 + dx, y0 + dy, steps=4); p.mouse.up(); p.wait_for_timeout(150)
    print('laptop — 1000×625, mouse')
    ctx = b.new_context(viewport={'width': 1000, 'height': 625}); p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('#machine option').length>1", timeout=60000)
    p.evaluate(CLICK, 'ae_atom'); p.wait_for_timeout(400); s0 = p.evaluate(STATE)
    check('1000 px + mouse: floating card, not a sheet', not s0['hidden'] and not s0['sheet'] and s0['h'] <= s0['vh'] - 90, s0)
    drag(p, '#insp [data-grip]', 180, 60); s1 = p.evaluate(STATE)
    check('card drags by its grip', abs(s1['left'] - s0['left'] - 180) <= 6 and abs(s1['top'] - s0['top'] - 60) <= 6, (s0['left'], s0['top'], s1['left'], s1['top']))
    n = p.evaluate("()=>document.querySelectorAll('#insp [data-mach]').length")
    first = p.evaluate("()=>{const a=document.querySelector('#insp [data-mach]'); return a?[a.dataset.mach,a.textContent]:null;}")
    p.locator('#insp [data-mach]').first.click(); p.wait_for_timeout(1200); s2 = p.evaluate(STATE)
    check('"Used by" click: the machine is selected, its card shows, its technologies are lit', n >= 1 and s2['machine'] == first[0] and first[1].strip()[:20] in s2['title'] and 0 < s2['lit'] < NN, (first, s2['machine'], s2['title'][:40], s2['lit']))
    check('"Used by" click: the map is in view', s2['mapBottom'] > 120 and s2['mapTop'] < s2['vh'] * 0.6, (s2['mapTop'], s2['mapBottom'], s2['vh']))
    # double click on a machine link inside a technology card must not undo the selection
    p.evaluate(CLICK, 'enc_dualrail'); p.wait_for_timeout(400)
    tgt = p.evaluate("()=>{const a=document.querySelector('#insp [data-mach]'); return a?a.dataset.mach:null;}")
    if tgt:
        p.locator('#insp [data-mach]').first.dblclick(); p.wait_for_timeout(500); s3 = p.evaluate(STATE)
        check('double click on a machine link keeps the machine selected', s3['machine'] == tgt, (tgt, s3['machine']))
    # fit stays fitted across a resize
    p.click('#zoom-fit'); p.wait_for_timeout(300); p.set_viewport_size({'width': 1200, 'height': 700}); p.wait_for_timeout(600); s4 = p.evaluate(STATE)
    check('fit width follows a resize', s4['svgW'] <= s4['wrapW'] + 2 and s4['svgW'] >= s4['wrapW'] - 40, (s4['svgW'], s4['wrapW']))
    p.set_viewport_size({'width': 1000, 'height': 625}); p.wait_for_timeout(600); s5 = p.evaluate(STATE)
    check('fit width follows a resize back', s5['svgW'] <= s5['wrapW'] + 2, (s5['svgW'], s5['wrapW']))
    ctx.close()
    print('phone — 400×800, touch: the sheet')
    ctx = b.new_context(viewport={'width': 400, 'height': 800}, has_touch=True, is_mobile=True); p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)
    p.evaluate(CLICK, 'ae_atom'); p.wait_for_timeout(500); t0 = p.evaluate(STATE)
    check('400 px: bottom sheet, page has room above it', not t0['hidden'] and t0['sheet'] and t0['hasSheet'] and t0['h'] <= t0['vh'] * 0.5, t0)
    drag(p, '#insp [data-grip]', 0, -150); t1 = p.evaluate(STATE)
    check('sheet grip drag makes the sheet taller', t1['h'] >= t0['h'] + 100, (t0['h'], t1['h']))
    p.evaluate("()=>history.replaceState(null,'',location.pathname)")   # the address carries the selection since 6 Nov 2026 (20261106-1): a reload with it would reopen the card and the click below would close it
    p.reload(wait_until='load'); p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)
    p.evaluate(CLICK, 'ae_atom'); p.wait_for_timeout(500); t2 = p.evaluate(STATE)
    check('sheet height is remembered after a reload', abs(t2['h'] - t1['h']) <= 12, (t1['h'], t2['h']))
    p.set_viewport_size({'width': 1000, 'height': 625}); p.wait_for_timeout(600); t3 = p.evaluate(STATE)
    check('resize to 1000 px on a touch screen keeps the sheet and the page room', t3['sheet'] and t3['hasSheet'], t3)
    ctx.close(); b.close()
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    return fails


def selections(pw):
    """Editor's reproduction of 21 Sep: click the trapped-ions line, then the dual-rail technology — the superconducting path was missing
    (the lit set was the empty intersection of an isolated path and a technology off it). Adjudication 12: a selection that cannot share a line
    with an older selection releases it. Checks the three pairings in both orders at 1280×800; 0 console errors."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    CLICK = "id=>{const g=[...document.querySelectorAll('#mapwrap g.station')].find(g=>g.querySelector('text.id')&&g.querySelector('text.id').textContent===id); g.dispatchEvent(new MouseEvent('click',{bubbles:true}));}"
    LINE = "id=>{const h=document.querySelector('#mapwrap path.phit[data-path=\"'+id+'\"]'); h.dispatchEvent(new MouseEvent('click',{bubbles:true}));}"
    print('selections — 1280×800')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)
    rd = lambda: p.evaluate(READ)
    ion = p.evaluate("()=>[...document.querySelectorAll('#pathchips .chip')].map(c=>c.dataset.chipPath).find(x=>x.startsWith('ion'))")
    pressed = lambda: p.evaluate("()=>[...document.querySelectorAll('#pathchips .chip[aria-pressed=\"true\"]')].map(c=>c.dataset.chipPath)")
    GR = json.load(open(ROOT / 'data' / 'graph.json', encoding='utf-8'))
    slots = {q['id']: [x for v in q['slots'].values() for x in v] for q in GR['paths']}
    dual_paths = {q for q, xs in slots.items() if 'enc_dualrail' in xs}
    # 1. the editor's steps: isolate the ion path, click dual-rail
    p.evaluate(LINE, ion); p.wait_for_timeout(300); r0 = rd()
    check('click on the trapped-ions line isolates it', r0['lines'] == [ion] and pressed() == [ion], (r0['lines'], pressed()))
    p.evaluate(CLICK, 'enc_dualrail'); p.wait_for_timeout(400); r1 = rd()
    check('then click on dual-rail: its paths are lit, the ion isolate is released', set(r1['lines']) == dual_paths and pressed() == [] and 'enc_dualrail' in r1['lit'], (r1['lines'], pressed()))
    check('… and the technology card shows', 'dual-rail' in r1['card'].lower() or 'dual' in r1['card'].lower(), r1['card'][:60])
    # 2. mirror: focus dual-rail, then isolate the ion path -> the focus is released, the ion path stands alone with its card
    p.keyboard.press('Escape'); p.wait_for_timeout(200); p.evaluate(CLICK, 'enc_dualrail'); p.wait_for_timeout(300)
    p.evaluate(LINE, ion); p.wait_for_timeout(400); r2 = rd(); sel = p.evaluate("()=>[...document.querySelectorAll('#mapwrap g.station.sel')].length")
    check('focus dual-rail, then isolate the ion path: the focus is released, the ion line stands alone', r2['lines'] == [ion] and sel == 0 and pressed() == [ion], (r2['lines'], sel, pressed()))
    # 3. compatible pair keeps the intersection: a technology on the isolated path
    on_ion = slots[ion][0]
    p.evaluate(CLICK, on_ion); p.wait_for_timeout(300); r3 = rd()
    check('a technology on the isolated path keeps the isolate (intersection)', r3['lines'] == [ion] and pressed() == [ion] and on_ion in r3['lit'], (r3['lines'], pressed()))
    # 4. machine x isolate: a superconducting machine chosen while the ion path is isolated releases the isolate
    p.select_option('#machine', 'google-willow'); p.wait_for_timeout(400); r4 = rd()
    check('a machine on another path releases the isolate', r4['lines'] == [WILLOW['map_path']] and pressed() == [] and r4['machine'] == 'google-willow', (r4['lines'], pressed(), r4['machine']))
    p.evaluate(LINE, ion); p.wait_for_timeout(400); r5 = rd()
    check('isolating another path releases the machine', r5['lines'] == [ion] and r5['machine'] == '' and pressed() == [ion], (r5['lines'], r5['machine']))
    # 5. machine x focus: a technology off the machine's path releases the machine; one on it keeps it
    p.click('#tg-reset'); p.wait_for_timeout(300); p.select_option('#machine', 'google-willow'); p.wait_for_timeout(300)
    p.evaluate(CLICK, 'transmon'); p.wait_for_timeout(300); r6 = rd()
    check('a technology on the machine\'s path keeps the machine', r6['machine'] == 'google-willow' and r6['lines'] == [WILLOW['map_path']], (r6['machine'], r6['lines']))
    p.evaluate(CLICK, 'ae_atom'); p.wait_for_timeout(300); r7 = rd()
    check('a technology off the machine\'s path releases the machine and lights its own paths', r7['machine'] == '' and len(r7['lines']) >= 1 and WILLOW['map_path'] not in r7['lines'] and 'ae_atom' in r7['lit'], (r7['machine'], r7['lines']))
    ctx.close(); b.close()
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    return fails


def hints(pw):
    """21–22 Sep 2026: term hints. The "Why" paragraph of About and the paragraphs that define terms carry none; a hint shows on hover
    and stays while the pointer moves into it; a click pins it; its text is selectable; Escape hides it; the hypothesis labels "H1 — …"
    are anchors, not hinted tokens; every hint key has a text; the masthead title carries no edition."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1200, 'height': 800}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('hints — 1200×800')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)
    check('title without edition', p.evaluate("()=>document.querySelector('h1.title').textContent.trim()") == 'Quantum Technology Atlas')
    why = p.evaluate("()=>{const ps=[...document.querySelectorAll('div.prose.lang-en p')]; const w=ps.find(x=>x.textContent.startsWith('Why a Quantum Technology Atlas')); return w?w.querySelectorAll('.tt').length:-1;}")
    check('the "Why" paragraph of About carries hints on its own terms (editor, 23 Sep)', why >= 1, why)
    defs = p.evaluate("()=>[...document.querySelectorAll('div.prose.lang-en p[data-nohint]')].map(x=>[x.textContent.slice(0,30), x.querySelectorAll('.tt').length])")
    check('definition paragraphs carry no hints (≥ 8 marked, 0 hints)', len(defs) >= 8 and all(n == 0 for _, n in defs), defs[:4])
    lab = p.evaluate("()=>[...document.querySelectorAll('div.prose.lang-en p[id^=en-h] > strong')].filter(s=>s.querySelector('.tt[data-t=hypothesis-id]')).length")
    check('the H1–H8 labels themselves are not hinted tokens', lab == 0, lab)
    keys = p.evaluate("()=>{const T=window.__TIPS||{}; const ks=[...new Set([...document.querySelectorAll('.tt[data-t]')].map(e=>e.dataset.t))]; return [ks.length, ks.filter(k=>!(T.en&&T.en[k])||!(T.ru&&T.ru[k])).length];}")
    check('every hint key has an EN and a RU text', keys[0] > 100 and keys[1] == 0, keys)
    el = p.locator('div.prose.lang-en .tt').first; el.scroll_into_view_if_needed(); el.hover(); p.wait_for_timeout(300)
    vis = p.evaluate("()=>{const t=document.getElementById('gtip'); return !t.hidden && t.textContent.length>20 && getComputedStyle(t).userSelect!=='none';}")
    check('hover shows the hint with selectable text', vis)
    # pointer travels into the tip: it stays
    bb = p.evaluate("()=>{const r=document.getElementById('gtip').getBoundingClientRect(); return [r.left+10, r.top+10];}")
    p.mouse.move(bb[0], bb[1]); p.wait_for_timeout(400)
    check('the hint stays while the pointer is inside it', p.evaluate("()=>!document.getElementById('gtip').hidden"))
    p.mouse.move(5, 5); p.wait_for_timeout(500)
    check('the hint hides when the pointer leaves', p.evaluate("()=>document.getElementById('gtip').hidden"))
    el.click(); p.wait_for_timeout(300); p.mouse.move(5, 5); p.wait_for_timeout(500)
    check('a click pins the hint (it survives the pointer leaving)', p.evaluate("()=>{const t=document.getElementById('gtip'); return !t.hidden && t.classList.contains('pinned');}"))
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Escape hides a pinned hint', p.evaluate("()=>document.getElementById('gtip').hidden"))
    ctx.close(); b.close()
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    return fails


def review23b(pw):
    """23 Sep 2026 (second review): the controls bar starts collapsed behind a labelled "Controls" button and remembers the reader's
    choice; 100 % is the map fitted to its frame's width (the first view until 3fd0803 of 13 Oct 2026, since then the first view is the
    whole map fitted to the height above the legend), 1:1 is the native width and shows its true percentage, a typed
    value is relative to the fit; the ORCID icon is the link and no separator precedes it; the map's caption sits below the map
    (linked §-references) and no lead paragraph precedes the map; §9 is one IEEE list and every in-text citation is a number;
    Table 8-6's first column (the forecast ledger) never breaks a code."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('review of 23 Sep (second) — 1280×800')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000); p.wait_for_timeout(600)
    st = p.evaluate("()=>({collapsed:document.getElementById('mapbar').classList.contains('collapsed'), label:document.getElementById('bartog').textContent.replace(/\\s+/g,' ').trim(), h:document.getElementById('bartog').getBoundingClientRect().height, sum:document.getElementById('barsum').textContent.trim(), chips:[...document.querySelectorAll('#pathchips .chip')].some(c=>c.offsetParent!==null), zoomVisible:document.getElementById('zoomlvl').offsetParent!==null})")
    check('controls bar starts collapsed, chips hidden, zoom window visible', st['collapsed'] and not st['chips'] and st['zoomVisible'], st)
    check('the toggle is a labelled button ≥ 28 px high', 'Controls' in st['label'] and st['h'] >= 28, st)
    check('collapsed bar shows the selection summary', 'all architectures' in st['sum'], st['sum'])
    # the first view since 3fd0803 (13 Oct 2026, the editor's order of 12 Oct): the whole map in the first screen — fitted to the height
    # left below the map's top edge and above its legend when that fit is smaller than the fit-width one (29–40 % by window size; 34 % at
    # 1280×800); the fit-width view (100 %) stays when it already shows the whole map, when fewer than 240 px are left, or when the page
    # opens at an address fragment or scrolled. The check recomputes the rule from the inputs map_js.py reads and tests the outcome.
    z0 = p.evaluate("()=>{const w=document.getElementById('mapwrap'); const s=w.querySelector('svg'); const lg=w.parentElement&&w.parentElement.nextElementSibling; const below=(lg&&lg.classList.contains('legend'))?lg.getBoundingClientRect().height+12:0; const vb=(s.getAttribute('viewBox')||'').split(' '); return {lvl:document.getElementById('zoomlvl').value, svgW:+s.getAttribute('width'), svgH:+s.getAttribute('height'), wrapW:w.clientWidth, wrapH:w.clientHeight, avail:Math.floor(window.innerHeight-w.getBoundingClientRect().top-below-6), H:+vb[3], fit:window.__fitScale(), widthMode:window.__fitModeIsWidth(), legendBottom:lg?Math.round(lg.getBoundingClientRect().bottom):null, innerH:window.innerHeight, hash:location.hash, y:window.pageYOffset};}")
    height_fit = z0['avail'] >= 240 and z0['avail'] / z0['H'] < z0['fit'] and not z0['hash'] and z0['y'] < 1
    whole = z0['svgW'] <= z0['wrapW'] + 1 and z0['svgH'] <= z0['wrapH'] + 1 and (z0['legendBottom'] is None or z0['legendBottom'] <= z0['innerH'] + 1)
    pct = int((z0['lvl'] or '0').rstrip('%') or 0)
    check('first view shows the whole map in the first screen (3fd0803: the height fit above the legend at 10–99 %, else the fit width at 100 %)',
          whole and ((not z0['widthMode'] and 10 <= pct < 100) if height_fit else (z0['widthMode'] and z0['lvl'] == '100%')), z0)
    p.click('#zoom-100'); p.wait_for_timeout(300)
    z1 = p.evaluate("()=>({lvl:document.getElementById('zoomlvl').value, svgW:+document.querySelector('#mapwrap svg').getAttribute('width'), fit:window.__fitScale()})")
    check('1:1 is the native width and shows its percentage of the fit', z1['svgW'] == 1490 and z1['lvl'] == str(round(1 / z1['fit'] * 100)) + '%', z1)
    zl = p.locator('#zoomlvl'); zl.click(); zl.fill('50'); zl.press('Enter'); p.wait_for_timeout(300)
    z2 = p.evaluate("()=>({lvl:document.getElementById('zoomlvl').value, svgW:+document.querySelector('#mapwrap svg').getAttribute('width'), wrapW:document.getElementById('mapwrap').clientWidth})")
    check('typed 50 = half the frame width', z2['lvl'] == '50%' and abs(z2['svgW'] - z2['wrapW'] / 2) < 30, z2)
    p.click('#zoom-in'); p.wait_for_timeout(200)
    check('+ steps to the next relative step (60 %)', p.evaluate("()=>document.getElementById('zoomlvl').value") == '60%')
    p.click('#bartog'); p.wait_for_timeout(300)
    st2 = p.evaluate("()=>({collapsed:document.getElementById('mapbar').classList.contains('collapsed'), chips:[...document.querySelectorAll('#pathchips .chip')].some(c=>c.offsetParent!==null), stored:localStorage.getItem('qmap.barcollapsed')})")
    check('the button expands the bar and the choice is stored', not st2['collapsed'] and st2['chips'] and st2['stored'] == '0', st2)
    p.reload(wait_until='load'); p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000); p.wait_for_timeout(400)
    check('the choice survives a reload', not p.evaluate("()=>document.getElementById('mapbar').classList.contains('collapsed')"))
    au = p.evaluate("()=>{const p=document.querySelector('.mast .author'); const a=p.querySelector('a.orcid'); return {text:p.textContent.replace(/\\s+/g,' ').trim(), icon:!!a&&!!a.querySelector('svg')&&!a.textContent.trim(), href:a?a.href:'', title:a?a.title:''};}")
    check('ORCID: the icon is the link, no text, no separator before it', au['icon'] and au['href'] == 'https://orcid.org/0000-0001-7362-9529' and au['text'].endswith('Raveh Neeman') and 'orcid.org' in au['title'], au)
    ld = p.evaluate("()=>{const l=document.querySelector('#mapbody .maplead'); const lg=document.querySelector('#mapbody .legend'); return {below:!!l&&!!lg&&(lg.compareDocumentPosition(l)&Node.DOCUMENT_POSITION_FOLLOWING)>0, top:!!document.querySelector('.mapsec .lead'), links:[...(l?l.querySelectorAll('.lang-en a.xref'):[])].map(a=>a.getAttribute('href')), hub:/\\bhubs?\\b/.test(l?l.textContent:''), transfer:/transfer hub/.test(l?l.textContent:'')};}")
    check('the caption sits below the map, none above, §-links resolve, no "hub"', ld['below'] and not ld['top'] and ld['links'] == ['#en-s7-5', '#en-s7'] and not ld['hub'] and not ld['transfer'], ld)
    rf = p.evaluate("()=>{const ol=document.querySelector('.secbody[data-sec=\"en-s9\"] ol.refs'); const li=ol?[...ol.querySelectorAll('li')]:[]; const cites=[...document.querySelectorAll('.prose.lang-en a.cite')]; return {n:li.length, first:li[0]?li[0].textContent.slice(0,40):'', numeric:cites.length>100&&cites.every(a=>/^\\[\\d+\\]$/.test(a.textContent)), resolve:cites.every(a=>document.getElementById(a.getAttribute('href').slice(1))), codes:/\\[[A-Z]{1,2}\\d{1,3}\\]/.test(document.querySelector('.prose.lang-en').textContent)};}")
    check('§9 is one numbered IEEE list; every citation is a number that resolves; no code left in the text', rf['n'] > 190 and rf['first'].startswith('[1]') and rf['numeric'] and rf['resolve'] and not rf['codes'], rf)
    t85 = p.evaluate("()=>{const a=document.getElementById('en-f1a'); const td=a.closest('td'); const r=a.getBoundingClientRect(); return {h:r.height, one:r.height<30, w:td.getBoundingClientRect().width};}")
    check('Table 8-6: the row code stays on one line', t85['one'] and t85['w'] >= 40, t85)
    errs = [e for e in errors if 'ERR_TUNNEL' not in e and 'net::' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


def review23c(pw):
    """23 Sep 2026 (third review): leaving full screen after toggling the controls returns to the page position; in full screen
    the edge toggles follow the machine selector; the zoom toolbar sits at the top of the controls row; the caption folds (closed by
    default); the author line precedes the abstract; §0 is "Takeaways"; §3.1 names the platforms."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1990, 'height': 1000}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('review of 23 Sep (third) — 1990×1000')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000); p.wait_for_timeout(500)
    p.evaluate("document.getElementById('mapbar').scrollIntoView()"); p.wait_for_timeout(200)
    y0 = p.evaluate("window.scrollY")
    p.click('#zoom-fs'); p.wait_for_timeout(600)
    p.click('#bartog'); p.wait_for_timeout(400)
    pos = p.evaluate("()=>{const q=s=>document.querySelector(s).getBoundingClientRect(); const m=q('#machine'), e=q('#tg-req'), z=q('.zoomctl'), b=q('#mapbar'), t=q('#bartog'); return {gap:Math.round(e.left-m.right), sameRow:Math.abs(e.top-m.top)<12, zoomTop:Math.abs(z.top-t.top)<16, zoomRight:b.right-z.right<40};}")
    check('full screen: the edge toggles follow the machine selector on the same row', 0 < pos['gap'] < 80 and pos['sameRow'], pos)
    check('the zoom toolbar sits at the top right of the controls row', pos['zoomTop'] and pos['zoomRight'], pos)
    p.click('#bartog'); p.wait_for_timeout(300)
    p.click('#zoom-fs'); p.wait_for_timeout(900)
    y1 = p.evaluate("window.scrollY")
    check('leaving full screen after toggling the controls returns to the page position', abs(y1 - y0) < 4, (y0, y1))
    ld = p.evaluate("()=>{const d=document.getElementById('maplead'); return {exists:!!d, open:d&&d.open, summary:d?d.querySelector('summary').textContent.trim():''};}")
    check('the caption folds and starts closed', ld['exists'] and not ld['open'] and 'How to read the map' in ld['summary'], ld)
    p.click('#maplead summary'); p.wait_for_timeout(200)
    check('the fold opens on click and the choice is stored', p.evaluate("()=>document.getElementById('maplead').open && localStorage.getItem('qmap.lead')==='1'"))
    order = p.evaluate("()=>{const a=document.querySelector('.mast .author'), s=document.querySelector('.mast .subtitle'); return a.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING ? 'author-first' : 'subtitle-first';}")
    check('the author line precedes the abstract', order == 'author-first', order)
    check('the abstract names the technology and machine counts of the data', p.evaluate("()=>{const t=document.querySelector('.mast .subtitle .lang-en').textContent; const n=Object.keys(window.__GRAPH.nodes||{}).length||window.__GRAPH.nodes.length; const m=(window.__MACH.machines||window.__MACH).length; return t.includes('('+n+')') && t.includes('('+m+')');}"))
    check('§0 is titled "Takeaways"', p.evaluate("()=>document.getElementById('en-s0').textContent.includes('Takeaways') && document.getElementById('ru-s0').textContent.includes('Выводы')"))
    check('§3.1 names the platforms', p.evaluate("()=>document.getElementById('en-s3-1').textContent.startsWith('3.1 Platform scores on the six criteria')"))
    check('§0 carries no coined terms (physics of fault tolerance, counts under quality, axes)', p.evaluate("()=>{const t=document.querySelector('.secbody[data-sec=\"en-s0\"] ol.es').textContent; return !/physics of fault tolerance|counts under quality|different axes/.test(t);}"))
    errs = [e for e in errors if 'ERR_TUNNEL' not in e and 'net::' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails



def folds(pw):
    """23 Sep 2026: every titled section and every table folds; defaults as before; a link into a folded section opens it; the choice is
    remembered; the briefs' sections fold too and their source fold stays outside the last section."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1300, 'height': 900}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('folds — 1300×900')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function("document.querySelectorAll('.foldbtn').length>0", timeout=60000); p.wait_for_timeout(300)
    c = p.evaluate("()=>({btns:document.querySelectorAll('.foldbtn').length, bodies:document.querySelectorAll('.secbody').length, h:[...document.querySelectorAll('.prose h2, .prose h3, .bbody h3')].filter(h=>!h.querySelector('.foldbtn')).length, tf:document.querySelectorAll('details.tblfold').length, tbl:document.querySelectorAll('.prose div.tbl, .bbody div.tbl').length, unfolded:[...document.querySelectorAll('.prose div.tbl, .bbody div.tbl')].filter(d=>!d.closest('details')).length, big:document.querySelectorAll('details.big-table').length, open:[...document.querySelectorAll('details.tblfold')].filter(d=>d.open).length, nested:document.querySelectorAll('details.tblfold details.tblfold, details.big-table details.tblfold').length, hidden:[...document.querySelectorAll('.secbody')].filter(b=>b.hidden).length})")
    check('every heading of the report and the briefs folds (one button, one body each)', c['btns'] == c['bodies'] and c['btns'] > 1500 and c['h'] == 0, c)
    check('every table of the report and the briefs folds once (big tables keep their own fold); all open by default', c['unfolded'] == 0 and c['tf'] + c['big'] == c['tbl'] and c['open'] == c['tf'] and c['nested'] == 0 and c['hidden'] == 0, c)
    p.click('#en-s3 .foldbtn'); p.wait_for_timeout(200)
    check('a heading folds its section and the choice is stored', p.evaluate("()=>document.querySelector('.secbody[data-sec=\"en-s3\"]').hidden && JSON.parse(localStorage.getItem('qmap.folds'))['en-s3']===1"))
    p.evaluate("location.hash='#en-s3-1'"); p.wait_for_timeout(400)
    check('a link into the folded section opens it', p.evaluate("()=>!document.querySelector('.secbody[data-sec=\"en-s3\"]').hidden && Math.abs(document.getElementById('en-s3-1').getBoundingClientRect().top)<80"))
    p.click('.secbody[data-sec="en-s3-1"] details.tblfold summary'); p.wait_for_timeout(200)
    check('a table folds under its caption and the choice is stored', p.evaluate("()=>!document.querySelector('.secbody[data-sec=\"en-s3-1\"] details.tblfold').open && /\"c\"/.test(localStorage.getItem('qmap.tfolds')||'')"))
    p.evaluate("history.replaceState(null,'',location.pathname)")   # a hash in the URL opens its section on load, by design
    p.reload(wait_until='load'); p.wait_for_function("document.querySelectorAll('.foldbtn').length>0", timeout=60000); p.wait_for_timeout(300)
    check('choices survive a reload', p.evaluate("()=>document.querySelector('.secbody[data-sec=\"en-s3\"]').hidden && !document.querySelector('.secbody[data-sec=\"en-s3-1\"] details.tblfold').open"))
    bf = p.evaluate("()=>{const s=document.getElementById('brief-transmon'); return {btns:s.querySelectorAll('.foldbtn').length, src:!s.querySelector('.secbody details.fold-src'), en:s.querySelectorAll('.lang-en .foldbtn, [lang=en] .foldbtn').length};}")
    check('a brief\'s sections fold and its sources fold stays outside them', bf['btns'] >= 8 and bf['src'], bf)
    errs = [e for e in errors if 'ERR_TUNNEL' not in e and 'net::' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


def scrollescape(pw):
    """24 Sep 2026: the map's scroll escape (two more wheel notches at the bottom hand over to the page). The strip's header legend
    fold and the two map-and-strip modes went with the strip (9 Oct 2026, D6-2)."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1300, 'height': 820}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('scroll escape — 1300×820')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function(f"document.querySelectorAll('#mapwrap g.station').length==={NN}", timeout=60000); p.wait_for_timeout(400)
    # scroll escape
    p.click('#bartog'); p.wait_for_timeout(200); p.click('#zoom-in'); p.click('#zoom-in'); p.wait_for_timeout(300)
    r = p.evaluate("""()=>{const w=document.getElementById('mapwrap'); w.scrollTop=w.scrollHeight; const ev=()=>w.dispatchEvent(new WheelEvent('wheel',{deltaY:100,bubbles:true,cancelable:true})); const y0=window.scrollY; ev(); const y1=window.scrollY; ev(); return {scrollable:w.scrollHeight>w.clientHeight+1, y0, y1};}""")
    p.wait_for_timeout(900)
    r2 = p.evaluate("()=>({y:window.scrollY, legendBottom:document.querySelector('#mapbody .legend').getBoundingClientRect().bottom})")
    check('at the map\'s bottom the first extra wheel notch does nothing, the second scrolls the page past the map', r['scrollable'] and r['y1'] == r['y0'] and r2['y'] > 400 and r2['legendBottom'] <= 4, (r, r2))
    r3 = p.evaluate("""()=>{const w=document.getElementById('mapwrap'); w.scrollTop=0; window.scrollTo(0,0); const y0=window.scrollY; w.dispatchEvent(new WheelEvent('wheel',{deltaY:100,bubbles:true,cancelable:true})); w.dispatchEvent(new WheelEvent('wheel',{deltaY:100,bubbles:true,cancelable:true})); return {y0, y1:window.scrollY};}""")
    p.wait_for_timeout(300)
    check('away from the bottom the wheel never hands over', p.evaluate("()=>window.scrollY") == 0, r3)
    r4 = p.evaluate("""()=>{const w=document.getElementById('mapwrap'); w.scrollTop=0; const top=document.getElementById('mapbody').getBoundingClientRect().top+window.pageYOffset; window.scrollTo(0,top); const y0=window.scrollY;
      const ev=()=>w.dispatchEvent(new WheelEvent('wheel',{deltaY:-100,bubbles:true,cancelable:true})); ev(); const y1=window.scrollY; ev(); return {y0, y1};}""")
    p.wait_for_timeout(900)
    check('at the map\'s top the second extra notch upward scrolls the page up (to the page top here: the masthead is shorter than the window)', r4['y0'] > 200 and r4['y1'] == r4['y0'] and p.evaluate("()=>window.scrollY") == 0, r4)
    p.click('#bartog'); p.wait_for_timeout(200)
    # header legend fold
    errs = [e for e in errors if 'ERR_TUNNEL' not in e and 'net::' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    return fails


def fullscreen(pw):
    """23 Sep 2026: the map's full-screen mode. The map block takes the screen (Fullscreen API, or the fixed fallback), the wrapper is
    sized to the screen, fit width / fit height / 1:1 keep working on that box, the glyph legend folds and unfolds, leaving restores
    the page layout; the map comes first on the page, the masthead carries no jump link, the ORCID badge and the GitHub link exist."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('fullscreen — 1280×800')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000); p.wait_for_timeout(500)
    order = p.evaluate("()=>{const m=document.getElementById('map'), a=document.querySelector('main .prose'); return m.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING ? 'map-first' : 'prose-first';}")
    check('the map comes before the prose', order == 'map-first', order)
    check('no map subtitle heading is visible', p.evaluate("()=>[...document.querySelectorAll('.mapsec h2')].every(h=>h.classList.contains('sr-only'))"))
    check('no "Jump to the map" link in the masthead', p.evaluate("()=>!document.querySelector('.mast .jump')"))
    check('ORCID badge links to the author record', p.evaluate("()=>{const a=document.querySelector('.mast a.orcid'); return !!a && a.href==='https://orcid.org/0000-0001-7362-9529' && !!a.querySelector('svg');}"))
    check('GitHub link carries the icon', p.evaluate("()=>{const a=document.querySelector('.pubmeta a.ghlink'); return !!a && !!a.querySelector('svg') && /github\\.com/.test(a.href);}"))
    check('eyebrow has no date', p.evaluate("()=>!/\\d{4}-\\d{2}-\\d{2}/.test(document.querySelector('.mast .eyebrow').textContent)"))
    p.click('#zoom-fs'); p.wait_for_timeout(600)
    st = p.evaluate("()=>({on:window.__mapFullscreenOn(), api:document.fullscreenElement===document.getElementById('mapbody'), fake:document.getElementById('mapbody').classList.contains('fsfake'), mh:parseFloat(document.getElementById('mapwrap').style.maxHeight)||0, glyph:document.getElementById('glyphlegend').open, pressed:document.getElementById('zoom-fs').getAttribute('aria-pressed')})")
    check('the button enters full screen (API or fallback) and sizes the wrapper', st['on'] and (st['api'] or st['fake']) and st['mh'] > 200 and st['pressed'] == 'true', st)
    check('the glyph legend folds in full screen', st['glyph'] is False, st['glyph'])
    p.click('#zoom-fit'); p.wait_for_timeout(400)
    s2 = p.evaluate("()=>{const s=document.querySelector('#mapwrap svg'), w=document.getElementById('mapwrap'); return {svgW:+s.getAttribute('width'), wrapW:w.clientWidth};}")
    check('fit width fills the full-screen wrapper', abs(s2['svgW'] - s2['wrapW']) <= 3, s2)
    p.click('#zoom-fith'); p.wait_for_timeout(500)
    s3 = p.evaluate("()=>{const s=document.querySelector('#mapwrap svg'), w=document.getElementById('mapwrap'); return {svgH:+s.getAttribute('height'), wrapH:w.clientHeight, bottom:Math.round(w.getBoundingClientRect().bottom), vh:innerHeight};}")
    check('fit height fits the map into the screen', s3['svgH'] <= s3['wrapH'] + 1 and s3['bottom'] <= s3['vh'] + 1, s3)
    p.click('#zoom-100'); p.wait_for_timeout(300)
    check('1:1 works in full screen', p.evaluate("()=>+document.querySelector('#mapwrap svg').getAttribute('width')>1400"))
    p.click('#zoom-fs'); p.wait_for_timeout(500)
    st4 = p.evaluate("()=>({on:window.__mapFullscreenOn(), mh:document.getElementById('mapwrap').style.maxHeight, glyph:document.getElementById('glyphlegend').open, pressed:document.getElementById('zoom-fs').getAttribute('aria-pressed')})")
    check('leaving restores the layout and the legend', not st4['on'] and st4['mh'] == '' and st4['glyph'] is True and st4['pressed'] == 'false', st4)
    ctx.close(); b.close()
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    return fails


def feedback(pw):
    """Send feedback (26 Sep 2026): the fixed button opens a sheet whose context names the edition, the language and the place
    (the open brief, or the section in view, or the map's selection); the GitHub-issue link and the mail link carry that context;
    a brief open and a machine chosen appear in it; Escape closes; RU labels; the button is hidden in print (CSS only)."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 900}); p = ctx.new_page()
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))   # the cards' pictures live in media/, which the deploy copies from the media register — absent in a bare dist (28 Sep 2026); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('#machine option').length>1", timeout=60000)
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    check('the feedback button is on the page, closed, with its tooltip text in both languages', p.evaluate("()=>{const b=document.getElementById('fbkbtn'), t=document.querySelector('#fbk .fbktip'); return !!b && document.getElementById('fbkpop').hidden && b.getAttribute('aria-expanded')==='false' && t.textContent.includes('Send feedback') && t.textContent.includes('Отправить отзыв');}"))
    p.select_option('#machine', 'google-willow'); p.wait_for_timeout(300)
    p.click('#fbkbtn'); p.wait_for_timeout(200)
    r = p.evaluate("()=>({open:!document.getElementById('fbkpop').hidden, ctx:document.getElementById('fbkctx').textContent, gh:document.getElementById('fbkgh').href, mail:document.getElementById('fbkmail').href, exp:document.getElementById('fbkbtn').getAttribute('aria-expanded')})")
    check('the sheet opens with the edition, the language and the chosen machine in the context', r['open'] and r['exp'] == 'true' and 'edition: 2026.09' in r['ctx'] and 'language: en' in r['ctx'] and 'machine: google-willow' in r['ctx'], r['ctx'])
    check('the GitHub link is a prefilled new issue carrying the context', r['gh'].startswith('https://github.com/qraveh/qt-map/issues/new?title=Feedback') and 'google-willow' in r['gh'])
    check('the mail link carries the subject and the context', r['mail'].startswith('mailto:') and 'subject=' in r['mail'] and 'google-willow' in r['mail'])
    p.keyboard.press('Escape'); p.wait_for_timeout(150)
    check('Escape closes the sheet', p.evaluate("()=>document.getElementById('fbkpop').hidden && document.getElementById('fbkbtn').getAttribute('aria-expanded')==='false'"))
    p.evaluate("()=>window.__setLang('ru')"); p.evaluate("()=>location.hash='#brief-transmon'"); p.wait_for_timeout(400)
    p.click('#fbkbtn'); p.wait_for_timeout(200)
    r2 = p.evaluate("()=>({ctx:document.getElementById('fbkctx').textContent, gh:decodeURIComponent(document.getElementById('fbkgh').href), vis:getComputedStyle(document.querySelector('#fbkh .lang-ru')).display!=='none' && getComputedStyle(document.querySelector('#fbkh .lang-en')).display==='none'})")
    check('in Russian with a brief open: RU labels, the brief in the context, the issue title still English (the channel is English whatever the page language)', r2['vis'] and 'language: ru' in r2['ctx'] and 'location: brief transmon' in r2['ctx'] and 'title=Feedback: brief transmon' in r2['gh'], (r2['ctx'][:120], r2['gh'][:120]))
    # a section heading in Russian mode is reported by its English title with a § number, never by an element id
    p.evaluate("()=>{location.hash=''; document.getElementById('ru-s9').scrollIntoView();}"); p.wait_for_timeout(300)
    p.keyboard.press('Escape'); p.click('#fbkbtn'); p.wait_for_timeout(200)
    r3 = p.evaluate("()=>({ctx:document.getElementById('fbkctx').textContent, mail:decodeURIComponent(document.getElementById('fbkmail').href)})")
    check('the location is the English section title (§9 References), the mail goes to Raveh Neeman', 'location: §9 References' in r3['ctx'] and 'ru-s9' not in r3['ctx'] and r3['mail'].startswith('mailto:raveh.neeman@qodeh.com?subject=[QT Atlas] Feedback: §9 References'), (r3['ctx'][:160], r3['mail'][:120]))
    p.evaluate("()=>window.__setLang('en')")
    ctx.close(); b.close()
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    return fails


HE_PAGE = ROOT / 'dist' / 'he' / 'index.html'
P5 = """(L)=>{const c=document.querySelector('.secbody[data-sec="'+L+'-s5"]'); const p=c&&c.querySelectorAll('p')[3]; if(!p||!p.getClientRects().length) return null; const r=p.getBoundingClientRect(); return {top:Math.round(r.top), text:p.textContent.slice(0,24)};}"""


def hebrew(pw):
    """The Hebrew page (29 Sep 2026, the third language): dist/he/index.html loads right to left in Hebrew; the three language switches
    name the three languages in their own scripts; switching he → en → ru → he loads the other languages' fragments and keeps the
    reader's paragraph at the top; Find offers the three languages and "all"; the map's cards read the graph's Hebrew names; a Hebrew
    record page exists and its cards link Hebrew record pages."""
    import re as _re
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 860}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('Hebrew page — 1280×860')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(HE_PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0", timeout=60000)
    r = p.evaluate("()=>({dir:document.documentElement.dir, lang:document.documentElement.lang, app:document.getElementById('app').dataset.lang, others:document.getElementById('app').dataset.otherLangs})")
    check('dist/he/index.html: <html dir="rtl" lang="he">, the page in Hebrew, English and Russian as the other languages', r['dir'] == 'rtl' and r['lang'] == 'he' and r['app'] == 'he' and set(json.loads(r['others'])) == {'en', 'ru'}, r)
    sw = p.evaluate("()=>['.mast .controls .seg','.mb-seg','#floatlang'].map(s=>[...document.querySelectorAll(s+' [data-setlang]')].map(b=>b.dataset.setlang+':'+b.textContent.trim()))")
    check('the three switches (masthead, phone bar, floating pill) name English · Русский · עברית', all(sorted(x) == ['en:English', 'he:עברית', 'ru:Русский'] for x in sw), sw)
    t = p.evaluate("()=>{const t=document.querySelector('nav.toc').getBoundingClientRect(), m=document.querySelector('main').getBoundingClientRect(); return {toc:t.left, main:m.right, sw:document.documentElement.scrollWidth, vw:innerWidth};}")
    check('desktop: the contents column sits right of the text; no horizontal page scroll', t['toc'] >= t['main'] and t['sw'] <= t['vw'] + 1, t)
    # the reader's place across he → en → ru → he, the fragments loaded on the way
    p.evaluate("()=>{const p=document.querySelectorAll('.secbody[data-sec=\"he-s5\"] p')[3]; window.scrollTo(0, p.getBoundingClientRect().top + scrollY - 30);}"); p.wait_for_timeout(400)
    seq = [('he', p.evaluate(P5, 'he'))]
    for L in ('en', 'ru', 'he'):
        p.evaluate("(L)=>window.__setLang(L)", L)
        p.wait_for_function("(L)=>!document.documentElement.classList.contains('lang-loading') && window.__langLoaded(L)", arg=L, timeout=60000); p.wait_for_timeout(500)
        seq.append((L, p.evaluate(P5, L), p.evaluate("()=>document.documentElement.dir")))
    ok = all(x[1] and abs(x[1]['top'] - 30) <= 40 for x in seq) and [x[2] for x in seq[1:]] == ['ltr', 'ltr', 'rtl']
    check('he → en → ru → he: each language\'s fragment arrives and the 4th paragraph of §5 stays at the top (± 40 px); the direction follows', ok, seq)
    # Find: this page's language, the two others, and all
    p.evaluate("()=>window.__find.open(null,true)"); p.click('#findlang'); p.wait_for_timeout(200)
    menu = p.evaluate("()=>[...document.querySelectorAll('#findlangmenu button')].map(b=>b.textContent.trim())")
    p.click('#findlang'); p.evaluate("()=>window.__find.close()")
    check('Find: the language menu lists עברית, English, Русский and "all languages"', len(menu) == 4 and menu[:3] == ['עברית', 'English', 'Русский'], menu)
    # the cards read the graph's names in Hebrew (data/i18n/graph_he.json), English where a name has no Hebrew yet
    G = GRAPH; tr = next(n for n in G['nodes'] if n['id'] == 'transmon')
    p.evaluate("()=>window.__selectNode('transmon')"); p.wait_for_timeout(300)
    h3 = p.evaluate("()=>(document.querySelector('#insp h3')||{}).textContent||''")
    check('the technology card is titled with the graph\'s Hebrew name (English if none)', h3.strip() == (tr.get('he') or tr['en']), (h3, tr.get('he')))
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close(); b.close()
    # a Hebrew record page: in Hebrew, right to left, its cards link the Hebrew record pages and its language links name the other two
    rec = ROOT / 'dist' / 'he' / 'technology' / 'transmon.html'
    h = rec.read_text(encoding='utf-8') if rec.exists() else ''
    links = _re.findall(r'<a (?:class="[^"]*" )?href="((?:\.\./)+[^"#]*?/(?:technology|machine|architecture|organisation)/[^"#]+\.html)"', _re.sub(r'<div class="recbar">.*?</div>', '', h, flags=_re.S))
    outside = [x for x in links if not x.startswith('../../he/')]
    check('dist/he/technology/transmon.html: <html lang="he" dir="rtl">; its cards link only Hebrew record pages (%d links)' % len(links), h.startswith('<!doctype html>\n<html lang="he" dir="rtl">') and links and not outside, outside[:5])
    langs = _re.findall(r'<a class="rb-lang" href="([^"]+)" hreflang="(\w+)"[^>]*>([^<]+)</a>', h)
    check('the record page links its English and Russian twins by name', sorted((l, n) for _, l, n in langs) == [('en', 'English'), ('ru', 'Русский')] and all((ROOT / 'dist' / 'he' / 'technology' / u).resolve().exists() for u, _, _ in langs), langs)
    return fails


TREAD = r"""()=>{ const t=document.getElementById('maptable'); const rows=[...t.querySelectorAll('tr.trow[data-id]')]; const idOf=g=>g.querySelector('text.id').textContent;
  const y=document.getElementById('cmptray');
  return {hidden:t.hidden, mapHidden:document.getElementById('mapwrap').hidden, rows:rows.length, groups:t.querySelectorAll('tr.tgrp').length,
   visible:rows.filter(r=>!r.classList.contains('out')).map(r=>r.dataset.id), dimmed:rows.filter(r=>r.classList.contains('dim')&&!r.classList.contains('out')).map(r=>r.dataset.id),
   order:rows.map(r=>r.dataset.id), first:rows[0]?rows[0].dataset.id:null, pinfirst:rows.filter(r=>r.classList.contains('pinfirst')).map(r=>r.dataset.id),
   pinned:rows.filter(r=>r.querySelector('[data-pin]').checked).map(r=>r.dataset.id), shown:((document.getElementById('tshown')||{}).textContent||'').trim(),
   status:((document.getElementById('tstatus')||{}).textContent||'').trim(), sort:[...t.querySelectorAll('th[aria-sort]')].filter(h=>h.getAttribute('aria-sort')!=='none').map(h=>[h.className,h.getAttribute('aria-sort')]),
   legendInTable:!!t.querySelector('#lenslegend'), legendChips:t.querySelectorAll('#lenslegend [data-lv]').length, lens:document.getElementById('lens').value,
   lit:[...document.querySelectorAll('#mapwrap g.station:not(.dim)')].map(idOf), cmpsel:[...document.querySelectorAll('#mapwrap g.station.cmpsel')].map(idOf),
   lines:[...document.querySelectorAll('#mapwrap path.pathline:not(.dim)')].map(p=>p.dataset.path), sel:[...document.querySelectorAll('#mapwrap g.station.sel')].map(idOf),
   tray:y.hidden?null:{cols:y.querySelectorAll('thead th').length-1, same:y.querySelectorAll('td.same').length, rows:y.querySelectorAll('tbody tr').length, text:y.innerText.replace(/\s+/g,' ').slice(0,160)},
   sw:[...document.querySelectorAll('#viewsw [data-view]')].map(b=>[b.dataset.view,b.getAttribute('aria-checked')]), zoomVisible:document.getElementById('zoomlvl').offsetParent!==null,
   cmpon:t.classList.contains('cmpon'), pinCol:(()=>{const c=t.querySelector('td.tpin'); return !!(c&&c.offsetParent!==null);})(), cardPos:getComputedStyle(document.getElementById('insp')).position, side:document.querySelector('.mapgrid').classList.contains('sidecard'),
   cardBox:(()=>{const i=document.getElementById('insp'); if(i.hidden)return null; const r=i.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];})(), tabBox:(()=>{const r=t.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)];})(),
   cardKind:(()=>{const i=document.getElementById('insp'); if(i.hidden)return ''; return i.querySelector('[data-mclose]')?'machine':(i.querySelector('.ptab:not(.mtab)')?'path':(i.querySelector('.briefbtn')?'node':'other'));})(),
   rulerDot:(()=>{const i=t.querySelector('tr.trow[data-id="transmon"] .ttrack i'); return i?getComputedStyle(i).borderRadius:null;})(), tscale:((t.querySelector('th.tc-time .tscale')||{}).textContent||'').replace(/\s+/g,' ').trim(), caption:((t.querySelector('caption')||{}).textContent||''),
   hash:location.hash, y:window.pageYOffset, card:document.getElementById('insp').hidden?'':document.getElementById('insp').innerText.slice(0,400),
   cardDl:((document.querySelector('#insp dl')||{}).innerText||'')+' | '+((document.querySelector('#insp .cntdef')||{}).textContent||''),
   cmpBtn:(()=>{const b=document.querySelector('#insp [data-cmp]'); return b?b.getAttribute('aria-pressed'):null;})(),
   dir:(()=>{const tb=t.querySelector('table.ttab'); return tb?[tb.getAttribute('dir'),getComputedStyle(tb).direction]:null;})(),
   barX:(()=>{const r=t.querySelector('tr.trow .tbar'); if(!r)return null; const i=[...r.querySelectorAll('i')]; return i.length>1?[Math.round(i[0].getBoundingClientRect().left),Math.round(i[1].getBoundingClientRect().left)]:null;})()}; }"""


def tableview(pw):
    """6 Nov 2026 (ticket 20261106-1, the editor's decisions 1–7 on the map's companion view): a "Map | Table" switch on the map bar; the
    table is the map's list view — every technology, §7.2's strings, grouped by layer; one state with the map (lens filter hides, an
    architecture or a machine dims, the focused technology never disappears); a sort by an attribute column sets the lens; a compare
    tray of ≤ 4 pinned technologies with equal values tinted and "show on the map"; the whole view state in a #map: fragment; a section
    anchor still jumps; the Hebrew page's table is right-to-left with the barcode mirrored; the technology card counts each value.
    9 Nov 2026 (local writer job 20261109-1, the editor's six remarks): a kept filter survives a sort by another column; an isolated architecture
    or a chosen machine hides the rows outside it and the count line names the scope with ✕; Escape with an isolate returns to the architecture
    card; the card sits beside the stage at ≥ 1200 px (⇤ floats it, ▣ returns it); the (b) time glyph is a ruler with its scale in the header;
    the compare tick boxes appear behind "compare technologies"; the machine select stays in view with the bar folded."""
    fails, errors = [], []
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1600, 'height': 1000}); p = ctx.new_page()
    def check(label, cond, detail=''):
        print(f"  [{'ok' if cond else 'FAIL'}] {label}{(' — ' + str(detail)) if (detail and not cond) else ''}")
        if not cond: fails.append(label)
    print('the Table view (20261106-1) — 1600×1000')
    p.on('console', lambda m: m.type == 'error' and not ('ERR_FILE_NOT_FOUND' in m.text and '/media/' in (m.location or {}).get('url', '')) and errors.append(m.text))
    p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    p.goto(PAGE.as_uri(), wait_until='load', timeout=120000); wait_langs(p); expand_bar(p)
    p.wait_for_function("document.querySelectorAll('#mapwrap g.station').length>0 && document.querySelectorAll('#maptable tr.trow').length>0", timeout=60000)
    LOSS = sorted(n['id'] for n in GRAPH['nodes'] if 'loss' in n['f']); LEAK = sorted(n['id'] for n in GRAPH['nodes'] if 'leak' in n['f'])
    r = p.evaluate(TREAD)
    check(f'default: the Map view, the table rendered with {NN} rows in 10 layer groups, hidden', r['sw'] == [['map', 'true'], ['table', 'false']] and r['hidden'] and not r['mapHidden'] and r['rows'] == NN and r['groups'] == 10, (r['sw'], r['rows'], r['groups']))
    default_order = r['order']
    p.click('#viewsw [data-view="table"]'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('the switch: Table shows the table in the map\'s place, hides the map and the zoom controls, the lens legend above the table', r['sw'] == [['map', 'false'], ['table', 'true']] and not r['hidden'] and r['mapHidden'] and not r['zoomVisible'] and r['legendInTable'] and r['legendChips'] >= 8, (r['sw'], r['zoomVisible'], r['legendInTable'], r['legendChips']))
    check(f'"{NN} of {NN} shown", no "show all" button without a filter', r['shown'].startswith(f'{NN} of {NN} shown') and 'show all' not in r['shown'], r['shown'])
    p.focus('#viewsw [data-view="table"]'); p.keyboard.press('ArrowLeft'); p.wait_for_timeout(150); r1 = p.evaluate(TREAD)
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(150); r2 = p.evaluate(TREAD)
    check('arrow keys move the switch both ways', r1['sw'][0][1] == 'true' and r1['hidden'] and r2['sw'][1][1] == 'true' and not r2['hidden'], (r1['sw'], r2['sw']))
    # sort: (f) sets the lens; asc → desc → the layer order
    p.click('#maptable th.tc-f .tsort'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('sort by (f): the lens becomes "Dominant error structure", aria-sort ascending, the groups go (one flat order)', r['lens'] == 'f' and r['sort'] == [['tc-f', 'ascending']] and r['groups'] == 0 and r['order'] != default_order, (r['lens'], r['sort'], r['groups']))
    asc = r['order']
    p.click('#maptable th.tc-f .tsort'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('second click: descending (the order reversed, "—" rows last in both)', r['sort'] == [['tc-f', 'descending']] and r['order'] != asc, r['sort'])
    p.click('#maptable th.tc-f .tsort'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('third click: back to the layer order with its groups; the lens stays', r['sort'] == [] and r['groups'] == 10 and r['order'] == default_order and r['lens'] == 'f', (r['sort'], r['groups'], r['lens']))
    # the legend filters both views; "n of N shown · show all"
    p.locator('#maptable #lenslegend [data-lv="loss"]').dispatch_event('click'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check(f'a legend chip (loss) filters both views: {len(LOSS)} rows visible = the technologies lit on the map', sorted(r['visible']) == LOSS and sorted(r['lit']) == LOSS, (len(r['visible']), len(r['lit'])))
    check(f'"{len(LOSS)} of {NN} shown · show all"', r['shown'].startswith(f'{len(LOSS)} of {NN} shown') and 'show all' in r['shown'], r['shown'])
    # the focused technology never disappears: pinned first, marked
    p.evaluate("()=>window.__selectNode('transmon')"); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('a focused technology outside the filter (transmon under loss) stays: the first row, marked "selected — outside the shown rows"', r['first'] == 'transmon' and r['pinfirst'] == ['transmon'] and 'transmon' in r['visible'] and len(r['visible']) == len(LOSS) + 1 and r['sel'] == ['transmon'], (r['first'], r['pinfirst'], len(r['visible'])))
    # the two counts come from the data, as map_js.attrCount computes them (7 Nov 2026: the six technologies of the T2 discovery made the typed "44 of 110" and "21 of 25" stale)
    aff_fab = (sum(1 for n in GRAPH['nodes'] if n['aff'] == 1.0), NN); det_det = (sum(1 for n in GRAPH['nodes'] if n['b']['det'] == 'det'), sum(1 for n in GRAPH['nodes'] if n['b']['det'] != 'na'))
    check('the technology card shows a count after each value and the definition line', f'· {aff_fab[0]} of {aff_fab[1]}' in r['cardDl'] and f'· {det_det[0]} of {det_det[1]}' in r['cardDl'] and 'n technologies share the value' in r['cardDl'], r['cardDl'][:200])
    p.keyboard.press('Escape'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('focus cleared: the row returns to its place, nothing marked', r['pinfirst'] == [] and r['first'] == default_order[0] and sorted(r['visible']) == LOSS, (r['pinfirst'], r['first']))
    p.locator('#tshown [data-tshowall]').click(); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check(f'"show all" clears the filter: {NN} rows, {NN} lit', len(r['visible']) == NN and len(r['lit']) == NN, (len(r['visible']), len(r['lit'])))
    # 9 Nov 2026 (20261109-1, remark 2.1): a kept filter survives a sort by another attribute's column; the status line says so
    p.locator('#maptable #lenslegend [data-lv="loss"]').dispatch_event('click'); p.wait_for_timeout(200)
    p.click('#maptable th.tc-c .tsort'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check(f'a sort by (c) under the loss filter keeps the filter and the lens (f): {len(LOSS)} rows, sorted by (c), the status line names the kept lens', sorted(r['visible']) == LOSS and r['lens'] == 'f' and r['sort'] == [['tc-c', 'ascending']] and 'the lens stays on' in r['status'], (len(r['visible']), r['lens'], r['sort'], r['status'][:80]))
    p.click('#maptable th.tc-c .tsort'); p.wait_for_timeout(150); p.click('#maptable th.tc-c .tsort'); p.wait_for_timeout(200)   # descending, then the layer order
    p.locator('#tshown [data-tshowall]').click(); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('the layer order and the full table are back', r['sort'] == [] and len(r['visible']) == NN, (r['sort'], len(r['visible'])))
    # 9 Nov 2026 (remark 4): an isolated architecture or a chosen machine hides the rows outside it; the count line names the scope with ✕
    p.evaluate("id=>{document.querySelector('#pathchips .chip[data-chip-path=\"'+id+'\"]').click();}", 'sc'); p.wait_for_timeout(300); r = p.evaluate(TREAD)
    SC = sorted({x for s in next(q for q in GRAPH['paths'] if q['id'] == 'sc')['slots'].values() for x in s})
    check(f'the Transmon lattice isolated: the table shows its {len(SC)} technologies only, none dimmed, the count line names the architecture', sorted(r['visible']) == SC and r['dimmed'] == [] and r['shown'].startswith(f'{len(SC)} of {NN} shown') and 'architecture:' in r['shown'], (len(r['visible']), len(r['dimmed']), r['shown']))
    # 9 Nov 2026 (remark 1): the card sits beside the stage at 1600 px — the frame's second column, never over the table
    check('… and the architecture card sits beside the table, not over it', r['cardKind'] == 'path' and r['side'] and r['cardPos'] == 'absolute' and r['cardBox'] is not None and r['cardBox'][0] >= r['tabBox'][2] - 1, (r['cardKind'], r['side'], r['cardPos'], r['cardBox'], r['tabBox']))
    p.locator('#insp [data-dock="left"]').click(); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('⇤ floats the card (fixed; the frame back to one column)', r['cardPos'] == 'fixed' and not r['side'], (r['cardPos'], r['side']))
    p.locator('#insp [data-dock="side"]').click(); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('▣ brings it back beside the stage', r['cardPos'] == 'absolute' and r['side'], (r['cardPos'], r['side']))
    # 9 Nov 2026 (remark 2.2): Escape with a technology focused on the isolated architecture returns to the architecture card
    p.evaluate("()=>window.__selectNode('transmon')"); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check('a technology focused on the isolated architecture, then Escape: the architecture card returns, the isolate stays', r['cardKind'] == 'path' and r['sel'] == [] and sorted(r['visible']) == SC, (r['cardKind'], r['sel'], len(r['visible'])))
    p.locator('#tshown [data-tunscope="arch"]').click(); p.wait_for_timeout(250); r = p.evaluate(TREAD)
    check(f'✕ on the scope releases the architecture: {NN} rows, no card', len(r['visible']) == NN and r['cardKind'] == '', (len(r['visible']), r['cardKind']))
    p.select_option('#machine', 'google-willow'); p.wait_for_timeout(300); r = p.evaluate(TREAD)
    check(f'Willow chosen: the table shows its {len(WILLOW_NODES)} technologies only; the count line names the machine', sorted(r['visible']) == sorted(WILLOW_NODES) and 'machine:' in r['shown'] and r['cardKind'] == 'machine', (len(r['visible']), r['shown'][:80], r['cardKind']))
    p.evaluate("()=>window.__selectNode('fluxonium')"); p.wait_for_timeout(250); r = p.evaluate(TREAD)
    check('a technology of the machine\'s architecture but not of its cells (fluxonium) stays as the first row, marked; the machine stays', r['first'] == 'fluxonium' and r['pinfirst'] == ['fluxonium'] and len(r['visible']) == len(WILLOW_NODES) + 1, (r['first'], r['pinfirst'], len(r['visible'])))
    p.locator('#tshown [data-tunscope="mach"]').click(); p.wait_for_timeout(250); p.keyboard.press('Escape'); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    check(f'✕ on the machine and Escape: {NN} rows, nothing marked or dimmed', len(r['visible']) == NN and r['pinfirst'] == [] and r['dimmed'] == [], (len(r['visible']), r['pinfirst'], len(r['dimmed'])))
    # 9 Nov 2026 (remark 5): the (b) time glyph is a ruler with a mark, its scale named in the header and the caption
    check('(b) time: a mark on a ruler (no round dot), the header scale "ns — ms", the caption says a shorter time is faster', r['rulerDot'] not in (None, '50%') and r['tscale'].startswith('ns') and r['tscale'].endswith('ms') and 'ruler' in r['caption'] and 'shorter time' in r['caption'], (r['rulerDot'], r['tscale'], r['caption'][-90:]))
    # the compare tray — behind the "compare technologies" control (9 Nov 2026, remark 3)
    check('the compare column is hidden until asked for', not r['cmpon'] and not r['pinCol'] and r['pinned'] == [], (r['cmpon'], r['pinCol'], r['pinned']))
    p.locator('#maptable [data-cmptoggle]').click(); p.wait_for_timeout(200); r = p.evaluate(TREAD)
    hint = p.evaluate("()=>((document.querySelector('#maptable .cmphint')||{}).textContent||'')")
    check('"compare technologies" shows the tick boxes and the instruction', r['cmpon'] and r['pinCol'] and 'tick up to four' in hint, (r['cmpon'], r['pinCol'], hint[:60]))
    for nid in ('transmon', 'fluxonium', 'ion', 'alkali'):
        p.locator(f'#maptable [data-pin="{nid}"]').click(); p.wait_for_timeout(80)
    r = p.evaluate(TREAD)
    check('four pins: the tray under the stage with four columns and seven attribute rows; equal values tinted', r['tray'] is not None and r['tray']['cols'] == 4 and r['tray']['rows'] == 7 and r['tray']['same'] >= 4 and sorted(r['pinned']) == ['alkali', 'fluxonium', 'ion', 'transmon'], (r['tray'], r['pinned']))
    p.locator('#maptable [data-pin="cavity"]').click(); p.wait_for_timeout(150); r = p.evaluate(TREAD)
    check('the fifth pin is refused with a one-line message; the box stays unchecked', 'cavity' not in r['pinned'] and len(r['pinned']) == 4 and 'four technologies at most' in r['status'], (r['pinned'], r['status']))
    p.locator('#cmptray [data-cmpshow]').click(); p.wait_for_timeout(300); r = p.evaluate(TREAD)
    pin_paths = sorted({pth['id'] for pth in GRAPH['paths'] if any(nid in {x for s in pth['slots'].values() for x in s} for nid in ('transmon', 'fluxonium', 'ion', 'alkali'))})
    check('"show on the map": the Map view, the four pins outlined, exactly the architectures through them lit', r['sw'][0][1] == 'true' and sorted(r['cmpsel']) == ['alkali', 'fluxonium', 'ion', 'transmon'] and sorted(r['lines']) == pin_paths, (r['sw'], r['cmpsel'], len(r['lines']), len(pin_paths)))
    p.locator('#cmptray [data-unpin="alkali"]').click(); p.wait_for_timeout(150); r = p.evaluate(TREAD)
    check('unpin from the tray: three columns left; the outline ends with the next change', r['tray'] is not None and r['tray']['cols'] == 3 and r['cmpsel'] == [], (r['tray'], r['cmpsel']))
    # the card's "add to compare" button pins too
    p.evaluate("()=>window.__selectNode('cavity')"); p.wait_for_timeout(150); p.locator('#insp [data-cmp="cavity"]').click(); p.wait_for_timeout(150); r = p.evaluate(TREAD)
    check('"add to compare" on the technology card pins it (four again)', sorted(r['pinned']) == ['cavity', 'fluxonium', 'ion', 'transmon'] and r['cmpBtn'] == 'true', (r['pinned'], r['cmpBtn']))
    # the address: written on every change, read at load
    check('the fragment carries the state: lens, tech, cmp', r['hash'].startswith('#map:') and 'lens=f' in r['hash'] and 'tech=cavity' in r['hash'] and 'cmp=transmon,fluxonium,ion,cavity' in r['hash'], r['hash'])
    # a same-document hash change (the §7.2 link, a pasted address in the same tab) reveals the stage on purpose
    p.evaluate("()=>{ window.scrollTo(0,0); location.hash='#map:view=map&tech=transmon'; }"); p.wait_for_timeout(600); r = p.evaluate(TREAD)
    bar = p.evaluate("()=>document.getElementById('mapbar').getBoundingClientRect().top")
    check('an in-page #map: address applies its state and brings the stage into view (the Map view, transmon focused, the map bar near the top)', r['hidden'] and r['sel'] == ['transmon'] and r['pinned'] == [] and -2 <= bar <= 140, (r['hidden'], r['sel'], r['pinned'], bar))
    # a fresh load at a #map: address: the page opens at its top with that state (the first-view rule treats #map: as no jump)
    url = PAGE.as_uri() + '#map:view=table&lens=f&lv=loss,leak&tech=ion&cmp=transmon,ion&sort=f:desc'
    p.goto('about:blank'); p.goto(url, wait_until='load', timeout=120000); wait_langs(p)
    p.wait_for_function("document.querySelectorAll('#maptable tr.trow').length>0", timeout=60000); p.wait_for_timeout(500); r = p.evaluate(TREAD)
    both = sorted(set(LOSS) | set(LEAK))
    check('a #map: address opens that state: the Table view, lens f with loss + leak kept, ion focused, two pins, sorted by (f) descending, the page at its top', not r['hidden'] and r['lens'] == 'f' and sorted(r['visible']) == both and r['sel'] == ['ion'] and sorted(r['pinned']) == ['ion', 'transmon'] and r['sort'] == [['tc-f', 'descending']] and r['y'] < 1 and r['hash'].startswith('#map:'), (r['lens'], len(r['visible']), len(both), r['sel'], r['pinned'], r['sort'], r['y']))
    chips = p.evaluate("()=>[...document.querySelectorAll('#lenslegend [data-lv][aria-pressed=\"true\"]')].map(b=>b.dataset.lv)")
    check('the legend shows the two kept values pressed', sorted(chips) == ['leak', 'loss'], chips)
    p.evaluate("()=>{location.hash='#en-s3-1';}"); p.wait_for_timeout(500); r = p.evaluate(TREAD)
    check('a section anchor still jumps (the page scrolls to §3.1) and the view state stays', r['y'] > 200 and not r['hidden'] and sorted(r['pinned']) == ['ion', 'transmon'] and r['hash'] == '#en-s3-1', (r['y'], r['hidden'], r['pinned'], r['hash']))
    errs = [e for e in errors if not ('fonts.g' in e and ('ERR_TUNNEL' in e or 'net::' in e)) and 'ERR_TUNNEL' not in e]
    check('0 console errors', not errs, errs[:3])
    ctx.close()
    # the Hebrew page: a right-to-left table, the barcode mirrored, the strings in Hebrew
    ctx = b.new_context(viewport={'width': 1600, 'height': 1000}); p = ctx.new_page(); errors2 = []
    p.on('pageerror', lambda e: errors2.append('pageerror: ' + str(e)))
    he = ROOT / 'dist' / 'he' / 'index.html'
    if he.exists():
        p.goto(he.as_uri(), wait_until='load', timeout=120000)
        p.wait_for_function("document.querySelectorAll('#maptable tr.trow').length>0", timeout=60000)
        mv = p.evaluate("()=>{const m=document.getElementById('machine'); return {collapsed:document.getElementById('mapbar').classList.contains('collapsed'), visible:m.offsetParent!==null, ph:(m.querySelector('option[value=\"\"]')||{}).textContent};}")
        check('the bar folded (the default): the machine select stays in view, its prompt in Hebrew (9 Nov 2026, remark 6)', mv['collapsed'] and mv['visible'] and mv['ph'] == 'בחרו מכונה…', mv)
        expand_bar(p)
        p.evaluate("()=>window.__setView('table')"); p.wait_for_timeout(300); r = p.evaluate(TREAD)
        check('Hebrew: <table dir="rtl">, the barcode\'s first slot on the right, the count line in Hebrew', r['dir'] == ['rtl', 'rtl'] and r['barX'] and r['barX'][0] > r['barX'][1] and r['shown'].startswith(f'מוצגות {NN} מתוך {NN}'), (r['dir'], r['barX'], r['shown']))
        sw = p.evaluate("()=>[...document.querySelectorAll('#viewsw [data-view] span')].filter(s=>getComputedStyle(s).display!=='none').map(s=>s.textContent)")
        check('Hebrew: the switch reads מפה | טבלה', sw == ['מפה', 'טבלה'], sw)
        check('Hebrew: 0 page errors', not errors2, errors2[:3])
    else:
        check('dist/he/index.html exists (prepare_dist.sh / the build writes it)', False, str(he))
    ctx.close(); b.close()
    return fails


if __name__ == '__main__':
    with sync_playwright() as pw:
        f = run(pw, 1600, 1000) + run(pw, 400, 800) + tables(pw, 1280, 900) + tables(pw, 400, 800) + sorting(pw, 1280, 900) + sorting(pw, 400, 800) + chapter8(pw, 1280, 900) + chapter8(pw, 400, 800) + laptop(pw) + selections(pw) + hints(pw) + fullscreen(pw) + review23b(pw) + review23c(pw) + folds(pw) + scrollescape(pw) + feedback(pw) + hebrew(pw) + tableview(pw)
    print('RESULT:', 'PASS' if not f else f'FAIL {f}')
    sys.exit(1 if f else 0)
