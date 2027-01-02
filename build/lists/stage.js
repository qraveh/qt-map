/* The two lists on the stage of the main page (2 Jan 2027): the buttons beside Map | Table, the entries of the contents and the
   addresses #machines… and #companies… put a list in the map's place. The list itself (assets/lists-data.js, assets/lists.js) is
   loaded the first time it is asked for. */
(function(){
var box=document.getElementById('lists'), sw=document.getElementById('listsw'), vsw=document.getElementById('viewsw'), bar=document.getElementById('mapbar');
if(!box||!sw||!bar)return;
var full=bar.parentNode, UP='@@UP@@', V='@@V@@', RX=/^#(machines|companies)(?::(.*))?$/, on='', X=null, wait=null, seen='', at=0, LG=window.__LANGS||{folder:{en:''}};
function lang(){ return document.documentElement.lang||'en'; }
function T(a,b,c){ var l=lang(); return l==='ru'?b:l==='he'?c:a; }
function href(kind,id){ return UP+((LG.folder||{})[lang()]||'')+(kind==='machines'?'machine/':'organisation/')+id+'.html'; }
function all(r,s){ return Array.prototype.slice.call(r.querySelectorAll(s)); }
function barH(){ return (document.querySelector('.mobilebar')||{}).offsetHeight||0; }
function room(){ box.style.setProperty('--lx-stick',barH()+'px'); }
function paint(){ full.classList.toggle('lists-on',!!on); bar.classList.toggle('listview',!!on); box.hidden=!on; room();
  all(sw,'[data-list]').forEach(function(b){ b.setAttribute('aria-pressed',String(b.dataset.list===on)); });
  if(vsw)all(vsw,'[data-view]').forEach(function(b){ b.setAttribute('aria-checked',String(!on&&window.__getView&&window.__getView()===b.dataset.view)); }); }
function failed(){ wait=null; box.innerHTML='<p class="lists-note">'+T('The list did not load.','Список не загрузился.','הרשימה לא נטענה.')+' <a href="'+href(on||'machines','index')+'">'+T('Open it as a page','Открыть его отдельной страницей','פתיחה כעמוד נפרד')+'</a></p>'; }
function need(f){ if(window.__Lists&&window.__Lists.mount){ f(); return; } if(wait){ wait.push(f); return; } wait=[f];
  box.innerHTML='<p class="lists-note" role="status">'+T('Loading the list','Загружаю список','הרשימה נטענת')+'</p>';
  var add=function(n,next){ var s=document.createElement('script'); s.src=UP+'assets/'+n+'.js?v='+V; s.onload=next; s.onerror=failed; document.head.appendChild(s); };
  add('lists-data',function(){ add('lists',function(){ var w=wait||[]; wait=null; w.forEach(function(g){ g(); }); }); }); }
function reveal(soft){ var t=bar.getBoundingClientRect().top, h=barH(); if(t<h-2||t>h+90)window.scrollTo({top:Math.max(0,t+window.pageYOffset-h-6),behavior:soft&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches)?'smooth':'auto'}); }
function go(f){ try{ history.pushState(null,'',f||location.pathname+location.search); }catch(e){} }
function open(kind,str,push){ if(window.__expandMap)window.__expandMap(); on=kind; paint(); if(push)go('#'+kind);
  need(function(){ if(!on)return; if(!X){ box.textContent=''; X=window.__Lists.mount(box,{kind:on,href:href,map:toMap,find:toFind,changed:function(k){ on=k; paint(); }}); }
    if(str==null)X.show(on); else X.restore(on,str); if(push)X.focus(); }); }
function leave(push){ if(!on)return; on=''; document.documentElement.classList.remove('lx-lock'); box.classList.remove('lx-facon'); paint(); if(push)go(window.__mapFrag?window.__mapFrag():''); if(window.__setView)window.__setView(window.__getView()); }
function toMap(id){ leave(true); if(window.__showMachine)window.__showMachine(id); }
function toFind(q){ if(window.__find){ window.__find.open(null); window.__find.search(q,{scope:'this'}).then(function(n){ if(n)window.__find.go(0); }); } }
function address(){ if(location.href===seen&&Date.now()-at<120)return; seen=location.href; at=Date.now(); var m=RX.exec(location.hash||''); if(m){ var was=on, r=box.getBoundingClientRect(); open(m[1],m[2]||''); if(!was||r.bottom<barH()+80||r.top>window.innerHeight-80)reveal(); } else if(on&&/^#?$|^#(map|map:.*|station-.*|machine-.*|architecture-.*)$/.test(location.hash||''))leave(); }   // another anchor of the page: the list stays on the stage
sw.addEventListener('click',function(e){ var b=e.target.closest('[data-list]'); if(!b)return; if(b.dataset.list===on){ if(X)X.focus(); } else open(b.dataset.list,null,true); reveal(true); });
if(vsw)['click','keydown'].forEach(function(t){ vsw.addEventListener(t,function(e){ if(on&&e.target.closest('[data-view]')&&(t==='click'||/^Arrow/.test(e.key)))leave(true); },true); });
// what selects on the map shows the map
['__selectNode','__showMachine','__isolatePath'].forEach(function(n){ var f=window[n]; if(f)window[n]=function(){ leave(true); return f.apply(this,arguments); }; });
(function(){ var f=window.__deepLink; if(f)window.__deepLink=function(h){ if(on&&/^#(map:|station-|machine-|architecture-)/.test(h||location.hash||''))leave(); return f.apply(this,arguments); }; })();
window.addEventListener('popstate',address); window.addEventListener('hashchange',address); window.addEventListener('resize',function(){ if(on)room(); });
window.__lists={open:function(k,s){ open(k,s==null?null:s,true); reveal(); },leave:function(){ leave(true); },on:function(){ return on; },list:function(){ return X; }};
// an address opened in a language whose text comes after the page (LANG_JS): the text that arrives does not carry the list away, unless the reader has moved already
if(RX.test(location.hash||'')){ address(); if(window.__langReady){ var still=true, ev=['wheel','touchstart','keydown','pointerdown'], stop=function(){ still=false; }; ev.forEach(function(t){ window.addEventListener(t,stop,{once:true,passive:true}); });
  window.__langReady(lang()).then(function(){ var k=function(){ if(on&&still)reveal(); }; k(); requestAnimationFrame(function(){ requestAnimationFrame(k); }); }); } }
})();
