JS = r"""
(function(){
'use strict';
const KEYREFS=window.__KEYREFS||{}; const G=window.__GRAPH, SHORT=window.__SHORT;
// the IEEE text of a technology's key reference n is the brief's own Sources entry (the embedded records carry no label since 27 Sep 2026)
function krLabel(sid,n){ const el=document.getElementById('brief-'+sid+'-en-src-'+n); const r=el&&el.querySelector('.ref'); return r?r.textContent.trim():''; }
// machines register (C2): slim copy embedded at build time — machines[], by_node{}, families[], urls{register,tech}
const MACH=window.__MACH||{machines:[],by_node:{},families:['SC','ION','ATOM','PHOTON','SPIN','DEFECT','TOPO','ANNEAL'],urls:{register:'',tech:''}};
const MBY=Object.fromEntries(MACH.machines.map(m=>[m.id,m]));
const REG_URL=id=>`machine/${id}.html`, TECH_URL=id=>`technology/${id}.html`;
const RTS=MACH.t||{}, RT=()=>RTS[lang()]||{};   // the register's enumerations per language (build/regvocab.py TABLES, embedded with the machines); a language without a table prints the register's English
const PICS=window.__PICS||{node:{},machine:{}};   // one hosted picture per technology and per machine for the cards (build_html.pics_slim, 28 Sep 2026)
const MEDIA_BASE=(function(){ const app=document.getElementById('app'); const lb=(app&&app.dataset.langBase)||'lang/'; return lb.replace(/lang\/?$/,'')+'media/'; })();   // 'media/' at the root, '../media/' one level down
const ORG_SLUG={}; (MACH.machines||[]).forEach(m=>{ if(m.oslug&&m.org&&!ORG_SLUG[m.org])ORG_SLUG[m.org]=m.oslug; });   // organisation name → its page (organisation/<slug>.html), from the machines (29 Sep 2026)
function orgLink(name){ const sl=ORG_SLUG[name]; return sl?`<a class="org" href="organisation/${sl}.html" title="${T('the organisation\'s page','страница организации','דף הארגון')}">${esc(name)}</a>`:linkOrgs(esc(name)); }
// who made, owns, runs and hosts a machine (3 Jan 2027), where data/register/machine-parties.csv says it: m.by = [makers, owners, operators, hosts], slugs of MACH.names
const BY_T=[['Maker','Изготовитель','יצרן'],['Owner','Владелец','בעלים'],['Operator','Оператор','מפעיל'],['Where it stands','Где стоит','היכן היא עומדת']];
function byLine(m){ const x=(m.by||[]).map((l,i)=>l.length?`<span class="empty">${T(...(i||l.length<2?BY_T[i]:['Makers','Изготовители','יצרנים']))}:</span> `+l.map(s=>`<a class="org" href="organisation/${s}.html">${esc(MACH.names[s]||s)}</a>`).join(', '):'').filter(Boolean); return x.length?`<div class="meta">${x.join(' · ')}</div>`:''; }
// organisation names in the cards link to their pages (the editor, 29 Sep 2026: "links to organizations … everywhere"). window.__ORGS: [name or
// alias, slug], longest first (build_html.orgs_slim, orgs.py's matcher). linkOrgs wraps EVERY occurrence in the text of an HTML string — never
// inside a tag, a link, code, a heading or a button; orgs.py's rules: case-sensitive whole words, the longest name first, a name under 4
// characters only as a whole token, and a name followed by "Computing"/"Computation" is a phrase unless the organisation's own name (so its
// slug) has that word. Addresses as orgLink's: organisation/<slug>.html from the page's language folder.
const ORGS=window.__ORGS||[], ORG_BY=new Map(ORGS); let ORG_RX;
const ORG_OPEN=['&quot;','&#x27;','&#39;','&lsquo;','&ldquo;','&laquo;','(','[','{','"',"'",'‘','“','«'], ORG_CLOSE=['&quot;','&#x27;','&#39;','&rsquo;','&rdquo;','&raquo;',')',']','}','"',"'",'’','”','»','.',',',';',':','!','?'], ORG_POSS=["'s",'’s','&#x27;s','&#39;s','&rsquo;s'];
function orgRx(){ if(ORG_RX!==undefined)return ORG_RX; ORG_RX=null; if(!ORGS.length)return ORG_RX;
  const SP='(?:\\s|&nbsp;)+', W=['Computation','Computing','computing','computation'];
  const ch=c=>c===' '?SP:c==='&'?'(?:&amp;|&#38;|&)':c==="'"?"(?:'|’|&#x27;|&#39;|&rsquo;)":c==='"'?'(?:"|&quot;)':c==='<'?'&lt;':c==='>'?'&gt;':c.replace(/[.*+?^${}()|[\]\\\/]/g,'\\$&');
  const alts=ORGS.map(([n,s])=>{ const g=W.filter(w=>s.indexOf(w.toLowerCase())<0); return [...n].map(ch).join('')+(g.length?`(?!${SP}(?:${g.join('|')})\\b)`:''); });
  try{ ORG_RX=new RegExp('(?<![\\p{L}\\p{N}_])(?:'+alts.join('|')+')(?![\\p{L}\\p{N}_])','gu'); }catch(e){} return ORG_RX; }
const orgNorm=s=>s.replace(/&nbsp;|\u00a0/g,' ').replace(/&amp;|&#38;/g,'&').replace(/&#x27;|&#39;|&rsquo;|’/g,"'").replace(/&quot;/g,'"').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/\s+/g,' ').trim();
function orgToken(s,a,b){ const sp=j=>/\s/.test(s[j])||s.startsWith('&nbsp;',j);   // s[a:b] is a whole whitespace-delimited token (orgs._exact_token)
  let i=a; while(i>0&&!/\s/.test(s[i-1])&&!s.endsWith('&nbsp;',i))i--; let pre=s.slice(i,a);
  while(pre){ const o=ORG_OPEN.find(x=>pre.endsWith(x)); if(!o)return false; pre=pre.slice(0,-o.length); }
  let j=b; while(j<s.length&&!sp(j))j++; let post=s.slice(b,j); const p=ORG_POSS.find(x=>post.startsWith(x)); if(p)post=post.slice(p.length);
  while(post){ const c=ORG_CLOSE.find(x=>post.startsWith(x)); if(!c)return false; post=post.slice(c.length); } return true; }
function linkOrgs(h){ const rx=orgRx(); if(!rx||!h)return h; let skip=0;
  return String(h).split(/(<[^>]*>)/).map(t=>{ if(!t)return t;
    if(t[0]==='<'){ const m=/^<(\/?)(a|code|h[1-6]|button|svg|script|style)\b/i.exec(t); if(m&&!/\/>$/.test(t))skip=Math.max(0,skip+(m[1]?-1:1)); return t; }
    if(skip)return t; let out='',i=0,m; rx.lastIndex=0;
    while((m=rx.exec(t))){ const k=orgNorm(m[0]), sl=ORG_BY.get(k);
      if(!sl||([...k].length<4&&!orgToken(t,m.index,m.index+m[0].length))){ rx.lastIndex=m.index+1; continue; }
      out+=t.slice(i,m.index)+`<a class="org" href="organisation/${sl}.html" title="${T('the organisation\'s page','страница организации','דף הארגון')}">${m[0]}</a>`; i=rx.lastIndex; }
    return out+t.slice(i); }).join(''); }
function picHTML(kind,id){ const p=(PICS[kind]||{})[id]; if(!p)return '';
  const img=`<img src="${MEDIA_BASE}${p.t}" alt="${esc(p.s.slice(0,140))}" loading="lazy" decoding="async"${p.w&&p.h?` width="${p.w}" height="${p.h}"`:''}>`;
  return `<figure class="cardpic">${p.u?`<a href="${esc(p.u)}" target="_blank" rel="noopener" title="${T('the source of the picture','источник картинки','מקור התמונה')}">${img}</a>`:img}<figcaption title="${T('click to read the whole caption','нажмите, чтобы прочитать подпись целиком','לחיצה מציגה את הכיתוב המלא')}"><span class="story">${kind==='machine'?linkOrgs(esc(p.s)):esc(p.s)}</span> <span class="credit">${p.c}</span></figcaption></figure>`; }   // a machine's story links its organisations (29 Sep 2026); the credit stays as the register gives it
function wirePic(){ insp.querySelectorAll('figure.cardpic').forEach(f=>{ const img=f.querySelector('img'); if(img)img.addEventListener('error',()=>f.remove());   // a picture the host does not serve: the card simply has none
  const c=f.querySelector('figcaption'); if(c)c.addEventListener('click',ev=>{ if(ev.target.closest('a'))return; c.classList.toggle('open'); }); }); }
function ruPlural(n,f){n=Math.abs(parseInt(n,10)||0); if(n%10===1&&n%100!==11)return f[0]; if(n%10>=2&&n%10<=4&&!(n%100>=12&&n%100<=14))return f[1]; return f[2];}
function heCount(n,f){ const k=Math.abs(parseInt(n,10)||0); return k===1?f[0]:`${n} ${f[1]}`; }   // Hebrew: (one, many) — f[0] is the whole phrase for 1 («טכנולוגיה אחת»), otherwise «N טכנולוגיות»
function statusT(s){ s=s||''; const st=RT().status; if(!st)return s; const i=s.indexOf('('); const head=i<0?s:s.slice(0,i), tail=i<0?'':' '+s.slice(i); return head.split('/').map(w=>st[w.trim()]||w.trim()).filter(Boolean).join(' / ')+tail; }
function scopeT(x){ return (RT().scope||{})[x]||x; }
function qubitsT(q){ return T(`${q} physical qubits`,`${q} ${ruPlural(q,(RT().plural||{}).qubits||['физический кубит','физических кубита','физических кубитов'])}`,heCount(q,(RT().plural||{}).qubits||['קיוביט פיזי אחד','קיוביטים פיזיים'])); }
function unitsT(u){ if(!u||!u[0])return ''; const b=u[0], s=u[1]||'?'; const tip=T('unit: one physically separate machine with a named cloud backend or site. Built: every unit the sources name, retired ones included (≥N = at least N). In service: in operation at the date of the count, 6 November 2026 (? = the sources say nothing). The register file units.md holds the rule','экземпляр: одна физически отдельная машина с именованным облачным бэкендом или площадкой. Построено: все экземпляры, названные источниками, включая выведенные из эксплуатации (≥N — не менее N). В работе: в эксплуатации на дату подсчёта, 6 ноября 2026 (? — источники молчат). Правило — в файле реестра units.md','יחידה: מכונה אחת נפרדת פיזית עם backend ענן או אתר בשם. נבנו: כל היחידות שהמקורות מונים, כולל אלה שהוצאו משירות (≥N = לפחות N). בשירות: בפעולה בתאריך הספירה, 6 בנובמבר 2026 (? = המקורות שותקים). הכלל בקובץ המרשם units.md'); const sv=s==='?'?T('in service: unknown','в работе: неизвестно','בשירות: לא ידוע'):T(`${s} in service`,`в работе ${s}`,`${s} בשירות`); return `<span class="units" title="${esc(tip)}">${T('units','экземпляры','יחידות')}: ${T(`${b} built`,`построено ${b}`,`נבנו ${b}`)} · ${sv}</span>`; }   // the register's count of the type's physical instances (data/register/units.md, 6 Nov 2026), defined in the tooltip
function stationsT(n){ return T(`10 layers · ${n} technologies counting alternates`,`10 слоёв · ${n} ${ruPlural(n,(RT().plural||{}).stations||['технология','технологии','технологий'])} с учётом альтернатив`,`10 שכבות · ${heCount(n,(RT().plural||{}).stations||['טכנולוגיה אחת','טכנולוגיות'])} כולל החלופיות`); }   // every record has its own page since 27 Sep 2026 (the register's private working pages are no longer linked)
const app=document.getElementById('app');
const lang=()=>app.getAttribute('data-lang')||'en';
// a string in the page's language: T(English, Russian[, Hebrew]) — a missing language reads English (29 Sep 2026: any language of window.__LANGS)
const T=(a,b,c)=>{ const L=lang(); return L==='en'?a:(L==='ru'?b:(c!=null?c:a)); };
// a name of the data in the page's language, English where the language has none: N(node), N(path), N(layer), N(n.desc) …
const PGL=app.getAttribute('data-page-lang')||'en', N=o=>o?(o[lang()]??o.en??o[PGL]):'';   // the long texts of another language come with its fragment (LANG_JS); until then the page's own
const LIX=Object.fromEntries((((window.__LANGS||{}).list)||['en','ru']).map((l,i)=>[l,i]));   // a language's position in an (en, ru, he) list
const SL=id=>{ const s=SHORT[id]; return s?(s[LIX[lang()]]||s[0]):id; };   // a technology's short map label
const FAMC={SC:'var(--sc)',ION:'var(--ion)',ATOM:'var(--atom)',PHOTON:'var(--photon)',SPIN:'var(--spin)',DEFECT:'var(--defect)',TOPO:'var(--topo)',ANNEAL:'var(--anneal)'};
const FAMN={SC:['superconducting circuits','сверхпроводниковые схемы','מעגלים מוליכי-על'],ION:['trapped ions','ионы в ловушках','יונים לכודים'],ATOM:['neutral atoms','нейтральные атомы','אטומים ניטרליים'],PHOTON:['photonics','фотоника','פוטוניקה'],SPIN:['semiconductor spins','полупроводниковые спины','ספינים במוליכים למחצה'],DEFECT:['defect spins','спины дефектов','ספיני פגם'],TOPO:['topological','топологические','טופולוגי'],ANNEAL:['quantum annealers','квантовый отжиг','מחשבי הרפיה קוונטית']};   // full platform names (editor, 17 Sep: "neutral atoms", not "atoms")
const NEUTRAL=new Set(['TOPO','ANNEAL']);
const NODE=Object.fromEntries(G.nodes.map(n=>[n.id,n]));
const PATH=Object.fromEntries(G.paths.map(p=>[p.id,p]));
const V=G.vocab;
const vt=(tab,key)=>{const e=V[tab][String(key)]; return e?(e[LIX[lang()]]||e[0]):String(key);};   // vocabulary lists [en, ru, he]
const fmtN=v=>v>=100?v.toFixed(0):(v>=10?v.toFixed(0):v.toPrecision(2)); const fmtT=x=>{if(x==null)return '—';const v=Math.pow(10,x);if(v>=1)return fmtN(v)+' s';if(v>=1e-3)return fmtN(v*1e3)+' ms';if(v>=1e-6)return fmtN(v*1e6)+' µs';return fmtN(v*1e9)+' ns';};
// ---------- primary path membership
const prim={}, alt={};
G.paths.forEach(p=>{Object.entries(p.slots).forEach(([L,ids])=>{ids.forEach((id,i)=>{(i===0?prim:alt)[id]=(i===0?prim:alt)[id]||[]; (i===0?prim:alt)[id].push(p.id);});});});
const famOf=id=>{const ps=(prim[id]||[]).concat(alt[id]||[]); return ps.length?PATH[ps[0]].family:null;};
const famsOf=id=>[...new Set((prim[id]||[]).concat(alt[id]||[]).map(p=>PATH[p].family))];
// ---------- layout
const COLW=141, NW=124, NH=40, ROWH=48, X0=64, Y0=64, BANDGAP=26;
const BANDS=[0,0.25,0.5,0.75,1];
const bandIdx=a=>BANDS.indexOf(a);
const byLayer={}; G.nodes.forEach(n=>{(byLayer[n.layer]=byLayer[n.layer]||[]).push(n);});
const maxc=BANDS.map((b,bi)=>Math.max(...Object.values(byLayer).map(ns=>ns.filter(n=>bandIdx(n.aff)===bi).length)));
const bandTop=[]; let yy=Y0; BANDS.forEach((b,bi)=>{bandTop.push(yy); yy+= (maxc[bi]||0)*ROWH + (maxc[bi]?BANDGAP:0);});
const H=yy+10, W=X0+10*COLW+16;
const statusRank={D:0,E:1,T:2,X:3};
G.nodes.forEach(n=>{n._fam=famOf(n.id); n._fams=famsOf(n.id);});
Object.values(byLayer).forEach(ns=>{
  BANDS.forEach((b,bi)=>{ns.filter(n=>bandIdx(n.aff)===bi).sort((a,c)=>(statusRank[a.status]-statusRank[c.status])||a.id.localeCompare(c.id)).forEach((n,i)=>{n.x=X0+(n.layer-1)*COLW; n.y=bandTop[bi]+i*ROWH; n.cx=n.x+NW/2; n.cy=n.y+NH/2;});});
});
// ---------- svg
const wrap=document.getElementById('mapwrap');
const svg=d3.select(wrap).append('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('width',W).attr('height',H).attr('role','img').attr('aria-label','Technology map: ten stack layers as columns, carrier-nature affinity as rows, architectures as coloured lines');
// zoom control: pinned top-right on desktop; on ≤1024 px it moves into the scroller and sticks to its top-right corner
// (the editor, 28 Sep 2026: on top, not at the bottom); when the map's top edge scrolls under the sticky page bar the
// control is pushed down by the bar's height, so it never hides under it
(function(){ const zb=wrap.querySelector('.zoombar'), win=document.querySelector('#mapbar .zoomwin'), ctl=document.querySelector('.zoomctl'); if(!zb||!win||!ctl)return; let mq=null; try{ mq=window.matchMedia('(max-width:1024px)'); }catch(e){}
  const place=()=>{ if(mq&&mq.matches){ zb.appendChild(ctl); wrap.insertBefore(zb,wrap.firstChild); offset(); } else { zb.style.top=''; win.appendChild(ctl); const row=document.querySelector('#mapbar .chipsrow'); if(row)row.insertBefore(win,row.firstChild); } };   // first in the row: a float rises to the line it starts on   // desktop: the window floats at the top right of the controls row (23 Sep 2026)
  function offset(){ if(!(mq&&mq.matches))return; const bar=document.querySelector('.mobilebar'); const bh=(bar&&getComputedStyle(bar).position==='sticky'&&bar.offsetParent)?bar.getBoundingClientRect().bottom:0; const top=wrap.getBoundingClientRect().top; zb.style.top=Math.max(0,bh-top)+'px'; }
  window.__placeZoom=place; place(); if(mq){ if(mq.addEventListener)mq.addEventListener('change',place); else if(mq.addListener)mq.addListener(place); }
  window.addEventListener('scroll',offset,{passive:true}); window.addEventListener('resize',offset); const mb=document.getElementById('mapbody'); if(mb)mb.addEventListener('scroll',offset,{passive:true}); })();
const defs=svg.append('defs');
defs.append('pattern').attr('id','hatch').attr('patternUnits','userSpaceOnUse').attr('width',6).attr('height',6).attr('patternTransform','rotate(45)').append('line').attr('x1',0).attr('y1',0).attr('x2',0).attr('y2',6).attr('stroke','var(--nat)').attr('stroke-width',1.2).attr('opacity',.55);
defs.append('marker').attr('id','arr').attr('viewBox','0 0 10 10').attr('refX',9).attr('refY',5).attr('markerWidth',7).attr('markerHeight',7).attr('orient','auto-start-reverse').append('path').attr('d','M0,0 L10,5 L0,10 z').attr('fill','var(--ink)');
const gBands=svg.append('g').attr('class','bandl'), gLanes=svg.append('g').attr('class','laneh'), gPaths=svg.append('g'), gAlt=svg.append('g'), gEdges=svg.append('g'), gNodes=svg.append('g');
// band labels + separators
BANDS.forEach((b,bi)=>{ if(!maxc[bi])return; const y0=bandTop[bi]-8;
  gBands.append('line').attr('class','bandline').attr('x1',X0-40).attr('x2',W-8).attr('y1',y0).attr('y2',y0);
  gBands.append('text').attr('x',X0-44).attr('y',y0+14).attr('text-anchor','end').attr('transform',`rotate(-90 ${X0-44} ${y0+14})`).text(''); });
const bandLabel=gBands.append('g');
// lane headers
const laneHead=gLanes.selectAll('g').data(G.layers).join('g').attr('transform',d=>`translate(${X0+(d.n-1)*COLW},0)`);
laneHead.append('text').attr('x',0).attr('y',18).attr('class','t');
laneHead.append('text').attr('x',0).attr('y',31).attr('class','t t2');
laneHead.append('text').attr('x',0).attr('y',44).attr('class','sub').text(d=>String(d.n).padStart(2,'0'));
// path offsets at shared primary nodes
const offsetAt={}; G.nodes.forEach(n=>{const ps=prim[n.id]||[]; ps.forEach((p,k)=>{offsetAt[p+'|'+n.id]=(k-(ps.length-1)/2)*4;});});
const line=d3.line().x(d=>d.x).y(d=>d.y).curve(d3.curveMonotoneX);
function pathPoints(p){const pts=[]; for(let L=1;L<=10;L++){const ids=p.slots[L]||[]; if(!ids.length)continue; const n=NODE[ids[0]]; pts.push({x:n.cx,y:n.cy+(offsetAt[p.id+'|'+n.id]||0),L});} return pts;}
const pathSel=gPaths.selectAll('path').data(G.paths).join('path').attr('class',d=>'pathline'+(NEUTRAL.has(d.family)?' neutral':'')).attr('d',d=>line(pathPoints(d))).attr('stroke',d=>FAMC[d.family]).attr('data-path',d=>d.id);
// path lines are selectable: a wide invisible twin of each line takes the pointer — hover names the path, click isolates it (same as its chip)
const gPathHit=svg.insert('g',function(){return gAlt.node();}).attr('class','pathhits');
const pathHit=gPathHit.selectAll('path').data(G.paths).join('path').attr('class','phit').attr('d',d=>line(pathPoints(d))).attr('data-path',d=>d.id);
// skipped-layer markers: a dotted circle on a path's line in every layer where the architecture has no technology (the line
// jumps the column); the marker sits on the drawn curve (its y read off the rendered path at the column's x), so it is seen
// as part of its line and not of a neighbouring technology (the editor's question of 27 Sep 2026)
function yOnPath(el,x){ const len=el.getTotalLength(); if(!(len>0))return null; const p0=el.getPointAtLength(0), p1=el.getPointAtLength(len); if(x<=p0.x)return p0.y; if(x>=p1.x)return p1.y; let lo=0,hi=len; for(let i=0;i<26;i++){ const m=(lo+hi)/2; if(el.getPointAtLength(m).x<x)lo=m; else hi=m; } return el.getPointAtLength((lo+hi)/2).y; }
const emptyMarks=[]; pathSel.each(function(p){ const pts=pathPoints(p); for(let L=1;L<=10;L++){ const ids=p.slots[L]||[]; if(ids.length)continue; const x=X0+(L-1)*COLW+NW/2; let y=null; try{ y=yOnPath(this,x); }catch(e){} if(y==null){ const prev=[...pts].reverse().find(q=>q.L<L)||pts[0]; y=prev.y; } emptyMarks.push({p,L,x,y}); } });
gPaths.selectAll('circle.empty').data(emptyMarks).join('circle').attr('class','emptyslot').attr('cx',d=>d.x).attr('cy',d=>d.y).attr('r',5).attr('fill','var(--surface)').attr('stroke',d=>FAMC[d.p.family]).attr('stroke-dasharray','2 2').attr('stroke-width',1.5).attr('data-path',d=>d.p.id).append('title');
// alternates stubs
const stubs=[]; G.paths.forEach(p=>{Object.entries(p.slots).forEach(([L,ids])=>{if(ids.length<2)return; const a=NODE[ids[0]]; ids.slice(1).forEach(id=>{const b=NODE[id]; stubs.push({p,a,b});});});});
gAlt.selectAll('path').data(stubs).join('path').attr('class','altstub').attr('stroke',d=>FAMC[d.p.family]).attr('data-path',d=>d.p.id).attr('d',d=>{const x=d.a.cx+NW/2-8; return `M${x},${d.a.cy} C${x+14},${d.a.cy} ${x+14},${d.b.cy} ${x},${d.b.cy}`;});
// nodes
function wrapLabel(s){ if(s.length<=17) return [s]; const w=s.split(' '); let a='',b=''; for(const x of w){ if((a+' '+x).trim().length<=17 && !b) a=(a+' '+x).trim(); else b=(b+' '+x).trim(); } if(b.length>19) b=b.slice(0,18)+'…'; return [a,b]; }
const st=gNodes.selectAll('g.station').data(G.nodes,d=>d.id).join('g').attr('class',d=>'station'+(d.status==='E'?' emerging':'')+(d.status==='X'?' empty':'')+(d.status==='T'?' theory':'')+(d.offdiag.length?' offd':'')).attr('transform',d=>`translate(${d.x},${d.y})`).attr('tabindex',0).attr('role','button');
st.append('rect').attr('class','box').attr('width',NW).attr('height',NH).attr('rx',7);
st.append('rect').attr('class','lensbar').attr('x',0).attr('y',0).attr('width',4).attr('height',NH).attr('rx',2).attr('fill','transparent');
st.append('rect').attr('class','hatchov').attr('width',NW).attr('height',NH).attr('rx',7).attr('fill','url(#hatch)').attr('opacity',d=>d.offdiag.length?1:0).attr('pointer-events','none');
st.append('text').attr('class','l1').attr('x',9).attr('y',15);
st.append('text').attr('class','l2').attr('x',9).attr('y',27);
st.append('text').attr('class','id').attr('x',NW-6).attr('y',NH-5).attr('text-anchor','end').text(d=>d.id);
// family badges
st.each(function(d){const g=d3.select(this); const ps=(prim[d.id]||[]), as=(alt[d.id]||[]); const n=ps.length+as.length; const pitch=n>11?6:9, w=n>11?5:7; let x=9;   // one square per architecture line through the technology (the editor, 29 Sep 2026: "should be 7", not one per family); 17 lines fit at a 6-px pitch
  const order=p=>[Object.keys(FAMC).indexOf(PATH[p].family),G.paths.findIndex(q=>q.id===p)];
  ps.slice().sort((a,b)=>{const u=order(a),v=order(b); return u[0]-v[0]||u[1]-v[1];}).forEach(p=>{const f=PATH[p].family; g.append('rect').attr('class','badge').attr('data-path',p).attr('x',x).attr('y',NH-9).attr('width',w).attr('height',4).attr('rx',1).attr('fill',FAMC[f]); x+=pitch;});
  as.slice().sort((a,b)=>{const u=order(a),v=order(b); return u[0]-v[0]||u[1]-v[1];}).forEach(p=>{const f=PATH[p].family; g.append('rect').attr('class','badge alt').attr('data-path',p).attr('x',x).attr('y',NH-9).attr('width',w).attr('height',4).attr('rx',1).attr('fill',FAMC[f]).attr('fill-opacity',.45).attr('stroke',FAMC[f]).attr('stroke-width',.8); x+=pitch;}); });   // an alternate's badge is the same square, half-tone (the hollow outline read as "no badge" — the editor, 28 Sep 2026)
// tooltip
const tip=document.getElementById('maptip');
// ≤1024 the inspector is a bottom sheet lying over the lower part of the map; report its top edge
function sheetCover(){ const i=document.getElementById('insp'); if(!i||i.hidden)return null;
  const wr=wrap.getBoundingClientRect(), ir=i.getBoundingClientRect();
  if(ir.width<10||ir.height<10)return null;
  return (ir.left<=wr.left+2&&ir.right>=wr.right-2&&ir.top>wr.top&&ir.top<wr.bottom)?ir.top:null; }
function placeTip(ev){ const r=wrap.getBoundingClientRect(); let x=ev.clientX-r.left+wrap.scrollLeft+14, y=ev.clientY-r.top+wrap.scrollTop+14; const tw=tip.offsetWidth, th=tip.offsetHeight; if(ev.clientX-r.left+14+tw>wrap.clientWidth) x=ev.clientX-r.left+wrap.scrollLeft-tw-14; if(ev.clientY-r.top+14+th>wrap.clientHeight) y=ev.clientY-r.top+wrap.scrollTop-th-14;
  const sc=sheetCover(); if(sc!=null){ const maxY=sc-r.top+wrap.scrollTop-th-8; if(y>maxY)y=maxY; }
  tip.style.left=Math.max(wrap.scrollLeft,x)+'px'; tip.style.top=Math.max(wrap.scrollTop,y)+'px'; }
function stationTip(d){ const L=lang(); const k=state.lens; let h=`<b>${esc(N(d))}</b> <span style="opacity:.7">${d.id}</span><br>${vt('STATUS',d.status)} · ${d.since<2030?d.since:'—'} · ${T('layer','слой','שכבה')} ${d.layer}`;
  const ps=(prim[d.id]||[]), as=(alt[d.id]||[]);
  if(ps.length||as.length) h+=`<br><span class="tk">${T('architectures','архитектуры','ארכיטקטורות')}</span> ${ps.length+as.length}${as.length?` (${ps.length} ${T('primary','основная','ראשית')}, ${as.length} ${T('alternate','альтернатива','חלופית')})`:''}: `+ps.map(p=>`<i class="sw" style="background:${FAMC[PATH[p].family]}"></i>${esc(N(PATH[p]))}`).concat(as.map(p=>`<i class="sw hollow" style="border-color:${FAMC[PATH[p].family]}"></i>${esc(N(PATH[p]))} <span style="opacity:.7">(${T('alternate','альтернатива','חלופית')})</span>`)).join(' · ');
  if(k==='family'){ const f=d._fams; h+=`<br><span class="tk">${T('outline','рамка','מסגרת')}</span> ${f.length?f.map(x=>T(...FAMN[x])).join(' + '):'—'}`; }
  else { const c=lensColor(d,k); const v=lensValue(d,k); const lab=k==='time'?(v==='none'?T('no time','нет времени','ללא זמן'):TBINS[+v][1]):catLabel(k,v); h+=`<br><span class="tk">${T('lens','линза','עדשה')}</span> ${esc(N(LENSES[k]))}: <i class="sw" style="background:${c||'transparent'};border:1px solid ${c||'var(--bg)'}"></i>${esc(lab)}`; }
  const fl=[]; if(d.offdiag&&d.offdiag.length)fl.push(T('hatched: crossing technology','штриховка: сквозная технология','קווקוו: טכנולוגיה חוצה')); if(d.status==='X')fl.push('∅ '+T('empty slot','пустой слот','משבצת ריקה')); if(fl.length)h+=`<br>${fl.join(' · ')}`;
  h+=`<br><span style="opacity:.6">${T('click for the card','клик — карточка','לחיצה — הכרטיס')}</span>`; return h; }
st.on('mousemove',(ev,d)=>{if(tipPinned)return; tip.style.display='block'; tip.classList.add('wide'); tip.innerHTML=stationTip(d); placeTip(ev);}).on('mouseleave',()=>{if(!tipPinned)hideTip();});
st.on('click',(ev,d)=>{ev.stopPropagation(); unpinTip(); select(d.id===state.focus?null:d.id);}).on('keydown',(ev,d)=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault(); select(d.id===state.focus?null:d.id);}});
svg.on('click',()=>select(null));
document.addEventListener('keydown',ev=>{if(ev.key==='Escape')select(null);});
// ---------- state & rendering
const state={focus:null,isolate:null,machine:null,lens:'family',lensFilter:null,showConf:false,showRep:false,showReq:false,zoom:1,view:'map',cmp:[],sort:null,sortDir:1,tscopeAll:false};   // view, cmp (pinned technologies, ≤ 4), sort: the Table view (ticket 20261106-1)
var mapBooted=false;   // set after the first render: a #map: address reveals the stage only when it arrives later (at load the page opens at its top)
var cmpShow=false;   // "show on the map": the pinned technologies and their architectures lit until the next selection
var cmpOn=null;   // the compare tick boxes of the table: null = shown while pins exist, true / false = the reader's choice by the "compare technologies" control (9 Nov 2026, remark 3 of the editor's audit)
// zoom scales the *rendered* SVG only; the viewBox and every node attribute stay in map units,
// so anything that scrolls the wrapper to a node must multiply that node's attributes by state.zoom.
function scrollToNode(m){ const z=state.zoom||1; wrap.scrollTo({left:Math.max(0,m.x*z-200),top:Math.max(0,m.y*z-200),behavior:'smooth'}); }
function noHover(){ try{ return window.matchMedia('(hover: none)').matches; }catch(e){ return false; } }
function hideTip(){ tip.style.display='none'; tip.classList.remove('wide'); }
// A tip opened by a tap is "pinned": it must survive the synthetic mouse events and the edge redraw
// that the same tap triggers. Only another tap (outside an edge) or a technology click takes it down.
let tipPinned=false;
function unpinTip(){ tipPinned=false; hideTip(); }
document.addEventListener('pointerdown',function(ev){ const t=ev.target; if(t&&t.closest&&t.closest('g.edge'))return; unpinTip(); },true);
const LENSES={   // editor's order of 17 Sep 2026: family → manufacturing → error structure → mobility → control placement → time → readout (mechanism, mid-circuit) → entangling;
 // nine lenses since 9 Oct 2026 (D6-1): control modality, destructive readout, carrier affinity and technology status stay as rows of the technology card, not lenses
 // plain names, no attribute letters (brief E): the letter stays on the technology card's attribute rows and, muted, in the lens legend's title
 family:{en:'Platform family',ru:'Семейство платформ',he:'משפחת פלטפורמות'},
 g:{en:'Manufacturing technology',ru:'Технология производства',he:'טכנולוגיית ייצור'},
 f:{en:'Dominant error structure',ru:'Доминирующая структура ошибок',he:'מבנה השגיאות השולט'},
 d:{en:'Mobility / connectivity',ru:'Подвижность / связность',he:'ניידות / קישוריות'},
 place:{en:'Control: placement (temperature stage)',ru:'Управление: размещение (температурная ступень)',he:'בקרה: מיקום (שלב הטמפרטורה)'},
 time:{en:'Characteristic time (gate or readout)',ru:'Характерное время (вентиль или считывание)',he:'זמן אופייני (שער או קריאה)'},
 mech:{en:'Readout: mechanism',ru:'Считывание: механизм',he:'קריאה: מנגנון'},
 mid:{en:'Readout: mid-circuit?',ru:'Считывание: внутрисхемное?',he:'קריאה: באמצע המעגל?'},
 det:{en:'Entangling: deterministic / heralded',ru:'Запутывание: детерминированное / с оповещением (heralded)',he:'שזירה: דטרמיניסטית / מבושרת (heralded)'}};
const LENSCOORD={g:'(g)',f:'(f)',d:'(d)',place:'(e)',time:'(b)/(c)',mech:'(c)',mid:'(c)',det:'(b)'};   // the report's attribute letter, shown once as a muted suffix of the lens legend's title
// reading marks (brief E, editor's decision): no lens — glyphs on the technologies, static legend keys with counts, badges on the technology card
const OFFDEF=['a crossing technology: it takes a trait from the other side of the natural/fabricated divide — hatched on the map (see §7.5)','сквозная технология: берёт свойство с другой стороны раздела естественное/искусственное — на карте заштрихована (см. §7.5)','טכנולוגיה חוצה: היא נוטלת מאפיין מהצד השני של החלוקה טבעי–מיוצר — מקווקוות במפה (ראו §7.5)'];
const EMPTYDEF=['an empty slot: no technology has been demonstrated here yet','пустая ячейка: технологии здесь ещё не продемонстрировано','משבצת ריקה: עדיין לא הודגמה כאן טכנולוגיה'];
const isOffd=n=>!!(n.offdiag&&n.offdiag.length), isEmpty=n=>n.status==='X';
function glyphKeys(){ document.querySelectorAll('#glyphlegend [data-glyph]').forEach(el=>{ const k=el.dataset.glyph; const f=(k==='offd'?isOffd:isEmpty); const c=el.querySelector('.cnt'); if(c)c.textContent=G.nodes.filter(f).length; el.title=T(...(k==='offd'?OFFDEF:EMPTYDEF)); }); }
// categorical lens palette (deliberately not the family palette: while a lens is active, path lines turn neutral so colour means the lens value only)
const LENSPAL=['#3B6FD4','#E0862B','#2FA66A','#C94C6B','#7C5CC4','#C7A22B','#2AA5B8','#8B6A45','#D07AB5','#6E7F91'];
const CATS={
 mech:['disp','s2c','qcap','erasure','fluor','img','spd','flux','homodyne','none'], d:['static','longrange','shared','bus','transport','flying','none'],
 place:['RT','4K','mK','none'], f:['pauli','coherent','leak','burst','bias','gauss','erasure','loss','unknown','none'],
 g:['sclitho','3d','cmos','mbe','mems','pic','optics','stm','diamond','none'],
 det:['det','her','na'], mid:['yes','no','none']};
const VTAB={mech:'MECH',d:'MOB',place:'PLACE',f:'ERR',g:'FAB',det:'DET'};
const YESNO={yes:['yes','да','כן'],no:['no','нет','לא'],none:['no readout','без считывания','ללא קריאה']};
function catLabelSafe(k,v){ try{ if(k==='family')return T(...FAMN[v]); if(k==='time')return v==='none'?'—':TBINS[Number(v)][1]; return catLabel(k,v);}catch(e){return String(v);} }
function catLabel(k,v){ if(k==='mid')return T(...YESNO[v]); return vt(VTAB[k],v); }
function lensValues(n,k){ if(k==='f')return (n.f&&n.f.length)?n.f:['none']; if(k==='place')return (n.e.place&&n.e.place.length)?n.e.place:['none']; if(k==='family')return n._fams; return [lensValue(n,k)]; }   // every value a technology carries for a lens (f and place are lists; place since 17 Sep 2026)
function lensValue(n,k){ if(k==='mech')return n.c?n.c.mech:'none'; if(k==='d')return n.d; if(k==='place')return (n.e.place&&n.e.place[0])||'none'; if(k==='f')return n.f[0]||'none'; if(k==='g')return n.g;
  if(k==='det')return n.b.det||'na'; if(k==='mid')return n.c?(n.c.mid?'yes':'no'):'none'; if(k==='time'){const t=timeOf(n); return t==null?'none':timeBin(t);} return null;}
function timeOf(n){ if(n.b.t!=null)return n.b.t; if(n.c&&n.c.t!=null)return n.c.t; return null; }
const TBINS=[[-8.5,'≤ 3 ns'],[-7.5,'~30 ns'],[-6.5,'~300 ns'],[-5.5,'~3 µs'],[-4.5,'~30 µs'],[-3.5,'~300 µs'],[-2.5,'≥ 3 ms']];
function timeBin(t){ let best=0; TBINS.forEach((b,i)=>{ if(Math.abs(b[0]-t)<Math.abs(TBINS[best][0]-t))best=i; }); return String(best); }
// resolve CSS colour tokens at runtime (d3 cannot interpolate var(--x) strings); re-resolved on theme change
function css(v){ return getComputedStyle(document.documentElement).getPropertyValue(v).trim()||'#888'; }
let timeScale=null;
function buildScales(){ timeScale=d3.scaleLinear().domain([-8.5,-6.5,-4.5,-2.5]).range([css('--lens4'),css('--lens3'),css('--lens2'),css('--lens1')]).interpolate(d3.interpolateRgb).clamp(true); }   // fast = the strong end of the ramp, slow = the pale end
buildScales();
function lensShown(n,k){ if(k==='family')return n._fams.length===1?n._fams[0]:(n._fams.length?'multi':'none'); let v=lensValue(n,k); if((k==='f'||k==='place')&&state.lensFilter){ const hit=lensValues(n,k).find(x=>state.lensFilter.has(x)); if(hit)v=hit; } return v; }   // a multi-value technology shows the value it is lit for
function lensColor(n,k){ if(k==='family')return null; if(k==='time'){const t=timeOf(n); return t==null?null:timeScale(t);} let v=lensShown(n,k);   // a multi-value technology takes the colour of the value it is lit for
  if(v==null||v==='none')return null; const i=CATS[k].indexOf(v); return i<0?null:LENSPAL[i%LENSPAL.length]; }
function tint(c){ const x=d3.color(c); if(!x)return 'var(--surface)'; x.opacity=0.22; return x.formatRgb(); }
function lensItems(k){ const count=v=>G.nodes.filter(n=>lensValues(n,k).includes(v)).length;
  if(k==='family') return Object.keys(FAMC).map(f=>({c:FAMC[f],t:T(...FAMN[f]),v:f,n:G.nodes.filter(n=>n._fams.includes(f)).length}));
  if(k==='time') return TBINS.map((b,i)=>({c:timeScale(b[0]),t:b[1],v:String(i),n:count(String(i))})).concat([{c:null,t:T('no time (code, decoder, fab)','нет времени (код, декодер, производство)','ללא זמן (קוד, מפענח, ייצור)'),v:'none',n:count('none')}]);
  return CATS[k].map(v=>({c:v==='none'?null:LENSPAL[CATS[k].indexOf(v)%LENSPAL.length],t:catLabel(k,v),v,n:count(v)})); }
function nodeMatchesFilter(n){ const k=state.lens, v=state.lensFilter; if(v==null)return true; if(k==='family')return n._fams.some(f=>v.has(f)); return lensValues(n,k).some(x=>v.has(x)); }
function filterHas(x){ return !!(state.lensFilter&&state.lensFilter.has(x)); }
// plain click: keep only this value (click again to clear); Ctrl / ⌘ / Shift-click: add or remove this value
function toggleFilter(v,multi){ cmpShow=false; if(v===''){ state.lensFilter=null; return; }
  if(multi){ const st=new Set(state.lensFilter||[]); if(st.has(v))st.delete(v); else st.add(v); state.lensFilter=st.size?st:null; }
  else state.lensFilter=(state.lensFilter&&state.lensFilter.size===1&&state.lensFilter.has(v))?null:new Set([v]); }
function applyLens(){ const k=state.lens; const leg=document.getElementById('lenslegend'); const lensed=k!=='family';
  const fv=(document.activeElement&&document.activeElement.closest&&document.activeElement.closest('#lenslegend [data-lv]'))?document.activeElement.dataset.lv:null;   // keyboard focus survives the re-render (6 Nov 2026)
  svg.classed('lensed',lensed);
  st.select('rect.box').attr('stroke',d=>{ if(!lensed){ const f=d._fams; return f.length===1?FAMC[f[0]]:(f.length>1?'var(--ink)':'var(--mid)'); } const c=lensColor(d,k); return c||'var(--mid)'; })
    .attr('fill',d=>{ if(!lensed)return 'var(--surface)'; const c=lensColor(d,k); return c?tint(c):'var(--surface)'; });
  st.select('rect.lensbar').attr('fill',d=>{ if(!lensed)return 'transparent'; return lensColor(d,k)||'transparent'; });
  const items=lensItems(k).filter(it=>it.n>0);
  leg.innerHTML='<span class="lbl">'+T('lens legend · click a value to keep only those technologies · Ctrl-click adds a value','легенда линзы · клик по значению оставляет только эти технологии · Ctrl-клик добавляет значение','מקרא העדשה · לחיצה על ערך משאירה רק את הטכנולוגיות שלו · לחיצה עם Ctrl מוסיפה ערך')+(LENSCOORD[k]?' <span class="cnt">'+T('attribute','атрибут','תכונה')+' '+LENSCOORD[k]+'</span>':'')+'</span>'+items.map(it=>`<button type="button" class="k lk" data-lv="${it.v}" aria-pressed="${String(filterHas(it.v))}"><i class="sw" style="background:${it.c||'transparent'};border:1px solid ${it.c?it.c:'var(--mid)'}"></i>${esc(it.t)} <span class="cnt">${it.n}</span></button>`).join('')+(state.lensFilter!=null?`<button type="button" class="k lk clear" data-lv="">${T('clear filter','сбросить фильтр','ניקוי המסנן')} ✕</button>`:'');
  leg.querySelectorAll('[data-lv]').forEach(b=>{ b.addEventListener('click',ev=>{ toggleFilter(b.dataset.lv,ev.ctrlKey||ev.metaKey||ev.shiftKey); applyLens(); drawEdges(); dimming(); });
    b.addEventListener('mouseenter',()=>{ const v=b.dataset.lv; if(v==='')return; st.classed('peek',d=>lensValues(d,k).includes(v)); });
    b.addEventListener('mouseleave',()=>{ st.classed('peek',false); }); });
  if(fv!=null){ const nb=leg.querySelector(`[data-lv="${fv}"]`); if(nb)try{ nb.focus({preventScroll:true}); }catch(e){} }
  if(state.focus) inspect(NODE[state.focus]);
}
const LENSROWS={time:['b','c'],det:['b'],mech:['c'],mid:['c'],d:['d'],place:['e'],f:['f'],g:['g']};
function relabel(){ st.attr('aria-label',d=>N(d)+' · '+T('layer','слой','שכבה')+' '+d.layer); st.select('text.l1').text(d=>wrapLabel(SL(d.id))[0]); st.select('text.l2').text(d=>wrapLabel(SL(d.id))[1]||'');
  laneHead.each(function(d){const s=N(d); let a=s,b=''; if(s.length>16){ const i=s.indexOf(' / ')>0?s.indexOf(' / '):s.lastIndexOf(' '); a=s.slice(0,i); b=s.slice(i).replace(/^ \/ /,'/ ').trim(); } d3.select(this).select('text.t:not(.t2)').text(a); d3.select(this).select('text.t2').text(b);});
  bandLabel.selectAll('*').remove(); BANDS.forEach((b,bi)=>{ if(!maxc[bi])return; const y=bandTop[bi]+(maxc[bi]*ROWH)/2; bandLabel.append('text').attr('x',X0-30).attr('y',y).attr('text-anchor','middle').attr('transform',`rotate(-90 ${X0-30} ${y})`).text(vt('AFF',b).split(' ')[0].toUpperCase()); });
  gPaths.selectAll('circle.emptyslot').select('title').text(d=>{ const nm=N(d.p.short)||N(d.p), ly=N(G.layers[d.L-1]); return T(`${nm}: no technology in layer ${d.L} (${ly}) — the line skips this layer`,`${nm}: в слое ${d.L} (${ly}) у этой архитектуры нет технологии — линия пропускает слой`,`${nm}: אין טכנולוגיה בשכבה ${d.L} (${ly}) — הקו מדלג על השכבה הזו`); });
  document.querySelectorAll('[data-chip-path]').forEach(b=>{const p=PATH[b.dataset.chipPath]; b.querySelector('span.t').textContent=N(p.short)||N(p); b.title=N(p);});
  document.querySelectorAll('#lens option').forEach(o=>{o.textContent=N(LENSES[o.value]);});
  glyphKeys();
  document.querySelectorAll('#machine optgroup').forEach(o=>{ if(FAMN[o.dataset.fam])o.label=T(...FAMN[o.dataset.fam]); });
  const mo=document.querySelector('#machine option[value=""]'); if(mo)mo.textContent=T('choose a machine…','выберите машину…','בחרו מכונה…');   // the entry point names its action; the group stays in view with the bar folded (9 Nov 2026, remark 6 of the editor's audit)
  // the card on screen is re-rendered in the new language as it is — the same card, open or closed (a closed machine card no longer reopens,
  // an architecture card opened from a machine card is no longer replaced by it: 29 Sep 2026)
  renderTable(); applyLens(); if(!insp.hidden&&cardOf){ const k=cardOf[0], id=cardOf[1]; if(k==='node'&&NODE[id])inspect(NODE[id]); else if(k==='machine'&&MBY[id])inspectMachine(MBY[id]); else if(k==='path'&&PATH[id])inspectPath(PATH[id]); }
}
// the three selections (isolated path, focused technology, machine) narrow each other only while they can share a line; a new
// selection that cannot (a technology off the isolated path or the machine's path, a path not through the focused technology or not the
// machine's, a machine on another path) releases the older one instead of leaving an empty picture (adjudication 12, 21 Sep 2026)
function pathsOf(id){ return new Set((prim[id]||[]).concat(alt[id]||[])); }
function releaseIsolate(){ state.isolate=null; chipsWrap.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed','false')); }
function releaseFocus(){ state.focus=null; st.classed('sel',false); }
function releaseMachine(){ state.machine=null; const ms=document.getElementById('machine'); if(ms)ms.value=''; st.classed('altuse',false); }
function select(id){ cmpShow=false; if(id&&id!==state.focus)pushHist(); if(id){ const ps=pathsOf(id); if(state.isolate&&!ps.has(state.isolate))releaseIsolate(); if(state.machine&&MBY[state.machine]&&!ps.has(MBY[state.machine].path))releaseMachine(); }
  state.focus=id; st.classed('sel',d=>d.id===id); drawEdges(); dimming(); if(id){insp.hidden=false; inspect(NODE[id]);} else if(state.machine&&MBY[state.machine]){ inspectMachine(MBY[state.machine]); } else if(state.isolate&&PATH[state.isolate]){ inspectPath(PATH[state.isolate]); } else {insp.hidden=true; insp.innerHTML=''; cardOf=null;} sheetRoom(); }   // the card follows the selection that remains — the machine's, else the isolated architecture's (9 Nov 2026, remark 2 of the editor's audit: Escape and the background click left the isolate without its card)
function sheetRoom(){ try{ document.body.classList.toggle('has-sheet', !insp.hidden && sheetMode()); }catch(e){} }
window.__sheetRoom=sheetRoom;   // room to scroll the map above the bottom sheet (≤ 1024 px)
function edgeOn(e){ return (e.type==='conflicts'&&state.showConf)||(e.type==='replaces'&&state.showRep)||(e.type==='requires'&&state.showReq); }
// neighbours through the relation types currently toggled on — the toggles decide which relations exist on the map at all
function neighbours(id){ const s=new Set([id]); G.edges.forEach(e=>{ if(!edgeOn(e))return; if(e.src===id)s.add(e.dst); if(e.dst===id)s.add(e.src); }); return s; }
// what stays lit: keepN = technologies, keepP = lines; null = everything. One rule for the map and for the edges.
//   isolated path      -> its technologies and its line
//   focused technology    -> its lines in full (every technology on every path through it, primary or alternate) plus its neighbours
//                         through the toggled relation types
//   lens value         -> the technologies with that value; a family value also keeps that family's lines; any other value keeps
//                         the lines through at least one kept technology (the editor, 27 Sep 2026 — until then every line went
//                         quiet under a non-family value unless a path was isolated or a technology focused); a value never
//                         removes a line that an isolated path, a focused technology or a machine keeps
// the three narrow each other (intersection); the focused technology itself is always lit
function litSets(){ const f=state.focus, iso=state.isolate;
  let keepN=null, keepP=null;
  if(iso){ keepP=new Set([iso]); keepN=pathMembers(iso); }
  if(f){ const ps=new Set((prim[f]||[]).concat(alt[f]||[])); keepP=keepP?new Set([...keepP].filter(p=>ps.has(p))):ps;
    const pm=new Set(); ps.forEach(pid=>pathMembers(pid).forEach(x=>pm.add(x))); neighbours(f).forEach(x=>pm.add(x)); pm.add(f);
    keepN=keepN?new Set([...keepN].filter(n=>pm.has(n))):pm; }
  if(state.lensFilter!=null){ const lf=new Set(G.nodes.filter(nodeMatchesFilter).map(n=>n.id)); keepN=keepN?new Set([...keepN].filter(x=>lf.has(x))):lf;
    if(state.lens==='family'){ const fp=new Set(G.paths.filter(p=>state.lensFilter.has(p.family)).map(p=>p.id)); keepP=keepP?new Set([...keepP].filter(p=>fp.has(p))):fp; }
    else if(!keepP&&!(state.machine&&MBY[state.machine])){ keepP=new Set(G.paths.filter(p=>[...pathMembers(p.id)].some(x=>lf.has(x))).map(p=>p.id)); } }   // a lens value never removes a line an isolate, a focus or a machine keeps (adjudication 14; the machine term below sets keepP)
  // machine (register): one more term of the same intersection — its real technologies on every layer (primary and alternate) and its own path line
  const mm=state.machine&&MBY[state.machine]; if(mm){ const ms=machNodes(mm).all; keepN=keepN?new Set([...keepN].filter(x=>ms.has(x))):new Set(ms);
    const mp=new Set([mm.path]); keepP=keepP?new Set([...keepP].filter(p=>mp.has(p))):mp; }
  if(f&&keepN)keepN.add(f);
  return {keepN:keepN,keepP:keepP}; }
// the machine's technologies: all real nodes across the ten layers (gaps and the none/undisclosed cell values are not nodes); alt = used only as an alternate
function machNodes(m){ if(m._nodes)return m._nodes; const all=new Set(), pr=new Set(), al=new Set();
  Object.values(m.layers||{}).forEach(cells=>cells.forEach(c=>{ if(!NODE[c[0]])return; all.add(c[0]); (c[1]==='alternate'?al:pr).add(c[0]); }));
  m._nodes={all:all,alt:new Set([...al].filter(x=>!pr.has(x)))}; return m._nodes; }
function machCell(m,id){ const n=NODE[id]; if(!n)return null; return ((m.layers||{})[String(n.layer)]||[]).find(c=>c[0]===id)||null; }
function dimming(){ const f=state.focus, iso=state.isolate; const L=litSets(); let keepN=L.keepN, keepP=L.keepP;
  if(cmpShow&&state.cmp.length){ const C=cmpLit(); keepN=C.keepN; keepP=C.keepP; }   // "show on the map" (the compare tray): the pinned technologies and the lines through them
  st.classed('cmpsel',d=>!!(cmpShow&&state.cmp.includes(d.id)));
  st.classed('dim',d=>keepN?!keepN.has(d.id):false); const mm=state.machine&&MBY[state.machine], ma=mm?machNodes(mm).alt:null;
  st.classed('altuse',d=>!!(ma&&ma.has(d.id)&&(!keepN||keepN.has(d.id))));   // used by the machine only as an alternate — dashed while lit
  st.classed('member',d=>iso?!!(PATH[iso].slots&&Object.values(PATH[iso].slots).flat().includes(d.id)):false);
  svg.classed('iso',!!iso); svg.classed('filtered',state.lensFilter!=null);   // the lines follow litSets().keepP (a lens value keeps the lines through its technologies — 27 Sep 2026)
  pathSel.classed('dim',d=>keepP?!keepP.has(d.id):false); pathHit.classed('dim',d=>keepP?!keepP.has(d.id):false);
  gAlt.selectAll('path').classed('dim',d=>keepP?!keepP.has(d.p.id):false);
  gPaths.selectAll('circle.emptyslot').attr('opacity',d=>keepP?(keepP.has(d.p.id)?1:.08):1);
  if(window.__barSummary)window.__barSummary();
  sheetRoom(); tableSync();   // the Table view mirrors the same state (20261106-1)
}
function edgePath(a,b){ const dx=b.cx-a.cx; if(Math.abs(dx)<1){ const x=a.cx+NW/2; return `M${a.cx+NW/2-2},${a.cy} C${x+22},${a.cy} ${x+22},${b.cy} ${b.cx+NW/2-2},${b.cy}`; }
  const sx=dx>0?a.cx+NW/2:a.cx-NW/2, tx=dx>0?b.cx-NW/2:b.cx+NW/2; const mx=(sx+tx)/2; return `M${sx},${a.cy} C${mx},${a.cy} ${mx},${b.cy} ${tx},${b.cy}`; }
function pathMembers(pid){ return new Set(Object.values(PATH[pid].slots).flat()); }
function drawEdges(){ gEdges.selectAll('*').remove(); const f=state.focus;
  // the edge toggles alone decide which relation types are drawn — with or without a selection, focused technology included;
  // whatever is lit (litSets) narrows them to the relations among the lit technologies (with a lens value on: within the lens)
  const lit=litSets().keepN;
  const es=G.edges.filter(e=>{ if(e.type==='defines'||e.type==='transfers')return false;
    if(lit&&!(lit.has(e.src)&&lit.has(e.dst)))return false;
    return edgeOn(e); });
  const ETYPE={replaces:['is an alternative to','— альтернатива для','היא חלופה עבור'],conflicts:['conflicts with','конфликтует с','מתנגשת עם']};
  // a dependency reads in the supply direction — "B is needed by A" — and its arrowhead sits at A, the technology that needs B
  // (the editor, 27 Sep 2026: the words and the arrow must agree); one-of and soft dependencies say so
  const depTip=e=>{const L=lang(); const a=N(NODE[e.src]), b=N(NODE[e.dst]); const soft=e.strength==='soft';
    return T(`<b>${esc(b)}</b>${e.any?' <span style="opacity:.7">(or an alternative)</span>':''} ${soft?'is the usual route for':'is needed by'} <b>${esc(a)}</b>`,
      `<b>«${esc(b)}»</b>${e.any?' <span style="opacity:.7">(или альтернатива)</span>':''} ${soft?'обычно служит технологии':'требуется технологии'} <b>«${esc(a)}»</b>`,
      `<b>${esc(b)}</b>${e.any?' <span style="opacity:.7">(או חלופה)</span>':''} ${soft?'היא הדרך המקובלת עבור':'נחוצה עבור'} <b>${esc(a)}</b>`); };
  const edgeTip=e=>{const L=lang(); const a=N(NODE[e.src]), b=N(NODE[e.dst]); let h=e.type==='requires'?depTip(e):`<b>${esc(a)}</b> ${T(...ETYPE[e.type])} <b>${esc(b)}</b>`;
    if(N(e)) h+=`<br>${esc(N(e))}`;
    if(e.type==='conflicts'&&e.price){ h+=`<br><span class="tk">${T('price','цена','מחיר')}</span> ${esc(N(e.price))}<br><span class="tk">${T('mitigation','смягчение','הפחתה')}</span> ${esc(N(e.mitig))}<br><span class="tk">${T('status','статус','מצב')}</span> ${esc(vt('CONSTAT',e.status))} · ${e.date}`; }
    return h; };
  const g=gEdges.selectAll('g').data(es).join('g').attr('class',e=>'edge '+e.type);
  g.append('path').attr('class','hit').attr('d',e=>edgePath(NODE[e.src],NODE[e.dst]));
  g.append('path').attr('class','vis').attr('d',e=>edgePath(NODE[e.src],NODE[e.dst])).attr('marker-start',e=>e.type==='requires'?'url(#arr)':null).classed('soft',e=>e.strength==='soft');   // the head at the dependent (src), by auto-start-reverse
  g.on('mousemove',(ev,e)=>{if(tipPinned)return; tip.style.display='block'; tip.classList.add('wide'); tip.innerHTML=edgeTip(e); placeTip(ev);}).on('mouseleave',()=>{if(!tipPinned)hideTip();})
   .on('click',(ev,e)=>{ev.stopPropagation(); if(e.type==='conflicts'){ select(state.focus===e.src?e.dst:e.src); }})
   // touch (no hover): a tap on an edge shows its tip at the tap point, clamped by placeTip
   .on('pointerdown',(ev,e)=>{ if(ev.pointerType==='mouse'&&!noHover())return; ev.stopPropagation(); tipPinned=true; tip.style.display='block'; tip.classList.add('wide'); tip.innerHTML=edgeTip(e); placeTip(ev); }); }
// ---------- inspector
const insp=document.getElementById('insp');
var cardOf=null;   // the card on screen: ['node'|'machine'|'path', id] — relabel re-renders exactly this one (29 Sep 2026)
// the machine-card chip follows the card: shown while a chosen machine's card is closed (the editor, 29 Sep 2026); declared after insp — a
// top-level use before this line is a TDZ error that aborts the whole script
new MutationObserver(()=>{ try{ machCardBtn(); }catch(e){} }).observe(insp,{attributes:true,attributeFilter:['hidden'],childList:true});
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
// no negative lookbehind here: Safari before 16.4 throws a SyntaxError on it and would kill the script.
// Instead match an already-built href="…" first and pass it through unchanged.
function lk(s){ return esc(s).replace(/arXiv:\s?((?:\d{4}\.\d{4,5}|[a-z\-]+\/\d{7})(?:v\d+)?)/g,(m,id)=>`<a href="https://arxiv.org/abs/${id}" target="_blank" rel="noopener">${m}</a>`).replace(/\b(10\.\d{4,9}\/[^\s,;)]+)/g,(m,d)=>`<a href="https://doi.org/${d}" target="_blank" rel="noopener">${m}</a>`).replace(/href="https?:\/\/[^"]*"|https?:\/\/[^\s<)]+/g,m=>m.indexOf('href="')===0?m:`<a href="${m}" target="_blank" rel="noopener">${m}</a>`); }
// card header: drag grip + dock buttons on desktop; on ≤ 1024 the card is a bottom sheet,
// so the dock buttons are hidden by CSS and a ⌃/⌄ button grows the sheet to 90vh instead.
// "go backward" (the editor's item 15, 27 Sep 2026): every change of the card's subject — a technology, an architecture, a
// machine — pushes the previous selection; ← restores it (the lens and its filter included). The record pages are the same
// cards at their own addresses: every card links to its page (technology/<id>.html …), relative to the page's language folder.
const HIST=[]; function snapshot(){ return {focus:state.focus,isolate:state.isolate,machine:state.machine,lens:state.lens,lensFilter:state.lensFilter?new Set(state.lensFilter):null}; }
function pushHist(){ const s=snapshot(); const last=HIST[HIST.length-1]; if(last&&last.focus===s.focus&&last.isolate===s.isolate&&last.machine===s.machine)return; HIST.push(s); if(HIST.length>40)HIST.shift(); }
function applySnapshot(s){ state.focus=s.focus; state.isolate=s.isolate; state.machine=(s.machine&&MBY[s.machine])?s.machine:null; state.lens=s.lens||'family'; state.lensFilter=s.lensFilter?new Set(s.lensFilter):null;
  chipsWrap.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed',String(c.dataset.chipPath===state.isolate))); if(machSel)machSel.value=state.machine||''; st.classed('sel',d=>d.id===state.focus);
  const sel=document.getElementById('lens'); if(sel)sel.value=state.lens; applyLens(); drawEdges(); dimming();
  if(state.focus){ inspect(NODE[state.focus]); insp.hidden=false; } else if(state.machine){ inspectMachine(MBY[state.machine]); } else if(state.isolate){ inspectPath(PATH[state.isolate]); } else inspectEmpty(); sheetRoom(); }
function goBack(){ const s=HIST.pop(); if(s)applySnapshot(s); } window.__goBack=goBack;
const COURSE=window.__COURSE||{};   // architecture → the open chapters of its course (build/course.py, 2 Jan 2027)
function courseLink(id){ const c=COURSE[id]; return c?` <a class="pagelink" href="course/index.html#${id}" title="${T('the course on this architecture, open chapters: ','курс по этой архитектуре, открыты главы: ','הקורס על ארכיטקטורה זו, פרקים פתוחים: ')+c}">${T('course ↗','курс ↗','קורס ↗')}</a>`:''; }
function pageLink(kind,id){ return `<a class="pagelink" href="${kind}/${id}.html" title="${T('this record at its own address','эта запись на своём адресе','הרשומה הזו בכתובת משלה')}">${T('page ↗','страница ↗','דף ↗')}</a>`; }
function gripHTML(){ const sheet=insp.classList.contains('sheet-max');
  return '<div class="grip" data-grip="1">⠿ <span class="sp"></span>'+
    '<button type="button" data-back="1" title="'+T('back to the previous card','к предыдущей карточке','חזרה לכרטיס הקודם')+'" aria-label="back"'+(HIST.length?'':' disabled')+'>←</button>'+
    '<button type="button" data-dock="side" title="'+T('beside the map','рядом с картой','לצד המפה')+'">▣</button>'+
    '<button type="button" data-dock="left" title="dock left">⇤</button>'+
    '<button type="button" data-dock="right" title="dock right">⇥</button>'+
    '<button type="button" data-sheet="1" aria-pressed="'+String(sheet)+'" aria-label="expand card">'+(sheet?'⌄':'⌃')+'</button>'+
    '<button type="button" data-close="1" aria-label="close">✕</button></div>'; }
function inspectPathHTML(p){ const L=lang();
  const members=new Set(Object.values(p.slots).flat());
  const rows=G.layers.map(l=>{const ids=p.slots[String(l.n)]||[]; return `<tr><td class="ln">${l.n} ${esc(N(l))}</td><td>${ids.length?ids.map((id,i)=>`<a href="#" data-goto="${id}" class="${i?'alt':'prim'}">${esc(N(NODE[id]))}</a>`).join('<span class="empty"> · </span>'):((p.na||{})[String(l.n)]?`<span class="empty">— ${esc(T(...p.na[String(l.n)]))}</span>`:`<span class="empty">∅ ${T('empty slot','пустой слот','משבצת ריקה')}</span>`)}</td></tr>`;}).join('');
  const R=p.round||{}, RP=R.parts||{}, MS=R.missing||[], RX=p.react||{}, CO=p.coh||{}; const PN={gates:['gates','вентили','שערים'],transport:['transport','транспорт','הובלה'],'1q':['1Q','1Q','1Q'],readout:['readout','считывание','קריאה'],reset:['reset','сброс','איפוס']};
  const fS=x=>{if(x==null)return '—'; if(x===0)return '0'; return fmtT(Math.log10(x));}; const fE=x=>x==null?'—':x.toExponential(1).replace('e+','e').replace('e-','e−');
  const offs=[...members].filter(id=>NODE[id].offdiag&&NODE[id].offdiag.length), empties=[...members].filter(id=>NODE[id].status==='X');
  const rel=G.edges.filter(e=>members.has(e.src)&&members.has(e.dst)&&(e.type==='requires'||e.type==='replaces'||e.type==='conflicts'));
  const relRows=(type,head,glyph)=>{ const xs=rel.filter(e=>e.type===type); if(!xs.length)return ''; const nm=id=>`<a href="#" data-goto="${id}" title="${esc(N(NODE[id]))}">${esc(SHORT[id]?SL(id):N(NODE[id]))}</a>`;
    return `<div><span class="tk">${glyph} ${head} · ${xs.length}</span></div>`+xs.map(e=>type==='requires'
      ?`<div class="rel requires">${nm(e.dst)} <span class="empty">${e.strength==='soft'?T('is the usual route for','обычно служит технологии','היא הדרך המקובלת עבור'):T('is needed by','требуется технологии','נחוצה עבור')}</span> ${nm(e.src)}${e.any?' <span class="empty">('+T('or an alternative','или альтернатива','או חלופה')+')</span>':''}</div>`
      :`<div class="rel ${e.type}">${nm(e.src)} <span class="empty">${type==='replaces'?T('alternative to','альтернатива для','חלופה עבור'):T('conflicts with','конфликтует с','מתנגשת עם')}</span> ${nm(e.dst)}${type==='conflicts'&&e.status?' <span class="empty">· '+esc(vt('CONSTAT',e.status))+'</span>':''}</div>`).join(''); };
  const relHTML=rel.length?relRows('requires',T('dependencies','зависимости','תלויות'),'→')+relRows('conflicts',T('conflicts','конфликты','התנגשויות'),'✕')+relRows('replaces',T('alternatives','альтернативы','חלופות'),'⇄'):`<div class="empty">${T('no recorded relations among these technologies','между этими технологиями связей не записано','לא נרשמו קשרים בין הטכנולוגיות האלה')}</div>`;
  return `${gripHTML()}<h3><i class="sw" style="--c:${FAMC[p.family]}"></i> ${esc(N(p))}</h3><div class="meta">${T('architecture','архитектура','ארכיטקטורה')} · ${p.id} · ${stationsT(members.size)} · ${pageLink('architecture',p.id)}${courseLink(p.id)}</div>
  <div class="space"><h4>${T('Actors & goals','Участники и цели','שחקנים ויעדים')}</h4><div>${linkOrgs(esc(p.actors))}</div><div class="empty">${T('goals','цели','יעדים')}: ${esc(p.goals)}</div></div>
  <div class="space"><h4>${T('Derived clocks','Выведенные такты','שעונים נגזרים')}</h4><dl>
   <dt>${T('syndrome round','раунд синдрома','סבב סינדרום')}</dt><dd><b>${(MS.length?'≥ ':'')+fS(R.total)}</b>${R.total?` · ${T('limiter','ограничитель','גורם מגביל')}: ${T(...(PN[R.limiter]||[R.limiter,R.limiter]))} · ${T('round of','раунд кода','סבב של הקוד')} ${esc(R.code||'')}${R.d2?' (d₂ = '+R.d2+(R.d1?', d₁ = '+R.d1:'')+')':''}`:''}</dd>
   ${R.total?`<dt>${T('parts','части','חלקים')}</dt><dd>${Object.keys(PN).map(k=>`${T(...PN[k])} ${MS.includes(k)?T('unpublished','не опубл.','לא פורסם'):fS(RP[k])}`).join(' · ')}</dd>`:''}
   <dt>${T('measured cycle','измеренный цикл','מחזור נמדד')}</dt><dd>${esc(p.cycle||'—')}</dd>
   <dt>${T('reaction time','время реакции','זמן תגובה')}</dt><dd>${RX.loop!=null?`<b>${fS(RX.loop)}</b> ${T('(published loop)','(опубликованный контур)','(לולאה שפורסמה)')} · `:''}${T('floor','нижняя граница','חסם תחתון')} ${fS(RX.floor)} ${RX.loop==null?`<span class="empty">· ${T('no published loop time with a decoder on this architecture','нет опубликованного времени контура с декодером на этой архитектуре','לא פורסם זמן לולאה עם מפענח בארכיטקטורה זו')}</span>`:''}</dd>
   <dt>${T('coherence','когерентность','קוהרנטיות')}</dt><dd>T1 ${fS(CO.t1)} · T2 ${fS(CO.t2)}${CO.t2_scope&&CO.t2_scope!=='typical'?' ('+CO.t2_scope+')':''} · ${T('ops per coherence','операций на когерентность','פעולות לזמן קוהרנטיות')} <b>${fE(CO.ops_per_coh)}</b></dd>
   <dt>${T('idle exposure per round','экспозиция простоя за раунд','חשיפת סרק לסבב')}</dt><dd>t_round/T2 = ${fE(CO.idle_exposure)} · ${T('measured idle error','измеренная ошибка простоя','שגיאת סרק נמדדת')} ${fE(CO.idle_measured)}</dd>
   ${(R.notes||[]).length?`<dt>${T('notes','примечания','הערות')}</dt><dd class="empty">${esc((R.notes||[]).join('; '))}</dd>`:''}
  </dl><div class="empty" style="margin-top:4px">${T('t_round = d₂·(t_2Q + t_move) + d₁·t_1Q + t_meas + t_reset — a sum of the round\'s phases, from the code node, the attributes and the standard records; the measured cycle is the check.','t_round = d₂·(t_2Q + t_move) + d₁·t_1Q + t_meas + t_reset — сумма фаз раунда из узла кода, атрибутов и стандартных рекордов; измеренный цикл — проверка.','t_round = d₂·(t_2Q + t_move) + d₁·t_1Q + t_meas + t_reset — סכום שלבי הסבב, מצומת הקוד, מהתכונות ומהרשומות הסטנדרטיות; המחזור הנמדד הוא הבדיקה.')}</div></div>
  <div class="space"><h4>${T('Technologies by layer — primary, then alternates','Технологии по слоям — основная, затем альтернативы','טכנולוגיות לפי שכבה — הראשית, ואחריה החלופיות')}</h4><table class="ptab">${rows}</table><div class="empty" style="margin-top:4px">${T('a technology name selects it on the map — its card opens here; ← returns to this card','имя технологии выбирает её на карте — её карточка откроется здесь; ← возвращает к этой карточке','שם טכנולוגיה בוחר אותה במפה — הכרטיס שלה ייפתח כאן; ← מחזיר לכרטיס הזה')}</div></div>
  <div class="space"><h4>${T('Relations within the architecture','Связи внутри архитектуры','קשרים בתוך הארכיטקטורה')}</h4>${relHTML}<div class="empty" style="margin-top:3px">${T('the edge toggles draw each type on the map, among these technologies only','переключатели рёбер рисуют каждый тип на карте — только между этими технологиями','מתגי הקשתות מציירים במפה כל סוג, בין הטכנולוגיות האלה בלבד')}</div></div>
  <div class="space"><h4>${T('Reading','Чтение','סימוני המפה')}</h4><div>${T('hatched (crossing)','штрихованные (сквозные)','מקווקוות (חוצות)')}: ${offs.length?offs.map(id=>`<a href="#" data-goto="${id}">${esc(N(NODE[id]))}</a>`).join(', '):'—'}</div><div>∅ ${T('empty slots','пустые слоты','משבצות ריקות')}: ${empties.length?empties.map(id=>`<a href="#" data-goto="${id}">${esc(N(NODE[id]))}</a>`).join(', '):'—'}</div></div>
  ${pathMachinesHTML(p)}`;
}
function inspectPath(p){ insp.hidden=false; insp.innerHTML=inspectPathHTML(p); cardOf=['path',p.id];
  insp.querySelectorAll('[data-goto]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); select(a.dataset.goto); const m=NODE[a.dataset.goto]; scrollToNode(m);}));
  insp.querySelectorAll('[data-mach]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); showMachine(a.dataset.mach);}));
  insp.querySelector('[data-close]').addEventListener('click',()=>{state.isolate=null; chipsWrap.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed','false')); inspectEmpty(); drawEdges(); dimming();}); wireCard();
}
// the register's machines on an architecture, by organisation (the editor, 27 Sep 2026: the intuitive way from an architecture to its machines)
function pathMachinesHTML(p){ const L=lang(); const ms=(MACH.machines||[]).filter(m=>m.path===p.id); if(!ms.length) return `<div class="space useby"><h4>${T('Machines on this architecture','Машины этой архитектуры','מכונות בארכיטקטורה זו')}</h4><div class="empty">${T('no registered machine yet','пока ни одной машины в реестре','עדיין אין מכונה במרשם')}</div></div>`;
  const byOrg=new Map(); ms.forEach(m=>{ const k=m.org||'—'; if(!byOrg.has(k))byOrg.set(k,[]); byOrg.get(k).push(m); });
  const groups=[...byOrg.entries()].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0])).map(([org,list])=>`<li class="fam">${orgLink(org)} <span class="empty">${list.length}</span></li>`+list.sort((a,b)=>a.name.localeCompare(b.name)).map(m=>{const ev=m.ev||[0,0]; return `<li class="primary${state.machine===m.id?' cur':''}"><a href="#" data-mach="${m.id}" title="${esc(machLabel(m))}">${esc(m.name)}</a> <span class="empty">${esc(statusT(m.status))}${m.q!=null&&m.q!==''?' · '+m.q+' q':''} · <span title="${esc(T(...EVC_TIP))}">✅ ${ev[0]}/${ev[1]}</span></span> <a class="reg" href="${REG_URL(m.id)}" title="${T('the machine\'s page','страница машины','דף המכונה')}">↗</a></li>`;}).join('')).join('');
  return `<div class="space useby"><h4>${T('Machines on this architecture','Машины этой архитектуры','מכונות בארכיטקטורה זו')} <span class="empty">${ms.length}</span></h4><ul class="useby">${groups}</ul><div class="empty" style="margin-top:4px">${T('click a machine to light its technologies and open its card · ↗ its page','клик по машине подсвечивает её технологии и открывает карточку · ↗ её страница','לחיצה על מכונה מדגישה את הטכנולוגיות שלה ופותחת את הכרטיס שלה · ↗ הדף שלה')}</div></div>`; }
function inspectEmpty(){ insp.hidden=true; insp.innerHTML=''; cardOf=null; sheetRoom(); }
// ---------- machines (register): evidence glyphs, the machine card, the "Used by" block
const EVG=[[/figure/,'▣'],[/whitepaper/,'▥'],[/paper/,'▤'],[/vendor/,'▦'],[/datasheet/,'▧'],[/press/,'▨']];
function evGlyph(t){ t=String(t||''); for(const [re,g] of EVG)if(re.test(t))return g; return '◌'; }
// the glyph is the link to the evidence (title = its type), the locator follows in small type, then ✅ verified / 🔎 not yet
function vfHTML(v){ return `<span class="vf" title="${v?T('verified','проверено','מאומת'):T('not verified','не проверено','לא מאומת')}">${v?'✅':'🔎'}</span>`; }   // one cell's check mark
function evHTML(c){ const g=evGlyph(c[3]); const a=c[4]?`<a class="ev" href="${esc(c[4])}" target="_blank" rel="noreferrer" title="${esc(c[3]||'')}">${g}</a>`:`<span class="ev" title="${esc(c[3]||'')}">${g}</span>`;
  return a+(c[5]?` <span class="loc">${esc(c[5])}</span>`:'')+' '+vfHTML(c[6]); }
function machLabel(m){ return m.name+' · '+m.org; }
const NA_T={none:['none — nothing in this layer','none — в этом слое ничего нет','none — אין דבר בשכבה זו'],undisclosed:['undisclosed — exists, nothing published','undisclosed — есть, но не опубликовано','undisclosed — קיים, אך דבר לא פורסם']};
// the count at the foot of a machine card and after a machine's name in a list: the set it counts (review R3, finding Q11; the same words as cards.EVC_TIP)
const EVC_TIP=['a cell is one entry of the machine in one layer of the stack, with its source: a technology, an Atlas gap, or the value none or undisclosed. Every cell is counted. ✅ verified: the cited source was opened and shows it in this machine; 🔎 not verified: the source was not re-opened, or the cell is an inference','ячейка — одна запись машины в одном слое стека вместе с источником: технология, пробел Атласа либо значение none или undisclosed. Считаются все ячейки. ✅ проверено: источник был открыт и показывает это в этой машине; 🔎 не проверено: источник не открывался заново или ячейка — вывод','תא הוא רשומה אחת של המכונה בשכבה אחת של המחסנית, יחד עם המקור שלה: טכנולוגיה, פער אטלס, או הערך none או undisclosed. כל התאים נספרים. ✅ מאומת: המקור המצוטט נפתח והוא מראה זאת במכונה זו; 🔎 לא מאומת: המקור לא נפתח מחדש, או שהתא הוא הסקה'];
const PROF_T=[['qubit type','тип кубита','סוג הקיוביט'],['gate mechanism','механизм вентиля','מנגנון השער'],['connectivity','связность','קישוריות'],['control','управление','בקרה'],['control placement','размещение управления','מיקום הבקרה'],['readout','считывание','קריאה']];
function inspectMachineHTML(m){ const L=lang(); const gaps=m.gaps||{}, na=m.na||{};
  const rows=G.layers.map(l=>{ const k=String(l.n); const cells=(m.layers||{})[k]||[], gs=gaps[k]||[], ns=na[k]||[];
    const cellHTML=cells.map(c=>{ const n=NODE[c[0]]; const name=n?`<a href="#" data-goto="${c[0]}" class="${c[1]==='alternate'?'alt':'prim'}">${esc(N(n))}</a>`:esc(c[0]);
      return `<div class="mc">${name} <span class="empty">· ${c[1]==='alternate'?T('alternate','альтернатива','חלופית'):T('primary','основная','ראשית')}</span> ${evHTML(c)}${c[2]?`<div class="ms">${linkOrgs(lk(c[2]))}</div>`:''}</div>`; }).join('');
    const gapHTML=gs.map(g=>`<div class="mc empty">— (${T('Atlas gap','пробел Атласа','פער אטלס')}: ${esc(g[0])}) ${vfHTML(g[1])}</div>`).join('');   // a gap or a value is a cell with its own check: [id or value, verified]
    const naHTML=ns.map(v=>`<div class="mc empty">— ${esc(T(...(NA_T[v[0]]||[v[0],v[0]])))} ${vfHTML(v[1])}</div>`).join('');
    return `<tr><td class="ln">${l.n} ${esc(N(l))}</td><td>${cellHTML+gapHTML+naHTML||`<span class="empty">—</span>`}</td></tr>`; }).join('');
  const prof=(m.prof||[]).map((v,i)=>v?`<div class="mc"><span class="empty">${T(...PROF_T[i])}:</span> ${linkOrgs(esc(v))}</div>`:'').join('');
  const ev=m.ev||[0,0]; const q=(m.q!=null&&m.q!=='')?qubitsT(m.q):T('qubits not published','число кубитов не опубликовано','מספר הקיוביטים לא פורסם');
  return `${gripHTML()}<h3><i class="sw" style="--c:${FAMC[m.family]||'var(--mid)'}"></i> ${esc(m.name)}</h3><div class="meta">${orgLink(m.org)} · ${T(...(FAMN[m.family]||[m.family,m.family]))} · ${esc(statusT(m.status))}${m.status_date?' ('+esc(m.status_date)+')':''} · ${q}${m.u&&m.u[0]?' · '+unitsT(m.u):''}</div>${byLine(m)}
  <div class="mlinks">${pageLink('machine',m.id)} <span class="empty">${T('architecture','архитектура','ארכיטקטורה')}:</span> <a href="#" class="archlink" data-arch="${esc(m.path)}" title="${T('isolate this architecture on the map','выделить эту архитектуру на карте','בידוד הארכיטקטורה הזו במפה')}">${PATH[m.path]?esc(N(PATH[m.path])):esc(m.path)}</a></div>
  ${picHTML('machine',m.id)}${prof?`<div class="space"><h4>${T('Register profile — the machine\'s variant of its architecture','Профиль реестра — вариант архитектуры у этой машины (поля реестра — на английском)','פרופיל המרשם — הגרסה של המכונה לארכיטקטורה שלה (שדות המרשם באנגלית)')}</h4>${prof}</div>`:''}
  <div class="space"><h4>${T('Technologies by layer — the machine\'s cell per layer','Технологии по слоям — ячейка машины на каждом слое','טכנולוגיות לפי שכבה — התא של המכונה בכל שכבה')}</h4><table class="ptab mtab">${rows}</table>
   <div class="empty" style="margin-top:4px">${T('lit on the map: these technologies and the machine\'s architecture line; dashed outline = used only as an alternate','подсвечено на карте: эти технологии и линия архитектуры машины; пунктирная рамка = только как альтернатива','מודגשים במפה: הטכנולוגיות האלה וקו הארכיטקטורה של המכונה; מסגרת מקוטעת = בשימוש כחלופית בלבד')}</div></div>
  <div class="mfoot"><span title="${esc(T(...EVC_TIP))}">${T('verified cells','проверено ячеек','תאים מאומתים')}: ✅ ${ev[0]} ${T('of','из','מתוך')} ${ev[1]}</span> <button type="button" class="chip" data-mclose="1">${T('clear machine','снять машину','ביטול בחירת המכונה')} ✕</button></div>`;
}
function inspectMachine(m){ insp.hidden=false; insp.innerHTML=inspectMachineHTML(m); cardOf=['machine',m.id];
  insp.querySelectorAll('[data-goto]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); select(a.dataset.goto); const n=NODE[a.dataset.goto]; if(n)scrollToNode(n);}));
  insp.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',ev=>{ev.stopPropagation(); insp.hidden=true; insp.innerHTML=''; sheetRoom(); machCardBtn();}));   // the card closes, the machine stays chosen (the editor, 29 Sep 2026)
  insp.querySelectorAll('[data-mclose]').forEach(b=>b.addEventListener('click',ev=>{ev.stopPropagation(); setMachine(null);}));
  insp.querySelectorAll('a.archlink[data-arch]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); const pid=a.dataset.arch; if(!PATH[pid])return; if(state.isolate!==pid)isolatePath(pid); else {pushHist(); inspectPath(PATH[pid]);} }));   // the machine's architecture, isolated and shown; ← returns to the machine
  wireCard(); wirePic(); sheetRoom();
}
// "Used by" — the machines whose register cell on this technology's layer is this technology (primary first, then alternate, grouped by family)
function usedByHTML(n){ const L=lang(); const ub=MACH.by_node[n.id]||{primary:[],alternate:[]}; const P=(ub.primary||[]).filter(id=>MBY[id]), A=(ub.alternate||[]).filter(id=>MBY[id]&&!P.includes(id));
  const N=P.length+A.length; const head=N?`${T('Used by','Используют','בשימוש:')} ${N} ${T(N===1?'machine':'machines','машин',N===1?'מכונה':'מכונות')} (${P.length} ${T('primary','основная','ראשית')} · ${A.length} ${T('alternate','альтернатива','חלופית')})`:T('Used by no registered machine','Не используется ни одной зарегистрированной машиной','אינה בשימוש באף מכונה במרשם');
  if(!N)return `<div class="space useby"><h4>${head}</h4></div>`;
  const KIND={paper:['paper','статья','מאמר'],whitepaper:['whitepaper','whitepaper','מסמך טכני'],product:['product page','страница продукта','דף מוצר'],docs:['docs','документация','תיעוד'],blog:['blog','блог','בלוג'],press:['press','пресса','עיתונות'],other:['link','ссылка','קישור']};
  const refsHTML=m=>(m.refs||[]).map(r=>`<a class="mref" href="${esc(r[1])}" target="_blank" rel="noreferrer" title="${esc(r[2]||r[1])}">${T(...(KIND[r[0]]||KIND.other))}</a>`).join(' ');
  const li=(id,role)=>{ const m=MBY[id]; const c=machCell(m,n.id); return `<li class="${role}${state.machine===id?' cur':''}"><a href="#" data-mach="${id}" title="${esc(machLabel(m))}">${esc(m.name)}</a> <span class="empty">${orgLink(m.org)}</span> <a class="reg" href="${REG_URL(id)}" title="${T('the machine\'s page','страница машины','דף המכונה')}">↗</a> ${refsHTML(m)}${c?' '+evHTML(c):''}${role==='alternate'?` <span class="empty">(${T('alternate','альтернатива','חלופית')})</span>`:''}</li>`; };
  const fams=MACH.families||Object.keys(FAMC); const groups=fams.map(f=>{ const ps=P.filter(id=>MBY[id].family===f), as=A.filter(id=>MBY[id].family===f); if(!ps.length&&!as.length)return '';
    return `<li class="fam"><i class="sw" style="--c:${FAMC[f]||'var(--mid)'}"></i>${T(...(FAMN[f]||[f,f]))} <span class="empty">${ps.length+as.length}</span></li>`+ps.map(id=>li(id,'primary')).join('')+as.map(id=>li(id,'alternate')).join(''); }).join('');
  return `<div class="space useby"><h4>${head}</h4><ul class="useby">${groups}</ul><div class="empty" style="margin-top:4px">${T('click a machine to light its technologies on the map · ↗ its page · paper / product / press: links that name the machine (attribution checked on 20 Sep 2026)','клик по машине подсвечивает её технологии на карте · ↗ её страница · статья / продукт / пресса: ссылки, где машина названа (атрибуция проверена 20 сентября 2026)','לחיצה על מכונה מדגישה את הטכנולוגיות שלה במפה · ↗ הדף שלה · מאמר / מוצר / עיתונות: קישורים שבהם המכונה נזכרת בשמה (הייחוס נבדק ב-20 בספטמבר 2026)')}</div></div>`; }
function placeText(n){ const ps=(n.e.place&&n.e.place.length)?n.e.place:['none']; return CATS.place.filter(p=>ps.includes(p)).concat(ps.filter(p=>!CATS.place.includes(p))).map(p=>vt('PLACE',p)).join(' / '); }   // every stage the technology carries, in the vocabulary's order (RT → 4 K → mK)
function inspectHTML(n){ const L=lang(); const c=n.c;
  // after each value: how many technologies share it, of those for which the attribute is defined (decision 7 of 6 Nov 2026) — the same counting as the lens legend
  const cT=c?(c.lo!=null?((h=>T('≈ '+fmtT(c.lo)+' ('+c.lo_note[0]+') to ≈ '+h,'от ≈ '+fmtT(c.lo)+' ('+c.lo_note[1]+') до ≈ '+h,'≈ '+fmtT(c.lo)+' ('+c.lo_note[2]+') עד ≈ '+h))((v=>v>=1e-4&&v<1e-3?Number((v*1e3).toPrecision(1))+' ms':fmtT(c.t))(Math.pow(10,c.t)))):fmtT(c.t)):'';
  const rows=[[T('(a) carrier affinity','(a) сродство носителя','(a) זיקת הנושא'),esc(vt('AFF',n.aff))+cntHTML('aff',String(n.aff)),'aff'],
  [T('(b) time · entangling','(b) время · запутывание','(b) זמן · שזירה'),esc(n.b.t!=null?fmtT(n.b.t):'—')+(n.b.det!=='na'?' · '+esc(vt('DET',n.b.det))+cntHTML('det',n.b.det):''),'b'],
  [T('(c) readout','(c) считывание','(c) קריאה'),c?`${esc(vt('MECH',c.mech))}${cntHTML('mech',c.mech)} · ${esc(cT)} · ${c.destr?T('destructive','разрушающее','הרסנית'):T('non-destructive','неразрушающее','לא הרסנית')} · ${c.mid?T('mid-circuit','внутрисхемное','mid-circuit'):T('no mid-circuit','не внутрисхемное','ללא mid-circuit')}`:'—','c'],
  [T('(d) mobility','(d) подвижность','(d) ניידות'),esc(vt('MOB',n.d))+(n.d!=='none'?cntHTML('d',n.d):''),'d'],[T('(e) control','(e) управление','(e) בקרה'),n.e.mod==='none'?'—':`${esc(vt('MOD',n.e.mod))}${cntHTML('mod',n.e.mod)} @ ${placeHTML(n)}`,'e'],
  [T('(f) error structure','(f) структура ошибки','(f) מבנה השגיאה'),n.f.map(x=>esc(vt('ERR',x))+cntHTML('f',x)).join(', '),'f'],[T('(g) manufacturing','(g) производство','(g) ייצור'),esc(vt('FAB',n.g))+(n.g!=='none'?cntHTML('g',n.g):''),'g']];
  const lr=LENSROWS[state.lens]||[];
  // reading marks: one line per mark (crossing technology — its flag definitions; empty slot)
  const marks=[];
  if(isOffd(n)) marks.push(`<div><span class="flag off" title="${esc(T(...OFFDEF))}">${T('crossing technology','сквозная технология','טכנולוגיה חוצה')}</span> — ${esc(n.offdiag.map(o=>vt('OFFDIAG',o)).join('; '))}</div>`);
  if(isEmpty(n)) marks.push(`<div><span class="flag empty" title="${esc(T(...EMPTYDEF))}">∅ ${T('empty slot','пустой слот','משבצת ריקה')}</span></div>`);
  const flags=marks.length?[`<div class="marks"><span class="tk">${T('Reading marks','Метки чтения','סימוני המפה')}</span>${marks.join('')}</div>`]:[];
  const reqOut=G.edges.filter(e=>e.type==='requires'&&e.src===n.id), reqIn=G.edges.filter(e=>e.type==='requires'&&e.dst===n.id), rep=G.edges.filter(e=>e.type==='replaces'&&(e.src===n.id||e.dst===n.id)), con=G.edges.filter(e=>e.type==='conflicts'&&(e.src===n.id||e.dst===n.id));
  const other=(e)=>e.src===n.id?e.dst:e.src;
  const link=id=>`<a href="#" data-goto="${id}">${esc(N(NODE[id]))}</a>`;
  return `${gripHTML()}<h3>${esc(N(n))}</h3><div class="meta">${n.id} · ${T('layer','слой','שכבה')} ${n.layer} ${esc(N(G.layers[n.layer-1]))} · ${vt('STATUS',n.status)}${n.since<2030?' · '+T('since','с','מאז')+' '+n.since:''}</div>
  <p>${lk(N(n.desc))}</p>${picHTML('node',n.id)}<div>${flags.join(' ')}</div>
  <button type="button" class="briefbtn" data-brief="${n.id}">${T('Brief →','Обзор →','תקציר ←')}</button> ${pageLink('technology',n.id)} ${cmpBtnHTML(n.id)}
  ${(KEYREFS[n.id]||[]).length?`<div class="space keys"><h4>${T('Key references','Ключевые источники','מקורות מרכזיים')}</h4>${KEYREFS[n.id].map(r=>{const lab=krLabel(n.id,r.n)||r.label||''; return `<div class="kr"><a href="${r.url}" target="_blank" rel="noopener">[${r.n}]</a> ${esc(lab.length>92?lab.slice(0,90)+'…':lab)}${r.year?' <span class="empty">· '+r.year+'</span>':''}</div>`;}).join('')}</div>`:''}
  <div class="space"><h4>${T('Design space — attributes','Пространство проектирования — атрибуты','מרחב התכן — תכונות')}</h4><dl>${rows.map(([k,v,key])=>`<dt class="${lr.includes(key)?'lensrow':''}">${k}</dt><dd class="${lr.includes(key)?'lensrow':''}">${v}</dd>`).join('')}</dl><div class="empty cntdef">${T('· n of N — n technologies share the value, of the N for which the attribute is defined (an attribute does not apply to every layer)','· n из N — n технологий с этим значением из N, у которых атрибут определён (атрибут применим не к каждому слою)','· n מתוך N — n טכנולוגיות חולקות את הערך, מתוך N שהתכונה מוגדרת להן (תכונה אינה חלה על כל שכבה)')}</div></div>
  <div class="space"><h4>${T('Evaluation space — dated attributes','Пространство оценки — датированные атрибуты','מרחב ההערכה — תכונות מתוארכות')}</h4>${n.defines.length?n.defines.map(d=>`<div class="def"><div><span class="k">${esc(d.metric)}</span> → <b>${esc(d.value)}</b></div><div class="d">${T('defines','определяет','מגדירה')}: ${vt('OUT',d.out)} · ${d.date} · <a href="${d.url}" target="_blank" rel="noopener">${T('source','источник','מקור')}</a></div></div>`).join(''):`<p class="empty">${T('no dated attribute','нет датированных атрибутов','אין תכונות מתוארכות')}</p>`}${N(n.attrs)?`<p style="margin:6px 0 0">${lk(N(n.attrs))}</p>`:''}</div>
  ${(n.records||[]).length?`<div class="space"><h4>${T('Standard records','Стандартные рекорды','רשומות סטנדרטיות')}</h4>${n.records.map(r=>{const RK=(G.vocab.RECKEYS||{})[r.key]||[r.key,r.key], RD=(G.vocab.RECDEF||{})[r.key]; const val=r.num==null?`<span class="empty">${T('not published','не опубликовано','לא פורסם')}</span>`:(r.unit==='s'?fmtT(Math.log10(r.num)):(r.unit==='Hz'?r.num.toExponential(1)+' Hz':(r.unit==='dB'?String(+r.num.toPrecision(3))+' dB':(r.unit==='count'?String(r.num):(r.num<0.01||r.num>1e4?r.num.toExponential(2):String(+r.num.toPrecision(3))))))); return `<div class="def"><div><span class="k"${RD?` title="${esc(T(...RD))}"`:''}>${esc(T(...RK))}</span> → <b>${val}</b> <span class="empty">· ${esc(scopeT(r.scope))}</span></div><div class="d">${esc(r.text)} · ${r.date} · <a href="${r.url}" target="_blank" rel="noopener">${T('source','источник','מקור')}</a> [${r.tag}]${r.note?` <span class="empty" title="${esc(r.note)}">ⓘ</span>`:''}</div></div>`;}).join('')}</div>`:''}
  <div class="space"><h4>${T('Actors & goals — annotations','Участники и цели — аннотации','שחקנים ויעדים — ביאורים')}</h4>${linkOrgs((prim[n.id]||[]).concat(alt[n.id]||[]).map(p=>`<div class="pathtag"><i class="sw" style="--c:${FAMC[PATH[p].family]}"></i>${esc(N(PATH[p]))}${(alt[n.id]||[]).includes(p)?' <span class="empty">('+T('alternate','альтернатива','חלופית')+')</span>':''}<span class="empty"> — ${esc(PATH[p].actors)} · ${PATH[p].goals}</span></div>`).join(''))||`<p class="empty">${T('on no architecture','не входит ни в одну архитектуру','אינה חלק מאף ארכיטקטורה')}</p>`}</div>
  <div class="space"><h4>${T('Edges','Рёбра','קשתות')}</h4>
   ${reqOut.length?`<div><b>${T('needs','нужно','דורשת')}:</b> ${reqOut.map(e=>link(e.dst)+(e.any?'<span class="empty">°</span>':'')+(e.strength==='soft'?'<span class="empty">·</span>':'')).join(', ')}</div>`:''}
   ${reqIn.length?`<div><b>${T('needed by','нужен для','נחוצה עבור')}:</b> ${reqIn.map(e=>link(e.src)+(e.any?'<span class="empty">°</span>':'')+(e.strength==='soft'?'<span class="empty">·</span>':'')).join(', ')}</div>`:''}
   ${rep.length?`<div><b>${T('alternatives','альтернативы','חלופות')}:</b> ${rep.map(e=>link(other(e))).join(', ')}</div>`:''}
   ${con.length?`<div><b style="color:var(--crit)">${T('conflicts with','конфликтует с','מתנגשת עם')}:</b></div>`+con.map(e=>`<div class="conf"><div>${link(other(e))} <span class="cst ${e.status}">${esc(vt('CONSTAT',e.status))}</span></div><div class="cm">${lk(N(e))}</div><div class="cm"><span class="tk">${T('price','цена','מחיר')}</span> ${lk(e.price?N(e.price):'')}</div><div class="cm"><span class="tk">${T('mitigation','смягчение','הפחתה')}</span> ${lk(e.mitig?N(e.mitig):'')}${e.url?' · <a href="'+e.url+'" target="_blank" rel="noopener">'+e.date+'</a>':''}</div></div>`).join(''):''}
   ${(reqOut.length||reqIn.length||rep.length||con.length)?`<div class="empty" style="margin-top:4px">° ${T('one of several that would do','одно из нескольких, что подошли бы','אחת מכמה שהיו מתאימות')} · ${T('the usual route, not a strict need','обычный маршрут, не строгая необходимость','הדרך המקובלת, לא דרישה מחייבת')}</div>`:`<p class="empty">—</p>`}</div>
  ${usedByHTML(n)}`;
}
function inspect(n){ insp.hidden=false; insp.innerHTML=inspectHTML(n); cardOf=['node',n.id];
  insp.querySelectorAll('[data-goto]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); select(a.dataset.goto); const m=NODE[a.dataset.goto]; scrollToNode(m);}));
  insp.querySelectorAll('[data-mach]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); showMachine(a.dataset.mach);}));
  insp.querySelectorAll('[data-cmp]').forEach(b=>b.addEventListener('click',ev=>{ ev.stopPropagation(); togglePin(b.dataset.cmp); }));   // "add to compare" (the tray, 20261106-1)
  insp.querySelector('[data-close]').addEventListener('click',()=>select(null)); wireCard(); wirePic();
}
pathHit.on('mousemove',(ev,p)=>{ if(tipPinned)return; pathSel.classed('hov',d=>d.id===p.id); tip.style.display='block'; tip.classList.remove('wide'); tip.innerHTML=`<i class="sw" style="background:${FAMC[p.family]}"></i><b>${esc(N(p))}</b> · ${T('click to isolate this architecture','клик — изолировать эту архитектуру','לחיצה — בידוד הארכיטקטורה הזו')}`; placeTip(ev); })
  .on('mouseleave',()=>{ pathSel.classed('hov',false); if(!tipPinned)hideTip(); })
  .on('click',(ev,p)=>{ ev.stopPropagation(); hideTip(); pathSel.classed('hov',false); isolatePath(p.id); });
document.querySelectorAll('#mapbar [data-goto]').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault(); select(a.dataset.goto); const m=NODE[a.dataset.goto]; scrollToNode(m); document.getElementById('mapwrap').scrollIntoView({block:'nearest'});}));
// ---------- controls
const bar=document.getElementById('mapbar');
const chipsWrap=document.getElementById('pathchips');
function isolatePath(pid){ cmpShow=false; if(state.isolate!==pid)pushHist(); state.isolate=state.isolate===pid?null:pid; chipsWrap.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed',String(c.dataset.chipPath===state.isolate)));
  if(state.isolate){ if(state.focus&&!pathsOf(state.focus).has(pid))releaseFocus(); if(state.machine&&MBY[state.machine]&&MBY[state.machine].path!==pid)releaseMachine(); }   // adjudication 12
  if(state.isolate){ if(!state.focus){ inspectPath(PATH[pid]); } } else if(!state.focus){ if(state.machine&&MBY[state.machine])inspectMachine(MBY[state.machine]); else inspectEmpty(); } drawEdges(); dimming(); }   // a focused technology on the path stays focused: the terms narrow each other
G.paths.forEach(p=>{const b=document.createElement('button'); b.className='chip'; b.dataset.chipPath=p.id; b.setAttribute('aria-pressed','false'); b.innerHTML=`<i class="sw" style="--c:${FAMC[p.family]}"></i><span class="t"></span>`; b.addEventListener('click',()=>isolatePath(p.id)); chipsWrap.appendChild(b);});
if(window.__placeZoom)window.__placeZoom();   // the zoom window sits at the end of the paths row (desktop) — chips exist now
const lensSel=document.getElementById('lens'); Object.keys(LENSES).forEach(k=>{const o=document.createElement('option'); o.value=k; lensSel.appendChild(o);}); lensSel.addEventListener('change',()=>{cmpShow=false; state.lens=lensSel.value; state.lensFilter=null; applyLens(); drawEdges(); dimming();});
// machine selector: one optgroup per family (register order), options "name · org" by name; the machine is one more term of the lit set
const machSel=document.getElementById('machine');
if(machSel){ (MACH.families||[]).forEach(f=>{ const ms=MACH.machines.filter(m=>m.family===f).sort((a,b)=>a.name.localeCompare(b.name)||a.org.localeCompare(b.org)); if(!ms.length)return;
    const og=document.createElement('optgroup'); og.dataset.fam=f; og.label=T(...(FAMN[f]||[f,f])); ms.forEach(m=>{ const o=document.createElement('option'); o.value=m.id; o.textContent=machLabel(m); og.appendChild(o); }); machSel.appendChild(og); });
  machSel.addEventListener('change',()=>setMachine(machSel.value||null)); }
function setMachine(id,nopush){ cmpShow=false; if(!nopush&&id&&MBY[id]&&id!==state.machine)pushHist(); state.machine=(id&&MBY[id])?id:null; if(machSel&&machSel.value!==(state.machine||''))machSel.value=state.machine||'';
  if(state.machine){ const mp=MBY[state.machine].path; if(state.isolate&&state.isolate!==mp)releaseIsolate(); if(state.focus&&!pathsOf(state.focus).has(mp))releaseFocus(); }   // adjudication 12
  drawEdges(); dimming();
  if(state.focus)inspect(NODE[state.focus]);                       // a focused technology keeps its card; the machine stays a term of the lit set
  else if(state.machine)inspectMachine(MBY[state.machine]);
  else if(state.isolate)inspectPath(PATH[state.isolate]); else inspectEmpty(); }
function machCardBtn(){ const b=document.getElementById('machcard'); if(!b)return; b.hidden=!(state.machine&&MBY[state.machine]&&(insp.hidden||!insp.querySelector('[data-mclose]'))); }
(function(){ const b=document.getElementById('machcard'); if(b)b.addEventListener('click',()=>{ if(state.machine&&MBY[state.machine]){ inspectMachine(MBY[state.machine]); machCardBtn(); } }); })();
window.__selectMachine=id=>{ setMachine(id||null); return state.machine; };
// a machine chosen from a card (the "Used by" list): the machine becomes the selection — its card, its full lit set (the technology focus is
// released, otherwise the lit set would be the intersection with that technology's paths) — and the map is brought into view if it is off-screen
function showMachine(id){ if(!id||!MBY[id])return; if(id!==state.machine)pushHist(); state.focus=null; st.classed('sel',false); setMachine(id,true); revealMap(); }
function revealMap(){ try{ const r=wrap.getBoundingClientRect(); const top=(document.querySelector('.mobilebar')||{}).offsetHeight||0; const sheetH=(!insp.hidden&&sheetMode())?insp.getBoundingClientRect().height:0;
  const room=window.innerHeight-sheetH; if(r.top<top||r.top>room*0.6||r.bottom<top+120){ const y=r.top+window.pageYOffset-top-6; window.scrollTo({top:Math.max(0,y),behavior:'smooth'}); } }catch(e){} }
document.getElementById('tg-conf').addEventListener('click',ev=>{ if(window.__barSummary)setTimeout(window.__barSummary,0);state.showConf=!state.showConf; ev.currentTarget.setAttribute('aria-pressed',String(state.showConf)); drawEdges(); dimming();});
document.getElementById('tg-rep').addEventListener('click',ev=>{ if(window.__barSummary)setTimeout(window.__barSummary,0);state.showRep=!state.showRep; ev.currentTarget.setAttribute('aria-pressed',String(state.showRep)); drawEdges(); dimming();});
document.getElementById('tg-req').addEventListener('click',ev=>{ if(window.__barSummary)setTimeout(window.__barSummary,0);state.showReq=!state.showReq; ev.currentTarget.setAttribute('aria-pressed',String(state.showReq)); drawEdges(); dimming();});
// reset map: the default view — every path, the family lens with no value kept, no edges, nothing isolated or focused (zoom and the bar's collapsed state are view settings and stay)
document.getElementById('tg-reset').addEventListener('click',()=>{cmpShow=false; state.sort=null; state.sortDir=1; state.isolate=null; state.machine=null; if(machSel)machSel.value=''; st.classed('altuse',false); state.showConf=state.showRep=state.showReq=false; ['tg-conf','tg-rep','tg-req'].forEach(i=>document.getElementById(i).setAttribute('aria-pressed','false')); chipsWrap.querySelectorAll('.chip').forEach(c=>c.setAttribute('aria-pressed','false'));
  state.lens='family'; state.lensFilter=null; lensSel.value='family'; applyLens(); select(null); renderTable();});   // the table's sort goes back to the layer order; the view and the pins stay (view settings)
// ---------- zoom: rendered width/height only, viewBox untouched (so the map stays crisp and text stays text)
// zoom (23 Sep 2026, the editor's review): 100 % is the map fitted to the width of its frame — the natural reading size on
// this window — not the drawing's native 1,490 px width. The percentage shown, the − / + steps and a typed value are all
// relative to that fit, so 100 % means "fills the frame" on every screen; "1:1" is the native size (labels as designed).
const ZSTEPS=[50,60,70,85,100,125,150,200,300];  // the − / + buttons walk these (percent of the fitted size)
const ZMIN=0.2, ZMAX=2.5;                        // absolute bounds on the scale factor (fit-width on a phone is ≈ 0.25)
function applyZoom(z,keepCentre){ if(keepCentre)state.fitMode=null;
  z=Math.max(ZMIN,Math.min(ZMAX,z));
  const old=state.zoom||1; let fx=0,fy=0;
  if(keepCentre){ fx=(wrap.scrollLeft+wrap.clientWidth/2)/(W*old); fy=(wrap.scrollTop+wrap.clientHeight/2)/(H*old); }
  state.zoom=z; svg.attr('width',Math.floor(W*z)).attr('height',Math.floor(H*z));
  const el=document.getElementById('zoomlvl'); if(el&&document.activeElement!==el)el.value=zoomPct(z)+'%';
  if(keepCentre){ wrap.scrollLeft=Math.max(0,fx*W*z-wrap.clientWidth/2); wrap.scrollTop=Math.max(0,fy*H*z-wrap.clientHeight/2); }
}
function zoomPct(z){ return Math.round((z||1)/(window.__fitScale?window.__fitScale():1)*100); }
function zoomFromPct(p){ return p/100*(window.__fitScale?window.__fitScale():1); }
function zoomStep(d){ const cur=zoomPct(state.zoom); let i=0; for(let k=1;k<ZSTEPS.length;k++){ if(Math.abs(ZSTEPS[k]-cur)<Math.abs(ZSTEPS[i]-cur))i=k; } applyZoom(zoomFromPct(ZSTEPS[Math.max(0,Math.min(ZSTEPS.length-1,i+d))]),true); }
(function(){ const zi=document.getElementById('zoom-in'), zo=document.getElementById('zoom-out'), zf=document.getElementById('zoom-fit'), z1=document.getElementById('zoom-100');
  if(zi)zi.addEventListener('click',()=>zoomStep(1));
  if(zo)zo.addEventListener('click',()=>zoomStep(-1));
  // fit width: a first pass can leave a horizontal bar when the vertical scrollbar appears (or vanishes) at the new
  // height and changes clientWidth; measure again after layout and settle on the width that actually fits.
  // scrollbar-aware fits: compute from the box that will exist at the target zoom, so pressing again changes nothing
  function sbSize(){ const d=document.createElement('div'); d.style.cssText='position:absolute;top:-9999px;left:-9999px;width:100px;height:100px;overflow:scroll;visibility:hidden'; document.body.appendChild(d); const r={w:d.offsetWidth-d.clientWidth,h:d.offsetHeight-d.clientHeight}; d.remove(); return r; }
  function box(){ const cs=getComputedStyle(wrap); const sb=sbSize(); const bw=(parseFloat(cs.borderLeftWidth)||0)+(parseFloat(cs.borderRightWidth)||0), bh=(parseFloat(cs.borderTopWidth)||0)+(parseFloat(cs.borderBottomWidth)||0);
    const w0=wrap.offsetWidth-bw; let h0=parseFloat(cs.maxHeight); if(!(h0>0))h0=wrap.offsetHeight-bh; return {w0:w0,h0:h0,sb:sb}; }
  function fitScale(){ const b=box(); if(!(b.w0>50))return 1; let z=(b.w0-2)/W; if(Math.floor(H*z)>b.h0) z=(b.w0-b.sb.w-2)/W; return z; }
  window.__fitScale=fitScale;
  function fitWidth(){ applyZoom(fitScale(),false); wrap.scrollLeft=0; state.fitMode='width'; }
  if(zf)zf.addEventListener('click',fitWidth);
  // a fitted map stays fitted when the window changes (resize, rotation, browser zoom); any other zoom action clears the mode;
  // the percentage shown is relative to the fit, so it is refreshed on every resize
  let rt=null; window.addEventListener('resize',()=>{ clearTimeout(rt); rt=setTimeout(()=>{ if(state.fitMode==='width')fitWidth(); else { const el=document.getElementById('zoomlvl'); if(el&&document.activeElement!==el)el.value=zoomPct(state.zoom)+'%'; } },150); });
  window.__refit=()=>{ if(state.fitMode==='width')fitWidth(); };
  // fit height: the whole map, top to bottom, in the window — so it first does what align-top does (bar to the top of the
  // window, wrapper allowed to take the rest), instantly, then measures the height actually visible below the wrapper's
  // top edge and fits to that; if the page cannot scroll far enough for the bar to reach the top, the smaller visible
  // height wins, so the bottom of the map is never below the window
  function fitHeight(){ state.fitMode=null; const off=pageBarH()+4; const bar=document.getElementById('mapbar')||wrap;
    wrap.classList.add('tall'); wrap.style.maxHeight=tallHeight()+'px';
    const y=bar.getBoundingClientRect().top+window.pageYOffset-off; window.scrollTo(0,Math.max(0,y));
    const b=box(); const cs=getComputedStyle(wrap); const bh=(parseFloat(cs.borderTopWidth)||0)+(parseFloat(cs.borderBottomWidth)||0);
    const top=wrap.getBoundingClientRect().top; const avail=Math.max(200,Math.min(b.h0,window.innerHeight-top-6));
    fitTo(avail); }
  // the whole map, top to bottom, in a box of the given height (the wrapper takes that height; the zoom follows)
  function fitTo(avail){ state.fitMode=null; wrap.classList.add('tall'); wrap.style.maxHeight=avail+'px'; const b=box(); const cs=getComputedStyle(wrap); const bh=(parseFloat(cs.borderTopWidth)||0)+(parseFloat(cs.borderBottomWidth)||0);
    const inner=avail-bh; let z=(inner-1)/H; if(Math.floor(W*z)>b.w0) z=(inner-b.sb.h-1)/H;
    applyZoom(z,false); wrap.scrollTop=0; }
  window.__fitHeightTo=fitTo; window.__fitWidth=fitWidth; window.__fitModeIsWidth=()=>state.fitMode==='width';
  const zfh=document.getElementById('zoom-fith'); if(zfh)zfh.addEventListener('click',fitHeight);
  // align top: the map *header* (the bar with the controls and the zoom window) goes to the top of the window and the map
  // takes the rest of the height; the wrapper keeps that height until the window is resized
  function pageBarH(){ const b=document.querySelector('.mobilebar'); return (b&&getComputedStyle(b).position==='sticky'&&b.offsetParent)?b.offsetHeight:0; }
  window.__pageBarH=pageBarH;
  function tallHeight(){ const off=pageBarH()+4; const bar=document.getElementById('mapbar'); const gap=bar?(wrap.getBoundingClientRect().top-bar.getBoundingClientRect().top):0; return Math.max(300,window.innerHeight-off-gap-6); }
  function alignTop(){ const off=pageBarH()+4; const bar=document.getElementById('mapbar')||wrap; wrap.classList.add('tall'); wrap.style.maxHeight=tallHeight()+'px';
    const y=bar.getBoundingClientRect().top+window.pageYOffset-off; window.scrollTo({top:Math.max(0,y),behavior:'smooth'}); }
  const zt=document.getElementById('zoom-top'); if(zt)zt.addEventListener('click',alignTop);
  window.__refitTall=function(){ if(wrap.classList.contains('tall')){ wrap.style.maxHeight=tallHeight()+'px'; } };
  window.addEventListener('resize',window.__refitTall);
  if(z1)z1.addEventListener('click',()=>applyZoom(1,true));
  const zl=document.getElementById('zoomlvl');
  if(zl){ const commit=()=>{ const v=parseInt(String(zl.value).replace(/[^0-9]/g,''),10); if(!isNaN(v)&&v>=10&&v<=1000)applyZoom(zoomFromPct(v),true); zl.value=zoomPct(state.zoom)+'%'; };   // outside 10–1000 % (or not a number): the previous value stays
    zl.addEventListener('focus',()=>{ zl.value=String(zoomPct(state.zoom)); try{zl.select();}catch(e){} });
    zl.addEventListener('keydown',ev=>{ if(ev.key==='Enter'){ev.preventDefault(); commit(); zl.blur();} else if(ev.key==='Escape'){ev.preventDefault(); zl.value=zoomPct(state.zoom)+'%'; zl.blur();} else if(ev.key==='ArrowUp'||ev.key==='ArrowDown'){ ev.preventDefault(); const cur=parseInt(String(zl.value).replace(/[^0-9]/g,''),10)||zoomPct(state.zoom); const nv=Math.max(10,Math.min(1000,cur+(ev.key==='ArrowUp'?5:-5))); applyZoom(zoomFromPct(nv),true); zl.value=String(zoomPct(state.zoom)); } });
    zl.addEventListener('input',()=>{ const c=String(zl.value).replace(/[^0-9]/g,''); if(c!==zl.value)zl.value=c; });
    zl.addEventListener('blur',commit); }
  // first view (the editor's order of 12 Oct 2026, a screenshot of his display: "this scaling/layout of the Atlas title page is
  // how I want the atlas page will open up"): the page opens at its top with the whole map in the first screen — the map fitted
  // to the height left below its top edge and above its legend (39 % at 1920×1080, 32 % at 1536×864). It is measured once the map
  // bar has its remembered state: the bar's block runs after this one, hence the zero-delay timer (an animation frame would wait
  // until a tab opened in the background is shown). The fit-width view stays when it already shows the whole map, when the window
  // leaves less than 240 px, when the page opens at an address fragment or scrolled, or when the map is folded away.
  // On a phone the fit would make labels unreadable, so the map opens at a legible scale instead — 0.85 of native if technology
  // labels stay ≥ 10 px, otherwise native — and shows its true percentage
  let phone=false; try{ phone=window.matchMedia('(max-width:600px)').matches; }catch(e){}
  if(phone){ let z=1; try{ const t=wrap.querySelector('g.station text'); const fs=t?(parseFloat(getComputedStyle(t).fontSize)||11):11; z=(fs*0.85>=10)?0.85:1; }catch(e){} applyZoom(z,false); }
  else { fitWidth(); setTimeout(()=>{ if((location.hash&&!/^#map:/.test(location.hash))||window.pageYOffset>=1||wrap.offsetWidth<50) return;   // a #map: fragment opens the page at the top, the map (or the table) first (20261106-1)
    const lg=wrap.parentElement&&wrap.parentElement.nextElementSibling, below=(lg&&lg.classList.contains('legend'))?lg.getBoundingClientRect().height+12:0;
    const avail=Math.floor(window.innerHeight-wrap.getBoundingClientRect().top-below-6);
    if(avail>=240&&avail/H<fitScale()) fitTo(avail); },0); } })();
window.__mapZoom={get:()=>state.zoom||1, set:(z)=>{ applyZoom(z,false); state.fitMode=null; }, min:ZMIN, max:ZMAX};   // for the pinch handler outside this scope (28 Sep 2026)
// collapsible map bar: one line with a summary of the current selection and the zoom window
(function(){ const bar=document.getElementById('mapbar'), tog=document.getElementById('bartog'), sum=document.getElementById('barsum'); if(!bar||!tog||!sum)return; const KEY='qmap.barcollapsed';
  function summary(){ const L=lang(); const parts=[];
    if(state.machine&&MBY[state.machine])parts.push(T('machine','машина','מכונה')+': <b>'+esc(MBY[state.machine].name)+'</b>');
    if(state.isolate){ const p=PATH[state.isolate]; parts.push(`<i class="sw" style="background:${FAMC[p.family]}"></i><b>${esc(N(p))}</b>`); } else parts.push(T('all architectures','все архитектуры','כל הארכיטקטורות'));
    if(state.lens&&state.lens!=='family'){ const lz=LENSES[state.lens]; parts.push(T('lens','линза','עדשה')+': <b>'+esc(lz?(lz[L]||lz.en||state.lens):state.lens)+'</b>'+(state.lensFilter!=null?' = <b>'+esc([...state.lensFilter].map(v=>catLabelSafe(state.lens,v)).join(', '))+'</b>':'')); }
    const ed=[]; if(state.showReq)ed.push(T('dependencies','зависимости','תלויות')); if(state.showRep)ed.push(T('alternatives','альтернативы','חלופות')); if(state.showConf)ed.push(T('conflicts','конфликты','התנגשויות')); if(ed.length)parts.push(T('edges','рёбра','קשתות')+': '+ed.join(', '));
    if(state.focus)parts.push(T('technology','технология','טכנולוגיה')+': <b>'+esc(N(NODE[state.focus]))+'</b>');
    sum.innerHTML=parts.join(' · '); }
  function setC(c){ bar.classList.toggle('collapsed',c); tog.setAttribute('aria-expanded',String(!c)); tog.querySelector('.when-open').hidden=c; tog.querySelector('.when-closed').hidden=!c; sum.hidden=!c; if(c)summary(); try{localStorage.setItem(KEY,c?'1':'0');}catch(e){} if(window.__refitTall)window.__refitTall(); }
  window.__barSummary=()=>{ if(bar.classList.contains('collapsed'))summary(); };
  window.__barCollapsed=()=>bar.classList.contains('collapsed'); window.__setBarCollapsed=setC;
  let c=true; try{const v=localStorage.getItem(KEY); if(v!==null)c=(v==='1');}catch(e){}   // collapsed by default (23 Sep 2026); the reader's last choice is kept
  setC(c); tog.addEventListener('click',()=>setC(!bar.classList.contains('collapsed')));
  document.querySelectorAll('[data-setlang]').forEach(b=>b.addEventListener('click',()=>setTimeout(()=>{ if(bar.classList.contains('collapsed'))summary(); },0)));
})();
// ---------- the Table view (ticket 20261106-1, the editor's word of 6 Nov 2026): the map's list view — one state, two views.
// The rows are window.__TABLE (build/node_table.py): the strings of §7.2 in every language, never recomputed here; the glyphs (a dot on
// the time track, the nine-slot error barcode) and the sort keys read the graph. The table reads and writes the map's own state:
// the lens filter hides rows (the map dims them), an architecture or a machine dims rows (as the map does), the focused technology is
// never hidden (pinned first when the filter excludes it), a sort by an attribute column sets the lens, the pins fill the compare tray,
// and the whole view state travels in the address (#map:…).
const TBL=window.__TABLE||{cols:{},cap:{},lay:{},rows:[]};
const TROW=Object.fromEntries(TBL.rows.map(r=>[r.id,r]));
const mtab=document.getElementById('maptable'), tray=document.getElementById('cmptray'), vsw=document.getElementById('viewsw');
const FORD=CATS.f.filter(x=>x!=='none');   // the nine error types in the lens legend's order — the barcode's slots
const TMIN=-9, TMAX=-2;   // the time track spans the seven decades of the time lens's bins (TBINS: −8.5 … −2.5)
const TCOL=['layer','name','aff','time','det','c','d','mod','place','f','g','status','since'];   // the columns in order; TBL.cols[L] names them
const TLENS={time:'time',det:'det',c:'mech',d:'d',place:'place',f:'f',g:'g'};   // a column's lens where one exists — sorting by the column sets it
const SRANK={D:0,E:1,T:2,X:3}, PRANK={RT:0,'4K':1,mK:2,none:3}, DRANK={det:0,her:1,na:2};
const TORDER=G.nodes.slice().sort((a,b)=>a.layer-b.layer||a.y-b.y||a.id.localeCompare(b.id)).map(n=>n.id);   // the map's own vertical order within a layer
function phoneTable(){ try{ return window.matchMedia('(max-width:600px)').matches; }catch(e){ return false; } }
function tcells(id){ const r=TROW[id]; return r?(r.c[lang()]||r.c.en):null; }   // [aff, time, det, c, d, mod, place, f, g, status, since]
function tname(id){ const r=TROW[id]; return r?(r.n[lang()]||r.n.en):id; }
function tlayer(l){ return (TBL.lay[lang()]||TBL.lay.en||{})[String(l)]||''; }
function tcols(){ return TBL.cols[lang()]||TBL.cols.en||[]; }
function techsT(n){ return T(`${n} technologies`,`${n} ${ruPlural(n,(RT().plural||{}).stations||['технология','технологии','технологий'])}`,heCount(n,(RT().plural||{}).stations||['טכנולוגיה אחת','טכנולוגיות'])); }
// the counts on the technology card (decision 7): n technologies share the value, of the N for which the attribute is defined
const ADEF={aff:n=>true, det:n=>n.b.det!=='na', mech:n=>!!n.c, d:n=>n.d!=='none', mod:n=>n.e.mod!=='none', place:n=>n.e.mod!=='none', f:n=>!!(n.f&&n.f.length), g:n=>n.g!=='none'};
const AVAL={aff:n=>[String(n.aff)], det:n=>[n.b.det], mech:n=>[n.c?n.c.mech:'none'], d:n=>[n.d], mod:n=>[n.e.mod], place:n=>(n.e.place&&n.e.place.length)?n.e.place:['none'], f:n=>n.f||[], g:n=>[n.g]};
const ACNT={};
function attrCount(k,v){ const key=k+'|'+v; if(!ACNT[key]){ let n=0,N=0; G.nodes.forEach(x=>{ if(!ADEF[k](x))return; N++; if(AVAL[k](x).includes(v))n++; }); ACNT[key]=[n,N]; } return ACNT[key]; }
function cntHTML(k,v){ const r=attrCount(k,v); return ` <span class="cnt" title="${esc(T('technologies sharing this value, of those for which the attribute is defined','технологий с этим значением из тех, у кого атрибут определён','טכנולוגיות החולקות ערך זה, מתוך אלה שהתכונה מוגדרת להן'))}">· ${T(`${r[0]} of ${r[1]}`,`${r[0]} из ${r[1]}`,`${r[0]} מתוך ${r[1]}`)}</span>`; }
function placeHTML(n){ const ps=(n.e.place&&n.e.place.length)?n.e.place:['none']; return CATS.place.filter(p=>ps.includes(p)).concat(ps.filter(p=>!CATS.place.includes(p))).map(p=>esc(vt('PLACE',p))+(p==='none'?'':cntHTML('place',p))).join(' / '); }
function cmpBtnHTML(id){ const on=state.cmp.includes(id); return `<button type="button" class="chip cmpbtn" data-cmp="${id}" aria-pressed="${String(on)}" title="${esc(T('pin this technology in the compare tray under the map (four at most)','закрепить технологию в сравнении под картой (не больше четырёх)','הצמדת הטכנולוגיה למגש ההשוואה מתחת למפה (ארבע לכל היותר)'))}">${on?T('in the comparison ✓','в сравнении ✓','בהשוואה ✓'):T('add to compare','добавить к сравнению','הוספה להשוואה')}</button>`; }
// ---- sorting
function tkey(id,col){ const n=NODE[id], c=tcells(id); if(!c)return null; const txt=i=>c[i]==='—'?null:c[i];
  switch(col){ case 'layer': return n.layer; case 'name': return tname(id).toLowerCase(); case 'aff': return n.aff; case 'time': return n.b.t==null?null:n.b.t;
    case 'det': return n.b.det==='na'?null:DRANK[n.b.det]; case 'c': return txt(3); case 'd': return n.d==='none'?null:txt(4); case 'mod': return txt(5);
    case 'place': { if(n.e.mod==='none')return null; const ps=(n.e.place||[]).map(p=>PRANK[p]??3); return ps.length?Math.min(...ps):null; }
    case 'f': return FORD.map(x=>(n.f||[]).includes(x)?'1':'0').join('')+'|'+(txt(7)||''); case 'g': return n.g==='none'?null:txt(8); case 'status': return SRANK[n.status]; case 'since': return n.since<2030?n.since:null; }
  return null; }
function torder(){ const base=TORDER.slice(); if(!state.sort)return base; const col=state.sort, dir=state.sortDir; const idx=Object.fromEntries(base.map((id,i)=>[id,i]));
  return base.sort((a,b)=>{ const ka=tkey(a,col), kb=tkey(b,col); if(ka==null&&kb==null)return idx[a]-idx[b]; if(ka==null)return 1; if(kb==null)return -1;   // "—" last in both directions; ties keep the layer order (stable)
    const r=(typeof ka==='number'&&typeof kb==='number')?ka-kb:String(ka).localeCompare(String(kb),lang(),{numeric:true}); return r?r*dir:idx[a]-idx[b]; }); }   // words by the shown language's collation (24 Nov 2026, QM-028)
function setSort(col){ if(!TCOL.includes(col)||col==='layer')return;
  if(state.sort!==col){ state.sort=col; state.sortDir=1; } else if(state.sortDir>0){ state.sortDir=-1; } else { state.sort=null; state.sortDir=1; }
  const lk=TLENS[col]; let kept=null;
  if(state.sort&&lk&&LENSES[lk]&&state.lens!==lk){ if(state.lensFilter==null){ cmpShow=false; state.lens=lk; lensSel.value=lk; applyLens(); drawEdges(); dimming(); } else kept=state.lens; }   // one gesture = "look at this attribute" — unless a filter is kept: the reader's filter is never discarded by a sort (9 Nov 2026, remark 2.1 of the editor's audit)
  renderTable();
  if(kept){ const cn=tcols()[TCOL.indexOf(col)], ln=N(LENSES[kept]); setStatus(T(`sorted by ${cn}; the lens stays on ${ln} with its filter — choose the lens to change it`,`отсортировано по столбцу «${cn}»; линза остаётся «${ln}» с её фильтром — смените линзу, чтобы изменить`,`מוין לפי ${cn}; העדשה נשארת ${ln} עם המסנן שלה — בחרו עדשה כדי לשנות`)); } }
// ---- glyphs
// (b) time: a ruler from 1 ns to 10 ms (TMIN … TMAX, log scale; the CSS draws the baseline and a tick per decade, the header names the scale) with a vertical
// mark at the value — not a dot on a gradient track, which read as a slider's handle and as "further right = more" (the editor, 9 Nov 2026, remark 5); hollow = heralded
function trackHTML(n){ const t=n.b.t; if(t==null)return ''; const x=Math.max(0,Math.min(1,(t-TMIN)/(TMAX-TMIN))); let c='var(--ink)'; try{ c=timeScale(t); }catch(e){}
  return `<span class="ttrack" aria-hidden="true"><i class="${n.b.det==='her'?'her':''}" style="inset-inline-start:${(x*100).toFixed(1)}%;--c:${c}"></i></span>`; }
function barHTML(n){ return `<span class="tbar" aria-hidden="true">${FORD.map(x=>`<i class="${(n.f||[]).includes(x)?'on':''}" style="--c:${LENSPAL[CATS.f.indexOf(x)%LENSPAL.length]}" title="${esc(catLabel('f',x))}"></i>`).join('')}</span>`; }
// ---- rendering
function pinBox(id){ return `<input type="checkbox" data-pin="${id}" ${state.cmp.includes(id)?'checked':''} aria-label="${esc(T('compare','сравнить','השוואה'))}: ${esc(tname(id))}">`; }
function firstMark(){ return `<span class="tfirst">${T('selected — outside the shown rows','выбрана — вне показанных строк','נבחרה — מחוץ לשורות המוצגות')}</span>`; }
function rowHTML(id){ const n=NODE[id], c=tcells(id); if(!n||!c)return '';
  const td=(i,cls,glyph)=>`<td class="${cls||''}${c[i]==='—'?' na':''}">${glyph||''}${esc(c[i])}</td>`;
  return `<tr data-id="${id}" class="trow"><td class="tpin">${pinBox(id)}</td><td class="tl"><span class="tln">${n.layer}</span> ${esc(tlayer(n.layer))}</td><th scope="row" class="tn"><button type="button" class="tgo" data-goto="${id}" title="${esc(T('open the card; the map shows the technology when you switch back','открыть карточку; карта покажет технологию при возврате','פתיחת הכרטיס; המפה תציג את הטכנולוגיה בחזרה'))}">${esc(tname(id))}</button> <span class="tid">${id}</span>${firstMark()}</th>${td(0)}${td(1,'tt',trackHTML(n))}${td(2)}${td(3)}${td(4)}${td(5)}${td(6)}${td(7,'tf',barHTML(n))}${td(8)}${td(9)}${td(10)}</tr>`; }
function cardHTML(id){ const n=NODE[id], c=tcells(id), cols=tcols(); if(!n||!c)return ''; const rows=[]; for(let i=0;i<11;i++){ if(c[i]!=='—')rows.push([cols[i+2],c[i]]); }
  return `<div class="tcard" data-id="${id}"><div class="tch">${pinBox(id)} <button type="button" class="tgo" data-goto="${id}">${esc(tname(id))}</button> <span class="tid">${id}</span> <span class="tl">${n.layer} · ${esc(tlayer(n.layer))}</span>${firstMark()}</div><dl>${rows.map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl></div>`; }
function scrollRow(id){ const row=mtab&&mtab.querySelector(`[data-id="${id}"]`), sc=mtab&&mtab.querySelector('.tscroll'); if(!row||!sc)return;   // the table's own scroller only — never the window (a #map: address at load must leave the page at its top)
  const r=row.getBoundingClientRect(), b=sc.getBoundingClientRect(), head=34; if(r.top<b.top+head||r.bottom>b.bottom)sc.scrollTop+=(r.top-b.top)-head-6; }
function parkLegend(){ const leg=document.getElementById('lenslegend'), bar=document.getElementById('mapbar'); if(leg&&bar&&leg.parentElement!==bar)bar.appendChild(leg); }
function placeLegend(){ const leg=document.getElementById('lenslegend'); if(!leg)return; if(state.view==='table'&&mtab){ const head=mtab.querySelector('.thead'); if(head&&leg.parentElement!==head)head.insertBefore(leg,head.firstChild); } else parkLegend(); }   // one legend, one implementation: above the table in Table view, in the bar in Map view
let lastFocus=null, lastFirst=null, lastScope=null;
function focusKey(){ const ae=document.activeElement; if(!ae||!mtab||!mtab.contains(ae)||!ae.dataset)return null; const d=ae.dataset;   // a keyboard user's place across a re-render (the accessibility walk of 6 Nov 2026)
  if(d.goto)return `[data-goto="${d.goto}"]`; if(d.pin)return `[data-pin="${d.pin}"]`; if(d.col)return `th.tc-${d.col} .tsort`; if(d.tshowall)return '[data-tshowall]'; if(d.tscope)return '[data-tscope]'; if(d.cmptoggle)return '[data-cmptoggle]'; if(d.tunscope)return `[data-tunscope="${d.tunscope}"]`; if(d.lv!=null)return `#lenslegend [data-lv="${d.lv}"]`; return null; }
function renderTable(){ if(!mtab)return; const fk=focusKey(); parkLegend(); const L=lang(), cols=tcols(), phone=phoneTable(), order=torder(), grouped=!state.sort;
  const cap=(TBL.cap[L]||TBL.cap.en||'').replace('{s71}',`<a class="xref" href="#${L}-s7-1">§7.1</a>`);
  if(vsw)vsw.setAttribute('aria-label',T('view: map or table','вид: карта или таблица','תצוגה: מפה או טבלה'));
  const cmpOnNow=(cmpOn==null)?state.cmp.length>0:cmpOn; mtab.classList.toggle('cmpon',cmpOnNow);   // the pin column shows behind "compare technologies", or while pins exist (9 Nov 2026, remark 3)
  let h=`<div class="thead"><div class="tmeta"><span class="tshown" id="tshown" aria-live="polite"></span><button type="button" class="chip cmptog" data-cmptoggle="1" aria-pressed="${String(cmpOnNow)}" title="${esc(T('show a tick box on every row: tick up to four technologies to see their attributes side by side under the table','показать флажок в каждой строке: отметьте до четырёх технологий, чтобы увидеть их атрибуты рядом под таблицей','הצגת תיבת סימון בכל שורה: סמנו עד ארבע טכנולוגיות כדי לראות את התכונות שלהן זו לצד זו מתחת לטבלה'))}">${T('compare technologies','сравнить технологии','השוואת טכנולוגיות')}</button>${cmpOnNow?`<span class="cmphint">${T('tick up to four technologies — they appear side by side under the table','отметьте до четырёх технологий — они встанут рядом под таблицей','סמנו עד ארבע טכנולוגיות — הן יוצגו זו לצד זו מתחת לטבלה')}</span>`:''}<span class="tstatus" id="tstatus" aria-live="polite"></span></div></div>`;
  if(phone){ const f=state.focus, scope=(f&&!state.tscopeAll)?NODE[f].layer:null; lastScope=scope;
    const ids=order.filter(id=>scope==null||NODE[id].layer===scope);
    h+=`<div class="tscope">${scope!=null?`${T('layer','слой','שכבה')} ${scope} · ${esc(tlayer(scope))} · <button type="button" class="k lk" data-tscope="all">${T('show all layers','показать все слои','הצג את כל השכבות')}</button>`:(f?`${T('all layers','все слои','כל השכבות')} · <button type="button" class="k lk" data-tscope="layer">${T('only the layer of the selected technology','только слой выбранной технологии','רק השכבה של הטכנולוגיה שנבחרה')}</button>`:T('all layers','все слои','כל השכבות'))}</div>`;
    h+=`<div class="tscroll"><div class="tcards">${ids.map(cardHTML).join('')}</div><p class="tcap">${cap}</p></div>`; }
  else { lastScope=null;
    h+=`<div class="tscroll"><table class="ttab" dir="${document.documentElement.dir||'ltr'}"><caption>${cap}</caption><thead><tr><th scope="col" class="tpin" title="${esc(T('compare: tick up to four technologies','сравнить: отметьте до четырёх технологий','השוואה: סמנו עד ארבע טכנולוגיות'))}"><span aria-hidden="true">☑</span><span class="sr-only">${T('compare','сравнить','השוואה')}</span></th>`
      +cols.map((c,i)=>{ const k=TCOL[i], on=state.sort===k, sortable=k!=='layer'; const ttl=T('sort by this column — a second click reverses, a third restores the layer order','сортировать по этому столбцу — второй клик в обратном порядке, третий возвращает порядок по слоям','מיון לפי העמודה — לחיצה שנייה הופכת את הסדר, שלישית מחזירה את סדר השכבות')+(TLENS[k]?' · '+T('also sets the lens — unless a filter is kept','и задаёт линзу — если не задан фильтр','וגם קובעת את העדשה — אלא אם נשמר מסנן'):'')+(k==='time'?' · '+T('the ruler: 1 ns … 10 ms, shorter = faster','линейка: 1 ns … 10 ms, короче = быстрее','הסרגל: 1 ns … 10 ms, קצר יותר = מהיר יותר'):'');
        return `<th scope="col" class="tc-${k}"${sortable?` aria-sort="${on?(state.sortDir>0?'ascending':'descending'):'none'}"`:''}>${sortable?`<button type="button" class="tsort" data-col="${k}" title="${esc(ttl)}">${esc(c)}<span class="sortind" aria-hidden="true">${on?(state.sortDir>0?' ▲':' ▼'):''}</span></button>`:esc(c)}${k==='time'?`<span class="tscale" aria-hidden="true" title="${esc(T('the ruler runs from 1 ns to 10 ms (log scale); a shorter time is a faster operation','линейка от 1 ns до 10 ms (логарифмическая шкала); чем короче время, тем быстрее операция','הסרגל נמשך מ-1 ns עד 10 ms (סולם לוגריתמי); זמן קצר יותר הוא פעולה מהירה יותר'))}"><span>ns</span><span class="sep"></span><span>ms</span></span>`:''}</th>`; }).join('')+`</tr></thead><tbody>`;
    let last=null; order.forEach(id=>{ const n=NODE[id]; if(grouped&&n.layer!==last){ last=n.layer; h+=`<tr class="tgrp" data-layer="${n.layer}"><th scope="colgroup" colspan="${cols.length+1}">${n.layer} · ${esc(tlayer(n.layer))} — ${techsT((byLayer[n.layer]||[]).length)}</th></tr>`; } h+=rowHTML(id); });
    h+=`</tbody></table></div>`; }
  mtab.innerHTML=h; placeLegend(); wireTable(); lastFirst=null; tableSync(); if(fk){ const nb=mtab.querySelector(fk); if(nb)try{ nb.focus({preventScroll:true}); }catch(e){} } }
function wireTable(){ if(!mtab)return;
  mtab.querySelectorAll('[data-pin]').forEach(cb=>cb.addEventListener('change',()=>{ if(!togglePin(cb.dataset.pin,cb.checked))cb.checked=false; }));
  mtab.querySelectorAll('[data-goto]').forEach(b=>b.addEventListener('click',ev=>{ ev.preventDefault(); const id=b.dataset.goto; select(id===state.focus?null:id); }));   // the same as clicking the technology on the map
  mtab.querySelectorAll('.tsort').forEach(b=>b.addEventListener('click',()=>setSort(b.dataset.col)));
  mtab.querySelectorAll('[data-tscope]').forEach(b=>b.addEventListener('click',()=>{ state.tscopeAll=b.dataset.tscope==='all'; renderTable(); }));
  mtab.querySelectorAll('[data-cmptoggle]').forEach(b=>b.addEventListener('click',()=>{ cmpOn=!((cmpOn==null)?state.cmp.length>0:cmpOn); renderTable(); })); }
function setStatus(msg){ const el=document.getElementById('tstatus'); if(el)el.textContent=msg||''; const tl=tray&&tray.querySelector('.cstatus'); if(tl)tl.textContent=msg||''; }
function scopeSet(){ let s=null; if(state.isolate&&PATH[state.isolate])s=pathMembers(state.isolate); const mm=state.machine&&MBY[state.machine]; if(mm){ const ms=machNodes(mm).all; s=s?new Set([...s].filter(x=>ms.has(x))):new Set(ms); } return s; }   // the rows an isolated architecture or a chosen machine keeps in the table (9 Nov 2026, remark 4 of the editor's audit: the two define a subset, so the rows outside are hidden, not dimmed; a focused technology only dims)
function inShown(n,scope){ return nodeMatchesFilter(n)&&(!scope||scope.has(n.id)); }
function pathNameT(p){ const s=p.short?(p.short[lang()]??p.short.en):null; return s||(p[lang()]??p.en); }
function tableSync(){ if(!mtab||!mtab.firstChild||typeof litSets!=='function')return; const f=state.focus; const scope=scopeSet();
  if(phoneTable()!==!!mtab.querySelector('.tcards')){ renderTable(); return; }   // the window crossed the phone width: the other renderer
  if(phoneTable()){ const lsc=(f&&!state.tscopeAll)?NODE[f].layer:null; if(lsc!==lastScope){ renderTable(); return; } }
  const first=(f&&!inShown(NODE[f],scope))?f:null; if(first!==lastFirst){ lastFirst=first; if(!first){ renderTable(); return; } }   // back to the order when the pinned-first row returns to the shown set
  const Lt=litSets(); let keepN=Lt.keepN; if(cmpShow&&state.cmp.length)keepN=cmpLit().keepN;
  const N=G.nodes.length; let shown=0;
  mtab.querySelectorAll('[data-id]').forEach(el=>{ const id=el.dataset.id, n=NODE[id]; if(!n)return; const inF=inShown(n,scope), out=!inF&&id!==f;
    el.classList.toggle('out',out); el.classList.toggle('dim',!out&&!!keepN&&!keepN.has(id)); el.classList.toggle('sel',id===f); el.classList.toggle('pinfirst',id===f&&!inF); el.classList.toggle('pinned',state.cmp.includes(id));
    const cb=el.querySelector('[data-pin]'); if(cb)cb.checked=state.cmp.includes(id); if(!out)shown++; });
  if(first){ const row=mtab.querySelector(`[data-id="${first}"]`); const body=row&&row.parentElement; if(body&&body.firstElementChild!==row)body.insertBefore(row,body.firstElementChild); }
  mtab.querySelectorAll('tr.tgrp').forEach(g=>{ const l=+g.dataset.layer; const any=[...mtab.querySelectorAll('tr.trow[data-id]')].some(r=>NODE[r.dataset.id]&&NODE[r.dataset.id].layer===l&&!r.classList.contains('out')); g.classList.toggle('out',!any); });
  const tsh=document.getElementById('tshown'); if(tsh){ let sc=''; const ip=state.isolate&&PATH[state.isolate], mm2=state.machine&&MBY[state.machine];   // the scope that hides rows is named, with ✕ to release it (9 Nov 2026, remark 4)
    if(ip)sc+=` · <button type="button" class="k lk clear" data-tunscope="arch" title="${esc(T('show every architecture again','снова показать все архитектуры','הצגת כל הארכיטקטורות שוב'))}">${T('architecture','архитектура','ארכיטקטורה')}: ${esc(pathNameT(ip))} ✕</button>`;
    if(mm2)sc+=` · <button type="button" class="k lk clear" data-tunscope="mach" title="${esc(T('clear the machine','снять машину','ביטול בחירת המכונה'))}">${T('machine','машина','מכונה')}: ${esc(mm2.name)} ✕</button>`;
    tsh.innerHTML=T(`${shown} of ${N} shown`,`показано ${shown} из ${N}`,`מוצגות ${shown} מתוך ${N}`)+(state.lensFilter!=null?` · <button type="button" class="k lk clear" data-tshowall="1">${T('show all','показать все','הצג הכול')} ✕</button>`:'')+sc;
    tsh.querySelectorAll('[data-tshowall]').forEach(b=>b.addEventListener('click',()=>{ toggleFilter('',false); applyLens(); drawEdges(); dimming(); }));
    tsh.querySelectorAll('[data-tunscope]').forEach(b=>b.addEventListener('click',()=>{ if(b.dataset.tunscope==='arch'){ if(state.isolate)isolatePath(state.isolate); } else setMachine(null); })); }
  if(f&&f!==lastFocus&&state.view==='table')scrollRow(f); lastFocus=f;
  renderTray(); writeFragment(); }
// 28 Dec 2026: the table follows the window across the phone width at once. Until then a window resized, or a phone turned, across 600 px kept the other renderer (the wide table in a narrow window, the cards in a wide one) until the next selection — found by the random suite of build/audit/vv once it ran again (review R4, finding CORE-08)
window.addEventListener('resize',()=>{ if(mtab&&mtab.firstChild&&phoneTable()!==!!mtab.querySelector('.tcards'))renderTable(); });
// ---- the compare tray (≤ 4 pinned technologies, under the stage, in both views)
function togglePin(id,on){ if(!NODE[id])return false; const has=state.cmp.includes(id); if(on===undefined)on=!has;
  if(on&&!has){ if(state.cmp.length>=4){ setStatus(T('four technologies at most — unpin one to add another','не больше четырёх технологий — снимите одну, чтобы добавить другую','ארבע טכנולוגיות לכל היותר — הסירו אחת כדי להוסיף אחרת')); return false; } state.cmp.push(id); }
  else if(!on&&has){ state.cmp=state.cmp.filter(x=>x!==id); }
  setStatus(''); cmpShow=false; dimming(); if(cardOf&&cardOf[0]==='node'&&cardOf[1]===id&&!insp.hidden)inspect(NODE[id]); return true; }
function cmpLit(){ const ids=state.cmp.filter(id=>NODE[id]); const keepN=new Set(ids), keepP=new Set(); ids.forEach(id=>pathsOf(id).forEach(p=>{ keepP.add(p); pathMembers(p).forEach(x=>keepN.add(x)); })); return {keepN,keepP}; }
function cmpRows(id){ const n=NODE[id], c=tcells(id); return [c[0], (n.b.t==null&&n.b.det==='na')?'—':`${c[1]}; ${c[2]}`, c[3], c[4], n.e.mod==='none'?'—':`${c[5]} @ ${c[6]}`, c[7], c[8]]; }   // §7.2's joins (build/node_table.sec72)
function renderTray(){ if(!tray)return; const ids=state.cmp.filter(id=>NODE[id]&&TROW[id]); if(!ids.length){ tray.hidden=true; tray.innerHTML=''; return; }
  const cols=tcols(); const labels=[cols[2],cols[3]+' · '+cols[4],cols[5],cols[6],cols[7]+' · '+cols[8],cols[9],cols[10]]; const vals=ids.map(cmpRows);
  const pinnedT=T(`${ids.length} pinned`,`закреплено: ${ids.length}`,`מוצמדות: ${ids.length}`);
  let h=`<div class="ctop"><span class="lbl">${T('compare','сравнить','השוואה')}</span><span class="cn" aria-live="polite">${pinnedT}</span><span class="cstatus" aria-live="polite"></span><button type="button" class="chip" data-cmpshow="1" aria-pressed="${String(cmpShow)}">${T('show on the map','показать на карте','הצג במפה')}</button><button type="button" class="chip" data-cmpclear="1">${T('clear','очистить','ניקוי')} ✕</button></div>`;
  h+=`<div class="cwrap"><table class="ctab"><thead><tr><th scope="col"><span class="sr-only">${T('attribute','атрибут','תכונה')}</span></th>${ids.map(id=>`<th scope="col"><button type="button" class="tgo" data-goto="${id}">${esc(tname(id))}</button><button type="button" class="cx" data-unpin="${id}" aria-label="${esc(T('unpin','снять','הסרה'))}: ${esc(tname(id))}">✕</button></th>`).join('')}</tr></thead><tbody>`;
  labels.forEach((lab,r)=>{ const cnt={}; vals.forEach(v=>{ cnt[v[r]]=(cnt[v[r]]||0)+1; });   // equal values are tinted: differences are the norm, the coincidences are the news
    h+=`<tr><th scope="row">${esc(lab)}</th>${vals.map(v=>`<td class="${cnt[v[r]]>1&&v[r]!=='—'?'same':''}">${esc(v[r])}</td>`).join('')}</tr>`; });
  h+=`</tbody></table></div>`; tray.hidden=false; tray.innerHTML=h;
  tray.querySelectorAll('[data-unpin]').forEach(b=>b.addEventListener('click',()=>togglePin(b.dataset.unpin,false)));
  tray.querySelectorAll('[data-goto]').forEach(b=>b.addEventListener('click',()=>{ const id=b.dataset.goto; select(id===state.focus?null:id); if(state.view==='map'&&NODE[id])scrollToNode(NODE[id]); }));
  tray.querySelectorAll('[data-cmpclear]').forEach(b=>b.addEventListener('click',()=>{ state.cmp=[]; cmpShow=false; setStatus(''); dimming(); if(cardOf&&cardOf[0]==='node'&&!insp.hidden)inspect(NODE[cardOf[1]]); }));
  tray.querySelectorAll('[data-cmpshow]').forEach(b=>b.addEventListener('click',()=>{ cmpShow=!cmpShow; setView('map'); drawEdges(); dimming(); if(cmpShow&&state.cmp[0]&&NODE[state.cmp[0]])scrollToNode(NODE[state.cmp[0]]); })); }
// ---- the view switch (Map | Table) — a radiogroup on the map bar; the table takes the map's place, the zoom controls hide
function setView(v){ v=(v==='table')?'table':'map'; const was=state.view; state.view=v; const bar=document.getElementById('mapbar'); if(bar)bar.classList.toggle('tableview',v==='table');
  wrap.hidden=(v==='table'); if(mtab)mtab.hidden=(v!=='table');
  if(vsw)vsw.querySelectorAll('[data-view]').forEach(b=>{ const on=b.dataset.view===v; b.setAttribute('aria-checked',String(on)); b.tabIndex=on?0:-1; });
  placeLegend();
  if(v==='map'&&was!=='map'){ if(window.__refit)window.__refit(); if(window.__refitTall)window.__refitTall(); if(window.__placeZoom)window.__placeZoom(); if(state.focus&&NODE[state.focus])scrollToNode(NODE[state.focus]); }
  if(v==='table'&&state.focus)scrollRow(state.focus);
  writeFragment(); }
window.__setView=setView; window.__getView=()=>state.view; window.__mapFrag=()=>fragState(); window.__togglePin=togglePin; window.__pins=()=>state.cmp.slice();
if(vsw){ vsw.querySelectorAll('[data-view]').forEach(b=>{ b.addEventListener('click',()=>setView(b.dataset.view));
  b.addEventListener('keydown',ev=>{ if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(ev.key)){ ev.preventDefault(); const other=b.dataset.view==='map'?'table':'map'; setView(other); const nb=vsw.querySelector(`[data-view="${other}"]`); if(nb)nb.focus(); } }); }); }
// ---- the address: the whole view state in a #map: fragment, read at load and on every change of the hash, written on every change of the state
function fragState(){ const q=[]; if(state.view==='table')q.push('view=table'); if(state.lens&&state.lens!=='family')q.push('lens='+state.lens);
  if(state.lensFilter&&state.lensFilter.size)q.push('lv='+[...state.lensFilter].map(encodeURIComponent).join(','));
  if(state.focus)q.push('tech='+encodeURIComponent(state.focus)); if(state.isolate)q.push('arch='+encodeURIComponent(state.isolate)); if(state.machine)q.push('mach='+encodeURIComponent(state.machine));
  if(state.cmp.length)q.push('cmp='+state.cmp.map(encodeURIComponent).join(',')); if(state.sort)q.push('sort='+state.sort+(state.sortDir<0?':desc':''));
  const e=[]; if(state.showReq)e.push('req'); if(state.showRep)e.push('alt'); if(state.showConf)e.push('conf'); if(e.length)q.push('edges='+e.join(','));
  return q.length?'#map:'+q.join('&'):''; }
let applying=false, lastFrag=null;
function writeFragment(){ if(applying||!mapBooted)return;   // never before the deep link has been read (the first render's default state would erase a #map: address)
  const h=location.hash||'', want=fragState(); if(want===lastFrag)return; if(h.indexOf('#brief-')===0||/^#(machines|companies)\b/.test(h))return;   // an open brief, an open list own the address; an unchanged state writes nothing (a late relabel must not overwrite a section anchor)
  lastFrag=want; if(want===h)return; if(!want&&h.indexOf('#map:')!==0)return;   // a section anchor stays until the map has a state of its own
  try{ history.replaceState(history.state,'',location.pathname+location.search+want); }catch(e){} }
function applyFragment(h){ const m=/^#map:(.*)$/.exec(h||''); if(!m)return false; applying=true;
  try{ const P={}; m[1].split('&').forEach(kv=>{ if(!kv)return; const i=kv.indexOf('='); const k=i<0?kv:kv.slice(0,i); let v=i<0?'':kv.slice(i+1); try{ v=decodeURIComponent(v); }catch(e){} P[k]=v; });
    const lens=(P.lens&&LENSES[P.lens])?P.lens:'family'; state.lens=lens; lensSel.value=lens;
    const valid=new Set(lensItems(lens).map(it=>it.v)); const vs=(P.lv||'').split(',').filter(v=>v&&valid.has(v)); state.lensFilter=vs.length?new Set(vs):null;
    const e=(P.edges||'').split(','); state.showReq=e.includes('req'); state.showRep=e.includes('alt'); state.showConf=e.includes('conf');
    [['tg-req',state.showReq],['tg-rep',state.showRep],['tg-conf',state.showConf]].forEach(([i,on])=>{ const b=document.getElementById(i); if(b)b.setAttribute('aria-pressed',String(on)); });
    releaseIsolate(); releaseMachine(); releaseFocus(); cmpShow=false;
    if(P.arch&&PATH[P.arch])isolatePath(P.arch);   // the driver's gesture order — isolate, machine, focus — so the release rules apply as on the map
    if(P.mach&&MBY[P.mach])setMachine(P.mach,true);
    if(P.tech&&NODE[P.tech])select(P.tech); else if(!state.isolate&&!state.machine)select(null);
    state.cmp=(P.cmp||'').split(',').filter(id=>NODE[id]).slice(0,4); const sm=/^(\w+)(?::(desc))?$/.exec(P.sort||''); state.sort=(sm&&TCOL.includes(sm[1])&&sm[1]!=='layer')?sm[1]:null; state.sortDir=(sm&&sm[2])?-1:1;
    applyLens(); drawEdges(); dimming(); renderTable(); setView(P.view==='table'?'table':'map');
    if(window.__expandMap)window.__expandMap(); if(mapBooted)revealStage(); }
  finally{ applying=false; }
  lastFrag=fragState(); writeFragment(); return true; }
function revealStage(){ try{ const el=(state.view==='table'&&mtab)?mtab:wrap; const r=el.getBoundingClientRect(); const top=(document.querySelector('.mobilebar')||{}).offsetHeight||0; const bar=document.getElementById('mapbar');
  if(r.top<top||r.top>window.innerHeight*0.6||r.bottom<top+120){ const y=(bar||el).getBoundingClientRect().top+window.pageYOffset-top-6; window.scrollTo({top:Math.max(0,y)}); } }catch(e){} }
// ---------- init
window.__relabelMap=relabel;
// theme changes must re-resolve the CSS colour tokens; buildScales/applyLens live in this closure
window.__mapTheme=function(){ buildScales(); applyLens(); renderTable(); };
// select a technology from outside the map (used by the technology briefs)
window.__mapContext=function(){ return {focus:state.focus,isolate:state.isolate,machine:state.machine,lens:state.lens,view:state.view,cmp:state.cmp.slice()}; };
window.__cardHTML={node:id=>NODE[id]?inspectHTML(NODE[id]):'', machine:id=>MBY[id]?inspectMachineHTML(MBY[id]):'', path:id=>PATH[id]?inspectPathHTML(PATH[id]):''};   // the cards as they render, for Find (28 Sep 2026)
window.__selectNode=function(id){ if(!NODE[id])return false; select(id); const m=NODE[id]; scrollToNode(m); return true; };
window.__showMachine=function(id){ if(!MBY[id])return false; showMachine(id); return true; };
window.__isolatePath=function(pid){ if(!PATH[pid])return false; if(state.isolate!==pid)isolatePath(pid); else { pushHist(); inspectPath(PATH[pid]); } revealMap(); return true; };
// deep links from the record pages and elsewhere (27 Sep 2026): #station-<id> focuses a technology, #machine-<id> chooses a
// machine, #architecture-<pid> isolates an architecture — at load and on every hash change; the map is brought into view
window.__deepLink=function(h){ let m; h=h||location.hash||'';
  if(/^#map:/.test(h)) return applyFragment(h);   // the view state (S5 of ticket 20261106-1): #map:view=table&lens=f&lv=…&tech=…&arch=…&mach=…&cmp=…&sort=…
  if((m=/^#station-(\w+)$/.exec(h))&&NODE[m[1]]){ select(m[1]); scrollToNode(NODE[m[1]]); revealMap(); return true; }
  if((m=/^#machine-([\w.-]+)$/.exec(h))&&MBY[m[1]]){ showMachine(m[1]); return true; }
  if((m=/^#architecture-(\w+)$/.exec(h))&&PATH[m[1]]){ if(state.isolate!==m[1])isolatePath(m[1]); revealMap(); return true; }
  if((m=/^#(station|machine|architecture)-([\w.-]+)$/.exec(h))){ cardOf=null; insp.hidden=false; insp.innerHTML=`${gripHTML()}<h3>${T('Not in this edition','Нет в этом издании','לא במהדורה זו')}</h3><p class="empty">${T('No '+m[1]+' with the id','Нет записи вида '+m[1]+' с идентификатором','אין רשומה מסוג '+m[1]+' עם המזהה')} <code>${esc(m[2])}</code>. ${T('Renamed or removed records are listed in the','Переименованные и удалённые записи перечислены в','לרשומות ששמן שונה או שהוסרו ראו את')} <a href='#editions-${lang()}'>${T('Editions table','таблице изданий','טבלת המהדורות')}</a>.</p>`; wireCard(); revealMap(); return false; }
  return false; };
window.addEventListener('hashchange',()=>window.__deepLink());
relabel(); inspectEmpty(); applyLens(); window.__deepLink(); mapBooted=true;
})();

// ---------- the caption below the map folds (23 Sep 2026, second review): closed by default, the reader's choice kept
(function(){ const d=document.getElementById('maplead'); if(!d)return; const KEY='qmap.lead'; try{ d.open=localStorage.getItem(KEY)==='1'; }catch(e){ d.open=false; }
  d.addEventListener('toggle',()=>{ try{localStorage.setItem(KEY,d.open?'1':'0');}catch(e){} }); })();

// ---------- collapsible map
(function(){ const body=document.getElementById('mapbody'); if(!body)return; const KEY='qmap.collapsed';
  function setC(c){ body.hidden=c; document.querySelectorAll('[data-mapcollapse]').forEach(b=>{b.setAttribute('aria-expanded',String(!c)); b.querySelectorAll('.when-open').forEach(x=>x.hidden=c); b.querySelectorAll('.when-closed').forEach(x=>x.hidden=!c);}); try{localStorage.setItem(KEY,c?'1':'0');}catch(e){} }
  let c=false; try{c=localStorage.getItem(KEY)==='1';}catch(e){}
  setC(c); document.querySelectorAll('[data-mapcollapse]').forEach(b=>b.addEventListener('click',()=>setC(!body.hidden)));
  window.__expandMap=()=>setC(false);
  document.querySelectorAll('a[href="#map"]').forEach(a=>a.addEventListener('click',()=>setC(false)));
})();

// ---------- full screen (23 Sep 2026): the whole map block (bar, legend, map, card) takes the screen; the map wrapper is
// sized to the screen height on entry and on every resize, so fit width / fit height / zoom keep working on the real box; the
// browser's own Escape or the button leaves; where the Fullscreen API is missing (iPhone) a fixed full-window layout stands in
(function(){ const body=document.getElementById('mapbody'), wrap=document.getElementById('mapwrap'); if(!body||!wrap)return;
  const btns=()=>document.querySelectorAll('[data-mapfs]');
  function on(){ return document.fullscreenElement===body||document.webkitFullscreenElement===body||body.classList.contains('fsfake'); }
  function size(){ if(!on())return; const mt=document.getElementById('maptable'); const el=(wrap.hidden&&mt)?mt:wrap; const top=el.getBoundingClientRect().top-body.getBoundingClientRect().top+body.scrollTop; const h=Math.max(240,body.clientHeight-top-10); wrap.classList.add('tall'); wrap.style.maxHeight=h+'px'; if(mt)mt.style.maxHeight=h+'px'; }   // the Table view takes the same height (20261106-1)
  let glyphWasOpen=null, pageY=null; const gl=document.getElementById('glyphlegend');
  function paint(){ const f=on(); body.classList.toggle('fs',f); btns().forEach(b=>{ b.setAttribute('aria-pressed',String(f)); b.querySelectorAll('.fs-on').forEach(x=>x.hidden=f); b.querySelectorAll('.fs-off').forEach(x=>x.hidden=!f); });
    if(f){ if(gl&&glyphWasOpen===null){ glyphWasOpen=gl.open; gl.open=false; } size(); }   // the glyph legend folds to give the map the height; it reopens on leaving
    else { wrap.style.maxHeight=''; wrap.classList.remove('tall'); const mt=document.getElementById('maptable'); if(mt)mt.style.maxHeight=''; if(gl&&glyphWasOpen!==null){ gl.open=glyphWasOpen; glyphWasOpen=null; } if(pageY!==null){ const y=pageY; pageY=null; window.scrollTo(0,y); requestAnimationFrame(()=>{ window.scrollTo(0,y); requestAnimationFrame(()=>window.scrollTo(0,y)); }); } }
    if(window.__refit)window.__refit(); if(window.__sheetRoom)window.__sheetRoom(); if(window.__placeZoom)window.__placeZoom(); }
  function enter(){ pageY=window.scrollY; if(window.__expandMap)window.__expandMap(); const req=body.requestFullscreen||body.webkitRequestFullscreen; if(req){ try{ const r=req.call(body); if(r&&r.catch)r.catch(()=>{ body.classList.add('fsfake'); paint(); }); return; }catch(e){} } body.classList.add('fsfake'); paint(); }
  function leave(){ if(document.fullscreenElement===body&&document.exitFullscreen)document.exitFullscreen(); else if(document.webkitFullscreenElement===body&&document.webkitExitFullscreen)document.webkitExitFullscreen(); body.classList.remove('fsfake'); paint(); }
  btns().forEach(b=>b.addEventListener('click',()=>on()?leave():enter()));
  document.addEventListener('fullscreenchange',paint); document.addEventListener('webkitfullscreenchange',paint);
  document.addEventListener('keydown',ev=>{ if(ev.key==='Escape'&&body.classList.contains('fsfake'))leave(); });
  let rt=null; window.addEventListener('resize',()=>{ if(!on())return; clearTimeout(rt); rt=setTimeout(()=>{ size(); if(window.__refit)window.__refit(); },120); });
  window.__mapFullscreen=(f)=>{ f?enter():leave(); return on(); }; window.__mapFullscreenOn=on;
})();

// ---------- the map scrolls on its own; at its bottom, two more wheel notches (or two clicks on the scrollbar's down arrow)
// hand over to the page, which scrolls until the map has left the window; at its top the same two notches upward hand over
// the other way — the page scrolls up until the map is below the window (or to the top of the page) (24–25 Sep 2026)
(function(){ const wrap=document.getElementById('mapwrap'), body=document.getElementById('mapbody'); if(!wrap||!body)return; let n=0, dir=0, t=null;
  const scrollable=()=>wrap.scrollHeight>wrap.clientHeight+1;
  const atBottom=()=>scrollable()&&wrap.scrollTop+wrap.clientHeight>=wrap.scrollHeight-1;
  const atTop=()=>scrollable()&&wrap.scrollTop<=0;
  function bump(d,ev){ if(d!==dir){ dir=d; n=0; } n++; clearTimeout(t); t=setTimeout(()=>{n=0;},1500); if(n>=2){ n=0; if(ev&&ev.cancelable)ev.preventDefault(); d>0?goDown():goUp(); } }
  function fs(){ return !!(window.__mapFullscreenOn&&window.__mapFullscreenOn()); }
  function goDown(){ const end=document.querySelector('#mapbody .legend')||wrap;
    if(fs()){ const y=end.getBoundingClientRect().bottom-body.getBoundingClientRect().top+body.scrollTop-2; body.scrollTo({top:y,behavior:'smooth'}); }
    else { const off=(window.__pageBarH?window.__pageBarH():0); const y=end.getBoundingClientRect().bottom+window.pageYOffset-off+2; window.scrollTo({top:Math.max(0,y),behavior:'smooth'}); } }
  function goUp(){ if(fs()){ body.scrollTo({top:0,behavior:'smooth'}); return; }
    const top=body.getBoundingClientRect().top+window.pageYOffset; const y=top-window.innerHeight-2;   // the map's top edge just below the window
    window.scrollTo({top:Math.max(0,y),behavior:'smooth'}); }
  wrap.addEventListener('wheel',ev=>{ if(ev.deltaY>0){ if(atBottom())bump(1,ev); else n=0; } else if(ev.deltaY<0){ if(atTop())bump(-1,ev); else n=0; } },{passive:false});
  wrap.addEventListener('mousedown',ev=>{ const r=wrap.getBoundingClientRect(); const x=ev.clientX-r.left, y=ev.clientY-r.top; const sbw=wrap.offsetWidth-wrap.clientWidth; if(!(sbw>0&&x>=wrap.clientWidth))return;
    if(y>=wrap.clientHeight-20&&atBottom())bump(1,null); else if(y<=20&&atTop())bump(-1,null); });
  wrap.addEventListener('scroll',()=>{ if(!atBottom()&&!atTop())n=0; },{passive:true});
  // touch (28 Sep 2026): a swipe that finds the map already at its bottom (or top) counts as one notch; the second such
  // swipe hands over to the page, exactly as two wheel notches do — the map never traps a finger
  let ty=null, tEdge=0;
  wrap.addEventListener('touchstart',ev=>{ if(ev.touches.length!==1){ ty=null; return; } ty=ev.touches[0].clientY; tEdge=atBottom()?1:(atTop()?-1:0); },{passive:true});
  wrap.addEventListener('touchmove',ev=>{ if(ty===null||ev.touches.length!==1)return; const dy=ty-ev.touches[0].clientY; if(tEdge===1&&dy>28&&atBottom()){ ty=null; bump(1,null); } else if(tEdge===-1&&dy<-28&&atTop()){ ty=null; bump(-1,null); } },{passive:true});
  wrap.addEventListener('touchend',()=>{ ty=null; },{passive:true});
  window.__mapScrollEscape=goDown; window.__mapScrollEscapeUp=goUp; window.__mapScrollBump=(d)=>bump(d||1,null);
})();
// ---------- pinch zoom (touch screens, 28 Sep 2026): two fingers scale the map about their midpoint, so the place under
// the fingers stays under them; a single finger pans natively (touch-action: pan-x pan-y). The zoom is the same rendered-
// size zoom as the − / + buttons (viewBox untouched), applied per animation frame while the fingers move.
(function(){ const wrap=document.getElementById('mapwrap'); const Z=window.__mapZoom; if(!wrap||!Z)return; let pinch=null, raf=0;
  const dist=t=>Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);
  const mid=t=>{ const r=wrap.getBoundingClientRect(); return {x:(t[0].clientX+t[1].clientX)/2-r.left, y:(t[0].clientY+t[1].clientY)/2-r.top}; };
  wrap.addEventListener('touchstart',ev=>{ if(ev.touches.length!==2){ if(ev.touches.length<2)pinch=null; return; }
    const m=mid(ev.touches), z0=Z.get(); pinch={d0:dist(ev.touches),z0:z0,cx:(wrap.scrollLeft+m.x)/z0,cy:(wrap.scrollTop+m.y)/z0,z:z0,m:m}; },{passive:true});
  wrap.addEventListener('touchmove',ev=>{ if(!pinch||ev.touches.length!==2)return; if(ev.cancelable)ev.preventDefault();
    pinch.z=Math.max(Z.min,Math.min(Z.max,pinch.z0*dist(ev.touches)/pinch.d0)); pinch.m=mid(ev.touches);
    if(!raf)raf=requestAnimationFrame(()=>{ raf=0; if(!pinch)return; Z.set(pinch.z); wrap.scrollLeft=Math.max(0,pinch.cx*pinch.z-pinch.m.x); wrap.scrollTop=Math.max(0,pinch.cy*pinch.z-pinch.m.y); }); },{passive:false});
  const end=ev=>{ if(pinch&&ev.touches.length<2){ const z=pinch.z, cx=pinch.cx, cy=pinch.cy, m=pinch.m; pinch=null; Z.set(z); wrap.scrollLeft=Math.max(0,cx*z-m.x); wrap.scrollTop=Math.max(0,cy*z-m.y); } };
  wrap.addEventListener('touchend',end,{passive:true}); wrap.addEventListener('touchcancel',end,{passive:true});
  window.__pinchState=()=>pinch;
})();

// ---------- floating card: drag, dock, remember
const CARDKEY='qmap.card';
function cardState(){ try{return JSON.parse(localStorage.getItem(CARDKEY)||'{}');}catch(e){return {};} }
function saveCard(o){ try{localStorage.setItem(CARDKEY,JSON.stringify(o));}catch(e){} }
// ≤ 1024 the card is a bottom sheet: the stored desktop position is ignored and every inline
// position style is cleared so the sheet rules in the stylesheet apply.
const SHEET_MQ='(max-width:700px), ((max-width:1024px) and (pointer:coarse))';   // same expression as the stylesheet: narrow viewports, or touch screens up to 1024px; a mouse laptop keeps the floating card (editor, 20 Sep 2026)
function sheetMode(){ try{ return window.matchMedia(SHEET_MQ).matches; }catch(e){ return false; } }
const SHEETKEY='qmap.sheet';
function sheetHeight(){ try{ const v=parseFloat(localStorage.getItem(SHEETKEY)); return (v>=0.2&&v<=0.9)?v:null; }catch(e){ return null; } }
function applySheetHeight(){ const v=sheetHeight(); if(sheetMode()&&v&&!insp.classList.contains('sheet-max')){ insp.style.maxHeight=Math.round(v*100)+'vh'; document.body.style.paddingBottom=Math.round(v*100+2)+'vh'; } else { insp.style.maxHeight=''; document.body.style.paddingBottom=''; } }
// beside the stage (9 Nov 2026, remark 1 of the editor's audit): on a desktop of 1200 px or more the open card is the second column of the map
// frame (.mapgrid.sidecard) — it never covers the map, the table or the contents list; ⇤ ⇥ float it as before, ▣ brings it back, a grip drag floats it
function sideMode(){ try{ return window.matchMedia('(min-width:1200px)').matches; }catch(e){ return false; } }
function sideOn(){ return !sheetMode()&&sideMode()&&(cardState().mode||'side')==='side'; }
function syncSide(){ const grid=document.querySelector('.mapgrid'); if(!grid)return; const on=sideOn()&&!insp.hidden; if(grid.classList.contains('sidecard')===on)return; grid.classList.toggle('sidecard',on);
  if(window.__refit)window.__refit(); if(window.__refitTall)window.__refitTall(); if(window.__placeZoom)window.__placeZoom(); }   // the stage changed width: a fitted map refits
window.__sideCard=()=>document.querySelector('.mapgrid').classList.contains('sidecard');
function placeCard(){ const o=cardState(); const w=insp.offsetWidth||336; const vw=window.innerWidth, vh=window.innerHeight;
  if(sheetMode()){ syncSide(); insp.style.left=''; insp.style.right=''; insp.style.top=''; insp.style.width=''; insp.style.height='';
    insp.querySelectorAll('[data-dock]').forEach(b=>b.setAttribute('aria-pressed','false')); applySheetHeight(); return; }
  insp.classList.remove('sheet-max'); applySheetHeight();
  if(sideOn()){ insp.style.left=''; insp.style.right=''; insp.style.top=''; insp.style.width=''; insp.style.height=''; syncSide();
    insp.querySelectorAll('[data-dock]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.dock==='side'))); return; }
  syncSide();
  const saved=o.mode||'side'; const mode=saved==='side'?(document.documentElement.dir==='rtl'?'right':'left'):saved;   // below the side threshold the default card floats at the page's start side (right in a right-to-left language, 29 Sep 2026)
  if(mode==='free'&&o.x!=null){ insp.style.left=Math.max(0,Math.min(vw-w,o.x))+'px'; insp.style.top=Math.max(0,Math.min(vh-80,o.y))+'px'; insp.style.right='auto'; }
  else if(mode==='right'){ insp.style.left='auto'; insp.style.right='16px'; insp.style.top=(o.y!=null?Math.max(0,Math.min(vh-80,o.y)):84)+'px'; }
  else { insp.style.left='16px'; insp.style.right='auto'; insp.style.top=(o.y!=null?Math.max(0,Math.min(vh-80,o.y)):84)+'px'; }
  if(o.w){ insp.style.width=Math.min(o.w,vw-32)+'px'; }
  insp.querySelectorAll('[data-dock]').forEach(b=>b.setAttribute('aria-pressed',String(mode===b.dataset.dock))); }
function wireCard(){ placeCard();
  const bk=insp.querySelector('[data-back]'); if(bk)bk.addEventListener('click',ev=>{ ev.stopPropagation(); if(window.__goBack)window.__goBack(); });
  const sb=insp.querySelector('[data-sheet]');
  if(sb) sb.addEventListener('click',function(ev){ ev.stopPropagation(); const on=!insp.classList.contains('sheet-max');
    if(on) insp.classList.add('sheet-max'); else insp.classList.remove('sheet-max');
    sb.textContent=on?'⌄':'⌃'; sb.setAttribute('aria-pressed',String(on)); applySheetHeight(); });
  if(sheetMode()){   // a bottom sheet is not moved; its grip resizes it by a vertical drag (20–90 % of the window), remembered per browser
    const g=insp.querySelector('[data-grip]'); if(!g)return;
    g.addEventListener('pointerdown',ev=>{ if(ev.target.closest('button'))return; ev.preventDefault(); insp.classList.remove('sheet-max'); const sb=insp.querySelector('[data-sheet]'); if(sb){ sb.textContent='⌃'; sb.setAttribute('aria-pressed','false'); }
      const y0=ev.clientY, h0=insp.getBoundingClientRect().height, vh=window.innerHeight; g.setPointerCapture(ev.pointerId); insp.classList.add('dragging');
      const mv=e=>{ const h=Math.max(0.2*vh,Math.min(0.9*vh,h0+(y0-e.clientY))); insp.style.maxHeight=h+'px'; document.body.style.paddingBottom=(h+16)+'px'; };
      const up=e=>{ g.removeEventListener('pointermove',mv); g.removeEventListener('pointerup',up); insp.classList.remove('dragging'); const h=insp.getBoundingClientRect().height; try{ localStorage.setItem(SHEETKEY,String(Math.round(h/vh*100)/100)); }catch(x){} applySheetHeight(); };
      g.addEventListener('pointermove',mv); g.addEventListener('pointerup',up); });
    return; }
  insp.querySelectorAll('[data-dock]').forEach(b=>b.addEventListener('click',ev=>{ev.stopPropagation(); const o=cardState(); o.mode=b.dataset.dock; saveCard(o); placeCard();}));
  const g=insp.querySelector('[data-grip]'); if(!g)return;
  g.addEventListener('pointerdown',ev=>{ if(ev.target.closest('button'))return; ev.preventDefault(); if(sideOn()){ const r0=insp.getBoundingClientRect(); saveCard(Object.assign(cardState(),{mode:'free',x:r0.left,y:r0.top})); placeCard(); }   // a drag takes the card out of the frame: it floats from where it was
    const r=insp.getBoundingClientRect(); const dx=ev.clientX-r.left, dy=ev.clientY-r.top; insp.classList.add('dragging'); g.setPointerCapture(ev.pointerId);
    const mv=e=>{ insp.style.left=(e.clientX-dx)+'px'; insp.style.top=(e.clientY-dy)+'px'; insp.style.right='auto'; };
    const up=e=>{ g.removeEventListener('pointermove',mv); g.removeEventListener('pointerup',up); insp.classList.remove('dragging'); const rr=insp.getBoundingClientRect(); saveCard(Object.assign(cardState(),{mode:'free',x:rr.left,y:rr.top})); };
    g.addEventListener('pointermove',mv); g.addEventListener('pointerup',up); });
}
// the sheet is viewport-wide by design — never record that width as the desktop card width
new MutationObserver(()=>{ try{ syncSide(); }catch(e){} }).observe(insp,{attributes:true,attributeFilter:['hidden']});   // the card opened or closed: the frame's second column follows
new ResizeObserver(()=>{ if(insp.hidden||sheetMode()||sideOn())return; const o=cardState(); const w=insp.offsetWidth; if(w&&Math.abs((o.w||336)-w)>2){o.w=w; saveCard(o);} }).observe(insp);
window.addEventListener('resize',()=>{ if(!insp.hidden){ placeCard(); wireCard(); } if(window.__sheetRoom)window.__sheetRoom(); });   // the sheet/card mode can flip on a resize (window, rotation, zoom): re-place, re-wire the grip, keep the page room
try{ var __th=function(){ if(window.__mapTheme)window.__mapTheme(); };
  var __mq=matchMedia('(prefers-color-scheme: dark)');
  if(__mq.addEventListener)__mq.addEventListener('change',__th); else if(__mq.addListener)__mq.addListener(__th);
  new MutationObserver(__th).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']}); }catch(e){}

// ---------- zoom bar for the big tables (editor's review of 17 Sep 2026, item 3): fit width · 1:1 · percentage
// A table is big when its natural width exceeds its wrapper (div.tbl) by more than 8 px. It then gets a small .zoomctl row
// above it (div.tblzoom) and is scaled with a transform; a sizer (div.tblsizer) keeps the layout box in step with the
// scaled table, so no dead space and no clipped rows. Default: fit width; the choice is kept per table in memory only.
// Measuring is driven by a ResizeObserver on every wrapper (load, window resize, fold opened, language switched, brief
// opened — each changes the wrapper's width from/to 0 or to another value); the work itself runs in the next frame.
(function(){
  var ZMIN=0.2, ZMAX=2, SLACK=8;
  var wraps=[].slice.call(document.querySelectorAll('div.tbl')); if(!wraps.length)return;
  var ST=new WeakMap();
  function clamp(z){ return Math.max(ZMIN,Math.min(ZMAX,z)); }
  function tableOf(w){ var st=ST.get(w); return st?st.t:w.querySelector('table'); }
  function show(st,force){ if(force||document.activeElement!==st.lvl) st.lvl.value=Math.round(st.z*100)+'%'; }
  function mk(w,t){
    var s=document.createElement('div'); s.className='tblsizer'; w.insertBefore(s,t); s.appendChild(t);
    var bar=document.createElement('div'); bar.className='tblzoom';
    bar.innerHTML='<div class="zoomctl" role="group" aria-label="table zoom"><span class="tzl">'+window.__LS('table','таблица','טבלה')+'</span>'
      +'<button type="button" class="zb zt" data-tz="fit" title="fit width"><span class="tzi" aria-hidden="true">⟷</span>'+window.__LS('fit width','по ширине','לרוחב')+'</button>'
      +'<button type="button" class="zb zt" data-tz="one" title="actual size">1:1</button>'
      +'<input class="zlvl" type="text" inputmode="numeric" pattern="[0-9]*" value="100%" aria-label="table zoom percent — type a number (20–200) and press Enter" title="type a percentage (20–200) and press Enter"></div>';
    w.insertBefore(bar,s);
    var st={w:w,t:t,s:s,bar:bar,lvl:bar.querySelector('.zlvl'),natW:0,natH:0,z:1,mode:'fit'};
    ST.set(w,st);
    bar.querySelector('[data-tz="fit"]').addEventListener('click',function(){ st.mode='fit'; run([w]); });
    bar.querySelector('[data-tz="one"]').addEventListener('click',function(){ st.mode='one'; run([w]); });
    var lvl=st.lvl;
    function commit(){ var v=parseInt(String(lvl.value).replace(/[^0-9]/g,''),10); if(!isNaN(v)&&v>0&&v!==Math.round(st.z*100)){ st.mode='pct'; st.z=clamp(v/100); run([w]); } show(st); }
    lvl.addEventListener('focus',function(){ lvl.value=String(Math.round(st.z*100)); try{lvl.select();}catch(e){} });
    lvl.addEventListener('keydown',function(ev){ if(ev.key==='Enter'){ ev.preventDefault(); commit(); lvl.blur(); } else if(ev.key==='Escape'){ ev.preventDefault(); show(st,true); lvl.blur(); } });
    lvl.addEventListener('input',function(){ var c=String(lvl.value).replace(/[^0-9]/g,''); if(c!==lvl.value)lvl.value=c; });
    lvl.addEventListener('blur',commit);
    return st;
  }
  // one reflow for all reads: reset every table to its natural box, read, then apply
  function run(list){
    var jobs=[];
    list.forEach(function(w){ var t=tableOf(w); if(!t)return; var st=ST.get(w);
      t.style.transform=''; t.style.width=''; if(st){ st.s.style.width=''; st.s.style.height=''; } jobs.push([w,t,st]); });
    var reads=jobs.map(function(j){ var w=j[0], t=j[1]; var cw=w.clientWidth; return {cw:cw,big:cw>0&&t.scrollWidth>cw+SLACK,natW:t.offsetWidth,natH:t.offsetHeight}; });
    jobs.forEach(function(j,i){ var w=j[0], t=j[1], st=j[2], r=reads[i];
      if(!r.big){ if(st){ st.bar.hidden=true; w.classList.remove('zoomed'); } return; }
      if(!st) st=mk(w,t);
      st.natW=r.natW; st.natH=r.natH;
      var z=st.mode==='one'?1:(st.mode==='pct'?st.z:clamp(Math.min(1,(r.cw-2)/r.natW)));
      st.z=z; t.style.width=r.natW+'px'; t.style.transform=z===1?'':'scale('+z+')';
      st.s.style.width=Math.ceil(r.natW*z)+'px'; st.s.style.height=Math.ceil(r.natH*z)+'px';
      w.classList.toggle('zoomed',z!==1); st.bar.hidden=false; show(st); });
  }
  var pending=[], raf=0;
  function flush(){ raf=0; var l=pending; pending=[]; run(l); }
  function schedule(w){ if(pending.indexOf(w)<0)pending.push(w); if(!raf)raf=requestAnimationFrame(flush); }
  if(typeof ResizeObserver==='function'){
    var seen=new WeakMap();
    var ro=new ResizeObserver(function(entries){ entries.forEach(function(e){ var w=e.target, cw=Math.round(e.contentRect.width); if(seen.get(w)===cw)return; seen.set(w,cw); if(cw>0)schedule(w); }); });
    wraps.forEach(function(w){ ro.observe(w); });
  } else {
    var tm=0; var all=function(){ clearTimeout(tm); tm=setTimeout(function(){ run(wraps.filter(function(w){ return w.clientWidth>0; })); },150); };
    window.addEventListener('resize',all); document.addEventListener('toggle',all,true); all();
  }
})();

// ---------- sortable tables (editor's review of 17 Sep 2026, second batch, brief D): asc → desc → default order
// A div.tbl[data-sort] (tagged at build time) remembers its build order per tbody (WeakMap) and moves the same <tr> nodes
// when a header is clicked. data-sort decides which columns sort: `numeric` — every column where ≥ 60 % of the non-null body cells
// parse to a number (the first number in the text that is not glued to a letter, so `1Q ×1.0` reads 1.0 and `H2` reads
// nothing; `—`, `n/a`, `not published`, empty → null, last in both directions); `date` — the column headed date/дата/תאריך or
// whose cells look like 2024-12 (also `Dec 2024`); `centrality` — the column headed centrality/центральность/מרכזיות;
// `platform-default` — the first column's header restores the build order, the other columns are numeric.
// Every table is set up once, on the page at load and again on every block a language fragment brings in (window.__hydrate):
// until 24 Nov 2026 the block ran once at load, so the tables of a language that arrived later — a switch, the browser's
// language, the idle preload — had no sort buttons, and sorting worked only in the page's own language (QM-028).
// The ↺ button lives in the zoom bar (div.tblzoom) when the table has one showing, otherwise in a minimal bar of its own.
(function(){
  // a number's digits may be grouped by a comma, a no-break, thin or narrow no-break space, or a plain space before exactly
  // three digits: the Russian tables write 11 902 and 1 000, the English 1,000 (QM-028: 11 902 read 11 until 24 Nov 2026)
  var NUM=/[-−+]?\d(?:\d|,(?=\d)|[\u00a0\u2009\u202f ](?=\d{3}(?!\d)))*(\.\d+)?([eE][-+]?\d+)?/g, GRP=/[,\u00a0\u2009\u202f ]/g, LET=/[A-Za-zА-Яа-яЁёא-ת]/;
  var MON={jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,oct:10,nov:11,dec:12,'янв':1,'фев':2,'мар':3,'апр':4,'май':5,'мая':5,'июн':6,'июл':7,'авг':8,'сен':9,'окт':10,'ноя':11,'дек':12,'ינו':1,'פבר':2,'מרץ':3,'אפר':4,'מאי':5,'יונ':6,'יול':7,'אוג':8,'ספט':9,'אוק':10,'נוב':11,'דצמ':12};
  function txt(el){ return (el.textContent||'').replace(/\s+/g,' ').trim(); }
  function isNull(s){ return s===''||/^(?:—|–|-|∅|n\/a|na|not published|не опубликовано|לא פורסם)(?:$|[\s—–:;,.(])/i.test(s); }
  // a cell's value: its first number not glued to a letter, times the power of ten written after it (2.2×10³; a bare 10⁻⁴),
  // in the unit written after that when it is a time or a frequency (ps … h, Hz … GHz; a range 1–5 ms reads its low end) —
  // {v, dim: 't' seconds | 'f' hertz | '' a plain number} or null. Until 24 Nov 2026 the bare first number was the key, so
  // 7.3×10⁻³ sorted as 7.3 and 100 ms above 10 s in seven columns of §7.4, §7.10 and §8.3 (QM-028)
  var SUP='⁰¹²³⁴⁵⁶⁷⁸⁹', POW=/^\s*[×x]\s*10([⁻⁺]?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/, BAREPOW=/^([⁻⁺]?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/;
  var UNIT=/^(?:\s*[–-]\s*\d[\d.]*)?\s*(ps|ns|µs|μs|us|ms|s|min|h|Hz|kHz|MHz|GHz)(?![A-Za-zА-Яа-яЁёא-ת])/;
  var TIME={ps:1e-12,ns:1e-9,'µs':1e-6,'μs':1e-6,us:1e-6,ms:1e-3,s:1,min:60,h:3600}, FREQ={Hz:1,kHz:1e3,MHz:1e6,GHz:1e9};
  function sup(sign,d){ var k=0; for(var i=0;i<d.length;i++) k=k*10+SUP.indexOf(d.charAt(i)); return sign==='⁻'?-k:k; }
  function val(s){
    if(isNull(s))return null; NUM.lastIndex=0; var m;
    while((m=NUM.exec(s))){ var a=m.index, b=a+m[0].length;
      if((a>0&&LET.test(s.charAt(a-1)))||(b<s.length&&LET.test(s.charAt(b))))continue;
      var v=parseFloat(m[0].replace(GRP,'').replace('−','-')); if(isNaN(v))return null;
      var rest=s.slice(b), p=POW.exec(rest), dim='';
      if(p){ v*=Math.pow(10,sup(p[1],p[2])); rest=rest.slice(p[0].length); }
      else if(m[0]==='10'&&(p=BAREPOW.exec(rest))){ v=Math.pow(10,sup(p[1],p[2])); rest=rest.slice(p[0].length); }
      var u=UNIT.exec(rest);
      if(u){ if(u[1] in TIME){ v*=TIME[u[1]]; dim='t'; } else { v*=FREQ[u[1]]; dim='f'; } }
      return {v:v,dim:dim};
    }
    return null;
  }
  function num(s){ var x=val(s); return x?x.v:null; }
  function date(s){
    if(isNull(s))return null; var m=/(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?/.exec(s);
    if(m) return +m[1]*10000+(+(m[2]||0))*100+(+(m[3]||0));
    m=/([A-Za-zА-Яа-яЁёא-ת]{3})[A-Za-zА-Яа-яЁёא-ת.]*\s+(\d{4})/.exec(s); if(m&&MON[m[1].toLowerCase()]) return +m[2]*10000+MON[m[1].toLowerCase()]*100;
    return null;
  }
  function T(){ return window.__LS.apply(null,arguments); }   // one span per language, T(English, Russian[, Hebrew]) (window.__LS, 29 Sep 2026)
  var ORIG=new WeakMap(), DONE=new WeakSet();
  function init(root){
    var wraps=root&&root.querySelectorAll?[].slice.call(root.querySelectorAll('div.tbl[data-sort]')):[];
    if(root&&root.matches&&root.matches('div.tbl[data-sort]'))wraps.unshift(root);
    wraps.forEach(function(w){ if(!DONE.has(w)){ DONE.add(w); setup(w); } });
  }
  function setup(w){
    var t=w.querySelector('table'); if(!t)return;
    var head=t.tHead&&t.tHead.rows[0]; if(!head)return;
    var bodies=[].slice.call(t.tBodies); if(!bodies.length)return;
    bodies.forEach(function(b){ ORIG.set(b,[].slice.call(b.rows)); });
    var ths=[].slice.call(head.cells), kind=w.getAttribute('data-sort'), n=ths.length;
    function colCells(i){ var out=[]; bodies.forEach(function(b){ [].forEach.call(b.rows,function(r){ if(r.cells[i]) out.push(r.cells[i]); }); }); return out; }
    // ≥ 60 % of the non-null body cells (— / n/a / empty do not count, so a sparse column such as 7.12 B's T2 still sorts), and ≥ 2 numbers
    function numeric(i){ var c=colCells(i), k=0, nn=0; c.forEach(function(x){ var s=txt(x); if(isNull(s))return; nn++; if(num(s)!==null)k++; }); return k>=2&&k>=0.6*nn; }
    var cols=[];   // per column: null (not sortable) | 'num' | 'date' | 'reset'
    for(var i=0;i<n;i++){
      var h=txt(ths[i]).toLowerCase(), c=null;
      if(kind==='numeric') c=numeric(i)?'num':null;
      else if(kind==='platform-default') c=i===0?'reset':(numeric(i)?'num':null);
      else if(kind==='date'){ if(/date|дата|תאריך/.test(h)) c='date'; else { var cc=colCells(i); var k=0; cc.forEach(function(x){ if(/^\d{4}-\d{2}/.test(txt(x)))k++; }); if(cc.length&&k>=0.6*cc.length)c='date'; } }
      else if(kind==='centrality') c=/centrality|центральность|מרכזיות/.test(h)?'num':null;
      cols.push(c);
    }
    if(!cols.some(function(c){return c;}))return;
    // per numeric column, the dimension most of its cells carry: a frequency in a time column sorts by its period (the
    // measured cycle «1 MHz clock» of §7.4 reads 1 µs), a time in a frequency column by its rate
    var dom=cols.map(function(c,i){ if(c!=='num')return ''; var nt=0,nf=0;
      colCells(i).forEach(function(x){ var y=val(txt(x)); if(y&&y.dim==='t')nt++; else if(y&&y.dim==='f')nf++; });
      return nt>nf?'t':(nf>nt?'f':''); });
    var state={col:-1,dir:0}, btns=[];
    ths.forEach(function(th,i){
      if(!cols[i]){ btns.push(null); return; }
      var b=document.createElement('button'); b.type='button'; b.className='sortbtn'+(cols[i]==='reset'?' sortreset':'');
      while(th.firstChild) b.appendChild(th.firstChild);
      if(cols[i]!=='reset'){ var ind=document.createElement('span'); ind.className='sortind'; ind.setAttribute('aria-hidden','true'); b.appendChild(ind); th.setAttribute('aria-sort','none'); }
      b.title=cols[i]==='reset'?'default order / исходный порядок / הסדר המקורי':'sort: ascending → descending → default order';
      th.appendChild(b); btns.push(b);
      b.addEventListener('click',function(){
        if(cols[i]==='reset'){ restore(); return; }
        // first click: ascending, or descending when the table asks for it (data-sort-first="desc": the brief index's centrality — editor, 17 Sep)
        var first=w.getAttribute('data-sort-first')==='desc'?-1:1;
        var dir=state.col===i?(state.dir===first?-first:(state.dir===-first?0:first)):first;
        if(dir===0) restore(); else sortBy(i,dir);
      });
    });
    function keyOf(cell,i){ var s=txt(cell); if(cols[i]==='date')return date(s); var y=val(s); if(!y)return null;
      return (dom[i]&&y.dim&&y.dim!==dom[i]&&y.v)?1/y.v:y.v; }
    function sortBy(i,dir){
      bodies.forEach(function(b){
        var orig=ORIG.get(b), rows=orig.map(function(r,k){ return {r:r,k:k,v:r.cells[i]?keyOf(r.cells[i],i):null}; });
        rows.sort(function(a,c){ if(a.v===null&&c.v===null)return a.k-c.k; if(a.v===null)return 1; if(c.v===null)return -1; return a.v===c.v?a.k-c.k:(a.v<c.v?-dir:dir); });
        rows.forEach(function(x){ b.appendChild(x.r); });
      });
      state.col=i; state.dir=dir; paint();
    }
    function restore(){ bodies.forEach(function(b){ ORIG.get(b).forEach(function(r){ b.appendChild(r); }); }); state.col=-1; state.dir=0; paint(); }
    function paint(){
      ths.forEach(function(th,i){ if(!cols[i]||cols[i]==='reset')return; var on=state.col===i;
        th.setAttribute('aria-sort',on?(state.dir===1?'ascending':'descending'):'none');
        var ind=btns[i].querySelector('.sortind'); ind.textContent=on?(state.dir===1?' ▲':' ▼'):''; });
      w.classList.toggle('sorted',state.col>=0); reset.classList.toggle('idle',state.col<0);
    }
    // ↺ default order: in the zoom bar when one is showing, else in a minimal bar of our own
    var reset=document.createElement('button'); reset.type='button'; reset.className='tsreset idle';
    reset.innerHTML='<span class="tsi" aria-hidden="true">↺</span> '+T('default order','исходный порядок','הסדר המקורי');
    reset.addEventListener('click',restore);
    var bar=document.createElement('div'); bar.className='tblbar'; bar.appendChild(reset); w.insertBefore(bar,w.firstChild);
    function place(){
      var z=null; for(var c=w.firstElementChild;c;c=c.nextElementSibling){ if(c.classList.contains('tblzoom')){ z=c; break; } }
      var host=(z&&!z.hidden)?z:bar;
      if(reset.parentNode!==host) host.appendChild(reset);
      if(bar.hidden!==(host!==bar)) bar.hidden=(host!==bar);   // only on change: the observer watches `hidden`
    }
    place();
    if(typeof MutationObserver==='function') new MutationObserver(place).observe(w,{childList:true,attributes:true,attributeFilter:['hidden'],subtree:true});
  }
  init(document); (window.__hydrators=window.__hydrators||[]).push(init);
})();

"""
