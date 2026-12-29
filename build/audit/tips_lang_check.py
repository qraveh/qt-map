#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tips_lang_check — the hints (window.__TIPS) of the three main pages in a browser, since each page carries only its own language's
(29 Dec 2026; the other languages' hints come with dist/lang/<L>.js, which keeps the Russian page under the 10,000,000 bytes that the
site's compression allows).

    PLAYWRIGHT_BROWSERS_PATH=<browsers> python build/audit/tips_lang_check.py      # needs Playwright, like c2_smoke.py; about a minute

For each main page (en, ru, he): A. normal load — the page's own hints inline, the others' own after their fragments, and a hover in
each language shows that language's text; B. the fragments do not arrive — a hint of another language shows the page's text and
nothing breaks; C. the reader's stored language differs from the page's — the page boots in it with its hints.
Standalone: not part of the CI list. Run it after a change to LANG_JS, GTIP_JS or tips_page() in build/build_html.py."""
import json, os, re, sys, pathlib
from playwright.sync_api import sync_playwright

DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'dist')
PAGES = {'en': DIST + '/index.html', 'ru': DIST + '/ru/index.html', 'he': DIST + '/he/index.html'}
LANGS = ['en', 'ru', 'he']
fails = []; n = 0


def check(name, ok, detail=''):
    global n
    n += 1
    print(('  ok   ' if ok else '  FAIL ') + name + ('' if ok else '  :: ' + str(detail)[:300]))
    if not ok: fails.append(name)


def page_tips(path):
    h = open(path, encoding='utf-8').read(); i = h.find('window.__TIPS='); j = h.find('</script>', i)
    return json.loads(h[i + len('window.__TIPS='):j].rstrip(';'))


def frag_tips(L):
    t = open(DIST + '/lang/%s.js' % L, encoding='utf-8').read(); a = 'window.__TIPS[%s]=' % json.dumps(L); x = t.find(a); y = t.find('\n', x)
    return json.loads(t[x + len(a):y].rstrip(';'))


EXP = {}
for L in LANGS:
    d = page_tips(PAGES[L]); EXP[L] = d[L]
    check('%s page: inline hints are its own language only (keys: %s)' % (L, ','.join(d.keys())), list(d.keys()) == [L], list(d.keys()))
    check('%s fragment file carries the same %d hints as the %s page' % (L, len(EXP[L]), L), frag_tips(L) == EXP[L])
check('the three languages have the same hint keys', set(EXP['en']) == set(EXP['ru']) == set(EXP['he']), {L: len(EXP[L]) for L in LANGS})

HOVER = """(L) => { const els=[...document.querySelectorAll('.lang-'+L+' .tt[data-t]')];
  for (const e of els) { const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); if (r.width>0 && r.height>0 && cs.visibility!=='hidden') { e.scrollIntoView({block:'center'}); e.setAttribute('data-tipscheck','1'); return e.getAttribute('data-t'); } }
  return null; }"""


def hover_tip(p, L):
    """the key of the first visible hint in a block of language L and the text the tooltip shows on hover"""
    p.evaluate("()=>document.querySelectorAll('[data-tipscheck]').forEach(e=>e.removeAttribute('data-tipscheck'))")
    p.mouse.move(2, 2); p.wait_for_timeout(350)
    key = p.evaluate(HOVER, L)
    if not key: return None, None
    p.wait_for_timeout(150)
    p.locator('[data-tipscheck="1"]').first.hover(); p.wait_for_timeout(350)
    txt = p.evaluate("()=>{const t=document.getElementById('gtip'); return (t&&!t.hidden)?t.textContent:'';}")
    return key, txt


with sync_playwright() as pw:
    b = pw.chromium.launch()
    for PL in LANGS:
        others = [x for x in LANGS if x != PL]
        url = pathlib.Path(PAGES[PL]).as_uri()
        # ---- A. normal load
        ctx = b.new_context(viewport={'width': 1400, 'height': 900}, locale='en-US'); p = ctx.new_page()
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(url, wait_until='load', timeout=120000)
        own = p.evaluate("(L)=>Object.keys(window.__TIPS[L]||{}).length", PL)
        check('A %s: own hints inline (%d)' % (PL, own), own == len(EXP[PL]), own)
        p.evaluate("() => Promise.all(JSON.parse(document.getElementById('app').getAttribute('data-other-langs')||'[]').map(l => window.__langReady(l)))")
        for L in others:
            got = p.evaluate("(L)=>{const d=window.__TIPS[L]||{}; return [Object.keys(d).length, Object.getPrototypeOf(d)===Object.prototype];}", L)
            same = p.evaluate("(a)=>{const d=window.__TIPS[a[0]]||{}; const e=a[1]; return Object.keys(e).every(k=>d[k]===e[k]) && Object.keys(d).length===Object.keys(e).length;}", [L, EXP[L]])
            check('A %s: after its fragment, %s hints are its own (%d, a plain object) and equal the %s page\'s' % (PL, L, got[0], L), got[0] == len(EXP[L]) and got[1] and same, got)
        for L in [PL] + others:
            p.evaluate("(L)=>window.__setLang(L)", L); p.evaluate("(L)=>window.__langReady(L)", L); p.wait_for_timeout(500)
            key, txt = hover_tip(p, L)
            check('A %s: hover in %s shows the %s text (key %s)' % (PL, L, L, key), bool(key) and txt == EXP[L].get(key), (key, (txt or '')[:60], EXP[L].get(key, '')[:60]))
        check('A %s: no script error' % PL, not errs, errs[:2])
        ctx.close()
        # ---- B. the fragments do not arrive
        ctx = b.new_context(viewport={'width': 1400, 'height': 900}, locale='en-US'); p = ctx.new_page()
        p.route('**/lang/*.js', lambda r: r.abort())
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(url, wait_until='load', timeout=120000); p.wait_for_timeout(1500)
        for L in others:
            st = p.evaluate("(a)=>{const d=window.__TIPS[a[0]], o=window.__TIPS[a[1]]; const ks=Object.keys(o); return [Object.keys(d).length, ks.every(k=>d[k]===o[k]), ks.length];}", [L, PL])
            check('B %s: without its fragment, a %s hint shows the page\'s text (inherited, %d keys, none its own)' % (PL, L, st[2]), st[0] == 0 and st[1], st)
        L = others[0]
        p.evaluate("(L)=>window.__setLang(L)", L); p.wait_for_timeout(1200)
        key, txt = hover_tip(p, L)
        if key: check('B %s: hover on an inline %s element shows the %s page\'s text (key %s)' % (PL, L, PL, key), txt == EXP[PL].get(key), (key, (txt or '')[:60]))
        else: print('  note B %s: no visible hint in an inline %s block (nothing to hover)' % (PL, L))
        p.evaluate("(L)=>window.__setLang(L)", PL); p.wait_for_timeout(600)
        key, txt = hover_tip(p, PL)
        check('B %s: own-language hover still shows its text (key %s)' % (PL, key), bool(key) and txt == EXP[PL].get(key), (key, (txt or '')[:60]))
        check('B %s: no script error' % PL, not errs, errs[:2])
        ctx.close()
        # ---- C. the reader's stored language is another one: the page boots in it
        L = others[-1]
        ctx = b.new_context(viewport={'width': 1400, 'height': 900}, locale='en-US')
        ctx.add_init_script("try{localStorage.setItem('qtech-lang','%s');}catch(e){}" % L); p = ctx.new_page()
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(url, wait_until='load', timeout=120000)
        p.evaluate("(L)=>window.__langReady(L)", L); p.wait_for_timeout(600)
        cur = p.evaluate("()=>document.getElementById('app').getAttribute('data-lang')")
        key, txt = hover_tip(p, L)
        check('C %s: booted in %s (stored choice), hover shows the %s text (key %s)' % (PL, L, L, key), cur == L and bool(key) and txt == EXP[L].get(key), (cur, key, (txt or '')[:60]))
        own = p.evaluate("(L)=>Object.keys(window.__TIPS[L]||{}).length", PL)
        check('C %s: the page\'s own hints are intact (%d)' % (PL, own), own == len(EXP[PL]), own)
        check('C %s: no script error' % PL, not errs, errs[:2])
        ctx.close()
    b.close()
print('tips_lang_check: %d check(s), %d failed%s' % (n, len(fails), (' — ' + '; '.join(fails)) if fails else ''))
sys.exit(1 if fails else 0)
