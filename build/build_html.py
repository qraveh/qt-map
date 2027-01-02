# -*- coding: utf-8 -*-
import re, json, sys, html
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,'build')); sys.path.insert(0,os.path.join(ROOT,'data'))
import markdown
import html as html_mod
import json, os
from page_css import CSS
from map_js import JS
from brief_js import BRIEF_JS
from find_js import FIND_JS, FIND_HTML, FIND_HINT
from labels import SHORT
import langs as LG   # the languages (29 Sep 2026: en, ru, he) — every per-language loop below reads LG.LANGS
import lists as LISTS   # the lists of machines and companies on the map's stage (2 Jan 2027)
import course as COURSE   # the ways to the courses on the architectures: the masthead's card, the contents' entry, the map's cards (2 Jan 2027)
import node_table   # the node table's rows for the map's Table view (ticket 20261106-1)
from langs import LANGS, NATIVE, FOLDER, pick, spans, fb_attrs, direction
# shared tooltip for .tt terms: hover, keyboard focus or a tap shows the explanation below the term, kept inside the viewport
GTIP_JS=r"""(function(){var tip=document.createElement('div');tip.id='gtip';tip.hidden=true;tip.setAttribute('role','tooltip');document.body.appendChild(tip);var cur=null,pinned=false,timer=null;
function textOf(el){var t=el.getAttribute('data-tip');if(t)return t;var L=(document.getElementById('app')||{getAttribute:function(){return 'en';}}).getAttribute('data-lang')||'en';var D=(window.__TIPS||{});return (D[L]||{})[el.getAttribute('data-t')]||(D.en||{})[el.getAttribute('data-t')]||'';}
function place(el){var r=el.getBoundingClientRect(),sx=window.scrollX,sy=window.scrollY,vw=document.documentElement.clientWidth;tip.style.left='0px';tip.style.top='0px';var w=tip.offsetWidth,h=tip.offsetHeight;var x=r.left+sx,y=r.bottom+sy+6;if(x+w>sx+vw-12)x=Math.max(sx+12,sx+vw-12-w);if(r.bottom+6+h>window.innerHeight&&r.top-6-h>0)y=r.top+sy-6-h;tip.style.left=x+'px';tip.style.top=y+'px';}
function show(el,pin){var t=textOf(el);if(!t)return;if(timer){clearTimeout(timer);timer=null;}cur=el;tip.textContent=t;tip.hidden=false;tip.classList.toggle('pinned',!!pin);place(el);}
function hide(){if(timer){clearTimeout(timer);timer=null;}tip.hidden=true;tip.classList.remove('pinned');cur=null;pinned=false;}
function later(){if(pinned)return;if(timer)clearTimeout(timer);timer=setTimeout(function(){if(!pinned)hide();},220);}   /* a short grace so the pointer can travel into the tip and select its text */
document.addEventListener('mouseover',function(ev){var el=ev.target.closest&&ev.target.closest('.tt');if(el){if(el!==cur&&!pinned)show(el,false);else if(el===cur&&timer){clearTimeout(timer);timer=null;}return;}if(tip.contains(ev.target)&&timer){clearTimeout(timer);timer=null;}});
document.addEventListener('mouseout',function(ev){var to=ev.relatedTarget;var el=ev.target.closest&&ev.target.closest('.tt');if((el&&el===cur)||tip.contains(ev.target)){if(to&&(tip.contains(to)||(cur&&cur.contains(to))))return;later();}});
document.addEventListener('click',function(ev){if(tip.contains(ev.target))return;var el=ev.target.closest&&ev.target.closest('.tt');if(!el){if(cur)hide();return;}if(cur===el&&pinned){hide();}else{pinned=true;show(el,true);}});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape')hide();});
window.addEventListener('scroll',function(){if(cur&&!tip.hidden)place(cur);},{passive:true});})();"""
from editions import data_cutoff_text as _dct
from editions import EDITIONS, editions_html, changelog_html, CHANGELOG_HEADS, CONCEPT_DOI, REPO, SITE, STATUS
import briefs as BR
import tables as TB   # the numbering of every table and the {{TBL:key}} references (the editor's order of 23 Nov 2026)
G=json.load(open(os.path.join(ROOT,'data','graph.json'),encoding='utf-8'))
_nolabel=[n['id'] for n in G['nodes'] if n['id'] not in SHORT or not SHORT[n['id']][0]]
if _nolabel: raise SystemExit('build/labels.py: every technology needs a short map label, in English at least — a missing language reads the English one (the map printed raw ids for 15 technologies until 27 Sep 2026) — missing: %s' % ', '.join(_nolabel))
# ---------- machines on the Atlas (C2): a slim, deterministic copy of data/machines.json for the page (window.__MACH)
MACH_PATH=os.path.join(ROOT,'data','machines.json')
MACH_URLS={'register':'machine/','tech':'technology/'}   # the machine's and the technology's own pages (relative to the page's language root); the register's private working pages are no longer linked (27 Sep 2026)
MACH_FAMILIES=['SC','ION','ATOM','PHOTON','SPIN','DEFECT','TOPO','ANNEAL']
def pics_slim():
    """One hosted picture per technology and per machine for the map's in-page cards (the editor, 28 Sep 2026): the same
    first pick the record pages show (build/media.py, so the deploy already hosts it under media/). {'node':{id:{t,s,c,u,w,h}},
    'machine':{...}} — t thumbnail file, s story, c credit (HTML), u source page, w/h pixel size when known."""
    import media; media.load()
    M=json.load(open(MACH_PATH,encoding='utf-8'))
    out={'node':{},'machine':{}}
    for kind,ids in (('node',[n['id'] for n in G['nodes']]),('machine',[m['id'] for m in M['machines']])):
        for i in ids:
            ps=media.pick('%s:%s'%(kind,i),n=1)
            if not ps or not ps[0].get('thumb'): continue
            a=ps[0]; d={'t':a['thumb'],'s':media.clean_text(a.get('story') or a.get('title') or ''),'c':media.credit_html(a),'u':a.get('source_page_url') or ''}
            try:
                if int(a.get('width') or 0) and int(a.get('height') or 0): d['w']=int(a['width']); d['h']=int(a['height'])
            except (TypeError,ValueError): pass
            out[kind][i]=d
    return out
def _oslug(m):
    """the slug of the machine's organisation page (organisation/<slug>.html), '' when the organisations register has none"""
    try:
        import orgs; return orgs.slug_for_machine(m) or ''
    except Exception: return ''
def mach_slim():
    """Per machine: id, name, org, family, path, status, status_date, q, u [units built, units in service] (the register's count of the
    type's physical instances, data/register/units.md; empty strings for a type without a count), layers {L:[[node,role,summary,ev_type,ev_url,ev_locator,verified],…]}
    (gap cells — node ids starting with ∅, not graph nodes — are left out of `layers`, listed in `gaps` {L:[[id,verified],…]}; the register's
    cell values `none` / `undisclosed` (schema of 26 Sep 2026) likewise in `na` {L:[[value,verified],…]}; both are counted in `ev`, so each
    carries its check and the card shows every mark its count counts — review R3, finding Q11, 16 Dec 2026),
    ev [verified,total], prof (the register's variant attributes: qubit type, gate mechanism, connectivity, control, control placement,
    readout); plus by_node restricted to graph nodes. Field order fixed, so the same input gives identical bytes."""
    if not os.path.exists(MACH_PATH): return {'machines':[],'by_node':{},'families':MACH_FAMILIES,'urls':MACH_URLS}
    M=json.load(open(MACH_PATH,encoding='utf-8'))
    import parties
    told={r['machine_id'] for r in parties.rows()}; names={}   # by: who made, owns, runs and hosts a machine, for those with a statement in data/register/machine-parties.csv; names: of these organisations
    out=[]
    for m in M['machines']:
        layers={}; gaps={}; na={}
        for L in [str(i) for i in range(1,11)]:
            cells=[]
            for c in m.get('layers',{}).get(L,[]):
                e=c.get('evidence') or {}
                if str(c['node']).startswith('∅'): gaps.setdefault(L,[]).append([c['node'],bool(e.get('verified'))]); continue
                if c.get('state') in ('none','undisclosed') or str(c['node']) in ('none','undisclosed'): na.setdefault(L,[]).append([str(c['node']),bool(e.get('verified'))]); continue
                cells.append([c['node'],c.get('role',''),c.get('summary',''),e.get('type',''),e.get('url',''),e.get('locator',''),bool(e.get('verified'))])
            if cells: layers[L]=cells
        ec=m.get('evidence_counts') or {}
        out.append({'id':m['id'],'name':m['name'],'org':m['org'],'oslug':_oslug(m),'family':m['family'],'path':m['map_path'],'status':m['status'],'status_date':m['status_date'],
                    'q':m.get('physical_qubits_num'),'u':[(m.get('units') or {}).get('built',''),(m.get('units') or {}).get('in_service','')],'layers':layers,'gaps':gaps,'na':na,'ev':[ec.get('verified',0),ec.get('total',0)],
                    'prof':[str((m.get('profile') or {}).get(k) or '') for k in ('qubit_type','gate_mechanism','connectivity','control','control_placement','readout')],
                    'refs':[[r['kind'],r['url'],r['title']] for r in (m.get('refs') or [])[:3]]})   # up to three attribution-verified links per machine
        if m['id'] in told:
            out[-1]['by']=[parties.holders(m['id'],k) for k in ('maker','owner','operator','site')]; names.update({o:parties.name(o) for l in out[-1]['by'] for o in l})
    by_node={k:{'primary':list(v.get('primary',[])),'alternate':list(v.get('alternate',[]))} for k,v in M['by_node'].items() if not str(k).startswith('∅')}
    import regvocab
    return {'machines':out,'names':dict(sorted(names.items())),'by_node':by_node,'families':MACH_FAMILIES,'urls':MACH_URLS,'t':regvocab.TABLES}   # t: the register's enumerations per language, {lang: table} (build/regvocab.py); a language without a table prints the register's English

MACH_PACK=((1,3,4,5),(0,1))   # the positions packed by mach_packed(): a layer cell's role, evidence type, source URL and locator; a reference's kind and URL
def mach_packed(M=None):
    """window.__MACH as the main page carries it: mach_slim() with the strings that repeat from cell to cell (MACH_PACK) replaced by
    their index in one list `strs`, in order of first appearance (machines, layers 1–10, cells, then the machine's refs), so the same
    input still gives identical bytes; MACH_UNPACK_JS, in the same script, puts the strings back before any other script runs, so every
    reader sees mach_slim() unchanged. Why: CloudFront compresses only objects of 1,000 to 10,000,000 bytes, and the Russian main page
    reached 10,016,242 bytes at e6c4b78 (17 Dec 2026), so it was served uncompressed; one source URL stood in its cells up to ten
    times. The packing takes ~120 KB off each language's main page."""
    M=mach_slim() if M is None else M
    S=[]; ix={}
    def put(x):
        if x not in ix: ix[x]=len(S); S.append(x)
        return ix[x]
    cpos,rpos=MACH_PACK
    out=[]
    for m in M['machines']:
        m=dict(m)
        m['layers']={L:[[put(v) if k in cpos else v for k,v in enumerate(c)] for c in cells] for L,cells in m['layers'].items()}
        m['refs']=[[put(v) if k in rpos else v for k,v in enumerate(r)] for r in m['refs']]
        out.append(m)
    P=dict(M); P['machines']=out
    if S: P['strs']=S
    return P
MACH_UNPACK_JS=('(function(M){var S=M&&M.strs;if(!S)return;delete M.strs;(M.machines||[]).forEach(function(m){var L=m.layers||{};'
                'for(var k in L)L[k].forEach(function(c){'+''.join('c[%d]=S[c[%d]];'%(i,i) for i in MACH_PACK[0])+'});'
                '(m.refs||[]).forEach(function(r){'+''.join('r[%d]=S[r[%d]];'%(i,i) for i in MACH_PACK[1])+'});});})(window.__MACH);')

# ---------- math: $...$ → HTML
GREEK={'Lambda':'Λ','lambda':'λ','mu':'µ','varepsilon':'ε','epsilon':'ε','kappa':'κ','alpha':'α','beta':'β','gamma':'γ','delta':'δ','Delta':'Δ','eta':'η','theta':'θ','sigma':'σ','pi':'π','tau':'τ','omega':'ω','Omega':'Ω','rho':'ρ','phi':'φ','chi':'χ','psi':'ψ','nu':'ν'}
SYM={'times':'×','sim':'∼','approx':'≈','le':'≤','ge':'≥','leq':'≤','geq':'≥','ll':'≪','gg':'≫','pm':'±','to':'→','rightarrow':'→','infty':'∞','propto':'∝','cdot':'·','diamond':'◇','rangle':'⟩','langle':'⟨','lvert':'|','rvert':'|','ast':'∗','circ':'∘','neq':'≠','ne':'≠','sqrt':'√','in':'∈','cup':'∪','cap':'∩','dots':'…','ldots':'…'}
def tex(s):
    s=s.replace('\\,',' ').replace('\\ ',' ').replace('\\;',' ')
    s=s.replace('\\%','%').replace('\\$','$').replace('\\_','_').replace('\\&','&amp;').replace('\\hbar','ℏ')   # escaped literals and ℏ
    s=re.sub(r'\\bar\s*([a-zA-Z])',lambda m:m.group(1)+'\u0304',s)
    s=re.sub(r'\\sqrt\{([^}]*)\}',lambda m:'√<span style="text-decoration:overline">'+m.group(1)+'</span>',s)
    s=re.sub(r'\\(text|mathrm)\{([^}]*)\}',lambda m:m.group(2),s)
    # sub/sup with braces or single char
    for _ in range(3):
        s=re.sub(r'\^\{([^{}]*)\}',lambda m:'<sup>'+m.group(1)+'</sup>',s)
        s=re.sub(r'_\{([^{}]*)\}',lambda m:'<sub>'+m.group(1)+'</sub>',s)
    s=re.sub(r'\^([A-Za-z0-9\-+])',lambda m:'<sup>'+m.group(1)+'</sup>',s)
    s=re.sub(r'_([A-Za-z0-9])',lambda m:'<sub>'+m.group(1)+'</sub>',s)
    s=re.sub(r'\\([A-Za-z]+)',lambda m:GREEK.get(m.group(1),SYM.get(m.group(1),m.group(0))),s)
    s=s.replace('{','').replace('}','')
    # `.m` is white-space:nowrap so a short formula never breaks. A few `$…$` runs in the reports are
    # long prose (currency amounts pair up into a false math span), and a nowrap span of that length
    # pushes the whole document sideways — mark those `long` so the stylesheet lets them wrap.
    s=s.replace('|','&#124;')   # a bar from \lvert inside a markdown table cell would split the cell
    plain=re.sub('<[^>]+>','',s)
    cls='m long' if len(plain)>50 else 'm'
    return '<span class="'+cls+'">'+s+'</span>'
# a math span opens at a `$` that is not a currency sign ("$10 B", "$1/qubit", "$14–17.6 B", "$/qubit") and closes at the next `$`;
# before 21 Sep 2026 a currency sign on the same line paired with the next formula's opener and swallowed the prose between
MATH=re.compile(r'(?<!\\)\$(?!\d[\d,.]*(?:\s|[BMk]\b|/|–|-|\)|$))(?!/)([^$\n]+?)(?<!\\)\$')
def premath(md):
    md=re.sub(r'\$\$(.+?)\$\$',lambda m:'<div class="m">'+tex(m.group(1))+'</div>',md,flags=re.S)
    md=MATH.sub(lambda m:tex(m.group(1)),md)
    return md.replace('\\$','$').replace('\\%','%')     # literal dollars and percents outside math

# ---------- markdown → html + structure
def convert(md,lang):
    P=lang+'-'
    md=premath(md)
    h=markdown.markdown(md,extensions=['tables','sane_lists'])
    # wrap tables
    h=re.sub(r'<table>',r'<div class="tbl"><table>',h); h=h.replace('</table>','</table></div>')
    # headings: ids and numbering
    # heading ids follow the printed section number (en-s7, en-s7-2), so they survive an inserted chapter and can be linked to;
    # the two unnumbered h2 are the subtitle (stripped below) and "About the atlas" (id en-s-about). Before 20 Sep 2026 the ids
    # carried a running counter that shifted whenever a heading was added, which broke every hard-coded anchor.
    toc=[]; k=0; j=0
    def h2(m):
        nonlocal k,j; k+=1; j=0; txt=m.group(m.lastindex); mm=re.match(r'(\d+)\.\s+(.*)',txt)
        num,title=(mm.group(1),mm.group(2)) if mm else ('',txt)
        hid=f'{P}s{num}' if num else (f'{P}s-subtitle' if k==1 else f'{P}s-about')
        toc.append((hid,num,re.sub('<[^>]+>','',title),2))
        return f'<h2 id="{hid}">'+(f'<span class="num">{num}</span>' if num else '')+f'{title}</h2>'
    def h3(m):
        nonlocal k,j; j+=1; txt=m.group(m.lastindex); mm=re.match(r'(\d+)\.(\d+)\s+(.*)',txt)
        num,title=(mm.group(1)+'.'+mm.group(2),mm.group(3)) if mm else ('',txt)
        hid=f'{P}s{mm.group(1)}-{mm.group(2)}' if mm else f'{P}s-x{j}'
        toc.append((hid,num,re.sub('<[^>]+>','',title),3))
        return f'<h3 id="{hid}">{txt}</h3>'
    # h2 and h3 in one pass, so the toc keeps document order (two passes listed every h3 after the last h2 — the 7.x/8.x entries
    # sat under 9 in the contents panel; the editor, 29 Sep 2026)
    h=re.sub(r'<h([23])>(.*?)</h\1>',lambda m: h2(m) if m.group(1)=='2' else h3(m),h)
    # h4 "8.3.k …" headings get ids too (en-s8-3-4), so the architecture record pages can find their narrative (29 Sep 2026)
    h=re.sub(r'<h4>((\d+)\.(\d+)\.(\d+)\s.*?)</h4>',lambda m: f'<h4 id="{P}s{m.group(2)}-{m.group(3)}-{m.group(4)}">{m.group(1)}</h4>',h)
    # the first h2 (subtitle line) is actually the subtitle: strip the first h1/h2 pair
    h=re.sub(r'<h1>.*?</h1>\s*','',h,count=1,flags=re.S)
    h=re.sub(r'<h2 id="'+P+r's-subtitle">.*?</h2>\s*','',h,count=1,flags=re.S); toc=[t for t in toc if t[0]!=P+'s-subtitle']
    # fold big tables in §8 (node table, edge lists) and §9 sources
    def fold(h,heading_regex,label):
        m=re.search(heading_regex,h)
        if not m: return h
        start=m.end(); t=h.find('<div class="tbl">',start); e=h.find('</div>',t)+6
        return h[:t]+f'<details class="fold big-table"><summary>{label}</summary>'+h[t:e]+'</details>'+h[e:]
    # target the headings by their printed number: the h3 ids carry a running counter, so id-based matching folded §1.2 and §3.1 instead of §7.2 and §7.9 (found 17 Sep 2026)
    h=fold(h,r'<h3 id="[^"]+">7\.2 [^<]*</h3>',pick(lang,('The technologies and their seven attributes','Технологии и их семь атрибутов','הטכנולוגיות ושבע התכונות שלהן')))     # one language per label since 27 Sep 2026; the table's title since its number (20261123-2): the fold's summary is its caption
    h=fold(h,r'<h3 id="[^"]+">7\.11 [^<]*</h3>',pick(lang,('Show records','Показать рекорды','הצג את הרשומות')))
    # the §7 edge lists fold under their bold caption, whichever language the markdown is in (a page may carry another language's text
    # until its own report exists — the Hebrew page reads report_EN.md, 29 Sep 2026)
    for lbl in [x for L in LANGS for x in EDGE_LABELS.get(L,[])]:
        h=fold(h,re.escape(lbl),re.sub('<[^>]+>','',lbl))
    h=re.sub(r'\bfig81t-(?:%s)\b'%'|'.join(LANGS),'fig81t-'+lang,h)   # Figure 8.1's title id carries the page's language, not the markdown's
    h=polish(h,lang)
    h=re.sub(r'(<h2 id="'+P+r's0">.*?</h2>\s*(?:<p>.*?</p>\s*)*)<ol>',lambda m:m.group(1)+'<ol class="es">',h,count=1,flags=re.S)   # the executive summary's list is justified
    return h,toc

EDGE_LABELS={'en':['<strong>dependencies — B is needed by A (the table lists A, then B)</strong>','<strong>alternatives (within layer)</strong>','<strong>conflicts</strong>','<strong>transfers (node → additional architectures)</strong>','<strong>defines (node → output; every row carries a source, a date and a number)</strong>'],
             'ru':['<strong>зависимости — «B» требуется технологии «A» (в таблице сначала A, затем B)</strong>','<strong>альтернативы (внутри слоя)</strong>','<strong>конфликтует</strong>','<strong>переносится (узел → дополнительные архитектуры)</strong>','<strong>определяет (узел → выход; каждая строка несёт источник, дату и число)</strong>'],
             'he':['<strong>תלויות — B נחוצה ל-A (בטבלה מופיעה A תחילה, ואחריה B)</strong>','<strong>חלופות (בתוך שכבה)</strong>','<strong>מתנגש</strong>','<strong>מגדיר (צומת ← פלט; כל שורה נושאת מקור, תאריך ומספר)</strong>']}   # a language's captions of the §7 edge lists (the report's own words; a translation adds its list)
# ---------- reader-facing polish (21 Sep 2026, the editor's review): labelled lists, definition-style items, and every
# reference made clickable — source codes [S1] to their entry in §9, §x.y to the heading, Figure/Table x.y to the figure or the
# section, hypotheses H1–H8 and forecast rows F1a–F6 to their anchors in §8. Text nodes only: never inside links, code, headings,
# scripts or SVG.
SKIP_TAGS={'a','code','pre','script','style','h1','h2','h3','nav','svg','title','summary'}
def map_text(h,fn):
    """apply fn to the text nodes of h that lie outside SKIP_TAGS elements and outside any element carrying data-nohint"""
    out=[]; stack=[]   # (tag name, skipping?)
    for tok in re.split(r'(<[^>]+>)',h):
        if tok.startswith('<'):
            out.append(tok); m=re.match(r'<(/?)([a-zA-Z0-9]+)',tok)
            if m and not tok.endswith('/>'):
                closing,name=m.group(1),m.group(2).lower()
                if closing:
                    for k in range(len(stack)-1,-1,-1):
                        if stack[k][0]==name: del stack[k]; break
                else: stack.append((name,name in SKIP_TAGS or 'data-nohint' in tok))
        else: out.append(tok if any(f for _,f in stack) else fn(tok))
    return ''.join(out)
# paragraphs that themselves define terms carry no hints (the definition is the text); the "Why" paragraph of About is narrative
NOHINT_OPENERS=['Terms used in this chapter','Термины этой главы','Two scores are given where they differ','Там, где оценки расходятся',
                'Each column is a score','Каждый столбец — оценка','כל עמודה היא ציון',   # §1.2's paragraph after the table opens so since QM-029 (24 Nov 2026)
                'Legend:','Легенда:','Nodes are technologies, not platforms','Узлы — технологии, а не платформы','Seven attributes per node','Семь атрибутов узла','Four edge types','Четыре типа рёбер',
                'Clock is not an attribute','Такт — не атрибут','Crossing test','Тест на пересечение','An evidence cell','Ячейка свидетельств',
                'מונחים בפרק זה','היכן שהציונים נבדלים, ניתנים שניים','מקרא:','הצמתים הם טכנולוגיות, לא פלטפורמות','שבע תכונות לכל צומת','ארבעה סוגי קשתות',
                'השעון אינו תכונה','מבחן החצייה']
def mark_nohint(h):
    def rep(m):
        plain=html_mod.unescape(re.sub(r'<[^>]+>','',m.group(2))).strip()
        return m.group(0) if not any(plain.startswith(o) for o in NOHINT_OPENERS) else '<p data-nohint="1"'+m.group(1)+'>'+m.group(2)+'</p>'
    return re.sub(r'<p((?: [^>]*)?)>(.*?)</p>',rep,h,flags=re.S)
CITE=re.compile(r'\[([A-Z]{1,2}\d{1,3})\]')
CITE_RUN=re.compile(r'\[[A-Z]{1,2}\d{1,3}\](?:(?:,?\s?|\s?[–-]\s?)\[[A-Z]{1,2}\d{1,3}\])*')   # [S3][S4], [S3], [S4], [X1]–[X4]
REFS=None
def refs():
    """The canonical bibliography (build/sources.py): codes → works, IEEE numbers by first citation in the English text."""
    global REFS
    if REFS is None:
        import sources
        REFS=sources.build()
    return REFS
def expand_codes(run):
    """the codes of a citation run; a range of codes [X1]–[X4] expands to X1, X2, X3, X4"""
    out=[]
    for m in re.finditer(r'\[([A-Z]{1,2})(\d{1,3})\](\s?[–-]\s?\[([A-Z]{1,2})(\d{1,3})\])?',run):
        if m.group(3) and m.group(4)==m.group(1) and int(m.group(5))>int(m.group(2)):
            out+=[m.group(1)+str(k) for k in range(int(m.group(2)),int(m.group(5))+1)]
        else:
            out.append(m.group(1)+m.group(2))
            if m.group(3): out.append(m.group(4)+m.group(5))
    return out
def polish(h,lang):
    P=lang+'-'
    h=mark_nohint(h)
    # 1. lists: "(a) …"/"(i) …" items carry their label as a hanging tag; "**Term** — text" items put the term on its own line
    h=re.sub(r'<li>\(([a-z]|[ivx]+)\)\s',lambda m:'<li class="lbl"><span class="lb">('+m.group(1)+')</span> ',h)
    h=re.sub(r'<li>(<p>)?<strong>([^<]{3,120})</strong>\s?—\s(\S)',lambda m:'<li class="def">'+(m.group(1) or '')+'<strong>'+m.group(2)+'</strong>'+m.group(3).upper(),h)
    # 2. §9 is generated (23 Sep 2026, the editor's review): the markdown's register (code → URLs) is replaced by the IEEE list of
    #    build/sources.py — one numbered entry per work, numbered by first citation in the English text, ids by code — followed by
    #    the register's closing note(s); anchors for hypotheses and forecast rows in §8, Figure 8.1
    i9=h.find(f'<h2 id="{P}s9">'); i8=h.find(f'<h2 id="{P}s8">')
    srcs=set()
    if i9>0:
        import sources
        order,works,alias,num,_=refs()
        e=h.find('</h2>',i9)+5; body=h[e:]
        keep=[p for p in re.findall(r'<p>.*?</p>',body,flags=re.S) if not CITE.search(p) and not re.search(r'End of (?:the )?\w+ edition|Конец \w+ издания',p)]
        import worknum
        _nlist=len({n for c in order for n in num[c] if n}); _nall=len(worknum.load()['works'])
        _rn=(f'A number stands for one work throughout the Atlas — here, in every technology brief and in later editions. This list holds all {_nall:,} works the Atlas cites, in that shared numbering. The report cites {_nlist:,} of them; the others entered through the technology briefs, which repeat their own entries under their text. Online sources were accessed in September 2026.',
             f'Номер обозначает одну работу во всём Атласе — здесь, в каждом обзоре по технологии и в последующих изданиях. В этом списке — все {_nall} работ, на которые ссылается Атлас, в общей нумерации. Отчёт ссылается на {_nlist} из них; остальные вошли через обзоры по технологиям, которые повторяют свои записи под своим текстом. Онлайн-источники просмотрены в сентябре 2026 г.',
             f'מספר מציין עבודה אחת בכל האטלס — כאן, בכל תקציר טכנולוגיה ובמהדורות הבאות. רשימה זו כוללת את כל {_nall:,} העבודות שהאטלס מצטט, במספור המשותף הזה. הדוח מצטט {_nlist:,} מהן; האחרות נכנסו דרך תקצירי הטכנולוגיות, וכל תקציר מביא את הפריטים שלו גם מתחת לטקסט שלו. המקורות המקוונים אוחזרו בספטמבר 2026.')
        note='<p class="refnote"%s>%s</p>'%(fb_attrs(lang,not LG.has(lang,_rn)),pick(lang,_rn))
        # the briefs' works (numbers after the report's) join the list, so every permanent number resolves here (the editor, 29 Sep 2026)
        import brief_refs as _brf
        _db=_brf.load(); _rep={n for c in order for n in num[c] if n}; _extra={}
        for _key in _db['works']:
            _n=_brf.number_of(_key,_db)
            if not _n or _n in _rep or _n in _extra: continue
            _rec=_brf.record_of(_key,_db); _eh=_brf.entry_html(_rec)
            if _rec.get('kind')=='report' and _rec.get('section'):   # the Atlas's own section as an internal link (a self-citation carries no DOI)
                _sec=re.sub(r'[^\d.]','',_rec['section']); _eh=re.sub(r'§(\d+(?:\.\d+)*)\.?$',lambda m:'<a class="xref" href="#%ss%s">§%s</a>.'%(P,m.group(1).replace('.','-'),m.group(1)),_eh)
            _extra[_n]='<li id="%ssrc-w%d" value="%d"><span class="src">[%d]</span> <span class="ref">%s</span></li>'%(P,_n,_n,_n,_eh)
        _brf.worknum.flush()
        _list=sources.render_list(lang,order,works,num)
        if _extra:
            _rows=re.findall(r'<li id="[^"]+" value="(\d+)">.*?</li>',_list,flags=re.S)
            _all=sorted([(int(m.group(1)),m.group(0)) for m in re.finditer(r'<li id="[^"]+" value="(\d+)">.*?</li>',_list,flags=re.S)]+list(_extra.items()))
            _list='<ol class="refs" data-nohint="1">\n'+'\n'.join(r for _,r in _all)+'\n</ol>'
        h=h[:e]+'\n'+note+'\n'+_list+'\n'+'\n'.join(keep)+'\n'
        srcs=set(num)
    h=re.sub(r'<p><strong>(H[1-8]) — ',lambda m:f'<p id="{P}{m.group(1).lower()}"><strong>{m.group(1)} — ',h)
    h=re.sub(r'<td>(F[1-6][abc]?)</td>',lambda m:f'<td><a class="src" id="{P}{m.group(1).lower()}">{m.group(1)}</a></td>',h)   # an anchor, not a link (never self-linked)
    h=h.replace('<figure class="fig81">',f'<figure class="fig81" id="{P}fig8-1">')
    ids=set(re.findall(r' id="([^"]+)"',h))
    # 3. links in the text
    def link(t,in_ch8):
        def cite(m):
            codes=expand_codes(m.group(0))
            if not codes or not all(c in srcs for c in codes): return m.group(0)
            import sources
            order,works,alias,num,_=refs()
            return sources.cite_html(codes,lang,works,num,order)
        t=CITE_RUN.sub(cite,t)
        def sec(m):
            a,b=m.group(1),m.group(2); tid=f'{P}s{a}'+(f'-{b}' if b else '')
            return f'<a class="xref" href="#{tid}">{m.group(0)}</a>' if tid in ids else m.group(0)
        t=re.sub(r'(?<!CFR )§(\d+)(?:\.(\d+))?',sec,t)
        def figtab(m):
            word,a,b=m.group(1),m.group(2),m.group(3); low=word.lower()
            tid=f'{P}fig{a}-{b}' if (low in ('figure','рисунок','рис.','fig.') or low.endswith('איור')) else f'{P}s{a}-{b}'
            return f'<a class="xref" href="#{tid}">{m.group(0)}</a>' if tid in ids else m.group(0)
        # Hebrew (29 Sep 2026): איור / טבלה, with a joined prefix letter (באיור, בטבלה, לטבלה, והטבלה …)
        t=re.sub(r'\b(Figure|Fig\.|Table|Рисунок|Рис\.|Таблица|табл\.|[ובלמשה]{0,2}(?:איור|טבלה))\s(\d)\.(\d+)\b',figtab,t)
        # hypotheses and forecast rows: after a §8.x reference anywhere; bare tokens only inside the chapter itself
        # (outside it, H1/H2 are half-years and Quantinuum machines)
        def hf(m):
            c=m.group(0); tid=f'{P}{c.lower()}'; return f'<a class="xref" href="#{tid}">{c}</a>' if tid in ids else c
        t=re.sub(r'(§8\.\d</a>,\s*)((?:[HF]\d[abc]?(?:,\s*|\s*(?:and|и)\s*|\s*ו[-־]?)?)+)',lambda m:m.group(1)+re.sub(r'\b[HF]\d[abc]?\b',hf,m.group(2)),t)
        if in_ch8:
            t=re.sub(r'(?<![\w/\-–])(?<!Quantinuum )(?<!Model )([HF][1-8][abc]?)(?![\w/\-–])(?! — )',lambda m:hf(m),t)   # not the label itself ("H1 — …")
        return t
    if i8>0 and i9>i8:
        h=map_text(h[:i8],lambda t:link(t,False))+map_text(h[i8:i9],lambda t:link(t,True))+map_text(h[i9:],lambda t:link(t,False))
    else:
        h=map_text(h,lambda t:link(t,False))
    h=score_tips(h,lang)
    h=tooltips(h,lang)
    return h

# ---------- tooltips (21 Sep 2026): the map's own terms and codes, and the field's abbreviations, explained where they stand.
# data/glossary-own.json (the report's own definitions) and data/glossary-field.json (standard expansions). Codes, marks and
# goal ids get a tooltip at every occurrence; words at their first occurrence in each section (h2/h3), so a reader who lands
# anywhere finds the term explained within the section. Text nodes only; never inside links, code, headings, SVG or math.
GLOSSARY=None
def glossary():
    global GLOSSARY
    if GLOSSARY is None:
        GLOSSARY=[]
        for fn in ('glossary-own.json','glossary-field.json'):
            part=json.load(open(os.path.join(ROOT,'data',fn),encoding='utf-8'))
            for e in part: e['own']=(fn=='glossary-own.json')   # the map's own terms are hinted in the report, not in the briefs
            GLOSSARY+=part
        for e in GLOSSARY:
            if e['id'] in ('notation-lambda','notation-code-distance'): e['scope']='first'   # notation: once per section is enough
            for L in LANGS:   # the definitions name the data's counts through the same placeholders as the report (27 Sep 2026: a tooltip said 14 architectures, 136 machines)
                if '{{' in (e.get(L) or ''): e[L]=report_numbers(e[L],L)
                for v in e.get('variants') or []:
                    if '{{' in v.get(L,''): v[L]=report_numbers(v[L],L)
    return GLOSSARY
def tips_dict():
    """the hints' texts per language (window.__TIPS: a main page carries its own language's, tips_page; a record page all of them, assets/tips.js);
    an entry without a language's text is absent there — the page then shows the English text (GTIP_JS), and a Hebrew page carries a hint
    only where the entry has Hebrew forms (tooltips)"""
    d={L:{} for L in LANGS}
    for e in glossary():
        for L in LANGS:
            if e.get(L): d[L][e['id']]=e[L]
            for k,v in enumerate(e.get('variants') or []):
                if v.get(L): d[L][e['id']+'@'+str(k)]=v[L]
    return d
def tips_page(pl):
    """window.__TIPS as the main page of language pl carries it (29 Dec 2026): its own language's hints in full and, of the English ones, only
    those its own language lacks (GTIP_JS falls back to English). Every other language's hints travel with that language's fragment
    (dist/lang/<L>.js, written with the fragments in main()): the three languages' hints were 194 KB of the Russian page, which stood 7 KB
    under the 10,000,000 bytes up to which CloudFront compresses an object. Until a fragment has arrived, LANG_JS lets a hint of its
    language show this page's text. The record pages keep all languages in one shared file (assets/tips.js, build/pages.py)."""
    d=tips_dict(); out={pl:d[pl]}
    miss={k:v for k,v in d['en'].items() if k not in d[pl]} if pl!='en' else {}
    if miss: out['en']=miss
    return out
# The long texts of the graph (2 Jan 2027): a technology's description and its state of the art, the price and the mitigation of a conflict.
# The main page of language pl carries them in its own language (in English where that language has none); another language's come with its
# fragment (dist/lang/<L>.js sets window.__GTEXT[L]; LANG_JS puts them into window.__GRAPH) and until then the cards show this page's text.
# In three languages they were 244 KB of every main page; the Russian one stood 20 KB under the 10,000,000 bytes up to which CloudFront
# compresses an object.
GTEXT_NODE=('desc','attrs'); GTEXT_EDGE=('price','mitig')
def graph_page(pl):
    own=lambda o:({pl:o[pl]} if o.get(pl) else {'en':o['en']}) if isinstance(o,dict) and o.get('en') is not None else o
    return dict(G,nodes=[dict(n,**{k:own(n[k]) for k in GTEXT_NODE if n.get(k)}) for n in G['nodes']],
                edges=[dict(e,**{k:own(e[k]) for k in GTEXT_EDGE if e.get(k)}) for e in G['edges']])
def graph_text(L):
    """{n: {technology id: [description, state of the art]}, e: [[price, mitigation] of every edge that has a price, in the order of the edges]}"""
    return {'n':{n['id']:[(n.get(k) or {}).get(L) for k in GTEXT_NODE] for n in G['nodes']},
            'e':[[(e.get(k) or {}).get(L) for k in GTEXT_EDGE] for e in G['edges'] if e.get('price')]}
def _gforms(e,L): return e.get('match' if L=='en' else 'match_'+L) or []   # the words a hint is attached to, in the text's language
def _grx(e,L): return e.get('re' if L=='en' else 're_'+L)
def variant_key(e,secnum):
    # a variant applies to sections before its "until" (About and §0 count as 0): the reader has not yet met the definition
    for k,v in enumerate(e.get('variants') or []):
        try:
            if secnum<float(v.get('until','0')): return e['id']+'@'+str(k)
        except ValueError: pass
    return e['id']
def _term_re(forms):
    alts=[]
    for f in forms:
        f=f.strip()
        if not f: continue
        esc=re.escape(f)
        if f[0].isalpha() and f[0].islower(): esc='['+f[0]+f[0].upper()+']'+re.escape(f[1:])   # sentence-initial capital
        # a Latin term after a Hebrew one-letter prefix and a hyphen (ב-QEC, ל-Willow, ה-transmon) is still the term (29 Sep 2026)
        left=(r'(?:(?<![\w\-])|(?<=[בלהומשכ]-))' if f[0].isalnum() else ''); right=r'(?![\w\-])' if f[-1].isalnum() else ''
        alts.append(left+esc+right)
    return '|'.join(alts)
def tooltips(h,lang,briefs=False):
    G_=glossary(); items=[]   # (entry, own regex, alternatives)
    for e in G_:
        if briefs and e.get('own') and not e.get('briefs'): continue   # a brief is a stand-alone article: field terms and the evidence codes only
        forms=_gforms(e,lang)   # a language's own forms only: an entry without them gets no hint there (never another language's)
        rx=_grx(e,lang)
        body=rx if rx else _term_re(forms)   # a regex replaces the plain forms (it carries the context rules)
        if not body: continue
        items.append((e,re.compile(body),body))
    if not items: return h
    # one combined regex, longer forms first so "path instance" beats "path"; the entry is identified by a full match afterwards
    items.sort(key=lambda x:-max(len(f) for f in (_gforms(x[0],lang) or ['']) ) )
    comb=re.compile('|'.join('(?:'+b+')' for _,_,b in items))
    def entry_of(txt):
        for e,rx,_ in items:
            if rx.fullmatch(txt): return e
        return None
    def process(segment):
        seen=set(); mh=re.match(r'<h[23] id="(?:%s)-s(\d+)(?:-(\d+))?"'%'|'.join(LANGS),segment)
        secnum=float(mh.group(1)+'.'+(mh.group(2) or '0')) if mh else 0.0
        major=str(int(secnum))
        for e,_,_ in items:                       # entries confined to some sections ("only") are marked seen elsewhere
            if e.get('only') and major not in e['only']: seen.add(e['id'])
        def wrap(e,txt): return '<span class="tt" data-t="'+variant_key(e,secnum)+'">'+txt+'</span>'   # the text comes from window.__TIPS[lang][key]
        def fn(t):
            if not t.strip(): return t
            out=[]; pos=0
            while True:
                m=comb.search(t,pos)
                while m:
                    e=entry_of(m.group(0))
                    if e and not (e['id'] in seen and (e['scope']=='first' or e.get('only'))): break
                    m=comb.search(t,m.start()+1)
                if not m: out.append(t[pos:]); break
                out.append(t[pos:m.start()]); out.append(wrap(e,m.group(0))); pos=m.end()
                if e['scope']=='first': seen.add(e['id'])
            return ''.join(out)
        return map_text(segment,fn)
    parts=re.split(r'(?=<h[23] id=")',h)
    return ''.join(process(pt) for pt in parts)
# §3.1: the axis letters and the scores explained from the §1.2 table itself (what the axis measures and its 5/3/1 anchors)
def score_tips(h,lang):
    P=lang+'-'; i12=h.find(f'<h3 id="{P}s1-2">'); i31=h.find(f'<h3 id="{P}s3-1">')
    if i12<0 or i31<0: return h
    seg=h[i12:]; tbl=seg[seg.find('<table>'):seg.find('</table>')]
    axes={}
    for row in re.findall(r'<tr>(.*?)</tr>',tbl,flags=re.S):
        cells=[html_mod.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',row,flags=re.S)]
        if len(cells) in (5,7) and re.match(r'[A-F]\.',cells[0]): axes[cells[0][0]]=cells
    if len(axes)!=6: return h
    tr=lambda *x: pick(lang,x)   # the tip's words in the page's language (a missing language reads English)
    def desc(L):
        a=axes[L]
        if len(a)==7: anch=f'5 = {a[2]}; 4 = {a[3]}; 3 = {a[4]}; 2 = {a[5]}; 1 = {a[6]}'   # the intermediate anchors were added on 26 Sep 2026 (Codex review, item 5)
        else: anch=f'5 = {a[2]}; 3 = {a[3]}; 1 = {a[4]}'
        return f'{a[0]} — {a[1]}. '+tr('Anchors: ','Опорные значения: ','ערכי עוגן: ')+anch
    j=h.find('</table>',i31); t31=h[i31:j]
    def th(m):
        L=m.group(2); return m.group(1)+'<span class="tt" data-tip="'+html_mod.escape(desc(L),quote=True)+'">'+L+m.group(3)+'</span></th>'
    t31=re.sub(r'(<th[^>]*>)([A-F])( [^<]+)</th>',th,t31)
    # the maturity index is two sums (the editor's decision D6-4, 9 Oct 2026): A–D, the scores the anchors fix, and E–F, the judgement scores
    mi_ad=tr('A–D — the sum of the four scores the anchors of §1.2 fix from measured figures and demonstrations (20 at most): how much of the fault-tolerance stack has been shown to work, not how useful the platform is',
             'A–D — сумма четырёх оценок, которые якоря §1.2 задают по измеренным цифрам и демонстрациям (не более 20): какая часть стека отказоустойчивости показана в работе, а не полезность платформы',
             'A–D — סכום ארבעת הציונים שהעוגנים של §1.2 קובעים לפי נתונים מדודים והדגמות (20 לכל היותר): איזה חלק ממחסנית הסבילות לתקלות הוכח כפועל, לא עד כמה הפלטפורמה שימושית')
    mi_ef=tr('E–F — the sum of the two judgement scores, scaling path and roadmap credibility (10 at most)',
             'E–F — сумма двух оценок-суждений: путь масштабирования и правдоподобие дорожной карты (не более 10)',
             'E–F — סכום שני ציוני השיפוט: נתיב ההגדלה ואמינות מפת הדרכים (10 לכל היותר)')
    def _mi(m):
        tip=mi_ad if m.group(2).startswith('A–D') else mi_ef
        return '<th'+m.group(1)+'><strong><span class="tt" data-tip="'+html_mod.escape(tip,quote=True)+'">'+m.group(2)+'</span></strong></th>'
    t31=re.sub(r'<th([^>]*)><strong>([^<]+)</strong></th>',_mi,t31)
    letters='ABCDEF'
    def row(m):
        cells=re.findall(r'<td[^>]*>.*?</td>',m.group(0),flags=re.S)
        if len(cells)!=9: return m.group(0)   # platform, A–F, the A–D sum, the E–F sum
        out=[cells[0]]
        for k,c in enumerate(cells[1:7]):
            L=letters[k]; inner=re.sub(r'^<td[^>]*>|</td>$','',c); txt=html_mod.unescape(re.sub(r'<[^>]+>','',inner)).strip()
            if re.fullmatch(r'\d',txt): tip=tr(f'{axes[L][0]} — {txt} of 5. Measures: ',f'{axes[L][0]} — {txt} из 5. Измеряет: ',f'{axes[L][0]} — {txt} מתוך 5. מודד: ')+desc(L).split(' — ',1)[1]
            elif txt.startswith('('): tip=tr(f'{axes[L][0]}: {txt[1:-1]} — the architecture\'s value by design, not a demonstrated one',f'{axes[L][0]}: {txt[1:-1]} — значение по замыслу архитектуры, не продемонстрированное',f'{axes[L][0]}: {txt[1:-1]} — ערך הארכיטקטורה לפי התכנון, לא ערך שהודגם')
            elif txt=='n/a': tip=tr(f'{axes[L][0]}: not applicable — annealers run no gate-model error correction, so the axis has no meaning for them',f'{axes[L][0]}: неприменимо — отжигатели не выполняют коррекцию ошибок вентильной модели, ось для них не имеет смысла',f'{axes[L][0]}: לא ישים — מחשבי הרפיה אינם מריצים תיקון שגיאות של מודל השערים, ולכן לציר אין משמעות עבורם')
            elif txt in ('—','-'): tip=tr(f'{axes[L][0]}: nothing to score yet',f'{axes[L][0]}: оценивать пока нечего',f'{axes[L][0]}: עדיין אין מה לדרג')
            else: out.append(c); continue
            out.append(c[:c.find('>')+1]+'<span class="tt" data-tip="'+html_mod.escape(tip,quote=True)+'">'+inner+'</span></td>')
        out+=cells[7:9]
        return '<tr>\n'+'\n'.join(out)+'\n</tr>'
    t31=re.sub(r'<tr>\s*<td>.*?</tr>',row,t31,flags=re.S)
    return h[:i31]+t31+h[j:]

# ---------- brief markdown (same TeX + markdown machinery, line breaks kept)
def brief_md2html(md):
    # ensure a blank line before a list that directly follows a paragraph line (CommonMark needs it)
    lines=md.split('\n'); out=[]
    for i,l in enumerate(lines):
        if re.match(r'^\s*[-*] ',l) and i>0 and lines[i-1].strip() and not re.match(r'^\s*[-*] |^\s*\d+\. |^\|',lines[i-1]):
            out.append('')
        out.append(l)
    md='\n'.join(out)
    # bare E_J / E_C style subscripts outside math → HTML subscripts
    md=re.sub(r'(?<![\w$\\`/])([A-ZΦΩ])_([A-Za-z0-9]{1,2})(?![\w{_])',lambda m:m.group(1)+'<sub>'+m.group(2)+'</sub>',md)
    return markdown.markdown(premath(md),extensions=['tables','sane_lists','nl2br'])

# insert map section after §0 (before <h2 id="en-s1">, section 1)
def insert_after_section(h,sec_id,block):
    i=h.find(f'<h2 id="{sec_id}">'); return h[:i]+block+h[i:]

# ---------- radars for §3.1
SCORES_META=[(('Superconducting','Сверхпроводники','מעגלים מוליכי-על'),'SC'),(('Neutral atoms','Нейтральные атомы','אטומים ניטרליים'),'ATOM'),(('Trapped ions','Ионы','יונים לכודים'),'ION'),(('Bosonic (cat/GKP/dual-rail)','Бозонные (кошачьи/GKP/двухрельсовые)','בוזוניים'),'SC'),(('Spin qubits (Si/Ge)','Спиновые кубиты','קיוביטי ספין'),'SPIN'),(('Photonic','Фотоника','פוטוניקה'),'PHOTON'),(('Topological','Топологические','טופולוגי'),'TOPO')]   # (names per language, family); the English name finds the §3.1 row
def scores_from_report():
    """the §3.1 scores read from report_EN.md (the radars were hard-coded until 26 Sep 2026 and drifted from the table): row label → six scores; a
    '(4 design)' cell reads as its number, '—' as 0"""
    t=open(os.path.join(ROOT,'report','report_EN.md'),encoding='utf-8').read(); i=t.find('### 3.1'); j=t.find('### 3.2',i); seg=t[i:j]
    out={}
    for line in seg.split('\n'):
        if not line.startswith('| ') or line.startswith('| Platform') or line.startswith('|---'): continue
        cells=[c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells)<8: continue
        vals=[]
        for c in cells[1:7]:
            m=re.search(r'\d',c.replace('*','')); vals.append(int(m.group(0)) if m else 0)
        out[cells[0].replace('*','').strip()]=vals
    return out
def SCORES():
    sc=scores_from_report(); res=[]
    for names,f in SCORES_META:
        n=names[0]; key=next((k for k in sc if k.startswith(n.split(' (')[0])),None)
        if key is None: raise SystemExit('§3.1 scores: no row for '+n)
        res.append(((n.split(' (')[0],)+tuple(names[1:]),f,sc[key]))
    return res
AXL=['A','B','C','D','E','F']
import math
def radar(name,fam,vals):
    cx=cy=70; R=52; pts=[]
    for i,v in enumerate(vals):
        a=-math.pi/2+i*2*math.pi/6; r=R*v/5; pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    grid=''.join(f'<polygon points="{" ".join(f"{cx+R*g/5*math.cos(-math.pi/2+i*2*math.pi/6):.1f},{cy+R*g/5*math.sin(-math.pi/2+i*2*math.pi/6):.1f}" for i in range(6))}" fill="none" stroke="var(--rule)" stroke-width="1"/>' for g in (1,2,3,4,5))
    spokes=''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx+R*math.cos(-math.pi/2+i*2*math.pi/6):.1f}" y2="{cy+R*math.sin(-math.pi/2+i*2*math.pi/6):.1f}" stroke="var(--rule)"/>' for i in range(6))
    labels=''.join(f'<text x="{cx+(R+11)*math.cos(-math.pi/2+i*2*math.pi/6):.1f}" y="{cy+(R+11)*math.sin(-math.pi/2+i*2*math.pi/6)+3.5:.1f}" text-anchor="middle" font-size="10" fill="var(--muted)" font-family="JetBrains Mono,monospace">{AXL[i]}</text>' for i in range(6))
    poly=f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="var(--{fam.lower()})" fill-opacity=".28" stroke="var(--{fam.lower()})" stroke-width="2"/>'
    dots=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="var(--{fam.lower()})"/>' for x,y in pts)
    return f'<svg viewBox="0 0 140 140" role="img" aria-label="{name} profile A–F">{grid}{spokes}{labels}{poly}{dots}</svg>'
def radars_block(lang):
    cap=pick(lang,{'en':'Profiles by axis (A channel · B clock · C scale · D FT progress · E scaling path · F roadmap credibility). The shape is the information: superconducting is round, ions are tall on A and short on B, atoms mirror ions on C/D, bosonic and photonic are B-only spikes.','ru':'Профили по осям (A канал · B такт · C масштаб · D прогресс к отказоустойчивости · E путь масштабирования · F правдоподобие карты). Информация — в форме: сверхпроводники круглые, ионы высокие по A и низкие по B, атомы зеркалят ионы по C/D, бозонные и фотоника — пики только по B.','he':'פרופילים לפי ציר (A ערוץ · B שעון · C קנה מידה · D התקדמות בסבילות לתקלות · E נתיב ההגדלה · F אמינות מפת הדרכים). הצורה היא המידע: המעגלים מוליכי-העל עגולים, היונים גבוהים ב-A ונמוכים ב-B, האטומים הם תמונת ראי של היונים ב-C/D, והבוזוניים והפוטוניקה הם חודים ב-B בלבד.'})
    cards=''.join(f'<div class="radar">{radar(pick(lang,names),f,v)}<div class="cap"><b>{pick(lang,names)}</b> · {sum(v)}</div></div>' for names,f,v in SCORES())
    return f'<div class="radars">{cards}</div><p class="figcap">{cap}</p>'
def glossary_html(lang):
    """The tooltip dictionary as a browsable Glossary at the end of About (27 Sep 2026: 178 definitions existed only on hover, which a phone
    cannot show): the Atlas's own terms first, then the field's terms and abbreviations, each alphabetical in the page's language."""
    L=lang; own=[e for e in glossary() if e['own']]; fld=[e for e in glossary() if not e['own']]
    def label(e):
        own_=e.get(L) and _gforms(e,L); m=(_gforms(e,L) if own_ else e.get('match')) or [e['id']]   # a term without the language's text is listed in English, form and definition
        t=m[0].strip(); return t[:1].upper()+t[1:] if t[:1].isalpha() else t
    def block(title,entries):
        rows=sorted(((label(e),pick(L,e),not e.get(L)) for e in entries if e.get(L) or e.get('en')),key=lambda x:(x[0].strip('[]∅✅🔎◎⤢ ').casefold(),x[0]))
        return f'<div class="glossary-h" role="heading" aria-level="3">{title}</div><dl class="glossary">'+''.join(f'<dt{fb_attrs(L,f)}>{html_mod.escape(k)}</dt><dd{fb_attrs(L,f)}>{html_mod.escape(v)}</dd>' for k,v,f in rows)+'</dl>'
    n=len(own)+len(fld)
    return (f'<details class="fold glossary-fold"><summary>{pick(L,("Glossary — %d terms as this Atlas uses them","Глоссарий — %d терминов в том смысле, в каком их употребляет Атлас","מילון מונחים — %d מונחים במובן שבו האטלס משתמש בהם")) % n}</summary>'
            + block(pick(L,('Terms of the Atlas','Термины Атласа','מונחי האטלס')), own)
            + block(pick(L,('Terms and abbreviations of the field','Термины и сокращения области','מונחים וקיצורים של התחום')), fld) + '</details>')
def insert_before_h2(h,h2_id,block):
    m=re.search(r'<h2 id="'+re.escape(h2_id)+r'"',h)
    if not m: return h
    return h[:m.start()]+block+h[m.start():]
def insert_after_h3_table(h,h3_num,block):
    m=re.search(r'<h3 id="[^"]+">'+re.escape(h3_num)+r' ',h); t=h.find('</div>',h.find('<div class="tbl">',m.end()))+6
    return h[:t]+block+h[t:]
# sortable tables (editor's review of 17 Sep 2026, second batch, brief D): tag the nth div.tbl after the h3 numbered h3_num;
# the JS block `tblsort` in map_js.py reads data-sort (platform-default · numeric · date · centrality) and data-default="build"
SORT_TABLES=[('3.1','platform-default',1),('7.4','numeric',1),('7.5','numeric',2),('7.9','date',1),('7.10','numeric',2),('8.1','numeric',1),('8.2','numeric',1),('8.3','numeric',1),('8.4','numeric',1)]   # 28 Sep 2026: §7.5 (hubs) and §7.8 (validity) removed, the rest renumbered
def tag_sortable(h,h3_num,kind,nth=1):
    m=re.search(r'<h3 id="[^"]+">'+re.escape(h3_num)+r' ',h)
    if not m: return h
    t=m.end()
    for _ in range(nth):
        t=h.find('<div class="tbl">',t)
        if t<0: return h
        t+=1
    t-=1
    return h[:t]+f'<div class="tbl" data-sort="{kind}" data-default="build">'+h[t+len('<div class="tbl">'):]
def tag_sortables(h):
    for num,kind,nth in SORT_TABLES: h=tag_sortable(h,num,kind,nth)
    return h

# ---------- folding (23 Sep 2026, the editor's request): every titled section and every table folds; defaults as before (open,
# except the two big tables), the reader's choices remembered per browser; a link into a folded section opens it (FOLD_JS)
FOLD_BTN=''   # the chevron buttons are made at load (FOLD_JS) from the section bodies: 1,700 buttons of markup would cost 200 KB
def fold_tables(h,lang,idprefix=''):
    """each div.tbl becomes details.tblfold (open); a bold caption paragraph just before it becomes the summary; a table the
    build already put behind a big-table fold is left alone"""
    out=[]; pos=0; k=0; pre_id=idprefix or lang
    for m in re.finditer(r'<div class="tbl"[^>]*>',h):
        s=m.start()
        if s<pos: continue
        e=h.find('</table></div>',s)
        if e<0: continue
        e+=len('</table></div>')
        pre=h[pos:s]
        if re.search(r'<details class="fold big-table">\s*<summary>(?:(?!</summary>).)*</summary>\s*$',pre,re.S):
            out.append(pre+h[s:e]); pos=e; continue
        cap=re.search(r'<p>(<strong>(?:(?!</strong>).)*</strong>)</p>\s*$',pre,re.S)
        if cap: summary=cap.group(1); pre=pre[:cap.start()]
        else: summary='<span class="tlbl">'+pick(lang,('table','таблица','טבלה'))+'</span>'
        tid=f'{pre_id}-tbl-{k}'; k+=1
        out.append(pre+f'<details class="tblfold" id="{tid}" data-def="1" open><summary>{summary}</summary>'+h[s:e]+'</details>'); pos=e
    out.append(h[pos:]); return ''.join(out)
def foldable(h,lang,levels=('h2','h3'),idprefix=''):
    """headings of the given levels get a chevron button; the content up to the next heading of the same or a higher level (or a
    top-level brief fold) is wrapped in div.secbody[data-sec=id]; headings without an id get one from idprefix"""
    h=fold_tables(h,lang,idprefix)
    pat=re.compile(r'<(h2|h3)((?: [^>]*)?)>(.*?)</\1>|<details class="fold bfold[^>]*>',re.S)
    out=[]; pos=0; open_lv=[]; k=0
    for m in pat.finditer(h):
        lv=m.group(1)
        if lv is None:   # a brief's own fold (sources, open items): a boundary — no section body swallows it
            out.append(h[pos:m.start()]); pos=m.start()
            while open_lv: out.append('</div>'); open_lv.pop()
            continue
        if lv not in levels: continue
        attrs=m.group(2) or ''; inner=m.group(3)
        out.append(h[pos:m.start()]); pos=m.end()
        while open_lv and open_lv[-1]>=lv: out.append('</div>'); open_lv.pop()
        idm=re.search(r' id="([^"]+)"',attrs)
        if idm: sid=idm.group(1)
        else: sid=f'{idprefix}-sec-{k}'; attrs+=f' id="{sid}"'
        k+=1
        out.append(f'<{lv}{attrs}>{inner}{FOLD_BTN.replace("{sid}",sid)}</{lv}><div class="secbody" data-sec="{sid}">'); open_lv.append(lv)
    out.append(h[pos:])
    while open_lv: out.append('</div>'); open_lv.pop()
    return ''.join(out)
# ---------- organisation links (the editor, 29 Sep 2026: "I do not see links to organizations. It should be everywhere"). In every prose block
# — a paragraph, a list item (its own text; a nested list's items are blocks of their own), a table cell, a definition, a figure caption; on
# the record pages also the cards' Actors & goals lines and cells (div.pathtag, div.actors, div.mc) — the first mention of each organisation
# of data/orgs/organisations.json links to its page (orgs.link_orgs, run on each block alone); an organisation the block already links (the
# §8.3 register lines, the cards' own links) is not linked again, nor `own` (an organisation's own page). Never in headings, navigation, the
# masthead, the map legend, summaries, buttons, the reference lists (§9, the briefs' Sources folds), picture credits, .meta/.btitle lines,
# nor inside an element whose click opens a brief (the briefs' index rows: such a link could not be followed). base: from the page to its
# language folder ('' on the main pages; the other language's fragment then resolves from its host page, like every relative link there).
ORG_BLOCKS={'p','li','td','dd','figcaption'}; ORG_BLOCK_CLASSES={'pathtag','actors','mc'}
ORG_SKIP={'h1','h2','h3','h4','h5','h6','nav','header','summary','button','svg','script','style','textarea','pre'}
ORG_SKIP_CLASSES={'refs','fold-src','mast','toc','glyphs','credit','meta','btitle'}
_OTAG=re.compile(r'<!--.*?-->|<(/?)([A-Za-z][A-Za-z0-9:-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>',re.S)
_OVOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
_OMARK='\x00org\x00'   # the base of orgs.link_orgs's links until the block keeps or drops them
def link_org_blocks(h,base='',own=()):
    import orgs
    out=[]; blocks=[]; skip=None; i=pos=0   # blocks: the open blocks [tag, slugs linked in it]; skip: [tag, depth] of an element copied as is
    def flush(j):
        seg=h[i:j]
        if not blocks or not seg.strip(): out.append(seg); return
        seen=blocks[-1][1]; seen.update(re.findall(r'href="[^"]*organisation/([^"/#]+)\.html"',seg))
        def keep(m):
            if m.group(1) in seen or m.group(1) in own: return m.group(2)
            seen.add(m.group(1)); return '<a class="org" href="%sorganisation/%s.html">%s</a>'%(base,m.group(1),m.group(2))
        out.append(re.sub(r'<a class="org" href="\x00org\x00organisation/([^"]+)\.html">(.*?)</a>',keep,orgs.link_orgs(seg,base=_OMARK)))
    while True:
        m=_OTAG.search(h,pos)
        if not m: break
        pos=m.end(); name=(m.group(2) or '').lower()
        if not name: continue                                   # a comment stays in its text run
        close=bool(m.group(1)); attrs=m.group(3) or ''; void=name in _OVOID or attrs.rstrip().endswith('/')
        if skip:                                                # inside a skipped element only its own nesting counts
            if name==skip[0] and not void: skip[1]+=-1 if close else 1
            if not skip[1]: out.append(h[i:pos]); i=pos; skip=None
            continue
        if close:
            k=next((k for k in range(len(blocks)-1,-1,-1) if blocks[k][0]==name),None)
            if k is not None: flush(m.start()); i=m.start(); del blocks[k:]
            continue
        if void: continue
        cm=re.search(r'\sclass="([^"]*)"',attrs); cls=set(cm.group(1).split()) if cm else set()
        if name in ORG_SKIP or cls&ORG_SKIP_CLASSES or ' data-brief=' in attrs:
            flush(m.start()); i=m.start()
            if name in ('script','style','textarea'):
                c=re.compile(r'</%s\s*>'%name,re.I).search(h,pos); pos=c.end() if c else len(h); out.append(h[i:pos]); i=pos
            else: skip=[name,1]
        elif name in ORG_BLOCKS or cls&ORG_BLOCK_CLASSES:
            flush(m.start()); i=m.start(); blocks.append([name,set()])
    if skip: out.append(h[i:])
    else: flush(len(h))
    return ''.join(out)
def orgs_slim():
    """window.__ORGS: [name or alias, slug] of every organisation name orgs.py's matcher knows (one organisation per name), longest first —
    the map's cards link organisation names with it (map_js linkOrgs, 29 Sep 2026)"""
    import orgs
    return [[k,s] for k,s in sorted(orgs.Matcher(orgs.load()['organisations']).owner.items(),key=lambda kv:(-len(kv[0]),kv[0]))]
TAG_JS=r"""(function(){ var T={en:{D:"[D] measured / peer-reviewed",C:"[C] company claim",R:"[R] roadmap / target",S:"[S] simulation / estimate",G:"[G] established / general fact",P:"[P] preprint / trade press"},ru:{D:"[D] измерено / рецензировано",C:"[C] заявление компании",R:"[R] дорожная карта / цель",S:"[S] симуляция / оценка",G:"[G] установленный / общий факт",P:"[P] препринт / отраслевая пресса"},he:{D:"[D] נמדד / עבר ביקורת עמיתים",C:"[C] טענת חברה",R:"[R] מפת דרכים / יעד",S:"[S] סימולציה / הערכה",G:"[G] עובדה מבוססת / כללית",P:"[P] קדם-פרסום / עיתונות מקצועית"}};
document.addEventListener('mouseover',function(e){ var t=e.target&&e.target.closest&&e.target.closest('span.tag'); if(!t||t.title)return; var m=/(?:^|\s)tag-([DCRSGP])(?:\s|$)/.exec(t.className); if(!m)return; var L=(document.documentElement.lang||'en').slice(0,2); t.title=(T[L]||T.en)[m[1]]; },true);   // a language without its table reads the English tags
})();"""
FOLD_JS=r"""(function(){ var KEY='qmap.folds', closed={}; try{ closed=JSON.parse(localStorage.getItem(KEY)||'{}')||{}; }catch(e){}
function q(sel,id){ return document.querySelector(sel+'[data-sec="'+(window.CSS&&CSS.escape?CSS.escape(id):id)+'"]'); }
function set(id,open,save){ var b=q('.secbody',id), btn=q('.foldbtn',id); if(!b)return; b.hidden=!open; if(btn){ btn.setAttribute('aria-expanded',String(open)); var hd=btn.closest('h2,h3'); if(hd)hd.classList.toggle('folded',!open); }
  if(save){ if(open)delete closed[id]; else closed[id]=1; try{ localStorage.setItem(KEY,JSON.stringify(closed)); }catch(e){} } }
var TK='qmap.tfolds', tf={}; try{ tf=JSON.parse(localStorage.getItem(TK)||'{}')||{}; }catch(e){}
// the fold buttons, the remembered folds and the table folds — run at load and on every block a language fragment brings in
function run(root){ root=root||document;
  root.querySelectorAll('.secbody[data-sec]').forEach(function(b){ var hd=b.previousElementSibling; if(!hd||!/^H[23]$/.test(hd.tagName)||hd.querySelector('.foldbtn'))return; var btn=document.createElement('button'); btn.type='button'; btn.className='foldbtn'; btn.dataset.sec=b.dataset.sec; btn.setAttribute('aria-expanded','true'); btn.title='collapse / expand'; hd.appendChild(btn); });
  root.querySelectorAll('.foldbtn[data-sec]').forEach(function(btn){ if(btn.dataset.wired)return; btn.dataset.wired='1'; var id=btn.dataset.sec; if(closed[id])set(id,false,false);
    var hd=btn.closest('h2,h3'); if(!hd)return; hd.classList.add('foldable');
    hd.addEventListener('click',function(ev){ if(ev.target.closest('a'))return; ev.preventDefault(); var b=q('.secbody',id); if(b)set(id,b.hidden,true); }); });
  root.querySelectorAll('details.tblfold[id]').forEach(function(d){ if(d.dataset.wired)return; d.dataset.wired='1'; var def=d.getAttribute('data-def')==='1'; if(tf[d.id]==='c')d.open=false; else if(tf[d.id]==='o')d.open=true;
    d.addEventListener('toggle',function(){ if(d.open===def)delete tf[d.id]; else tf[d.id]=d.open?'o':'c'; try{ localStorage.setItem(TK,JSON.stringify(tf)); }catch(e){} }); }); }
run(document); (window.__hydrators=window.__hydrators||[]).push(run);
function reveal(hash){ if(!hash||hash.length<2)return; var el=null; try{ el=document.getElementById(decodeURIComponent(hash.slice(1))); }catch(e){} if(!el)return;
  for(var p=el.parentElement;p;p=p.parentElement){ if(p.classList&&p.classList.contains('secbody')&&p.hidden)set(p.dataset.sec,true,false); if(p.tagName==='DETAILS'&&!p.open)p.open=true; }
  if(el.matches&&el.matches('.secbody[hidden]'))set(el.dataset.sec,true,false); }
document.addEventListener('click',function(ev){ var a=ev.target.closest&&ev.target.closest('a[href^="#"]'); if(a)reveal(a.getAttribute('href')); },true);
window.addEventListener('hashchange',function(){ reveal(location.hash); }); reveal(location.hash);
window.__revealSection=reveal; window.__setFold=set;
// a link into a block that a language fragment has not brought in yet: scroll there once it is (LANG_JS calls __revealHash)
window.__revealHash=function(h){ reveal(h); var el=null; try{ el=document.getElementById(decodeURIComponent(h.slice(1))); }catch(e){} if(el&&!el.closest('[data-lang-slot]'))el.scrollIntoView(); };
})();"""
# ---------- map section block
def map_block(lang,gsec='8'):
    return f'''<section class="mapsec">
<div class="maphead"><h2 class="sr-only">{pick(lang,('Quantum Technology Atlas','Атлас квантовых технологий','אטלס הטכנולוגיות הקוונטיות'))}</h2><button type="button" class="chip mapcol" data-mapcollapse="1" aria-expanded="true"><span class="when-open">{pick(lang,('▾ collapse the map','▾ свернуть карту','▾ כווץ את המפה'))}</span><span class="when-closed" hidden>{pick(lang,('▸ expand the map','▸ развернуть карту','▸ הרחב את המפה'))}</span></button></div>
</section>'''
NUMWORD_EN={14:'fourteen',15:'fifteen',16:'sixteen',17:'seventeen',18:'eighteen',19:'nineteen',20:'twenty'}
NUMWORD_RU={14:'четырнадцать',15:'пятнадцать',16:'шестнадцать',17:'семнадцать',18:'восемнадцать',19:'девятнадцать',20:'двадцать'}
NUMWORDS={'en':NUMWORD_EN,'ru':NUMWORD_RU}   # a language without number words (Hebrew) prints digits
def numword(lang,n): return NUMWORDS.get(lang,{}).get(n,str(n))
MAP_LEAD=('Columns are the ten layers of a quantum-computing stack, from the qubit’s carrier on the left to manufacturing on the right; each column holds the technologies that fill that layer. Within a column a technology sits higher the more natural its carrier is (atoms, ions and photons at the top) and lower the more fabricated (circuits, dots and cavities at the bottom). The order is not decoration: it predicts behaviour — natural carriers are identical and long-lived but slow and optically driven, fabricated ones are fast and wired but differ from unit to unit — and most technologies of a layer follow it. A hatched technology breaks the order — a *crossing technology*, one that takes a trait from the other side of the divide (§7.5). Coloured lines are the {N} architectures, one technology per layer; dashed hollow technologies are slots nobody has filled. Click a technology for its brief, pick a lens to recolour the map by one attribute, or choose a machine to light the technologies it uses. Construction rules and derived tables: §7.',
          'Колонки — десять слоёв стека квантового компьютера, от носителя кубита слева до производства справа; в каждой колонке — технологии, заполняющие этот слой. Внутри колонки технология стоит тем выше, чем естественнее её носитель (атомы, ионы и фотоны — вверху), и тем ниже, чем он искусственнее (схемы, квантовые точки и резонаторы — внизу). Этот порядок не украшение: он предсказывает поведение — естественные носители одинаковы и долгоживущи, но медленны и управляются оптически, искусственные быстры и подключены проводами, но различаются от экземпляра к экземпляру, — и большинство технологий слоя ему следует. Заштрихованная технология порядок нарушает — это *сквозная технология*, берущая свойство с другой стороны раздела (§7.5). Цветные линии — {N} архитектур, по одной технологии на слой; пунктирные полые технологии — слоты, которые никто не заполнил. Кликните технологию, чтобы открыть её обзор; выберите линзу, чтобы перекрасить карту по одному атрибуту, или машину, чтобы подсветить технологии, которые она использует. Правила построения и выведенные таблицы — в §7.',
          'העמודות הן עשר השכבות של מחסנית המחשוב הקוונטי, מנושא הקיוביט משמאל ועד הייצור מימין; כל עמודה מכילה את הטכנולוגיות הממלאות את השכבה. בתוך עמודה, טכנולוגיה ממוקמת גבוה יותר ככל שהנושא שלה טבעי יותר (אטומים, יונים ופוטונים למעלה), ונמוך יותר ככל שהוא מיוצר יותר (מעגלים, נקודות קוונטיות ומהודים למטה). הסדר אינו קישוט: הוא מנבא התנהגות — נושאים טבעיים זהים זה לזה וארוכי חיים, אך איטיים ומונעים באופן אופטי; נושאים מיוצרים מהירים ומחווטים, אך שונים מיחידה ליחידה — ורוב הטכנולוגיות בשכבה נוהגות לפיו. טכנולוגיה מקווקוות שוברת את הסדר — זוהי *טכנולוגיה חוצה*, טכנולוגיה שלוקחת מאפיין מהצד השני של החלוקה (§7.5). הקווים הצבעוניים הם {N} הארכיטקטורות, טכנולוגיה אחת בכל שכבה; טכנולוגיות חלולות בעלות מתאר מקווקו הן משבצות שאיש לא מילא. לחץ על טכנולוגיה כדי לפתוח את התקציר שלה, בחר עדשה כדי לצבוע מחדש את המפה לפי תכונה אחת, או בחר מכונה כדי להאיר את הטכנולוגיות שהיא משתמשת בהן. כללי הבנייה והטבלאות הנגזרות: §7.')   # {N}: the number of architectures, in words where the language has them
def map_lead(gsec='7'):
    """The map's caption (23 Sep 2026, the editor's review): below the map, one paragraph per language, its section references
    linked to the page's own language (a language without its text shows the English one)."""
    def link(t,lang):
        return re.sub(r'§(\d+)(?:\.(\d+))?',lambda m:'<a class="xref" href="#%s-s%s%s">%s</a>'%(lang,m.group(1),('-'+m.group(2)) if m.group(2) else '',m.group(0)),t.replace('§7',"§"+gsec))
    n=len(G['paths'])
    return ('<div class="maplead"><details id="maplead"><summary>'+spans(('How to read the map','Как читать карту','כיצד לקרוא את המפה'))+'</summary>'
            +''.join('<p class="lead lang-%s"%s>%s</p>'%(L,fb_attrs(L,not LG.has(L,MAP_LEAD)),link(pick(L,MAP_LEAD).replace('{N}',numword(L if LG.has(L,MAP_LEAD) else 'en',n)),L)) for L in LANGS)
            +'</details></div>')
MAPUI='''<div class="mapbar" id="mapbar">
 <div class="grp chipsrow"><button type="button" class="bartog" id="bartog" aria-expanded="true" aria-controls="mapbar" title="show or hide the map controls: lens, edges, reset, zoom, legend — the view switch, the architectures and the machine stay in view"><svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M2 4h12M2 8h12M2 12h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="6" cy="4" r="1.9" fill="var(--surface)" stroke="currentColor" stroke-width="1.4"/><circle cx="11" cy="8" r="1.9" fill="var(--surface)" stroke="currentColor" stroke-width="1.4"/><circle cx="5" cy="12" r="1.9" fill="var(--surface)" stroke="currentColor" stroke-width="1.4"/></svg><span class="lang-en">Controls</span><span class="lang-ru">Управление</span><span class="lang-he">פקדים</span><span class="when-open">▾</span><span class="when-closed" hidden>▸</span></button><div class="viewsw" id="viewsw" role="radiogroup" aria-label="view"><button type="button" class="vsb" role="radio" aria-checked="true" data-view="map"><span class="lang-en">Map</span><span class="lang-ru">Карта</span><span class="lang-he">מפה</span></button><button type="button" class="vsb" role="radio" aria-checked="false" data-view="table" tabindex="-1"><span class="lang-en">Table</span><span class="lang-ru">Таблица</span><span class="lang-he">טבלה</span></button></div>{LISTSW}<span class="lbl lang-en">architectures</span><span class="lbl lang-ru">архитектуры</span><span class="lbl lang-he">ארכיטקטורות</span><span class="barsum" id="barsum" hidden></span><span id="pathchips" class="grp"></span></div>
 <div class="grp"><span class="lbl lang-en">lens</span><span class="lbl lang-ru">линза</span><span class="lbl lang-he">עדשה</span><select id="lens" class="sel" aria-label="colour lens"></select></div>
 <div class="grp machgrp"><span class="lbl lang-en">machine</span><span class="lbl lang-ru">машина</span><span class="lbl lang-he">מכונה</span><select id="machine" class="sel" aria-label="machine — one more term of the lit set" title="light only the technologies this machine uses (its register cell per layer); intersects with the isolated architecture, the focused technology and the lens value"><option value="">—</option></select> <button type="button" class="chip" id="machcard" hidden title="open the chosen machine's card again"><span class="lang-en">card</span><span class="lang-ru">карточка</span><span class="lang-he">כרטיס</span></button></div>
 <div class="grp"><span class="lbl lang-en">edges</span><span class="lbl lang-ru">рёбра</span><span class="lbl lang-he">קשתות</span>
  <button class="chip tog" id="tg-req" aria-pressed="false"><span class="lang-en">all dependencies</span><span class="lang-ru">все зависимости</span><span class="lang-he">כל התלויות</span></button>
  <button class="chip tog" id="tg-rep" aria-pressed="false"><span class="lang-en">all alternatives</span><span class="lang-ru">все «альтернативы»</span><span class="lang-he">כל החלופות</span></button>
  <button class="chip tog" id="tg-conf" aria-pressed="false"><span class="lang-en">all conflicts</span><span class="lang-ru">все «конфликтует»</span><span class="lang-he">כל ההתנגשויות</span></button>
</div>
 <div class="grp"><button type="button" class="resetbtn" id="tg-reset" title="back to the default view: all architectures, no lens value, no edges, nothing selected"><svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M3.5 8a4.5 4.5 0 1 0 1.3-3.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M4.2 1.9v3.2h3.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">reset map</span><span class="lang-ru">сброс карты</span><span class="lang-he">איפוס המפה</span></button></div>
 <div class="zoomwin"><div class="zoomctl" role="group" aria-label="map zoom"><span class="zhint lang-en">zoom</span><span class="zhint lang-ru">масштаб</span><span class="zhint lang-he">הגדלה</span><button type="button" class="zb" id="zoom-out" aria-label="zoom out" title="zoom out (−)"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 8h10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button><input class="zlvl" id="zoomlvl" type="text" inputmode="numeric" pattern="[0-9]*" value="100%" aria-label="zoom percent — type a number and press Enter" title="100 % = the map fitted to the width of its frame; type a percentage and press Enter; ↑/↓ = ±5"><button type="button" class="zb" id="zoom-in" aria-label="zoom in" title="zoom in (+)"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 8h10M8 3v10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button><i class="zsep"></i><button type="button" class="zb zt" id="zoom-fit" title="fit width (= 100 %)"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 8h12M2 8l3-3M2 8l3 3M14 8l-3-3M14 8l-3 3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">fit</span><span class="lang-ru">вписать</span><span class="lang-he">התאם</span></button><button type="button" class="zb zt" id="zoom-fith" title="fit height"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M8 2v12M8 2L5 5M8 2l3 3M8 14l-3-3M8 14l3-3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">fit</span><span class="lang-ru">вписать</span><span class="lang-he">התאם</span></button><i class="zsep"></i><button type="button" class="zb zt" id="zoom-top" title="align the map to the top of the window (maximum height)"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 3h10M8 6v8M8 6L5 9M8 6l3 3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">top</span><span class="lang-ru">вверх</span><span class="lang-he">למעלה</span></button><button type="button" class="zb zt" id="zoom-100" title="native size — the drawing at its designed 1,490 px width, labels at their designed size">1:1</button><i class="zsep"></i><button type="button" class="zb zt zfs" id="zoom-fs" data-mapfs="1" aria-pressed="false" title="full screen — Esc or this button to leave"><i class="fs-on"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">full screen</span><span class="lang-ru">весь экран</span><span class="lang-he">מסך מלא</span></i><i class="fs-off" hidden><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M6 2v4H2M14 6h-4V2M10 14v-4h4M2 10h4v4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="lang-en">leave</span><span class="lang-ru">выйти</span><span class="lang-he">יציאה</span></i></button></div></div>
 <details class="glyphs" id="glyphlegend" open><summary><span class="lbl lang-en">legend</span><span class="lbl lang-ru">легенда</span><span class="lbl lang-he">מקרא</span></summary>
  <div class="glyphlist">
  <span class="gl mark" data-glyph="empty" title="an empty slot: no technology has been demonstrated here yet"><i class="lg emp">∅</i><span class="lang-en">empty slot</span><span class="lang-ru">пустой слот</span><span class="lang-he">משבצת ריקה</span> <span class="cnt"></span></span>
  <span class="gl" title="a relation between two technologies, drawn for the clicked technology or switched on under ‘edges’ — hover it for what it is"><i class="lg ed"></i><span class="lang-en">relation between technologies — hover it for what it is</span><span class="lang-ru">связь между технологиями — наведите, чтобы узнать какая</span><span class="lang-he">קשר בין טכנולוגיות — העבר את העכבר כדי לראות מהו</span></span>
  <span class="gl long"><i class="lg stn" aria-hidden="true"><svg viewBox="0 0 50 16" width="50" height="16"><rect x="0.6" y="0.6" width="21" height="14.8" rx="3.5" fill="var(--surface)" stroke="var(--ink2)" stroke-width="1.2"/><rect x="3.2" y="3.6" width="11" height="1.6" rx="0.8" fill="var(--ink)" opacity="0.8"/><rect x="3.2" y="10.8" width="4" height="2.2" rx="0.6" fill="var(--sc)"/><path d="M23.4 8H27M25.6 6.4L27.2 8L25.6 9.6" fill="none" stroke="var(--muted)" stroke-width="1"/><rect x="28.400000000000002" y="0.6" width="21" height="14.8" rx="3.5" fill="rgba(27,175,122,0.22)" stroke="var(--atom)" stroke-width="1.2"/><rect x="31.0" y="3.6" width="11" height="1.6" rx="0.8" fill="var(--ink)" opacity="0.8"/><rect x="31.0" y="10.8" width="4" height="2.2" rx="0.6" fill="var(--sc)"/><rect x="28.4" y="0.6" width="3.2" height="14.8" rx="1.4" fill="var(--atom)"/></svg></i><span class="lang-en">outline = family colour (dark: several families); with an attribute lens on (any but “Platform family”): tint + left band = the lens value (legend below)</span><span class="lang-ru">рамка = цвет семейства (тёмная: несколько семейств); при линзе по атрибуту (любой, кроме «семейства платформ»): оттенок + полоса слева = значение линзы (легенда ниже)</span><span class="lang-he">מסגרת = צבע המשפחה (כהה: כמה משפחות); כשעדשת תכונה פעילה (כל עדשה מלבד “משפחת פלטפורמה”): גוון + פס בצד שמאל = ערך העדשה (מקרא למטה)</span></span>
  <span class="gl"><i class="lg stn" aria-hidden="true"><svg viewBox="0 0 50 16" width="50" height="16"><rect x="0.6" y="0.6" width="21" height="14.8" rx="3.5" fill="var(--surface)" stroke="var(--ink2)" stroke-width="1.2"/><rect x="3.2" y="3.6" width="11" height="1.6" rx="0.8" fill="var(--ink)" opacity="0.8"/><rect x="3.2" y="10.8" width="4" height="2.2" rx="0.6" fill="var(--sc)"/><path d="M23.4 8H27M25.6 6.4L27.2 8L25.6 9.6" fill="none" stroke="var(--muted)" stroke-width="1"/><rect x="28.400000000000002" y="0.6" width="21" height="14.8" rx="3.5" fill="var(--surface)" stroke="var(--ink)" stroke-width="2.5"/><rect x="31.0" y="3.6" width="11" height="1.6" rx="0.8" fill="var(--ink)" opacity="0.8"/><rect x="31.0" y="10.8" width="4" height="2.2" rx="0.6" fill="var(--sc)"/></svg></i><span class="lang-en">thick outline = the clicked technology</span><span class="lang-ru">толстая рамка = выбранная технология</span><span class="lang-he">מסגרת עבה = הטכנולוגיה שנבחרה בלחיצה</span></span>
  <span class="gl"><i class="lg badges"><b></b><b></b></i><span class="lang-en">small squares = the architectures using the technology, one per architecture in its family's colour (■ primary, ▪ alternate)</span><span class="lang-ru">квадраты = архитектуры, использующие технологию, по одному на архитектуру цветом семейства (■ основная, ▪ альтернатива)</span><span class="lang-he">ריבועים קטנים = הארכיטקטורות המשתמשות בטכנולוגיה, אחד לכל ארכיטקטורה בצבע המשפחה שלה (■ ראשית, ▪ חלופית)</span></span>
  <span class="gl"><i class="lg ax">↕</i><span class="lang-en">rows natural → fabricated · columns = layers · click a technology</span><span class="lang-ru">строки естественное → искусственное · колонки — слои · клик по технологии</span><span class="lang-he">שורות: טבעי ← מיוצר · עמודות = שכבות · לחץ על טכנולוגיה</span></span>
  <span class="gl try"><span class="lang-en">try:</span><span class="lang-ru">попробуйте:</span><span class="lang-he">נסה:</span> <a href="#" data-goto="transmon">Transmon</a> · <a href="#" data-goto="code_qldpc">qLDPC</a> · <a href="#" data-goto="ro_erasure"><span class="lang-en">Erasure check</span><span class="lang-ru">Проверка стирания</span><span class="lang-he">בדיקת מחיקה</span></a></span>
  </div>
 </details>
 <div class="grp lenslegend" id="lenslegend"></div>
</div>
<div class="mapgrid"><div class="mapwrap" id="mapwrap"><div class="zoombar"></div><div class="tip" id="maptip"></div></div><div class="maptable" id="maptable" hidden></div><aside class="insp" id="insp" hidden></aside></div><div class="lists" id="lists" hidden></div><div class="cmptray" id="cmptray" hidden></div>
<div class="legend">
 <span class="k"><svg viewBox="0 0 26 16"><rect x="1" y="2" width="24" height="12" rx="4" fill="var(--surface)" stroke="var(--sc)" stroke-width="1.5"/></svg><span class="lang-en">demonstrated</span><span class="lang-ru">продемонстрировано</span><span class="lang-he">הודגם</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><rect x="1" y="2" width="24" height="12" rx="4" fill="var(--surface)" stroke="var(--mid)" stroke-width="1.5" stroke-dasharray="3 2"/></svg><span class="lang-en">emerging</span><span class="lang-ru">формируется</span><span class="lang-he">מתהווה</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><rect x="1" y="2" width="24" height="12" rx="4" fill="none" stroke="var(--mid)" stroke-width="1.5" stroke-dasharray="5 3"/></svg><span class="lang-en">empty slot ∅</span><span class="lang-ru">пустой слот ∅</span><span class="lang-he">משבצת ריקה ∅</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><defs><pattern id="hl" patternUnits="userSpaceOnUse" width="5" height="5" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="var(--nat)" stroke-width="1"/></pattern></defs><rect x="1" y="2" width="24" height="12" rx="4" fill="url(#hl)" stroke="var(--mid)"/></svg><span class="lang-en">crossing technology (hatched)</span><span class="lang-ru">сквозная технология (штриховка)</span><span class="lang-he">טכנולוגיה חוצה (מקווקוות)</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><line x1="2" y1="8" x2="24" y2="8" stroke="var(--sc)" stroke-width="3" stroke-linecap="round"/></svg><span class="lang-en">architecture (primary technology per layer)</span><span class="lang-ru">архитектура (основная технология на слой)</span><span class="lang-he">ארכיטקטורה (הטכנולוגיה הראשית בכל שכבה)</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><line x1="2" y1="8" x2="24" y2="8" stroke="var(--sc)" stroke-width="1.2" stroke-dasharray="2 3"/></svg><span class="lang-en">alternate node in the same slot</span><span class="lang-ru">альтернативный узел в том же слоте</span><span class="lang-he">טכנולוגיה חלופית באותה משבצת</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><line x1="2" y1="8" x2="24" y2="8" stroke="var(--sc)" stroke-width="3" stroke-linecap="round"/><circle cx="13" cy="8" r="4.5" fill="var(--surface)" stroke="var(--sc)" stroke-width="1.5" stroke-dasharray="2 2"/></svg><span class="lang-en" title="the architecture has no technology in this layer: its line jumps the column and the dotted circle marks the skipped layer (hover it for the layer's name)">layer skipped by the architecture</span><span class="lang-ru" title="у архитектуры нет технологии в этом слое: линия перескакивает колонку, а пунктирный кружок отмечает пропущенный слой (наведите — увидите слой)">слой, пропущенный архитектурой</span><span class="lang-he" title="לארכיטקטורה אין טכנולוגיה בשכבה זו: הקו שלה מדלג על העמודה, והעיגול המנוקד מסמן את השכבה שדולגה (מעבר עכבר מעליו מציג את שם השכבה)">שכבה שהארכיטקטורה מדלגת עליה</span></span>
 <span class="k"><svg viewBox="0 0 26 16"><rect x="4" y="6" width="7" height="4" rx="1" fill="var(--ion)"/><rect x="14" y="6" width="7" height="4" rx="1" fill="var(--atom)" fill-opacity=".45" stroke="var(--atom)" stroke-width=".8"/></svg><span class="lang-en">line badges: primary ■ / alternate ▪ (half-tone)</span><span class="lang-ru">метки линий: основной ■ / альтернатива ▪ (полутон)</span><span class="lang-he">תגי הקווים: ראשית ■ / חלופית ▪ (בחצי-גוון)</span></span>
</div>
{MAPLEAD}'''
# the contents of one language (fallback: its titles are another language's — marked, so they read in their own direction)
def toc_html(toc,lang,gsec='8',fallback=False):
    def li(i,num,t,lvl):
        sty=' style="padding-inline-start:14px;font-size:12.5px"' if lvl==3 else ''
        return '<li'+sty+'><a href="#'+i+'"><span class="n">'+num+'</span><span'+(fb_attrs(lang,fallback and i!='briefs' and not i.startswith('changelog-')))+'>'+html.escape(t)+'</span></a></li>'
    subs=(gsec+'.',str(int(gsec)+1)+'.')   # level-3 entries for the graph section and the machines chapter that follows it
    items=''.join(li(i,num,t,lvl) for i,num,t,lvl in toc if lvl==2 or num.startswith(subs))
    return f'<ol><li class="mapl"><a href="#map"><span class="n">◎</span><span>{pick(lang,("Technology map","Карта технологий","מפת הטכנולוגיות"))}</span></a></li>{"".join('<li class="mapl"><a href="#%s"><span class="n">%s</span><span>%s</span></a></li>'%(k,g,pick(lang,LISTS.LIST_N[k])) for k,g in (("machines","▦"),("companies","▤")))}{items}</ol>'
# find split point: before <h2 id="s3"> in each
def split_after_s2(h,lang):
    i=h.find(f'<h2 id="{lang}-s1">'); return h[:i],h[i:]   # the map block goes in before section 1
def split_before_num(h,toc,num):
    """Split a body just before the level-2 heading numbered <num> (e.g. '9. Sources')."""
    sid=next((t[0] for t in toc if t[3]==2 and t[1]==num),None)
    if sid is None: return h,''
    i=h.find(f'<h2 id="{sid}">')
    return (h,'') if i<0 else (h[:i],h[i:])
def toc_with_briefs(toc,lang,snum='9'):
    """Insert the Technology-briefs entry before the sources section."""
    out=list(toc); entry=('briefs','◈',pick(lang,BR.SECTION_TITLE),2)
    for k,t in enumerate(out):
        if t[3]==2 and t[1]==snum:
            out.insert(k,entry); return out
    out.append(entry); return out

PUBLIC=dict(mode='public',
    reports={L:os.path.join(ROOT,'report','report_%s.md'%L.upper()) for L in LANGS},   # a language whose report is missing is built from the English one (with a warning)
    out_body=os.path.join(ROOT,'build','_out','body.html'), out_full=os.path.join(ROOT,'dist','Quantum-Technology-Atlas-%s.html'%EDITIONS[0]['edition']),
    title='Quantum Technology Atlas', default_lang='en', graph_sec='7', sources_num='9', table_num='7.2', id_sections=('7.2','7.5','7.6','7.7'),
    briefs_dirs={L:os.path.join(ROOT,'briefs',L) for L in LANGS}, regmap=os.path.join(ROOT,'data','facts.json'),
    doi_concept=CONCEPT_DOI, doi_version=EDITIONS[0]['doi'], author='Raveh Neeman', publisher='Qodeh', url=SITE, repo=REPO, date=EDITIONS[0]['date'], edition=EDITIONS[0]['edition'],
    floating_lang_switch=True)   # a semi-transparent floating language switch on wide screens (the editor, 29 Sep 2026); False removes it
PUBLIC['report_en']=PUBLIC['reports']['en']   # the English report by its old key (sync_readme, older callers)

def lang_buttons(cur):
    """the language switch's buttons: every language of langs.LANGS by its own name, the page's language pressed (29 Sep 2026)"""
    return ''.join('<button type="button" data-setlang="%s" lang="%s"%s aria-pressed="%s">%s</button>'%(L,L,' dir="rtl"' if direction(L)=='rtl' else '','true' if L==cur else 'false',NATIVE[L]) for L in LANGS)
def floatlang(cfg):
    """the floating language switch: fixed at the top corner on wide screens (top right; top left on a right-to-left page), a
    little transparent until hovered; the masthead's switch scrolls away with the masthead, this one stays (the editor, 29 Sep
    2026); cfg['floating_lang_switch']=False removes it"""
    if not cfg.get('floating_lang_switch', True): return ''
    return f'''<div class="floatlang" id="floatlang" role="group" aria-label="language">{lang_buttons(cfg['default_lang'])}</div>'''
def navchrome(cfg):
    dl=cfg['default_lang']
    return f'''<div class="mobilebar" id="mobilebar">
 <button type="button" class="mb-btn" id="tocopen" aria-expanded="false" aria-controls="tocdrawer">{spans(('Contents','Содержание','תוכן העניינים'),cls='mb-lbl')} ☰</button>
 <a class="mb-btn" href="#map">{spans(('Map','Карта','מפה'))}</a>
 <button type="button" class="mb-btn findopen" data-findopen="1" aria-label="find in the Atlas" title="{FIND_HINT[dl]}"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><circle cx="6.5" cy="6.5" r="4.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 10l4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>{spans(('Find','Поиск','חיפוש'))}</button>
 <span class="mb-sp"></span>
 <div class="seg mb-seg" role="group" aria-label="language">{lang_buttons(dl)}</div>
</div>
<div class="tocbackdrop" id="tocbackdrop" hidden></div>
<aside class="tocdrawer" id="tocdrawer" hidden role="dialog" aria-modal="true" aria-label="contents">
 <div class="td-head"><span>{spans(('Contents','Содержание','תוכן העניינים'))}</span><button type="button" class="td-close" id="tocclose" aria-label="close">✕</button></div>
 <div class="td-body" id="tocdrawerbody"></div>
</aside>
{FIND_HTML}
{floatlang(cfg)}'''

NAVJS = r"""
/* ≤1024: the sidebar TOC is hidden, so the same markup is cloned into a drawer opened from the
   sticky bar. Closes on link tap, on ✕, on Escape, on backdrop tap; body scroll is locked while open.
   This listener is registered before the map/brief scripts, so its Escape can stop them from also
   firing (closing the drawer must not close an open brief or deselect a technology). */
(function(){
  var drawer=document.getElementById('tocdrawer'), back=document.getElementById('tocbackdrop'),
      btn=document.getElementById('tocopen'), closeBtn=document.getElementById('tocclose'),
      host=document.getElementById('tocdrawerbody'), toc=document.querySelector('nav.toc');
  if(!drawer||!back||!btn||!host||!toc) return;
  host.innerHTML=toc.innerHTML;
  var mq=window.matchMedia('(max-width:1024px)');
  function setOpen(o){
    drawer.hidden=!o; back.hidden=!o;
    btn.setAttribute('aria-expanded',String(!!o));
    if(o){ document.body.classList.add('drawer-open'); if(closeBtn&&closeBtn.focus)closeBtn.focus(); }
    else { document.body.classList.remove('drawer-open'); }
  }
  btn.addEventListener('click',function(){ setOpen(drawer.hidden); });
  if(closeBtn) closeBtn.addEventListener('click',function(){ setOpen(false); btn.focus(); });
  back.addEventListener('click',function(){ setOpen(false); });
  host.addEventListener('click',function(ev){ var t=ev.target; if(t&&t.closest&&t.closest('a')) setOpen(false); });
  document.addEventListener('keydown',function(ev){
    if(ev.key==='Escape'&&!drawer.hidden){ ev.stopImmediatePropagation(); setOpen(false); btn.focus(); }
  });
  function sync(){ if(!mq.matches&&!drawer.hidden) setOpen(false); }
  if(mq.addEventListener) mq.addEventListener('change',sync); else if(mq.addListener) mq.addListener(sync);
  window.addEventListener('resize',sync);
})();
/* ≤1024: the glyph legend collapses (it is nine long lines); above 1024 it stays open as before. */
(function(){
  var d=document.getElementById('glyphlegend'); if(!d||!window.matchMedia) return;
  var mq=window.matchMedia('(max-width:1024px)');
  function sync(){ d.open=!mq.matches; }
  sync();
  if(mq.addEventListener) mq.addEventListener('change',sync); else if(mq.addListener) mq.addListener(sync);
})();
/* the floating language switch shows once the masthead's own switch has scrolled out of view, so the page never
   carries two switches at once (the editor, 29 Sep 2026); absent when the build's floating_lang_switch is off. */
(function(){
  var f=document.getElementById('floatlang'), s=document.querySelector('.mast .controls .seg'), under=[document.getElementById('mapbar'),document.getElementById('lists')]; if(!f) return;
  var away=!s||!('IntersectionObserver' in window), clear=true;
  function paint(){ f.classList.toggle('show', away&&clear); }
  if(!away) new IntersectionObserver(function(es){ es.forEach(function(e){ away=!e.isIntersecting; }); paint(); },{threshold:0}).observe(s);
  /* the map's controls bar carries the zoom buttons at its right end, and the lists of machines and companies carry their filters, their view and the
     buttons of an open card there: while either passes under the pill's corner the pill steps aside (a list that is not shown has no height) */
  var t=null; function look(){ if(t) return; t=requestAnimationFrame(function(){ t=null; clear=!under.some(function(e){ var r=e&&e.getBoundingClientRect(); return r&&r.top<64&&r.bottom>0; }); paint(); }); }
  window.addEventListener('scroll',look,{passive:true}); window.addEventListener('resize',look); look();
})();
"""

def _counts():
    return len(G['nodes']), len(json.load(open(os.path.join(ROOT,'data','machines.json'),encoding='utf-8'))['machines'])
NUMWORD_EN_SMALL={0:'no',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten',11:'eleven',12:'twelve',13:'thirteen',14:'fourteen',15:'fifteen',16:'sixteen',17:'seventeen',18:'eighteen',19:'nineteen',20:'twenty',21:'twenty-one',22:'twenty-two',23:'twenty-three',24:'twenty-four',25:'twenty-five',26:'twenty-six',27:'twenty-seven',28:'twenty-eight',29:'twenty-nine',30:'thirty'}
NUMWORD_RU_SMALL={0:'ни одной',1:'одна',2:'две',3:'три',4:'четыре',5:'пять',6:'шесть',7:'семь',8:'восемь',9:'девять',10:'десять',11:'одиннадцать',12:'двенадцать',13:'тринадцать',14:'четырнадцать',15:'пятнадцать',16:'шестнадцать',17:'семнадцать',18:'восемнадцать',19:'девятнадцать',20:'двадцать',21:'двадцать одна',22:'двадцать две',23:'двадцать три',24:'двадцать четыре',25:'двадцать пять',26:'двадцать шесть',27:'двадцать семь',28:'двадцать восемь',29:'двадцать девять',30:'тридцать'}
def report_numbers(text,lang):
    """The hand-written report names the data's counts through placeholders filled here (26 Sep 2026): {{N_NODES}} technologies,
    {{N_PATHS}} architectures, {{N_MACHINES}} machines, {{N_CELLS}} evidence cells, {{N_PRESSONLY_WORD}} machines with no verified cell —
    so the text never carries a stale 96 / 14 / 136 / 1,533 again."""
    M=json.load(open(os.path.join(ROOT,'data','machines.json'),encoding='utf-8'))
    nm=len(M['machines']); cells=sum(m['evidence_counts']['total'] for m in M['machines']); press=sum(1 for m in M['machines'] if m['evidence_counts']['verified']==0)
    thou=(lambda n: f'{n:,}'.replace(',','\u00a0')) if lang=='ru' else (lambda n: f'{n:,}')   # Russian groups thousands with a space; English and Hebrew with a comma
    small={'en':NUMWORD_EN_SMALL,'ru':NUMWORD_RU_SMALL}.get(lang,{})   # Hebrew prints digits, no number words (29 Sep 2026)
    vals={'N_NODES':str(len(G['nodes'])),'N_PATHS':str(len(G['paths'])),'N_PATHS_WORD':numword(lang,len(G['paths'])),
          'N_MACHINES':str(nm),'N_CELLS':thou(cells),'N_PRESSONLY':str(press),'N_PRESSONLY_WORD':small.get(press,str(press))}
    vals['N_PRESSONLY_WORD_CAP']=vals['N_PRESSONLY_WORD'][:1].upper()+vals['N_PRESSONLY_WORD'][1:]
    from editions import data_cutoff_text as _dct; vals['N_DATA_CUTOFF']=_dct(lang)   # the live site's data cut-off, from the newest change ledger (8 Oct 2026)
    import machines_chapter as _mc                      # §8's headline figures: {{N_CODE_RUN}}, {{N_IC_NONE_OR_UNDISC}}, {{N_CTRL_EXT}}, {{N_OCC}} … (27 Sep 2026)
    vals.update({'N_'+k:str(v) for k,v in _mc.figures().items()})
    vals.update({'N_'+k:v for k,v in _mc.arch_figures(lang).items()})   # the narratives' counts per architecture, family and machine (29 Sep 2026)
    import counts as _cn; vals.update({'N_'+k:v for k,v in _cn.tech_placeholders(lang,M,G).items()})   # the briefs' and descriptions' counts per technology
    out=re.sub(r'\{\{(N_[A-Z0-9_]+)\}\}',lambda m: vals.get(m.group(1),m.group(0)),text)   # digits allowed in a name (N_SHARED2, N_H6_BOTH — 29 Sep 2026)
    left=re.findall(r'\{\{N_[A-Z0-9_]+\}\}',out)
    if left: raise SystemExit('report placeholders without a value: %s'%sorted(set(left)))
    return out
# The work's name in each language (the editor's word of 2 Oct 2026): the masthead and the browser tab carry the translated name, with the English
# name beneath it as the citable one; citation and Dublin Core metadata, the Zenodo record and CITATION.cff keep the English name only.
TITLE_L={'en':'Quantum Technology Atlas','ru':'Атлас квантовых технологий','he':'אטלס הטכנולוגיות הקוונטיות'}
def masthead(cfg):
    # The page is the publication artefact and names the work by its concept DOI whatever the repository's release stamp
    # (editions.STATUS governs CITATION.cff and the README only — the editor's word of 27 Sep 2026: no "beta", no "reserved").
    doi=cfg['doi_concept']; doiurl='https://doi.org/'+doi; NN,NM=_counts(); NM='<a href="#machines">%d</a>'%NM; NC='<a href="#companies">%d</a>'%LISTS.counts()[1]
    doi_html=f'<a href="{doiurl}" target="_blank" rel="noopener">{doi}</a>'
    return f'''<header class="mast">
 <div>
  <div class="eyebrow">{spans(('Edition','Издание','מהדורה'))} {cfg['edition']} · {' / '.join('<span lang="%s" dir="%s">%s</span>'%(L,direction(L),NATIVE[L]) for L in LANGS)}</div>
  <h1 class="title">{TITLE_L[cfg.get('page_lang','en')]}</h1>{('<p class="citename">Quantum Technology Atlas</p>' if cfg.get('page_lang','en')!='en' else '')}
  <p class="author">{spans(('Author','Автор','מחבר'))} · <b>{cfg['author']}</b> <a class="orcid" href="https://orcid.org/0000-0001-7362-9529" target="_blank" rel="noopener author" title="ORCID iD: https://orcid.org/0000-0001-7362-9529" aria-label="ORCID iD 0000-0001-7362-9529"><svg class="orcid-id" viewBox="0 0 256 256" width="16" height="16" aria-hidden="true"><path fill="#A6CE39" d="M256 128c0 70.7-57.3 128-128 128S0 198.7 0 128 57.3 0 128 0s128 57.3 128 128z"/><path fill="#FFF" d="M86.3 186.2H70.9V79.1h15.4v107.1zM108.9 79.1h41.6c39.6 0 57 28.3 57 53.6 0 27.5-21.5 53.6-56.8 53.6h-41.8V79.1zm15.4 93.3h24.5c34.9 0 42.9-26.5 42.9-39.7 0-21.5-13.7-39.7-43.7-39.7h-23.7v79.4zM88.7 56.8c0 5.5-4.5 10.1-10.1 10.1s-10.1-4.6-10.1-10.1c0-5.6 4.5-10.1 10.1-10.1s10.1 4.6 10.1 10.1z"/></svg></a></p>
  <p class="subtitle"><span class="lang-en">Every quantum-computing technology ({NN}) and every quantum machine built, announced or planned ({NM}): analysed and summarised, partitioned by seven stable design attributes, compared and combined in dozens of ways — with a brief on every technology and a card on every machine and company ({NC}).</span><span class="lang-ru">Все технологии квантовых вычислений ({NN}) и все построенные, объявленные или запланированные квантовые машины ({NM}): проанализированы и сведены, разбиты по семи устойчивым атрибутам конструкции, сопоставлены и скомбинированы десятками способов — с обзором каждой технологии и карточкой каждой машины и компании ({NC}).</span><span class="lang-he">כל טכנולוגיות המחשוב הקוונטי ({NN}) וכל המכונות הקוונטיות שנבנו, הוכרזו או תוכננו ({NM}): מנותחות ומסוכמות, מחולקות לפי שבע תכונות תכן יציבות, מושוות ומשולבות בעשרות דרכים — עם תקציר לכל טכנולוגיה וכרטיס לכל מכונה ולכל חברה ({NC}).</span></p>
 </div>
 {COURSE.door(cfg.get('page_lang','en'))}
 <div class="controls">
  <div class="seg" role="group" aria-label="language">{lang_buttons(cfg.get('page_lang','en'))}</div>
  <div class="pubmeta">
   <div>{spans(('Published by','Издатель','בהוצאת'))} <a href="https://qodeh.com" target="_blank" rel="noopener">{cfg['publisher']}</a> · {spans(('data as of '+_dct('en'),'данные по состоянию на '+_dct('ru'),'נתונים נכון ל-'+_dct('he')))}</div>
   <div>DOI {doi_html} · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="license noopener">CC BY 4.0</a> · <a class="ghlink" href="{cfg['repo']}" target="_blank" rel="noopener" title="github.com/qraveh/qt-map"><svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg> <span class="lang-en">GitHub — data &amp; source</span><span class="lang-ru">GitHub — данные и исходники</span><span class="lang-he">GitHub — נתונים וקוד מקור</span></a></div>
  </div>
 </div>
</header>'''

BUG_SVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2l1.9 2.2M16 2l-1.9 2.2"/><path d="M9 6.5h6a3 3 0 0 1 3 3V14a6 6 0 0 1-12 0V9.5a3 3 0 0 1 3-3z"/><path d="M12 6.5V20M3 13h3M18 13h3M4.5 8.5L7 10M19.5 8.5L17 10M4.5 18.5L7 16.5M19.5 18.5L17 16.5"/></svg>'
def feedback_html(cfg):
    """Send feedback (the editor's request of 26 Sep 2026): a fixed button with a bug icon and a tooltip; a click opens a small
    sheet showing the context the reader is looking at (edition, build, language, section or brief, the map's selection) and
    two channels — a GitHub issue prefilled with that context, and an e-mail to the editor (address assembled at click time)."""
    return f'''<div class="fbk" id="fbk"><button type="button" class="fbkbtn" id="fbkbtn" aria-haspopup="dialog" aria-expanded="false" aria-controls="fbkpop" aria-label="Send feedback">{BUG_SVG}</button><span class="fbktip" role="tooltip"><span class="lang-en">Send feedback</span><span class="lang-ru">Отправить отзыв</span><span class="lang-he">שליחת משוב</span></span></div>
<div class="fbkpop" id="fbkpop" role="dialog" aria-labelledby="fbkh" hidden>
 <h4 id="fbkh"><span class="lang-en">Send feedback</span><span class="lang-ru">Отправить отзыв</span><span class="lang-he">שליחת משוב</span></h4>
 <p><span class="lang-en">An error or a gap, a source or a machine we missed, a question, a disagreement with a reading or a verdict, an idea, a control that misbehaves — say what and where; the context below is attached.</span><span class="lang-ru">Ошибка или пробел, пропущенный источник или машина, вопрос, несогласие с трактовкой или вердиктом, идея, сбой в работе страницы — скажите, что и где; контекст ниже прилагается.</span><span class="lang-he">שגיאה או חוסר, מקור או מכונה שהוחמצו, שאלה, אי-הסכמה עם פרשנות או עם פסק, רעיון, פקד שאינו פועל כראוי — ציין מה ואיפה; ההקשר שלהלן מצורף.</span></p>
 <pre class="ctx" id="fbkctx"></pre>
 <div class="acts"><a class="chip" id="fbkgh" href="{cfg['repo']}/issues/new" target="_blank" rel="noopener"><span class="lang-en">Open a GitHub issue</span><span class="lang-ru">Открыть issue на GitHub</span><span class="lang-he">פתח issue ב-GitHub</span></a><a class="chip" id="fbkmail" href="#"><span class="lang-en">E-mail Raveh Neeman</span><span class="lang-ru">Написать Раве Нээману</span><span class="lang-he">שלח דוא״ל לרווה נאמן</span></a><button type="button" class="chip" id="fbkclose"><span class="lang-en">Close</span><span class="lang-ru">Закрыть</span><span class="lang-he">סגור</span> ✕</button></div>
</div>'''


FEEDBACK_JS=r"""(function(){var btn=document.getElementById('fbkbtn'),pop=document.getElementById('fbkpop'),wrap=document.getElementById('fbk');if(!btn||!pop)return;
function lang(){return (document.getElementById('app')||{}).getAttribute?document.getElementById('app').getAttribute('data-lang')||'en':'en';}
var LL=(window.__LANGS||{}).list||['en'],OTH=new RegExp('^('+LL.filter(function(l){return l!=='en';}).join('|')+')-'),ANY=new RegExp('^('+LL.join('|')+')-');   // a heading of another language is named by its English twin (29 Sep 2026: any language)
function htext(el){var en=document.getElementById(el.id.replace(OTH,'en-'));if(!en&&OTH.test(el.id)){var S=window.__SECTITLES||{};var t=S[el.id.replace(OTH,'')];var n0=el.querySelector('.num');var num0=n0?n0.textContent.trim():'';if(t)return (num0?('§'+num0+' '):'')+t;}en=en||el;var n=en.querySelector('.num');var num=n?n.textContent.trim():'';var rest=en.textContent.trim();if(num&&rest.indexOf(num)===0)rest=rest.slice(num.length).trim();return (num?('§'+num+' '):'')+rest;}
function where(){var h=location.hash||'';if(h.indexOf('#brief-')===0)return 'brief '+h.slice(7).replace(ANY,'');var best=null,top=window.scrollY+80;var hs=document.querySelectorAll('main h2[id],main h3[id],main h4[id]');for(var i=0;i<hs.length;i++){if(!hs[i].getClientRects().length)continue;var r=hs[i].getBoundingClientRect().top+window.scrollY;if(r<=top)best=hs[i];else break;}return best?htext(best).slice(0,90):(h?h.slice(1):'top');}   // hidden headings (the other language's blocks) have no rect and are skipped (27 Sep 2026)
function context(){var m=(window.__mapContext&&window.__mapContext())||{};var L=lang();var app=document.getElementById('app');var lines=['page: '+(document.title||'Quantum Technology Atlas'),'edition: '+((app&&app.getAttribute('data-edition'))||''),'language: '+L,'location: '+where()];if(m.focus)lines.push('technology: '+m.focus);if(m.isolate)lines.push('architecture: '+m.isolate);if(m.machine)lines.push('machine: '+m.machine);if(m.lens)lines.push('lens: '+m.lens);lines.push('url: '+location.href.split('#')[0]+(location.hash||''));lines.push('date: '+new Date().toISOString().slice(0,10));return lines.join('\n');}
function fill(){var c=context();document.getElementById('fbkctx').textContent=c;var loc=where();var title='Feedback: '+loc.slice(0,60);var body='Your feedback — what and where:\n\n\n---\nContext (attached automatically):\n'+c;   // the issue and the mail are English whatever the page's language (26 Sep 2026)
 var gh=document.getElementById('fbkgh');gh.href=gh.href.split('?')[0]+'?title='+encodeURIComponent(title)+'&body='+encodeURIComponent(body);
 var m=document.getElementById('fbkmail');m.href='mailto:'+['raveh.neeman','qodeh.com'].join('@')+'?subject='+encodeURIComponent('[QT Atlas] '+title)+'&body='+encodeURIComponent(body);}
function open(){fill();pop.hidden=false;wrap.classList.add('open');btn.setAttribute('aria-expanded','true');}
function close(){pop.hidden=true;wrap.classList.remove('open');btn.setAttribute('aria-expanded','false');}
btn.addEventListener('click',function(){pop.hidden?open():close();});
document.getElementById('fbkclose').addEventListener('click',close);
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!pop.hidden)close();});
document.addEventListener('click',function(e){if(!pop.hidden&&!pop.contains(e.target)&&!wrap.contains(e.target))close();});
window.__feedbackContext=context;})();"""


def footer(cfg):
    if cfg['mode']=='internal': return ''
    NN,NM=_counts()
    doi=cfg['doi_concept']; doiurl='https://doi.org/'+doi
    # the citation names the work, not an edition (the editor, 27 Sep 2026): the concept DOI is the work's identifier and
    # always resolves to its newest edition; the edition read is dated in the Editions table below
    cite=(f"{cfg['author']} (2026). <i>Quantum Technology Atlas</i>. {cfg['publisher']}. <a href=\"{doiurl}\">{doiurl}</a> — the DOI names the work as a whole and always resolves to its newest edition; each edition has its own DOI in the table below.",
          f"{cfg['author']} (2026). <i>Quantum Technology Atlas</i>. {cfg['publisher']}. <a href=\"{doiurl}\">{doiurl}</a> — DOI именует работу в целом и всегда ведёт на её последнее издание; у каждого издания свой DOI в таблице ниже.",
          f"{cfg['author']} (2026). <i>Quantum Technology Atlas</i>. {cfg['publisher']}. <a href=\"{doiurl}\">{doiurl}</a> — ה-DOI מזהה את היצירה כולה ותמיד מוביל למהדורה החדשה ביותר שלה; לכל מהדורה יש DOI משלה בטבלה שלהלן.")
    repo=f"<a href=\"{cfg['repo']}\">{cfg['repo'].replace('https://','')}</a>"
    # the colophon's paragraphs, (English, Russian[, Hebrew]) each; None marks the place of the Editions table
    P=[(f'<b>Cite as.</b> {cite[0]}', f'<b>Как цитировать.</b> {cite[1]}', f'<b>אופן הציטוט.</b> {cite[2]}'),
       (f'<b>License.</b> This work is licensed under the <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">Creative Commons Attribution 4.0 International License</a>: you may share and adapt it for any purpose, including commercially, provided you give appropriate credit, link to the license and indicate any changes. The interactive document, its technology graph ({NN} nodes, edges and attributes) and the {NN} technology briefs are all covered. Quoted figures remain the property of their cited sources.',
        f'<b>Лицензия.</b> Работа распространяется по лицензии <a href="https://creativecommons.org/licenses/by/4.0/deed.ru" rel="license">Creative Commons Attribution 4.0 International</a>: её можно распространять и перерабатывать в любых целях, включая коммерческие, при условии указания авторства, ссылки на лицензию и обозначения внесённых изменений. Лицензия покрывает интерактивный документ, граф технологий ({NN} узлов, рёбра и атрибуты) и {NN} обзоров. Цитируемые цифры остаются собственностью указанных источников.',
        f'<b>רישיון.</b> יצירה זו מופצת לפי <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">רישיון Creative Commons Attribution 4.0 International</a>: מותר לשתף ולעבד אותה לכל מטרה, כולל מטרה מסחרית, בתנאי שניתן קרדיט הולם, מצורף קישור לרישיון ומצוין אם בוצעו שינויים. הרישיון חל על המסמך האינטראקטיבי, על גרף הטכנולוגיות שלו ({NN} צמתים, קשתות ותכונות) ועל {NN} תקצירי הטכנולוגיות. המספרים המצוטטים נשארים קניינם של המקורות שמהם צוטטו.'),
       (f'<b>Data and source.</b> The graph (nodes, attributes, edges, dated records), the briefs and the build that renders this page are maintained at {repo}; corrections and new records are welcome as issues or pull requests; each edition is a tagged release archived on Zenodo.',
        f'<b>Данные и исходники.</b> Граф (узлы, атрибуты, рёбра, датированные рекорды), обзоры и сборка, порождающая эту страницу, ведутся в {repo}; исправления и новые рекорды принимаются как issue или pull request; каждое издание — тегированный релиз, архивируемый на Zenodo.',
        f'<b>נתונים וקוד מקור.</b> הגרף (צמתים, תכונות, קשתות, רשומות מתוארכות), התקצירים ותהליך הבנייה שמפיק דף זה מתוחזקים ב-{repo}; תיקונים ורשומות חדשות יתקבלו בברכה כ-issues או כ-pull requests; כל מהדורה היא גרסה מתויגת (release) הנשמרת בארכיון ב-Zenodo.'),
       None,
       ("<b>Disclosures.</b> This is a single-author publication, produced independently and published under the author's own imprint, Qodeh — no external funding, sponsorship or solicitation, and no affiliation with any vendor or laboratory named in it. Factual corrections are welcome.",
        '<b>Раскрытие.</b> Это публикация одного автора, подготовленная независимо и изданная под собственным импринтом автора, Qodeh — без внешнего финансирования, спонсорства и заказа, без аффилиации с какими-либо названными в ней компаниями и лабораториями. Фактические поправки приветствуются.',
        '<b>גילוי נאות.</b> זהו פרסום של מחבר יחיד, שהוכן באופן עצמאי ויוצא לאור בהוצאה העצמית של המחבר, Qodeh — ללא מימון חיצוני, חסות או הזמנה, וללא זיקה לאף יצרן או מעבדה הנזכרים בו. תיקונים עובדתיים יתקבלו בברכה.'),
       ("<b>Provenance.</b> Research and drafting with Claude (Anthropic) under the author's direction and review. In the comparison (§2–§3), the graph section (§7), the machines chapter (§8) and the briefs, figures carry an evidence tag ([D] measured / peer-reviewed, [C] company claim, [R] roadmap, [S] simulation or estimate, [G] established fact, [P] preprint or trade press) and trace to a dated, linked source; where only a secondary source exists, the text says so. Known conflicts between sources are stated, not averaged. Open verification items are listed at the end of each brief. Data cut-off: 26 September 2026 for edition 2026.09 (the report and the register); the site's data run to {{N_DATA_CUTOFF}}, the date of the newest entry in the <a href=\"#changelog-en\">Changelog</a> below; a brief's own “as of” date says when that brief was last researched.",
        '<b>Происхождение.</b> Исследование и написание — совместно с Claude (Anthropic) под руководством и с проверкой автора. В сравнении (§2–§3), разделе графа (§7), главе о машинах (§8) и обзорах цифры несут тег свидетельства ([D] измерено / рецензировано, [C] заявление компании, [R] дорожная карта, [S] симуляция или оценка, [G] установленный факт, [P] препринт или отраслевая пресса) и прослеживаются к датированному источнику по ссылке; где есть только вторичный источник, текст говорит об этом. Расхождения между источниками названы, а не усреднены. Открытые пункты верификации перечислены в конце каждого обзора. Срез данных: 26 сентября 2026 для издания 2026.09 (отчёт и реестр); данные сайта доведены до {{N_DATA_CUTOFF}} — даты новейшей записи в <a href="#changelog-ru">журнале изменений</a> ниже; дата «по состоянию на» внутри обзора говорит, когда этот обзор исследовался в последний раз.',
        '<b>אופן ההכנה.</b> המחקר והכתיבה נעשו בעזרת Claude (Anthropic) בהכוונת המחבר ובבדיקתו. בהשוואה (§2–§3), בפרק הגרף (§7), בפרק המכונות (§8) ובתקצירים, המספרים נושאים תג ראיות ([D] נמדד / עבר ביקורת עמיתים, [C] טענת חברה, [R] מפת דרכים, [S] סימולציה או הערכה, [G] עובדה מבוססת, [P] קדם-פרסום או עיתונות מקצועית) וניתנים למעקב עד מקור מתוארך ומקושר; כאשר קיים רק מקור משני, הטקסט אומר זאת. סתירות ידועות בין מקורות מוצגות, ואינן ממוצעות. פריטי אימות פתוחים מפורטים בסוף כל תקציר. הקפאת נתונים: 26 בספטמבר 2026 למהדורה 2026.09 (הדוח והמרשם); נתוני האתר מעודכנים עד {{N_DATA_CUTOFF}}, תאריך הרשומה החדשה ביותר ב<a href="#changelog-he">יומן השינויים</a> שלהלן; תאריך ה“נכון ל-” של כל תקציר מציין מתי נחקר אותו תקציר לאחרונה.'),
       (f'<b>Sharing image.</b> The picture shown when this page is shared: Raveh Neeman, <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>; a collage of photographs by OJB Quantum (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>), Steve Jurvetson (<a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>) and the U.S. National Institute of Standards and Technology (public domain) — <a href="{OG_CREDITS_URL}">full list of works</a>.',
        f'<b>Изображение для ссылок.</b> Картинка, которую показывают, когда этой страницей делятся: Raveh Neeman, <a href="https://creativecommons.org/licenses/by/4.0/deed.ru" rel="license">CC BY 4.0</a>; коллаж из фотографий OJB Quantum (<a href="https://creativecommons.org/licenses/by/4.0/deed.ru">CC BY 4.0</a>), Steve Jurvetson (<a href="https://creativecommons.org/licenses/by/2.0/deed.ru">CC BY 2.0</a>) и Национального института стандартов и технологий США (общественное достояние) — <a href="{OG_CREDITS_URL}">полный список работ</a>.',
        f'<b>תמונת השיתוף.</b> התמונה המוצגת כאשר משתפים דף זה: Raveh Neeman, <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>; קולאז׳ של תצלומים מאת OJB Quantum (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>), Steve Jurvetson (<a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>) וה-U.S. National Institute of Standards and Technology (נחלת הכלל) — <a href="{OG_CREDITS_URL}">הרשימה המלאה של היצירות</a>.')]
    # every paragraph in every language (a '#' inside a double-quoted literal starts a comment and fuses two languages' texts
    # into one: the Provenance paragraph, 27 Nov 2026, caught by the screenshots before it shipped)
    assert all(p is None or len(p)==len(LANGS) for p in P), 'colophon: a paragraph without its %d languages' % len(LANGS)
    def block(L):   # one language's colophon; a paragraph without the language's text is the English one, marked
        # §6 names the live site's data date too (the editor's D3 of 15 Oct 2026); the colophon is not passed through report_numbers(), so the one placeholder is filled here
        return '\n'.join(editions_html(L) if p is None else '  <p%s>%s</p>'%(fb_attrs(L,not LG.has(L,p)),pick(L,p).replace('{{N_DATA_CUTOFF}}',_dct(L if LG.has(L,p) else 'en'))) for p in P)
    # the colophon ends with the Changelog, newest first (the editor's word of 27 Nov 2026: «В конце страницы Атласа я хочу секцию
    # Changelog»; editions.changelog_html — one line per change ledger and per edition, for people)
    return '<footer class="colophon">\n'+'\n'.join(' <div class="lang-%s">\n%s\n%s\n </div>'%(L,block(L),changelog_html(L)) for L in LANGS)+'\n</footer>'

# ---------- sharing image (og:image / twitter:image)
# The picture social platforms show when the page is shared. Chosen by the editor on 2026-09-26 from the
# media register (SP08, 40_outputs/og-image, one of thirteen variants); a composite of photographs, no
# generative model. build/social/CREDITS.md is the register's credit file, copied as is, and the colophon
# links to it: several of the source photographs are CC BY, whose attribution is a licence condition.
# The JPEG here is not the register's file byte for byte: it is a web derivative of the register's 4800 x 2520
# master (2026-09-26, drawn anew from the originals, not enlarged), downscaled to 2400 x 1260 with Lanczos and
# encoded once as a baseline JPEG at quality 66 = 289,604 B. The register's own 2400 x 1260 is 676,616 B — over
# WhatsApp's documented 600 KB, and WhatsApp drops preview images well below that in practice (~300 KB), then caches
# the failure for about a week. WhatsApp is where this site's readers come from, so the size is the constraint.
OG_IMAGE_FILE = os.path.join(ROOT, 'build', 'social', 'og-image_quantum-technology-map.jpg')
OG_IMAGE_URL = 'https://qodeh.com/images/og-image_quantum-technology-map.jpg'
OG_IMAGE_ALT = 'A night sky of quantum hardware: a dilution refrigerator, a crystal of trapped ions, laser light, trapped-ion stars and qubit chips'
OG_CREDITS_URL = 'https://github.com/qraveh/qt-map/blob/main/build/social/CREDITS.md'

def og_image_size():
    """(width, height) read from the JPEG itself, so og:image:width/height cannot drift from the file
    when the image is replaced. Parses the SOFn marker; stdlib only, the pinned build gains no dependency.
    A missing or unreadable file stops the build: og:image pointing at nothing is worse than no build."""
    if not os.path.exists(OG_IMAGE_FILE):
        raise SystemExit('sharing image missing: ' + OG_IMAGE_FILE)
    data = open(OG_IMAGE_FILE, 'rb').read()
    if data[:2] != bytes([0xFF, 0xD8]):
        raise SystemExit('sharing image is not a JPEG: ' + OG_IMAGE_FILE)
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m in sof:
            return int.from_bytes(data[i + 7:i + 9], 'big'), int.from_bytes(data[i + 5:i + 7], 'big')
        if m == 0xFF or m == 0x01 or 0xD0 <= m <= 0xD8:
            i += 2 if m != 0xFF else 1
            continue
        i += 2 + int.from_bytes(data[i + 2:i + 4], 'big')
    raise SystemExit('no SOF marker in the sharing image: ' + OG_IMAGE_FILE)

def abstract(lang):
    """the Atlas in one sentence, per language — the page's description without its language/licence tail, and the abstract of
    the Zenodo record (the editor's text for ORCID, 30 Sep 2026: build/zenodo_meta.py writes it into .zenodo.json)"""
    NN,NM=_counts()
    return pick(lang,(f'Every quantum-computing technology ({NN}) and every quantum machine built, announced or planned ({NM}): analysed and summarised, partitioned by seven stable design attributes, compared and combined in dozens of ways — with a brief on every technology and a card on every machine.',
                  f'Все технологии квантовых вычислений ({NN}) и все построенные, объявленные или запланированные квантовые машины ({NM}): проанализированы и сведены, разбиты по семи устойчивым атрибутам конструкции, сопоставлены и скомбинированы десятками способов — с обзором на каждую технологию и карточкой на каждую машину.',
                  f'כל טכנולוגיות המחשוב הקוונטי ({NN}) וכל המכונות הקוונטיות שנבנו, הוכרזו או תוכננו ({NM}): מנותחות ומסוכמות, מחולקות לפי שבע תכונות תכן יציבות, מושוות ומשולבות בעשרות דרכים — עם תקציר לכל טכנולוגיה וכרטיס לכל מכונה.'))

def seo_description(lang):
    """the sentence search engines show under the title — at most 160 characters (Bing's rule; Google cuts at about 155): the
    abstract's own words, shortened (3 Oct 2026, the editor's word; Bing's analyzer had flagged the 315-character description).
    og:description, the JSON-LD and the Zenodo record keep the full abstract."""
    NN,NM=_counts()
    return pick(lang,(f'Every quantum-computing technology ({NN}) and every quantum machine built, announced or planned ({NM}), compared on seven design attributes — a brief on each.',
                      f'Все технологии квантовых вычислений ({NN}) и все квантовые машины ({NM}), сопоставленные по семи атрибутам конструкции, с обзором о каждой.',
                      f'כל טכנולוגיות המחשוב הקוונטי ({NN}) וכל המכונות הקוונטיות שנבנו, הוכרזו או תוכננו ({NM}), מושוות לפי שבע תכונות תכן — עם תקציר לכל טכנולוגיה וכרטיס לכל מכונה.'))

def page_title(lang):
    """the document title: the work's name in the page's language, the English name after it on the other pages"""
    return TITLE_L[lang] + (' — Quantum Technology Atlas' if lang!='en' else '')

def head_meta(cfg):
    if cfg['mode']=='internal': return '<meta name="color-scheme" content="light dark">'
    doi=cfg['doi_concept']; cite_doi='<meta name="citation_doi" content="'+doi+'">'; ident='https://doi.org/'+doi; NN,NM=_counts(); pl=cfg.get('page_lang','en')
    # the languages by their own names, not "bilingual" (29 Sep 2026: a third language joined)
    desc=abstract(pl)+' '+' / '.join(NATIVE[L] for L in LANGS)+'; CC BY 4.0.'
    seo=seo_description(pl)
    assert len(seo)<=160, 'meta description over 160 characters (%s): %d' % (pl, len(seo))
    # one page per language (27 Sep 2026): the alternates name every language page, x-default the English one
    site=cfg.get('site',SITE); alts=''.join(f'<link rel="alternate" hreflang="{L}" href="{site}{FOLDER[L]}">' for L in LANGS)+f'<link rel="alternate" hreflang="x-default" href="{site}">'
    ogw, ogh = og_image_size()
    ld={"@context":"https://schema.org","@type":"ScholarlyArticle","name":"Quantum Technology Atlas","headline":"Quantum Technology Atlas","version":cfg['edition'],"datePublished":cfg['date'],"codeRepository":cfg.get('repo'),"inLanguage":list(LANGS),
        "author":{"@type":"Person","name":cfg['author']},"publisher":{"@type":"Organization","name":cfg['publisher'],"url":"https://qodeh.com"},
        "license":"https://creativecommons.org/licenses/by/4.0/","isAccessibleForFree":True,"identifier":ident,"sameAs":ident,"url":cfg['url'],"image":OG_IMAGE_URL,"description":desc,
        "keywords":["quantum computing","quantum error correction","superconducting qubits","trapped ions","neutral atoms","photonic quantum computing","spin qubits","technology landscape","technology graph"]}
    # the <title> belongs in <head> (3 Oct 2026: it had been the first element of <body>; browsers hoist it, Bing's analyzer reported "Title tag missing")
    return (f'<title>{html.escape(page_title(pl))}</title>\n<meta name="color-scheme" content="light dark">\n<meta name="description" content="'+html.escape(seo)+'">\n'
            f'<meta name="author" content="{cfg["author"]}">\n<meta name="citation_title" content="Quantum Technology Atlas">\n<meta name="citation_author" content="{cfg["author"]}">\n'
            f'<meta name="citation_publication_date" content="{cfg["date"].replace("-","/")}">\n<meta name="citation_publisher" content="{cfg["publisher"]}">\n{cite_doi}\n<meta name="citation_language" content="{pl}">\n'
            f'<meta name="DC.title" content="Quantum Technology Atlas"><meta name="DC.creator" content="{cfg["author"]}"><meta name="DC.publisher" content="{cfg["publisher"]}"><meta name="DC.date" content="{cfg["date"]}"><meta name="DC.identifier" content="{ident}"><meta name="DC.rights" content="CC BY 4.0"><meta name="DC.language" content="{", ".join(LANGS)}">\n'
            f'<meta property="og:type" content="article"><meta property="og:title" content="Quantum Technology Atlas"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{cfg["url"]}">\n'
            # og:image:* attach to the most recently seen og:image, so they follow it here and nowhere else
            f'<meta property="og:image" content="{OG_IMAGE_URL}"><meta property="og:image:width" content="{ogw}"><meta property="og:image:height" content="{ogh}"><meta property="og:image:alt" content="{html.escape(OG_IMAGE_ALT)}"><meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="license" href="https://creativecommons.org/licenses/by/4.0/"><link rel="canonical" href="{cfg["url"]}">{alts}\n'
            '<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>')

PAGE_LANGS=tuple(LANGS)   # one page per language (27 Sep 2026; three since 29 Sep 2026); every other language's large blocks are fetched on demand
LANG_WAIT={'en':'The English text is loading…','ru':'Русский текст загружается…','he':'הטקסט בעברית נטען…'}
LANG_FAIL={'en':'The English text did not load. <a href="%P">Open the English page</a> or <a href="#" data-langretry="en">try again</a>.',
           'ru':'Русский текст не загрузился. <a href="%P">Открыть русскую страницу</a> или <a href="#" data-langretry="ru">повторить</a>.',
           'he':'הטקסט בעברית לא נטען. <a href="%P">פתח את הדף בעברית</a> או <a href="#" data-langretry="he">נסה שוב</a>.'}

def prose_div(L,k,html_,fallback=False):
    """a language's prose block; one whose text is English in place of the language's own (its report not written yet) says so"""
    return '<div class="prose lang-%s"%s>%s</div>'%(L,fb_attrs(L) if fallback else ' lang="%s"'%L,html_)
_BL_SPLIT=re.compile(r'(?=<div class="bl lang-\w+"[ >])'); _BL_LANG=re.compile(r'<div class="bl lang-(\w+)"')
def page_blocks(blocks_by_lang, briefs_block, page_lang, fallback):
    """The page of one language: its own prose and brief halves inline; every other language's prose and brief halves replaced by
    placeholders (data-lang-slot) that the page fills after its first paint from dist/lang/<lang>.js (fragments()). The briefs'
    index and every short inline group (UI strings, headings' twins) stay in the page."""
    prose={}
    for L,parts in blocks_by_lang.items():
        for k,html_ in parts.items():
            prose[(L,k)]=prose_div(L,k,html_,fallback.get(L)) if L==page_lang else \
                '<div class="prose lang-%s" lang="%s" data-lang-slot="%s:prose:%s"><p class="langwait">%s</p></div>'%(L,L,L,k,LANG_WAIT.get(L,LANG_WAIT['en']))
    def sec(m):
        out=[]
        for x in [x for x in _BL_SPLIT.split(m.group(2)) if x]:
            L=_BL_LANG.match(x).group(1)
            out.append(x if L==page_lang else '<div class="bl lang-%s" data-lang-slot="%s:brief:%s"><p class="langwait">%s</p></div>'%(L,L,m.group(1),LANG_WAIT.get(L,LANG_WAIT['en'])))
        return '<section class="brief" id="brief-%s" hidden>%s</section>'%(m.group(1),''.join(out))
    return prose,re.sub(r'<section class="brief" id="brief-(\w+)" hidden>(.*?)</section>',sec,briefs_block,flags=re.S)
def fragments(blocks_by_lang, briefs_block, fallback):
    """{lang: {slot: html}} — every language's prose and brief halves, the same for every page (the slots are keyed by language);
    the brief halves as briefs_block has them (a non-English Sources list is a clone of the English one, filled at load)"""
    frags={L:{} for L in LANGS}
    for L,parts in blocks_by_lang.items():
        for k,html_ in parts.items(): frags[L]['prose:'+k]=prose_div(L,k,html_,fallback.get(L))
    for m in re.finditer(r'<section class="brief" id="brief-(\w+)" hidden>(.*?)</section>',briefs_block,flags=re.S):
        for x in [x for x in _BL_SPLIT.split(m.group(2)) if x]: frags[_BL_LANG.match(x).group(1)]['brief:'+m.group(1)]=x
    return frags

LANG_JS=r"""(function(){var app=document.getElementById('app');if(!app)return;var PL=app.getAttribute('data-page-lang')||'en';var OTHERS=[];try{OTHERS=JSON.parse(app.getAttribute('data-other-langs')||'[]');}catch(e){}var BASE=app.getAttribute('data-lang-base')||'lang/';
var LG=window.__LANGS||{list:['en'],folder:{en:''}};
var loaded={},loading={};loaded[PL]=true;
// the hints (window.__TIPS, 29 Dec 2026): this page carries its own language's; another language's come with its fragment (dist/lang/<L>.js
// sets window.__TIPS[L]), and until then a hint of that language shows this page's text — the entry inherits from this page's hints
var TP=window.__TIPS=window.__TIPS||{};for(var ti=0;ti<OTHERS.length;ti++){TP[OTHERS[ti]]=Object.assign(Object.create(TP[PL]||null),TP[OTHERS[ti]]||{});}
// the long texts of the graph (window.__GTEXT, 2 Jan 2027): likewise; the cards and the Find list read them from window.__GRAPH
function graphText(L){var t=(window.__GTEXT||{})[L],G=window.__GRAPH;if(!t||!G)return;G.nodes.forEach(function(n){var x=t.n[n.id]||[];if(n.desc&&x[0]!=null)n.desc[L]=x[0];if(n.attrs&&x[1]!=null)n.attrs[L]=x[1];});var k=0;G.edges.forEach(function(e){if(!e.price)return;var x=t.e[k++]||[];if(x[0]!=null)e.price[L]=x[0];if(e.mitig&&x[1]!=null)e.mitig[L]=x[1];});if(window.__findInvalidate)window.__findInvalidate();}
function fill(L){graphText(L);var F=(window.__LANGFRAG||{})[L];if(!F)return false;var h=location.hash||'',hid=h.length>1?decodeURIComponent(h.slice(1)):'',had=!!(hid&&document.getElementById(hid));var slots=document.querySelectorAll('[data-lang-slot^="'+L+':"]');for(var i=0;i<slots.length;i++){var ph=slots[i];var html=F[ph.getAttribute('data-lang-slot').slice(L.length+1)];if(html==null)continue;var t=document.createElement('template');t.innerHTML=html;var nodes=[].slice.call(t.content.childNodes);ph.replaceWith.apply(ph,nodes);for(var k=0;k<nodes.length;k++){if(nodes[k].nodeType===1&&window.__hydrate)window.__hydrate(nodes[k]);}}loaded[L]=true;document.documentElement.classList.remove('lang-loading');if(window.__relabelMap)window.__relabelMap();if(hid&&!had&&h.indexOf('#brief-')!==0&&document.getElementById(hid)&&window.__revealHash)window.__revealHash(h);return true;}   // the hash's target only if it came with this fragment: a late fragment never pulls the reader back to a target that was already there (30 Sep 2026)
function load(L,cb){if(loaded[L]||OTHERS.indexOf(L)<0){if(cb)cb();return;}if(loading[L]){loading[L].push(cb);return;}loading[L]=[cb];var s=document.createElement('script');s.src=BASE+L+'.js';s.async=true;s.onload=function(){fill(L);var q=loading[L]||[];delete loading[L];for(var i=0;i<q.length;i++){if(q[i])q[i]();}};s.onerror=function(){var q=loading[L]||[];delete loading[L];document.documentElement.classList.remove('lang-loading');failed(L);for(var i=0;i<q.length;i++){if(q[i])q[i]();}};document.head.appendChild(s);}
// the fragment did not arrive (offline copy without lang/, a blocked request): every waiting slot says so once and points at the page
// that carries this language in full; a retry link tries the fragment again (27 Sep 2026)
var FAILMSG=@@FAILMSG@@,WAITMSG=@@WAITMSG@@;
function pageOf(L){var up=BASE.replace(/lang\/$/,'');return up+((LG.folder||{})[L]!=null?LG.folder[L]:L+'/')+'index.html';}   // the language's own page: langs.FOLDER
function failed(L){var msg=(FAILMSG[L]||FAILMSG.en).replace('%P',pageOf(L));var slots=document.querySelectorAll('[data-lang-slot^="'+L+':"] .langwait');for(var i=0;i<slots.length;i++){slots[i].innerHTML=msg;slots[i].classList.add('langfail');}}
document.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('a[data-langretry]'):null;if(!a)return;e.preventDefault();var L=a.getAttribute('data-langretry');var slots=document.querySelectorAll('[data-lang-slot^="'+L+':"] .langwait');for(var i=0;i<slots.length;i++){slots[i].classList.remove('langfail');slots[i].textContent=WAITMSG[L]||WAITMSG.en;}document.documentElement.classList.add('lang-loading');load(L);});
window.__loadLang=load;window.__langLoaded=function(L){return !!loaded[L];};
window.__langReady=function(L){return new Promise(function(res){load(L,res);});};
var idle=window.requestIdleCallback||function(f){setTimeout(f,800);};
window.addEventListener('load',function(){idle(function(){for(var i=0;i<OTHERS.length;i++)load(OTHERS[i]);});});
})();""".replace('@@FAILMSG@@',json.dumps(LANG_FAIL,ensure_ascii=False)).replace('@@WAITMSG@@',json.dumps(LANG_WAIT,ensure_ascii=False))

# A language switch keeps the reader's place (the editor, 29 Sep 2026). Before the switch: the block-level element at the window's top edge
# (under the phone's page bar), its container in its language (an id with the language prefix, a folding section, the brief's language
# half — the two bodies mirror each other paragraph by paragraph), its index among the container's blocks and the share of it above the
# edge. After the switch the twin (the other prefix; the same index) is put at the same share — and again once the other language's
# fragment has arrived, unless the reader (or a link) has moved the page meanwhile; a missing twin falls back to its container's top.
# The map card, the Find list and the brief's scroll boxes keep their scroll fraction. setLang calls window.__keepPlace(from, to).
PLACE_JS=r"""(function(){var app=document.getElementById('app');if(!app)return;
var BLK='p,li,h2,h3,h4,table,figure,blockquote,pre,.secbody>*',OVER='#insp,#findbar,#floatlang,#fbk,#fbkpop,#maptip,#tocdrawer,.tip',gen=0;
function sw(s,a,b){return s.replace(new RegExp('(^|-)'+a+'-'),'$1'+b+'-');}
function edge(){var m=document.querySelector('.mobilebar');var r=m&&m.getBoundingClientRect();return (r&&r.height&&r.top<=1&&r.bottom>0)?r.bottom:0;}
function box(e){var r=e.getBoundingClientRect();return (r.width||r.height)?r:null;}
function pick(c,y){var l=c.querySelectorAll(BLK);for(var i=0;i<l.length;i++){var r=box(l[i]);if(r&&r.bottom>y)return l[i];}return null;}   // document order: the first block still reaching below the line
function anchor(y){var m=document.querySelector('main');if(!m)return null;var mr=m.getBoundingClientRect(),hit=null,xs=[mr.left+mr.width/2,mr.left+24,mr.right-24];   // the right edge too: a right-to-left text starts there (29 Sep 2026)
 for(var i=0;i<xs.length&&!hit;i++){var es=document.elementsFromPoint(xs[i],y+1)||[];for(var k=0;k<es.length;k++){if(m.contains(es[k])&&!es[k].closest(OVER)){hit=es[k];break;}}}
 var a=hit?(hit.closest(BLK)||hit):m;if(!m.contains(a))a=m;for(var n=0;n<12;n++){var d=pick(a,y);if(!d)break;a=d;}return a===m?null:a;}
function sib(c,L,O){var p=c.parentElement,k=0,i,ch;if(!p)return null;ch=p.children;   // a language block's twin: the same-rank sibling of the other language
 for(i=0;i<ch.length&&ch[i]!==c;i++)if(ch[i].tagName===c.tagName&&ch[i].classList.contains('lang-'+L))k++;
 for(i=0;i<ch.length;i++)if(ch[i].tagName===c.tagName&&ch[i].classList.contains('lang-'+O)&&!k--)return ch[i];return null;}
function twin(c,L,O){var t;if(c.id){t=document.getElementById(sw(c.id,L,O));if(t&&t!==c)return t;}
 var s=c.classList.contains('secbody')&&c.getAttribute('data-sec');if(s){t=document.querySelector('.secbody[data-sec="'+sw(s,L,O)+'"]');if(t&&t!==c)return t;}
 return c.classList.contains('lang-'+L)?sib(c,L,O):null;}
function up(c,lb,L){if(c===lb)return null;var u=c.parentElement&&c.parentElement.closest('[id^="'+L+'-"],.secbody[data-sec],section.brief,.lang-'+L);return (u&&u!==lb&&lb.contains(u))?u:lb;}
function record(L,O){var y=edge(),a=anchor(y),rec={L:L,O:O,y:y,p:[],b:[]};
 if(a){var r=box(a);if(r){if(r.top<=y)rec.f=Math.min(1,(y-r.top)/(r.height||1));else rec.off=r.top-y;}
  var lb=a.closest('.lang-'+L);if(!lb)rec.el=a;   // the map: the same element in both languages
  else{var c=(a===lb||(a.id&&sw(a.id,L,O)!==a.id))?a:up(a,lb,L);rec.lb=lb;rec.c=c;rec.i=(c===a)?-1:[].indexOf.call(c.querySelectorAll(BLK),a);}}
 ['insp','findlist'].forEach(function(id){var e=document.getElementById(id);if(e&&!e.hidden&&e.scrollHeight>e.clientHeight)rec.p.push({e:e,f:e.scrollTop/e.scrollHeight});});
 document.querySelectorAll('#app .lang-'+L+' details.fold[open] .tbl').forEach(function(t){if(t.scrollTop>0){var lb=t.closest('.lang-'+L);rec.b.push({lb:lb,i:[].indexOf.call(lb.querySelectorAll('details.fold .tbl'),t),f:t.scrollTop/t.scrollHeight});}});
 return rec;}
function target(rec){if(rec.el)return rec.el.isConnected?{t:rec.el,x:1}:null;if(!rec.c)return null;
 for(var c=rec.c,first=true;c;c=up(c,rec.lb,rec.L),first=false){var tc=twin(c,rec.L,rec.O);if(!tc)continue;   // the other language still loading: its block's top for now
  if(!first||rec.i<0)return {t:tc,x:first};var e=tc.querySelectorAll(BLK)[rec.i];return e?{t:e,x:1}:{t:tc,x:0};}return null;}
function reveal(el){for(var p=el;p&&p!==app;p=p.parentElement){if(p.tagName==='DETAILS'&&!p.open&&p!==el)p.open=true;if(p.hidden&&p.classList.contains('secbody')&&window.__setFold)window.__setFold(p.getAttribute('data-sec'),true,false);}}
function apply(rec){var g=target(rec);if(g)reveal(g.t);
 rec.p.forEach(function(x){if(!x.e.hidden&&x.e.scrollHeight)x.e.scrollTop=x.f*x.e.scrollHeight;});
 rec.b.forEach(function(x){var t=sib(x.lb,rec.L,rec.O),b=t&&t.querySelectorAll('details.fold .tbl')[x.i];if(b&&b.scrollHeight)b.scrollTop=x.f*b.scrollHeight;});
 var r=g&&box(g.t);if(!r)return;var d=r.top-rec.y+(g.x?(rec.f!=null?rec.f*r.height:-(rec.off||0)):0);if(Math.abs(d)>=1)window.scrollTo(window.scrollX,window.scrollY+d);}
window.__keepPlace=function(L,O){var rec=record(L,O),my=++gen,moved=false,y1=null,waiting=false;
 function sc(){if(y1!=null&&Math.abs(window.scrollY-y1)>2)moved=true;}function hc(){moved=true;}
 function done(){window.removeEventListener('scroll',sc);window.removeEventListener('hashchange',hc);}
 function put(){try{apply(rec);}catch(e){}y1=window.scrollY;}
 function settle(last){requestAnimationFrame(function(){requestAnimationFrame(function(){if(my===gen&&!moved)put();if(last)done();});});}   // after the resize observers (the tables' zoom) have run
 window.addEventListener('scroll',sc,{passive:true});window.addEventListener('hashchange',hc);
 return {now:function(){put();waiting=!!(window.__langLoaded&&!window.__langLoaded(O));settle(!waiting);},
  later:function(){try{if(my!==gen||moved||app.getAttribute('data-lang')!==O){done();return;}put();settle(true);}catch(e){done();}}};};
})();"""

def compose(cfg,page_lang,prose,briefs_page,tocs,mapsecs,B,others,lang_base,fallback=None):
    dl=page_lang; fallback=fallback or {}
    D3=open(os.path.join(ROOT,'build','vendor','d3.v7.min.js'),encoding='utf-8').read()
    sectitles={h[0].replace('en-',''):h[2] for h in tocs['en'] if h and len(h)>2}
    each=lambda f:''.join(f(L) for L in LANGS)   # one block per language, in langs.LANGS order
    body=f"""<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700&family=Golos+Text:wght@400;500;600&family=Heebo:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap">
<style>{CSS}</style>
<div id="app" data-lang="{dl}" data-page-lang="{dl}" data-other-langs='{json.dumps(others)}' data-lang-base="{lang_base}" data-edition="{cfg['edition']}">
<a class="skip" href="#map">{pick(dl,('Skip to the map','К карте','דלג אל המפה'))}</a>
{navchrome(dict(cfg,default_lang=dl))}
{masthead(dict(cfg,page_lang=dl))}
<div class="page">
 <nav class="toc" aria-label="contents"><button type="button" class="findopen tocfind" data-findopen="1" title="{FIND_HINT[dl]}"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><circle cx="6.5" cy="6.5" r="4.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 10l4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg> {spans(('Find in the Atlas','Поиск по Атласу','חיפוש באטלס'))} <kbd>/</kbd></button>{each(lambda L:'<div class="lang-%s">%s</div>'%(L,COURSE.into_toc(toc_html(tocs[L],L,cfg['graph_sec'],fallback=fallback.get(L)),L,dl)))}</nav>
 <main>
  <div id="map">{each(lambda L:'<div class="lang-%s">%s</div>'%(L,mapsecs[L]))}</div>
  <div id="mapbody"><div class="mapfull">{MAPUI.replace("{LISTSW}",LISTS.stage_buttons()).replace("{MAPLEAD}",map_lead(cfg["graph_sec"]))}</div></div>
  {each(lambda L:prose[(L,'a')])}
  {each(lambda L:prose[(L,'b1')])}
  {briefs_page}
  {each(lambda L:prose[(L,'b2')])}
  {footer(cfg)}
 </main>
</div>
{feedback_html(cfg)}
</div>
<script>window.__LANGS={LG.js_config()};
// the page's scripts write a UI string as one span per language: __LS(English, Russian[, Hebrew]) — a missing language shows the English text, marked (29 Sep 2026)
window.__LS=function(){{var a=arguments,G=window.__LANGS;return G.list.map(function(L,i){{var x=a[i],fb=(x==null||x==='');return '<span class="lang-'+L+'"'+(fb&&i?' lang="en"'+(G.dir[L]==='rtl'?' dir="ltr"':''):'')+'>'+(fb?a[0]:x)+'</span>';}}).join('');}};</script>
<script>window.__GRAPH={json.dumps(graph_page(dl),ensure_ascii=False,separators=(',',':'))};window.__MACH={json.dumps(mach_packed(),ensure_ascii=False,separators=(',',':'))};{MACH_UNPACK_JS}window.__SHORT={json.dumps(SHORT,ensure_ascii=False,separators=(',',':'))};window.__TABLE={json.dumps(node_table.table_json(G),ensure_ascii=False,separators=(',',':'))};window.__KEYREFS={json.dumps(BR.key_refs_slim(BR.key_refs_all(B)),ensure_ascii=False,separators=(',',':'))}</script>
<script>window.__PICS={json.dumps(pics_slim(),ensure_ascii=False,separators=(',',':'))};window.__ORGS={json.dumps(orgs_slim(),ensure_ascii=False,separators=(',',':'))}</script>
<script>window.__SECTITLES={json.dumps(sectitles,ensure_ascii=False,separators=(',',':'))};window.__COURSE={COURSE.js()};</script>
<script>{D3}</script>
<script>window.__TIPS={json.dumps(tips_page(dl),ensure_ascii=False,separators=(',',':'))};</script>
<script>{LANG_JS}</script>
<script>{PLACE_JS}</script>
<script>
(function(){{const app=document.getElementById('app'); let boot=true;
 // the reader's place (PLACE_JS, 29 Sep 2026): found before the switch, restored after it and again when the language's fragment has arrived
 // any language of window.__LANGS (langs.LANGS); <html lang dir> follow the language shown, so a right-to-left language mirrors the page (29 Sep 2026)
 const LG=window.__LANGS, ok=x=>LG.list.indexOf(x)>=0;
 function setLang(l){{if(!ok(l))l='{dl}'; const was=app.getAttribute('data-lang'); let keep=null; if(!boot&&was!==l&&window.__keepPlace){{try{{keep=window.__keepPlace(was,l);}}catch(e){{}}}}
  app.setAttribute('data-lang',l); document.querySelectorAll('[data-setlang]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.setlang===l))); document.documentElement.lang=l; document.documentElement.dir=LG.dir[l]||'ltr'; try{{localStorage.setItem('qtech-lang',l);}}catch(e){{}} if(window.__langLoaded&&!window.__langLoaded(l)){{document.documentElement.classList.add('lang-loading'); if(window.__loadLang)window.__loadLang(l,keep?keep.later:null);}} if(window.__relabelMap)window.__relabelMap(); if(keep){{try{{keep.now();}}catch(e){{}}}}}}
 // the reader's stored choice; else the browser's language when the Atlas has it (ru → ru, he / iw → he); else this page's own
 let l='{dl}'; try{{const s=localStorage.getItem('qtech-lang'), nv=(navigator.language||'').toLowerCase(), bl=nv.startsWith('ru')?'ru':((nv.startsWith('he')||nv.startsWith('iw'))?'he':''); l=ok(s)?s:(ok(bl)?bl:'{dl}');}}catch(e){{}}
 document.querySelectorAll('[data-setlang]').forEach(b=>b.addEventListener('click',()=>setLang(b.dataset.setlang)));
 window.__setLang=setLang; setLang(l); boot=false;
}})();
</script>
<script>{NAVJS}</script>
<script>{JS}</script>
<script>{LISTS.stage_js(LG.up(dl),CSS)}</script>
<script>{BRIEF_JS}</script>
<script>{FIND_JS}</script>
<script>window.__GTIPS={json.dumps(BR.GTIPS,ensure_ascii=False,separators=(',',':'),sort_keys=True)};</script>
<script>(function(){{var T=window.__GTIPS||{{}};function run(root){{var as=(root||document).querySelectorAll('a.tag-link[data-g]');for(var i=0;i<as.length;i++){{var c=as[i].getAttribute('data-g');if(T[c])as[i].setAttribute('title',T[c]);as[i].removeAttribute('data-g');}}}}run(document);(window.__hydrators=window.__hydrators||[]).push(run);}})();{GTIP_JS}</script><script>{FOLD_JS}</script><script>{TAG_JS}</script>
<script>{FEEDBACK_JS}</script>
<script>window.__hydrate=function(root){{var hs=window.__hydrators||[];for(var i=0;i<hs.length;i++){{try{{hs[i](root);}}catch(e){{}}}}}};if(window.__relabelMap)window.__relabelMap();</script>
"""
    return LG.fill_twins(body)   # every language group of the templates gets its missing languages (the English text, marked) — langs.fill_twins

def build(cfg=PUBLIC):
    # every language of langs.LANGS (29 Sep 2026): its report when it exists, else the English one — the page is built all the same,
    # its prose marked as English (lang="en", dir="ltr" in a right-to-left language) until the translation arrives
    reports=cfg.get('reports') or {'en':cfg['report_en']}
    TXT={}; fallback={}
    for L in LANGS:
        p=reports.get(L)
        fallback[L]=not (p and os.path.exists(p))
        if fallback[L]: print('%s: %s missing — English text used'%(L,os.path.basename(p or 'report_%s.md'%L.upper())))
        TXT[L]=report_numbers(open(reports['en'] if fallback[L] else p,encoding='utf-8').read(),L)
    regmap=json.load(open(cfg['regmap'],encoding='utf-8')) if cfg.get('regmap') else None
    BR.configure(cfg['mode'],dirs=cfg.get('briefs_dirs'),regmap=regmap,table_num=cfg['table_num'],id_sections=cfg['id_sections'])
    B=BR.load_briefs()
    for b in B:   # the briefs name the register's counts through placeholders ({{N_T_RO_S2C_MACHINES}} …, 29 Sep 2026)
        for L in LANGS:
            LL='en' if b['fallback'].get(L) else L   # an untranslated brief shows the English text: its numbers in English words too
            if '{{' in b[L]['body']: b[L]['body']=report_numbers(b[L]['body'],LL)
            for k,v in list(b[L]['meta'].items()):
                if isinstance(v,str) and '{{' in v: b[L]['meta'][k]=report_numbers(v,LL)
    ids={b['id'] for b in B}
    colours=BR.family_colours(G)
    BR.TOOLTIPS=lambda h,lang:tooltips(h,lang,briefs=True)
    BR.FOLD=lambda h,lang,bid:foldable(h,lang,levels=('h3',),idprefix='brief-'+bid+'-'+lang)
    briefs_block=BR.briefs_section_html(B,brief_md2html,colours)
    _no=lambda x:x.count('<a class="org" href="')
    bodies={}; tocs0={}
    for L in LANGS:
        h,tocs0[L]=convert(TXT[L],L)
        h=insert_after_h3_table(h,'3.1',radars_block(L))
        h=insert_before_h2(h,L+'-s0',glossary_html(L))   # the Glossary closes About
        h=tag_sortables(h); h=BR.link_node_ids(h,ids); h=BR.autolink(h); h=foldable(h,L)
        # organisation names link to their pages, block by block, once the bodies are complete (29 Sep 2026; after the folds, so that a
        # table caption moved into its fold's summary stays plain)
        bodies[L]=link_org_blocks(h)
    briefs_block=link_org_blocks(briefs_block)
    # every table numbered (the editor's order of 23 Nov 2026, build/tables.py): the report per chapter («Table 8-3»), each
    # brief's half per document («Table 1»); then every {{TBL:key}} of the text replaced by its number, linked to the table
    TBLKEYS={}
    for L in LANGS:
        bodies[L],TBLKEYS[L]=TB.number_report(bodies[L],L)
    briefs_block=TB.number_briefs(briefs_block)
    for L in LANGS:
        bodies[L]=TB.resolve(bodies[L],L,TBLKEYS[L],'the report')
    briefs_block=TB.resolve_halves(briefs_block,TBLKEYS)
    halves=[x for x in _BL_SPLIT.split(briefs_block)]
    norg={L:(_no(bodies[L]),sum(_no(x) for x in halves if x.startswith('<div class="bl lang-%s"'%L))) for L in LANGS}
    mapsecs={L:map_block(L,cfg['graph_sec']) for L in LANGS}
    blocks={}; tocs={}
    for L in LANGS:
        a,b=split_after_s2(bodies[L],L); b1,b2=split_before_num(b,tocs0[L],cfg['sources_num'])
        blocks[L]=dict(a=a,b1=b1,b2=b2); tocs[L]=toc_with_briefs(tocs0[L],L,cfg['sources_num'])+[('changelog-'+L,'◷',pick(L,CHANGELOG_HEADS),2)]   # the colophon's Changelog, last (27 Nov 2026)
    briefs_full=BR.expand_clones(briefs_block)   # a page whose own language is not English carries its Sources lists in full
    # the language fragments (dist/lang/<lang>.js): every language's prose and brief halves, fetched by the other languages' pages
    os.makedirs(os.path.join(ROOT,'dist','lang'),exist_ok=True)
    TIPS=tips_dict()   # the language's hints, first in its file: the other languages' pages carry only their own (tips_page, 29 Dec 2026)
    for L,F in fragments(blocks,briefs_block,fallback).items():
        open(os.path.join(ROOT,'dist','lang',L+'.js'),'w',encoding='utf-8',newline='\n').write(
            'window.__TIPS=window.__TIPS||{};window.__TIPS[%s]=%s;\n'%(json.dumps(L),json.dumps(TIPS[L],ensure_ascii=False,separators=(',',':')))+
            'window.__GTEXT=window.__GTEXT||{};window.__GTEXT[%s]=%s;\n'%(json.dumps(L),json.dumps(graph_text(L),ensure_ascii=False,separators=(',',':')))+
            'window.__LANGFRAG=window.__LANGFRAG||{};window.__LANGFRAG[%s]=%s;\n'%(json.dumps(L),json.dumps(F,ensure_ascii=False,separators=(',',':'))))
    sizes=[]; page_html={}
    for pl in PAGE_LANGS:
        prose,briefs_page=page_blocks(blocks,briefs_full if pl!='en' else briefs_block,pl,fallback)
        body=compose(cfg,pl,prose,briefs_page,tocs,mapsecs,B,LG.others(pl),LG.up(pl)+'lang/',fallback)
        outdir=os.path.join(ROOT,'dist',FOLDER[pl]) if FOLDER[pl] else os.path.join(ROOT,'dist'); os.makedirs(outdir,exist_ok=True)
        out_full=os.path.join(outdir,os.path.basename(cfg['out_full']))
        pcfg=dict(cfg,url=cfg['url']+FOLDER[pl],page_lang=pl)
        full=f'<!doctype html>\n<html lang="{pl}" dir="{direction(pl)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{head_meta(pcfg)}<style>img{{max-width:100%}}[hidden]{{display:none!important}}</style></head><body>'+body+'</body></html>'
        open(out_full,'w',encoding='utf-8',newline='\n').write(full)
        page_html[pl]=full
        if pl=='en':
            os.makedirs(os.path.dirname(cfg['out_body']),exist_ok=True); open(cfg['out_body'],'w',encoding='utf-8',newline='\n').write(body)
        # the directory's default document: the public address is the directory (…/quantum-technology-atlas/, …/ru/, …/he/), the record
        # pages link to index.html so that the links also work from a folder on disk; a copy, not committed (27 Sep 2026)
        open(os.path.join(outdir,'index.html'),'w',encoding='utf-8',newline='\n').write(full)
        sizes.append('%s %d KB'%(pl,len(full)//1024))
    pending=' · '.join('%s %d'%(L,sum(1 for b in B if b['fallback'].get(L))) for L in LANGS if L!='en')
    # every record at its own address (build/pages.py): the cards, the briefs, the narratives, the organisations, the pictures
    import pages
    pages.ORG_LINKS=link_org_blocks   # the record pages link organisations block by block too (29 Sep 2026)
    pages.TABLES=lambda body,lang,plain=False: (TB.resolve_plain(body,lang,TBLKEYS[lang],'a record page') if plain else
                                                TB.resolve(TB.number_doc(body,lang),lang,TBLKEYS[lang],'a record page'))   # their tables numbered per page, the report's keys resolved (20261123-2)
    site=pages.Site(dict(cfg,og_image=OG_IMAGE_URL),G,json.load(open(MACH_PATH,encoding='utf-8')),B,BR,brief_md2html,colours,page_html,CSS,
                    json.dumps(tips_dict(),ensure_ascii=False,separators=(',',':')),GTIP_JS,TAG_JS,BR.key_refs_all(B))
    npages=site.build(PAGE_LANGS)
    LISTS.write(os.path.join(ROOT,'dist'))   # the two lists: assets/lists.js, assets/lists-data.js (2 Jan 2027); after the record pages' styles, which the card in the list shares
    if cfg['mode']=='public': sync_readme(TXT['en'])
    print('built', cfg['mode'], '; '.join(sizes),';',len(B),'briefs; briefs still in English:',pending,';',npages,'record pages (%s)'%' · '.join('%s %d'%(L,site.written_by.get(L,0)) for L in PAGE_LANGS))
    print('organisation links: report %s; briefs %s; record pages %d'%(' · '.join('%s %d'%(L,norg[L][0]) for L in LANGS),' · '.join('%s %d'%(L,norg[L][1]) for L in LANGS),site.org_links))


def sync_readme(report_en):
    """README.md carries the report's About paragraphs between <!-- about:begin --> and <!-- about:end --> (the GitHub landing text
    drifted from the page until 27 Sep 2026: it still denied the superconducting network node the page had granted)."""
    m=re.search(r'^## About the Atlas\n(.*?)(?=^## )',report_en,flags=re.M|re.S)
    if not m: raise SystemExit('README sync: the report has no "## About the Atlas" section')
    about='## About the Atlas — the five questions\n\n'+m.group(1).strip()+'\n'
    rp=os.path.join(ROOT,'README.md'); r=open(rp,encoding='utf-8').read()
    new=re.sub(r'(<!-- about:begin[^>]*-->\n).*?(<!-- about:end -->)',lambda mm: mm.group(1)+about+mm.group(2),r,count=1,flags=re.S)
    if new==r and about not in r: raise SystemExit('README sync: markers not found')
    # the README's own counts are placeholders too: <!-- n:N_MACHINES -->182<!-- /n --> is rewritten from the data at every build
    # (the header line still said "160 quantum machines" and "five edge types" on 30 Sep 2026)
    new=re.sub(r'(<!-- n:(N_[A-Z0-9_]+) -->)[^<]*(<!-- /n -->)',lambda mm: mm.group(1)+report_numbers('{{%s}}'%mm.group(2),'en')+mm.group(3),new)
    if new!=r: open(rp,'w',encoding='utf-8',newline='\n').write(new)

if __name__=='__main__':
    build(PUBLIC)
