/* The Atlas's two lists: every machine, every company (2 Jan 2027). One component for the stage of the main page (#machines,
   #companies) and for the indexes of the record pages. Rows, names and definitions come from window.__LISTS (build/lists.py);
   nothing is computed here that the register does not hold. A card is the record page itself, fetched and shown beside the list;
   where pages cannot be fetched (a copy opened from disk) the link opens the page. */
(function(){
'use strict';
if(window.__Lists)return;
var D=window.__LISTS; if(!D)return;
var CSS=/*@@CSS@@*/"";
var N=D.n, LANGI={en:0,ru:1,he:2};
var FAMC={SC:'var(--sc)',ION:'var(--ion)',ATOM:'var(--atom)',PHOTON:'var(--photon)',SPIN:'var(--spin)',DEFECT:'var(--defect)',TOPO:'var(--topo)',ANNEAL:'var(--anneal)'};
var ST=['deployed','demonstrated','announced','planned','retired','other'], STC=['var(--atom)','var(--fab)','var(--warn)','var(--mid)','var(--topo)','var(--photon)'];
var COMPANY={public:1,private:1,subsidiary:1,division:1,state:1,company:1};
var KORD=['company','public','private','subsidiary','division','state','university','laboratory','computing-centre'];
var PICK=4;   // rows compared side by side
// ---------- language
var L='en';
function T(a,b,c){ return L==='ru'?b:(L==='he'?c:a); }
function P(t){ return t?(t[LANGI[L]]||t[0]):''; }   // a [en, ru, he] triple
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function plural(n,ru,en,he){ n=Math.abs(n); if(L==='ru'){ var a=n%10,b=n%100; return a===1&&b!==11?ru[0]:(a>=2&&a<=4&&!(b>=12&&b<=14)?ru[1]:ru[2]); } if(L==='he')return he[n===1?0:1]; return en[n===1?0:1]; }
function nMach(n){ return L==='he'&&n===1?'מכונה אחת':fmt(n)+' '+plural(n,['машина','машины','машин'],['machine','machines'],['מכונה','מכונות']); }
function nOrg(n,all){ return all?(L==='he'&&n===1?'ארגון אחד':fmt(n)+' '+plural(n,['организация','организации','организаций'],['organisation','organisations'],['ארגון','ארגונים'])):(L==='he'&&n===1?'חברה אחת':fmt(n)+' '+plural(n,['компания','компании','компаний'],['company','companies'],['חברה','חברות'])); }
function fmt(n){ return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,','); }   // «1,121» in every language, as the Atlas writes its numbers
var MON={en:['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],ru:['','янв','фев','мар','апр','май','июн','июл','авг','сен','окт','ноя','дек'],he:['','ינו׳','פבר׳','מרץ','אפר׳','מאי','יוני','יולי','אוג׳','ספט׳','אוק׳','נוב׳','דצמ׳']};
function fdate(k){ if(!k)return '—'; var y=Math.floor(k/10000),m=Math.floor(k/100)%100; return (m?MON[L][m]+'\u00a0':'')+y; }
function isoKey(s){ var p=String(s||'').split('-'); return (+p[0]||0)*10000+(+p[1]||0)*100+(+p[2]||0); }
var SUP='⁰¹²³⁴⁵⁶⁷⁸⁹';
function ferr(x){ if(x==null)return ''; var e=x.toExponential(1).split('e'); return e[0]+'×10⁻'+String(Math.abs(+e[1])).split('').map(function(d){return SUP[+d];}).join(''); }
var CUR={USD:'$',EUR:'€',GBP:'£',JPY:'¥',CAD:'CA$',AUD:'A$',CNY:'CN¥',INR:'₹',ILS:'₪',KRW:'₩',DKK:'DKK ',CHF:'CHF '};
function money(a){ if(!a)return ''; var n=a[0],c=CUR[a[1]]||(a[1]+' '),u=''; if(n>=1e12){ n=n/1e12; u=T('T','\u00a0трлн','T'); } else if(n>=1e9){ n=n/1e9; u=T('B','\u00a0млрд','B'); } else if(n>=1e6){ n=n/1e6; u=T('M','\u00a0млн','M'); } else if(n>=1e3){ n=n/1e3; u=T('K','\u00a0тыс.','K'); }
  return '\u2066'+c+String(+n.toPrecision(4))+u+(a[3]?'+':'')+'\u2069'; }
// ---------- rows
function objs(cols,rows){ return rows.map(function(r,i){ var o={_i:i}; cols.forEach(function(c,j){ o[c]=r[j]; }); return o; }); }
var M=objs(D.mc,D.m), O=objs(D.oc,D.o), MB={}, OB={};
M.forEach(function(m){ MB[m.id]=m; m.yr=Math.floor(m.d/10000); m.mo=[]; String(m.dt).replace(/(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(20\d\d)/g,function(_,w,y){ m.mo.push(+y*100+MON.en.indexOf(w)); }); });
O.forEach(function(o){ OB[o.id]=o; o.ms=[]; o.firm=!!COMPANY[o.kind]; });
O.forEach(function(o){ o.hs=[]; }); M.forEach(function(m){ var o=OB[m.os], h=m.at&&OB[m.at[0]]; if(o)o.ms.push(m); if(h)h.hs.push(m); });
O.forEach(function(o){ o.cs=o.co.map(function(i){return MB[i];}).filter(Boolean); o.by=ST.map(function(_,i){ return o.ms.filter(function(m){return m.st===i;}).length; });
  var real=o.ms.filter(function(m){ return m.st<2&&m.q; }); o.big=real.length?real.reduce(function(a,b){return b.q>a.q?b:a;}):null;
  var acc={}; o.ms.forEach(function(m){ if(m.st<2||m.st===5)m.acc.forEach(function(a){ acc[a]=1; }); }); o.acc=Object.keys(acc); });
var QB=[1,5,10,20,50,100,200,500,1000,5000,1e5,1e12];
function qbin(q){ if(q==null)return 'none'; for(var i=QB.length-1;i>=0;i--)if(q>=QB[i])return String(QB[i]); return 'none'; }
function qlab(v){ if(v==='none')return T('not published','не опубликовано','לא פורסם'); var i=QB.indexOf(+v), a=QB[i], b=QB[i+1]-1; if(a>=1e5)return fmt(a)+'+'; return fmt(a)+'\u2013'+fmt(b); }
// ---------- text: one normal form for the rows and the query (case, accents, ё, final letters, dashes)
var FIN={'ך':'כ','ם':'מ','ן':'נ','ף':'פ','ץ':'צ'};
function norm(s){ return String(s==null?'':s).normalize('NFKD').replace(/[\u0300-\u036f\u0591-\u05c7]/g,'').toLowerCase().replace(/[ךםןףץ]/g,function(c){return FIN[c];}).replace(/ß/g,'ss').replace(/ø/g,'o').replace(/ł/g,'l'); }
function spell(w){ return w.replace('colour','color').replace('centre','center').replace('fibre','fiber').replace('analogue','analog'); }
function words(s){ var out=[]; norm(s).split(/\s+/).forEach(function(w){ var f=w.replace(/[^\p{L}\p{N}]+/gu,''); if(f)out.push(spell(f)); w.split(/[^\p{L}\p{N}]+/u).forEach(function(x){ if(x&&x!==f)out.push(spell(x)); }); }); return out; }
var SAID=N.said||{}, TYPED=N.typed||{}, CCX=N.ccx||{}, FAMX=N.famx||{}, SKIP={};   // how names are said or typed in Russian and Hebrew (build/list_words.py)
words(N.skip).forEach(function(w){ SKIP[w]=1; });
function fieldsOf(kind,r){ var f=[]; var add=function(w,s,land){ if(Array.isArray(s))s=s.join(' '); if(s)f.push([w,words(s),land||w>6]); };
  if(kind==='machines'){ var o=OB[r.os];
    add(10,r.name); add(8,words(r.name).map(function(w){return TYPED[w]||'';})); add(8,r.org); if(o){ add(9,o.al); add(8,SAID[o.id]); add(3,o.city,1); }   // a maker's own machines stand before those of a consortium it is in
   
    if(r.at){ var at=OB[r.at[0]]; add(6,r.at[1]); if(at){ add(6,at.name); add(6,at.al); add(6,SAID[at.id]); } }
    add(5,N.fam[r.fam]); add(4,FAMX[r.fam]); add(4,N.arch[r.arch]?N.arch[r.arch][1].concat(N.arch[r.arch][2]):''); r.cc.forEach(function(c){ add(4,N.cc[c],1); add(4,CCX[c],1); add(3,c,1); });
    add(3,N.st[r.st]); add(3,N.state[r.st]); add(2,r.stt); if(r.dec!=='none'&&r.dec!=='planned')add(2,DECN[r.dec]); r.acc.forEach(function(a){ add(3,N.acc[a][0]); }); add(2,r.acct); add(3,r.dt); add(3,String(r.yr)); if(r.q)add(4,String(r.q)); add(3,MON.en[Math.floor(r.d/100)%100]+' '+MON.ru[Math.floor(r.d/100)%100]);
    r.tech.forEach(function(t){ add(2,N.tech[t]); }); r.codes.forEach(function(c){ add(3,N.code[c]||c); }); add(1,r.id); }
  else { add(10,r.name); add(9,r.al); add(9,SAID[r.id]); add(5,r.ms.concat(r.cs,r.hs).map(function(m){return m.name;})); add(5,r.par); add(5,r.up);
    add(4,r.city,1); r.cc.forEach(function(c){ add(4,N.cc[c],1); add(4,CCX[c],1); add(3,c,1); }); add(3,N.kind[r.kind]); add(4,r.lst); add(4,r.fo); add(4,r.ceo);
    r.fam.forEach(function(x){ add(4,N.fam[x]); add(4,FAMX[x]); }); r.arch.forEach(function(a){ if(N.arch[a])add(3,N.arch[a][1].concat(N.arch[a][2])); }); if(r.fy)add(3,String(r.fy));
    var t={}; r.ms.forEach(function(m){ m.tech.forEach(function(x){ t[x]=1; }); }); Object.keys(t).forEach(function(x){ add(1,N.tech[x]); }); if(r.ab)r.ab.forEach(function(s){ add(1,s); }); add(1,r.id); }
  return f; }
var IX={}, VOC={}, BEG={};
function index(kind){ if(IX[kind])return IX[kind]; var rows=kind==='machines'?M:O, v={};
  IX[kind]=rows.map(function(r){ var f=fieldsOf(kind,r); f.forEach(function(x){ x[1].forEach(function(w){ v[w]=1; }); }); return f; }); VOC[kind]=Object.keys(v); BEG[kind]={}; return IX[kind]; }
function begins(kind,w){ index(kind); var c=BEG[kind]; if(c[w]==null)c[w]=VOC[kind].some(function(x){ return x.lastIndexOf(w,0)===0; }); return c[w]; }   // does any word of the list begin with it
// one typed word against a row: the best of its fields (whole word 3, beginning 2, inside 1), times the field's weight; a number only against the same number;
// the inside of a word counts only where no word of the list begins so: «ion» is not «million», «conducting» is superconducting
// a word that names a country, in any of its forms, counts in names and places alone: «германии» is also germanium, and a text may mention another country
var LAND={}; function land(w){ if(LAND[w])return w; var f=forms(w); for(var i=0;i<f.length;i++)if(LAND[f[i]])return f[i]; return ''; }
Object.keys(N.cc).forEach(function(c){ words(N.cc[c].join(' ')+' '+(CCX[c]||'')).forEach(function(w){ [w].concat(forms(w)).forEach(function(x){ LAND[x]=1; }); }); });
function wscore(fields,w,inside){ var best=0, dig=/^\d+$/.test(w), place=LAND[w]; for(var i=0;i<fields.length;i++){ var wt=fields[i][0], ws=fields[i][1]; if(wt*3<=best||(place&&!fields[i][2]))continue; for(var j=0;j<ws.length;j++){ var x=ws[j], s=0;
    if(x===w)s=3; else if(dig&&/^\d+$/.test(x))continue; else if(x.length>w.length&&x.lastIndexOf(w,0)===0)s=2; else if(inside&&w.length>2&&x.indexOf(w)>0)s=1; if(s*wt>best)best=s*wt; } } return best; }
function dist(a,b,max){ var la=a.length, lb=b.length; if(Math.abs(la-lb)>max)return max+1; var p=[],q=[],r=[],i,j; for(j=0;j<=lb;j++)p[j]=j;
  for(i=1;i<=la;i++){ q=[i]; var lo=i; for(j=1;j<=lb;j++){ var c=a[i-1]===b[j-1]?0:1; q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+c); if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])q[j]=Math.min(q[j],r[j-2]+1); if(q[j]<lo)lo=q[j]; } if(lo>max)return max+1; r=p; p=q; } return p[lb]; }
function nearest(kind,w){ if(w.length<4||/^\d+$/.test(w))return null; var max=w.length<7?1:2, best=null, bd=max+1; index(kind); VOC[kind].forEach(function(x){ if(x.length<3)return; var y=x.length>w.length+max?x.slice(0,w.length):x; var d=dist(w,y,max); if(d<bd||(d===bd&&best&&x.length<best.length)){ bd=d; best=x; } }); return bd<=max?best:null; }
// the other forms of a word, tried only when no row has it as typed: a Russian word without its ending, a Hebrew one without its ending or its one-letter prefix
function forms(w){ var out=[], m; if(/^[а-я]{5,}$/.test(w)){ m=w.replace(/(?:ыми|ими|ого|его|ому|ему|ами|ями|ах|ях|ов|ев|ей|ый|ий|ой|ая|яя|ое|ее|ые|ие|ых|их|ым|им|ую|юю|ам|ям|ом|ем|[аяыиуюеоьй])$/,''); if(m!==w&&m.length>3)out.push(m); }
  else if(/^[א-ת]{4,}$/.test(w)){ var p=/^[הבלמושכ]/.test(w)?w.slice(1):''; [w.replace(/(?:ימ|ות|ית|יה|ה|ת|י)$/,''),p,p.replace(/(?:ימ|ות|ית|יה|ה|ת|י)$/,'')].forEach(function(x){ if(x.length>2&&x!==w)out.push(x); }); } return out; }
function known(kind,w){ var i=!begins(kind,w); return index(kind).some(function(f){ return wscore(f,w,i)>0; }); }
// the same keys on another keyboard: «шиь» is «ibm», «הבמ» is not a word
var KB={en:"qwertyuiop[]asdfghjkl;'zxcvbnm,.",ru:'йцукенгшщзхъфывапролджэячсмитьбю',he:"/'קראטוןםפ][שדגכעיחלךף,זסבהנמצתץ"};
function swapKeys(s,a,b){ var A=KB[a],B=KB[b],o=''; s=s.toLowerCase(); for(var i=0;i<s.length;i++){ var k=A.indexOf(s[i]); o+=k<0?s[i]:B[k]; } return o; }
// figures in the query, in the three languages: «>100», «100+», «from 50 to 200», «не менее 100 кубитов», «יותר מ-100», «since 2024», «Mar 2025»; each becomes
// [lowest, highest, what is measured]. A bare number is not one of them: it is looked for as a word
var MEAS={q:function(r){return r.q;},big:function(r){return r.big?r.big.q:null;},ms:function(r){return r.ms.length;},emp:function(r){return r.emp?r.emp[0]:null;},yr:function(r){return r.yr||null;},fy:function(r){return r.fy;},
  ym:function(r){return r.d%10000>99?Math.floor(r.d/100):null;},ymd:function(r){return r.d%100?r.d:null;}};
var MONW={}; ['jan january янв январь января январе ינואר ינו׳','feb february фев февр февраль февраля феврале פברואר פבר׳','mar march мар март марта марте מרץ מרס','apr april апр апрель апреля апреле אפריל אפר׳','may май мая мае מאי','jun june июн июнь июня июне יוני',
  'jul july июл июль июля июле יולי','aug august авг август августа августе אוגוסט אוג׳','sep sept september сен сент сентябрь сентября сентябре ספטמבר ספט׳','oct october окт октябрь октября октябре אוקטובר אוק׳','nov november ноя нояб ноябрь ноября ноябре נובמבר נוב׳','dec december дек декабрь декабря декабре דצמבר דצמ׳'].forEach(function(s,i){ s.split(' ').forEach(function(w){ MONW[w]=i+1; }); });
// the words before a number: what they ask, and 0 for an amount, 1 for an amount or a year, 2 for a year alone
var ASK=[['≥',0,'at least|no (?:fewer|less) than|not (?:fewer|less) than|min(?:imum)?(?: of)?|(?:как )?минимум|не менее(?: чем)?|не меньше(?: чем)?|не ниже|לפחות|לא פחות מ'],['≤',0,'at most|no more than|not more than|max(?:imum)?(?: of)?|максимум|не более(?: чем)?|не больше(?: чем)?|не выше|לכל היותר|לא יותר מ'],
  ['>',0,'more than|greater than|larger than|over|above|больше(?: чем)?|более(?: чем)?|свыше|выше|יותר מ|מעל(?: ל)?'],['<',0,'less than|fewer than|smaller than|under|below|меньше(?: чем)?|менее(?: чем)?|ниже|פחות מ|מתחת ל'],
  ['≥',2,'since|starting (?:from|in)|начиная с|с|со|מאז|החל מ'],['>',2,'after|later than|после|позже|אחרי'],['<',2,'before|earlier than|раньше|לפני'],['≤',2,'until|till|by|по|к'],['≥',1,'from|от|מ'],['≤',1,'up to|до|עד'],['≥',0,'>=|=>|≥'],['≤',0,'<=|=<|≤'],['>',0,'>'],['<',0,'<'],['~',0,'about|around|approximately|roughly|около|примерно|порядка|בערך|סביב|≈|~']];
var FIGR={}; function figRules(kind){ if(FIGR[kind])return FIGR[kind]; var S0='(^|[\\s(,;])', E0='(?=$|[\\s),;.])', J='[\\s\\-\\u05be]*', V='(\\d{1,3}(?:[ ,\\u00a0]\\d{3})+(?!\\d)|\\d+(?:\\.\\d+)?)([kкmм](?!\\p{L})|\\s*(?:тыс\\p{L}*\\.?|thousand|млн\\.?|million|миллион\\p{L}*|אלף|מיליון)(?!\\p{L}))?',
    W='(?:q|qubits?|кубит\\p{L}*|קיוביט\\p{L}*'+(kind==='machines'?'':'|machines?|computers?|машин\\p{L}*|компьютер\\p{L}*|מכונ\\p{L}*|מחשב\\p{L}*|employees|people|staff|сотрудник\\p{L}*|человек|людей|עובד\\p{L}*')+')(?!\\p{L})', U='(?:[\\s\\-]*('+W+'))?', R=function(x){ return new RegExp(x,'giu'); };
  return (FIGR[kind]={between:R(S0+'(?:between|между|בין)'+J+V+U+'\\s*(?:and|и|ועד|ל|ו)'+J+V+U+E0), fromto:R(S0+'(?:from|от|со|с|מ)'+J+V+U+'\\s*(?:up to|to|until|till|до|по|ועד|עד)'+J+V+U+E0), range:R(S0+V+'\\s*(?:-|–|—|\\.{2,3}|…|to|до|עד)\\s*'+V+U+E0),
    more:R(S0+V+U+'\\s*(?:\\+|or more|and more|or above|and above|and up|or later|and later|и больше|и более|или больше|или более|и выше|и позже|или позже|ומעלה|או יותר|ואילך)'+U+E0), less:R(S0+V+U+'\\s*(?:or less|or fewer|and below|and under|or earlier|и меньше|и менее|или меньше|или менее|и ниже|и раньше|ומטה|או פחות)'+E0),
    ask:ASK.map(function(x){ return [x[0],x[1],R((/^[<>=≥≤≈]/.test(x[2])?'()':S0)+'(?:'+x[2]+')'+J+V+U+E0)]; }), equal:R(S0+V+'[\\s\\-]*('+W+')'+E0), round:R(S0+'(thousand|million|тысяч\\p{L}*|миллион\\p{L}*|אלף|מיליון)[\\s\\-]+('+W+')'+E0)}); }
function figures(kind,s){ var mach=kind==='machines', F=figRules(kind), num=[], soft=false, IN=1/0, yf=mach?'yr':'fy',
    val=function(a,u){ var n=+a.replace(/[ ,\u00a0]/g,''); return !u?n:/^\s*(?:[kк]|th|т|אלף)/i.test(u)?n*1e3:n*1e6; }, yes=function(n){ return n===0||n===IN||(n%1===0&&n>=(mach?2005:1850)&&n<=2060); },
    put=function(all,lo,hi,u,time){ var f=u?(/^(?:q|кубит|קיוביט)/i.test(u)?(mach?'q':'big'):/^(?:emp|people|staff|сотр|чел|люд|עובד)/i.test(u)?'emp':'ms'):null; if(hi<lo){ var t=lo; lo=hi; hi=t; }
      if(!f&&time&&yes(lo)&&yes(hi))f=yf; else if(time===2)return all; if(!f)f=mach?'q':null; if(!f)return all; if(!u)soft=true; num.push([lo,hi,f]); return ' '; };
  // a month and its year, whole: «Mar 2025», «14 марта 2025», «2025-03», «since March 2025»
  if(mach)s=s.replace(/(^|[\s(,;])(?:(since|from|after|before|until|by|up to|с|со|от|после|до|по|к|раньше|מאז|אחרי|לפני|עד)\s+)?(?:(\d{1,2})[\s-]+)?([\p{L}׳']+)\.?,?[\s-]+(20\d\d)(?![\d-])/giu,function(all,s0,op,day,w,y){ w=w.toLowerCase().replace("'",'׳'); var m=MONW[w]||(w[0]==='ב'&&MONW[w.slice(1)]); if(!m)return all;
      op=(op||'').toLowerCase(); var v=+y*100+m, a=/^(?:since|from|с|со|от|מאז)$/.test(op)?[v,IN]:/^(?:after|после|אחרי)$/.test(op)?[v+1,IN]:/^(?:before|раньше|לפני)$/.test(op)?[0,v-1]:op?[0,v]:null; num.push(a?[a[0],a[1],'ym']:day?[v*100+ +day,v*100+ +day,'ymd']:[v,v,'ym']); return ' '; })
    .replace(/(^|[\s(,;])(20\d\d)[-/.](0[1-9]|1[0-2])(?:[-/.](\d\d))?(?=$|[\s),;])/g,function(_,s0,y,m,d){ var v=+y*100+ +m; num.push(d?[v*100+ +d,v*100+ +d,'ymd']:[v,v,'ym']); return ' '; });
  s=s.replace(F.between,function(all,s0,a,u,x,b,v,y){ return put(all,val(a,u),val(b,v),y||x,1); }).replace(F.fromto,function(all,s0,a,u,x,b,v,y){ return put(all,val(a,u),val(b,v),y||x,1); })
    .replace(F.range,function(all,s0,a,u,b,v,x){ var lo=val(a,u), hi=val(b,v); if(!x&&yes(lo)&&hi<100&&hi>lo%100&&!v)hi+=lo-lo%100; return hi<=lo?all:put(all,!u&&v?val(a,v):lo,hi,x,1); })
    .replace(F.more,function(all,s0,a,u,x,y){ return put(all,val(a,u),IN,x||y,1); }).replace(F.less,function(all,s0,a,u,x){ return put(all,0,val(a,u),x,1); });
  F.ask.forEach(function(A){ s=s.replace(A[2],function(all,s0,a,u,x){ var n=val(a,u), p=A[0]; return put(all,p==='>'?n+1:p==='≥'?n:p==='~'?Math.round(n*.85):0,p==='<'?n-1:p==='≤'?n:p==='~'?Math.round(n*1.15):IN,x,A[1]); }); });
  s=s.replace(F.round,function(all,s0,w,x){ return put(all,/^(?:т|th|אלף)/i.test(w)?1e3:1e6,IN,x,0); }).replace(F.equal,function(all,s0,a,u,x){ return put(all,val(a,u),val(a,u),x,0); });
  return {num:num,rest:s,soft:soft}; }
function said(x){ var n=function(v){ return x[2]==='yr'||x[2]==='fy'?String(v):x[2]==='ym'?fdate(v*100):x[2]==='ymd'?(v%100)+'\u00a0'+fdate(v):fmt(v); }, w={q:T('qubits','кубиты','קיוביטים'),big:T('qubits of its largest machine','кубиты крупнейшей машины','קיוביטים במכונה הגדולה'),ms:T('machines','машины','מכונות'),emp:T('staff','сотрудники','עובדים'),yr:T('year','год','שנה'),fy:T('founded','основана','הוקמה'),ym:T('date','дата','תאריך'),ymd:T('date','дата','תאריך')}[x[2]];
  return w+': \u2066'+(x[0]===x[1]?n(x[0]):x[0]===0?'≤\u00a0'+n(x[1]):x[1]===1/0?'≥\u00a0'+n(x[0]):n(x[0])+'–'+n(x[1]))+'\u2069'; }   // how a figure of the query was read, for the line over the rows
function parseQ(kind,s,plain){ var fg=plain?{num:[],rest:s,soft:false}:figures(kind,s), num=fg.num, rest=fg.rest;
  var not=[], must=[]; rest.split(/\s+/).forEach(function(w){ if(!w)return; if(w.length>1&&w[0]==='-'){ words(w).forEach(function(x){ not.push(x); }); return; } var f=spell(norm(w).replace(/[^\p{L}\p{N}]+/gu,'')); if(f)must.push(f); });
  var real=must.filter(function(w){ return !SKIP[w]; }); if(real.length||num.length)must=real; else if(must.length>1||/^(?:маши|комп|machi|compa|compu|מכונ|חבר|מחש)/.test(must[0]||''))must=[];
  must=must.map(function(w){ var l=land(w); if(l&&known(kind,l))return l; if(known(kind,w))return w; var f=forms(w); for(var i=0;i<f.length;i++)if(known(kind,f[i]))return f[i]; return w; });
  return {num:num,must:must,not:not,all:words(s).join(' '),soft:fg.soft}; }
function searchWith(kind,pq){ var ix=index(kind), rows=kind==='machines'?M:O, out={}, full=false; pq.ins=pq.must.map(function(w){ return !begins(kind,w); }); rows.forEach(function(r,i){ var s=0;
    for(var a=0;a<pq.num.length;a++){ var v=MEAS[pq.num[a][2]](r); if((v==null||v<pq.num[a][0]||v>pq.num[a][1])&&!(pq.num[a][2]==='ym'&&pq.num[a][0]===pq.num[a][1]&&r.mo.indexOf(v=pq.num[a][0])>=0))return; }
    for(var b=0;b<pq.not.length;b++)if(wscore(ix[i],pq.not[b])>0)return;
    for(var c=0;c<pq.must.length;c++){ var x=wscore(ix[i],pq.must[c],pq.ins[c]); if(!x)return; s+=x; }
    if(pq.all){ var nm=words(r.name).join(' '); if(nm===pq.all){ s+=60; full=true; } else if(nm.lastIndexOf(pq.all,0)===0)s+=30; } out[r.id]=s||1; });
  if(full){ var top=0, k=Object.keys(out); k.forEach(function(i){ if(out[i]>top)top=out[i]; }); k.forEach(function(i){ if(out[i]<top*.12)delete out[i]; }); }   // a name typed in full: rows that only mention its words somewhere are left out
  return out; }
function size(o){ return Object.keys(o).length; }
// the query's answer: {hit:{id:score}, pq, fixed:the words used instead, why:'keys'|'typo'}
var QC={}, FULL={};
function isName(kind,q){ var f=FULL[kind]; if(!f){ f=FULL[kind]={}; (kind==='machines'?M:O).forEach(function(r){ f[words(r.name).join(' ')]=1; }); } return f[words(q).join(' ')]===1; }   // «72-qubit …» typed as the whole name of a machine asks for that machine, not for a figure
function answer(kind,q){ q=q.trim(); if(!q)return null; var key=kind+'|'+q; if(QC[key])return QC[key];
  var pq=parseQ(kind,q,isName(kind,q)), hit=searchWith(kind,pq), r={hit:hit,pq:pq,fixed:null};
  if(!size(hit)&&pq.soft){ var p0=parseQ(kind,q,true), h0=searchWith(kind,p0); if(size(h0)){ r={hit:h0,pq:p0,fixed:null}; hit=h0; } }   // figures that name no unit may be a part of a name
  if(!size(hit)&&pq.must.length){
    var tries=[['ru','en'],['he','en'],['en','ru'],['en','he']];
    for(var i=0;i<tries.length&&!r.fixed;i++){ var q2=swapKeys(q,tries[i][0],tries[i][1]); if(q2===q.toLowerCase())continue; var p2=parseQ(kind,q2); if(!p2.must.length)continue; var h2=searchWith(kind,p2); if(size(h2))r={hit:h2,pq:p2,fixed:q2,why:'keys'}; }
    if(!r.fixed){ var ix=index(kind), ch=false, m2=pq.must.map(function(w){ if(known(kind,w))return w; var n=nearest(kind,w); if(n){ ch=true; return n; } return w; });
      if(ch){ var p3={num:pq.num,must:m2,not:pq.not,all:m2.join(' ')}, h3=searchWith(kind,p3); if(size(h3))r={hit:h3,pq:p3,fixed:m2.join(' '),why:'typo'}; } } }
  var ks=Object.keys(QC); if(ks.length>200)QC={}; return (QC[key]=r); }
function mark(s,pq){ s=String(s==null?'':s); if(!pq||!pq.must.length)return esc(s);   // the typed words, marked where the row prints them
  var map=[], n=''; for(var i=0;i<s.length;i++){ var x=norm(s[i]).replace(/[^\p{L}\p{N}]/gu,''); for(var j=0;j<x.length;j++){ n+=x[j]; map.push(i); } }
  var on=[]; pq.must.forEach(function(v,i){ [v].concat(/color|center|fiber|analog$/.test(v)?[v.replace('color','colour').replace('center','centre').replace('fiber','fibre').replace(/analog$/,'analogue')]:[]).forEach(function(w){ var p=n.indexOf(w);
    while(p>=0){ var st=map[p]===0||!/[\p{L}\p{N}]/u.test(s[map[p]-1]||' ')||(pq.ins&&pq.ins[i]); if(st)for(var k=map[p];k<=map[p+w.length-1];k++)on[k]=1; p=n.indexOf(w,p+(st?w.length:1)); } }); });
  var out='', open=false; for(var c=0;c<s.length;c++){ if(on[c]&&!open){ out+='<mark>'; open=true; } else if(!on[c]&&open){ out+='</mark>'; open=false; } out+=esc(s[c]); } return out+(open?'</mark>':''); }
window.__Lists={_:{norm:norm,words:words,parseQ:parseQ,answer:answer,M:M,O:O,swapKeys:swapKeys,setLang:function(l){L=l;}}};
// ---------- small parts
var UID=0;
function svg(p,f){ return '<svg class="lx-i" viewBox="0 0 16 16" width="15" height="15" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'+(f||'')+'>'+p+'</svg>'; }
var IC={find:svg('<circle cx="7" cy="7" r="4.4"/><path d="M10.4 10.4 14 14"/>'),filter:svg('<path d="M2 4h12M4.5 8h7M6.5 12h3"/>'),x:svg('<path d="m4 4 8 8M12 4l-8 8"/>'),cols:svg('<path d="M2.5 3h11v10h-11zM6.2 3v10M9.8 3v10"/>'),
  more:svg('<path d="M3.2 8h.01M8 8h.01M12.8 8h.01"/>',' style="stroke-width:2.6"'),up:svg('<path d="m4 10 4-4 4 4"/>'),down:svg('<path d="m4 6 4 4 4-4"/>'),back:svg('<path d="M10 3.5 5.5 8l4.5 4.5"/>',' data-dir'),page:svg('<path d="M9 3h4v4M13 3 7.5 8.5M7 4H3.5v8.5H12V9"/>'),
  link:svg('<path d="M6.8 9.2a2.6 2.6 0 0 0 3.7 0l2-2a2.6 2.6 0 0 0-3.7-3.7l-.9.9M9.2 6.8a2.6 2.6 0 0 0-3.7 0l-2 2a2.6 2.6 0 0 0 3.7 3.7l.9-.9"/>'),map:svg('<path d="M8 14s4.5-4.2 4.5-7.5a4.5 4.5 0 0 0-9 0C3.5 9.800 8 14 8 14z"/><circle cx="8" cy="6.500" r="1.500"/>'),save:svg('<path d="M8 2.500v7.500M5 7.300 8 10.300l3-3M3 13h10"/>'),check:svg('<path d="m3.500 8.500 3 3 6-7"/>')};
function sw(c){ return '<span class="lx-sw" style="--c:'+c+'"></span>'; }
function famTag(f){ return '<span class="lx-tag" title="'+esc(P(N.fam[f]))+'">'+sw(FAMC[f])+esc(P(N.famS[f]))+'</span>'; }
function own(t){ return t&&L==='en'?' title="'+esc(t)+'"':''; }   // the register's own words, which are English
function stTag(i,full){ return '<span class="lx-tag"'+own(full)+'><span class="lx-dot" style="--c:'+STC[i]+'"></span>'+esc(P(N.st[i]))+'</span>'; }
function b(s){ return '<bdi>'+s+'</bdi>'; }
var NIL='<span class="lx-nil">—</span>';
function qtext(q){ return q==null?T('qubits not published','число кубитов не опубликовано','מספר הקיוביטים לא פורסם'):(L==='he'&&q===1?'קיוביט אחד':fmt(q)+'\u00a0'+plural(q,['кубит','кубита','кубитов'],['qubit','qubits'],['קיוביט','קיוביטים'])); }
function mag(q){ return q?Math.max(3,Math.min(100,Math.round(100*Math.log(q)/Math.log(1e6)))):0; }
function bar(parts,total,cls){ return '<span class="lx-bar '+(cls||'')+'" aria-hidden="true">'+parts.map(function(p){ return p[0]?'<i style="--c:'+p[1]+';flex-grow:'+p[0]+'"></i>':''; }).join('')+'</span>'; }
function X(v){ return Array.isArray(v)?P(v):v; }
function placeOf(r){ return [X(r.city),r.cc.map(function(c){return P(N.cc[c]);}).join(' / ')].filter(Boolean).join(', '); }
function usd(a){ if(!a)return null; if(a[1]==='USD')return a[0]; var x=(N.usd||{})[a[1]]; return x?a[0]*x:null; }
function asof(a){ return a&&a[2]?T('as of ','на ','נכון ל-')+a[2]:''; }
function scopeOf(r){ return r.firm?(r.ms.length||r.cs.length?'company':'supplier'):'lab'; }
var DECN={none:['no decoder named','декодер не назван','לא צוין מפענח'],planned:['planned','планируется','מתוכנן'],offline:['after the run','после прогона','אחרי הריצה'],'real-time-throughput':['in real time, without feedback','в реальном времени, без обратной связи','בזמן אמת, ללא משוב'],'feed-forward':['in real time, with feedback','в реальном времени, с обратной связью','בזמן אמת, עם משוב']};
// ---------- columns: title, what it means, the value sorted by (v), the value exported (x), the cell (h); num = figures, aligned to the end
function atLine(r,pq){ var o=r.at&&OB[r.at[0]]; return o?'<small>'+T('at ','на площадке: ','באתר: ')+orgLink(o.id,o.name,pq)+'</small>':''; }   // the centre that runs a machine of another maker
function codeName(c){ return P(N.code[c])||c; }
function orgLink(id,name,pq){ return id?'<a class="lx-o" href="'+esc(HREF('companies',id))+'" data-open="'+esc(id)+'" data-kind="companies">'+b(mark(name,pq))+'</a>':b(mark(name,pq)); }
var HREF=function(kind,id){ return (kind==='machines'?'machine/':'organisation/')+id+'.html'; };
function nameLink(kind,r,pq){ return '<a class="lx-n" href="'+esc(HREF(kind,r.id))+'" data-k="r-'+esc(r.id)+'" data-open="'+esc(r.id)+'" data-kind="'+kind+'">'+b(mark(r.name,pq))+'</a>'; }
var COLS={machines:{
  name:{t:['Machine','Машина','מכונה'],fix:1,v:function(r){return r.name;},h:function(r,pq,cs,own){ return nameLink('machines',r,pq)+((cs&&cs.indexOf('org')>=0)||(own&&OB[r.os]&&OB[r.os].name===r.org)?'':'<small>'+orgLink(r.os,r.org,pq)+'</small>'+atLine(r,pq)); }},
  org:{t:['Builder','Создатель','הבונה'],tip:['the company, laboratory or university that built it','компания, лаборатория или университет, которые её построили','החברה, המעבדה או האוניברסיטה שבנתה אותה'],v:function(r){return r.org;},h:function(r,pq){ return orgLink(r.os,r.org,pq)+atLine(r,pq); }},
  fam:{t:['Qubit type','Тип кубитов','סוג הקיוביט'],v:function(r){return P(N.fam[r.fam]);},x:function(r){return N.fam[r.fam][0];},h:function(r){ return famTag(r.fam); }},
  st:{t:['Status','Статус','סטטוס'],tip:['in operation: installed and running; demonstrated: shown in a laboratory or a paper; announced and planned: not yet shown','в эксплуатации: установлена и работает; продемонстрирована: показана в лаборатории или статье; анонсирована и запланирована: ещё не показана','בהפעלה: מותקנת ופועלת; הודגמה: הוצגה במעבדה או במאמר; הוכרזה ומתוכננת: טרם הוצגה'],v:function(r){return r.st;},x:function(r){return ST[r.st];},h:function(r){ return stTag(r.st,r.stt); }},
  q:{t:['Qubits','Кубиты','קיוביטים'],tip:['physical qubits of one machine, as published; the bar is on a logarithmic scale up to a million','физические кубиты одной машины, как опубликовано; полоска в логарифмическом масштабе до миллиона','קיוביטים פיזיים במכונה אחת, כפי שפורסם; הפס בסולם לוגריתמי עד מיליון'],num:1,desc:1,v:function(r){return r.q;},h:function(r){ return r.q==null?NIL:'<span class="lx-q0">'+fmt(r.q)+'</span><i class="lx-mag" style="--w:'+mag(r.q)+'%;--c:'+FAMC[r.fam]+'"></i>'; }},
  e2:{t:['2Q error','Ошибка 2Q','שגיאת 2Q'],tip:['error of a two-qubit gate: the median or mean over the device by a named protocol; empty where the Atlas ranks no figure; * is a figure of the builder alone','ошибка двухкубитного вентиля: медиана или среднее по устройству по названному протоколу; пусто, где Атлас не ранжирует цифру; * отмечает цифру самого создателя','שגיאת שער דו-קיוביטי: חציון או ממוצע על פני ההתקן לפי פרוטוקול נקוב; ריק במקום שהאטלס אינו מדרג נתון; * מסמן נתון של הבונה בלבד'],num:1,v:function(r){return r.e2;},h:function(r){ return r.e2==null?NIL:'<span class="lx-q0" dir="ltr">'+ferr(r.e2)+(r.e2c?'*':'')+'</span>'; }},
  acc:{t:['Access','Доступ','גישה'],v:function(r){return r.acc[0]==='unknown'?null:Object.keys(N.acc).indexOf(r.acc[0]);},x:function(r){return r.acct;},h:function(r){ return '<span title="'+esc(L==='en'?r.acct:r.acc.map(function(a){return P(N.acc[a][1]);}).join('; '))+'">'+esc(r.acc.map(function(a){return P(N.acc[a][0]);}).join(', '))+'</span>'; }},
  cc:{t:['Country','Страна','מדינה'],v:function(r){return r.cc.length?P(N.cc[r.cc[0]]):null;},x:function(r){return r.cc.join('/');},h:function(r){ return esc(r.cc.map(function(c){return P(N.cc[c]);}).join(' / '))||NIL; }},
  d:{t:['Date','Дата','תאריך'],tip:['the date the status rests on: launch, demonstration or announcement; for a plan, its target where the register names one','дата, на которой держится статус: запуск, демонстрация или объявление; у плана его срок, если реестр его называет','התאריך שעליו נשען הסטטוס: השקה, הדגמה או הכרזה; בתוכנית, מועד היעד אם המרשם נוקב בו'],num:1,desc:1,v:function(r){return r.d||null;},x:function(r){return r.dt;},h:function(r){ return '<span'+own(r.dt)+'>'+fdate(r.d)+'</span>'; }},
  arch:{t:['Architecture','Архитектура','ארכיטקטורה'],v:function(r){return N.arch[r.arch]?P(N.arch[r.arch][1]):null;},x:function(r){return r.arch;},h:function(r){ return N.arch[r.arch]?esc(P(N.arch[r.arch][1])):NIL; }},
  codes:{t:['Codes run','Запущенные коды','קודים שהורצו'],tip:['error-correcting codes run on a device of this machine','коды коррекции ошибок, запущенные на устройстве этой машины','קודים לתיקון שגיאות שהורצו על התקן של המכונה'],desc:1,v:function(r){return r.codes.length||null;},x:function(r){return r.codes.join('; ');},h:function(r,pq){ return r.codes.length?'<span class="lx-clip">'+r.codes.map(function(c){ return b(mark(codeName(c),pq)); }).join(', ')+'</span>':NIL; }},
  dec:{t:['Decoding','Декодирование','פענוח'],tip:['when the errors were decoded','когда декодировались ошибки','מתי פוענחו השגיאות'],desc:1,v:function(r){ var i=['none','planned','offline','real-time-throughput','feed-forward'].indexOf(r.dec); return i<1?null:i; },x:function(r){return r.dec;},h:function(r){ return r.dec==='none'?NIL:esc(P(DECN[r.dec])); }},
  ev:{t:['Verified','Проверено','מאומת'],tip:['cells of the machine’s row in the register confirmed at their sources, of all its cells','ячейки строки машины в реестре, подтверждённые по источникам, из всех её ячеек','תאים בשורת המכונה במרשם שאומתו במקורותיהם, מתוך כל תאיה'],num:1,desc:1,v:function(r){return r.ev[1]?r.ev[0]/r.ev[1]:null;},x:function(r){return r.ev[0]+'/'+r.ev[1];},h:function(r){ return '<span class="lx-q0" dir="ltr">'+r.ev[0]+'/'+r.ev[1]+'</span>'; }},
  u:{t:['Built','Построено','נבנו'],tip:['how many copies were built, as far as the sources show','сколько экземпляров построено, насколько видно из источников','כמה עותקים נבנו, ככל שעולה מן המקורות'],num:1,desc:1,v:function(r){ var m=/\d+/.exec(r.u); return m?+m[0]:null; },x:function(r){return r.u;},h:function(r){ return /\d/.test(r.u)?'<span dir="ltr">'+esc((/[≥~]?\s*\d+/.exec(r.u)||[r.u])[0])+'</span>':NIL; }},
  rec:{t:['Records','Рекорды','שיאים'],tip:['records of the Atlas’s tables set on this machine','рекорды таблиц Атласа, поставленные на этой машине','שיאים בטבלאות האטלס שנקבעו במכונה זו'],num:1,desc:1,v:function(r){return r.rec||null;},h:function(r){ return r.rec?fmt(r.rec):NIL; }}
},companies:{
  name:{t:['Company','Компания','חברה'],fix:1,v:function(r){return r.name;},h:function(r,pq){ return nameLink('companies',r,pq)+'<small>'+esc([r.lst.length?r.lst.join(', '):P(N.kind[r.kind])].concat(r.par?[X(r.par)]:[]).join(' · '))+'</small>'; }},
  ms:{t:['Machines','Машины','מכונות'],tip:['machines of the Atlas built by it; the bar shows their status','машины Атласа, построенные ею; полоска показывает их статус','מכונות האטלס שבנתה; הפס מראה את הסטטוס שלהן'],num:1,desc:1,v:function(r){return r.ms.length||null;},x:function(r){return r.ms.length;},h:function(r){ var t=r.by.map(function(n,i){return n?P(N.st[i])+': '+n:'';}).filter(Boolean).join(', '); return r.ms.length?'<span class="lx-q0" title="'+esc(t)+'">'+r.ms.length+'</span>'+bar(r.by.map(function(n,i){return [n,STC[i]];}),r.ms.length,'lx-mini'):(r.cs.length?'<span class="lx-sub" title="'+esc(T('built with others','построены вместе с другими','נבנו עם אחרים'))+'">+'+r.cs.length+'</span>':r.host?'<span class="lx-sub" title="'+esc(T('machines of others on its site','чужие машины на её площадке','מכונות של אחרים באתר שלה'))+'">'+T('hosts ','на площадке ','מארחת ')+r.host+'</span>':NIL); }},
  fam:{t:['Qubit types','Типы кубитов','סוגי קיוביטים'],v:function(r){return r.fam.length?P(N.fam[r.fam[0]]):null;},x:function(r){return r.fam.map(function(f){return N.fam[f][0];}).join('; ');},h:function(r){ return r.fam.map(famTag).join(' ')||NIL; }},
  big:{t:['Largest built','Крупнейшая','הגדולה שנבנתה'],tip:['the machine with the most physical qubits among those in operation or demonstrated','машина с наибольшим числом физических кубитов среди работающих и продемонстрированных','המכונה בעלת מספר הקיוביטים הפיזיים הגדול ביותר מבין הפועלות והמודגמות'],desc:1,v:function(r){return r.big?r.big.q:null;},x:function(r){return r.big?r.big.name+' ('+r.big.q+')':'';},h:function(r){ return r.big?'<a class="lx-o" href="'+esc(HREF('machines',r.big.id))+'" data-open="'+esc(r.big.id)+'" data-kind="machines">'+b(esc(r.big.name))+'</a> <span class="lx-sub">'+qtext(r.big.q)+'</span>':NIL; }},
  place:{t:['Head office','Штаб-квартира','מטה'],v:function(r){return r.cc.length?P(N.cc[r.cc[0]])+' '+X(r.city):null;},x:function(r){return (Array.isArray(r.city)?r.city[0]:r.city)+', '+r.cc.map(function(c){return N.cc[c][0];}).join('/');},h:function(r,pq){ var p=placeOf(r); return p?mark(p,pq):NIL; }},
  fy:{t:['Founded','Основана','הוקמה'],num:1,desc:1,v:function(r){return r.fy;},h:function(r){ return r.fy||NIL; }},
  emp:{t:['Staff','Сотрудники','עובדים'],num:1,desc:1,v:function(r){return r.emp?r.emp[0]:null;},x:function(r){return r.emp?r.emp[0]:'';},h:function(r){ return r.emp?'<span title="'+esc(asof(r.emp))+'">'+fmt(r.emp[0])+(r.emp[3]?'+':'')+'</span>':NIL; }},
  fund:{t:['Raised','Привлекла','גייסה'],tip:['money raised from investors in total, as the company or its filings state; figures in other currencies are ordered by their value in dollars','всего привлечено от инвесторов, по словам компании или её отчётности; суммы в других валютах стоят по порядку их стоимости в долларах','סך הכספים שגויסו ממשקיעים, לפי החברה או דיווחיה; סכומים במטבעות אחרים מסודרים לפי ערכם בדולרים'],num:1,desc:1,v:function(r){return usd(r.fund);},x:function(r){return r.fund?r.fund[0]+' '+r.fund[1]:'';},h:function(r){ return r.fund?'<span title="'+esc(asof(r.fund))+'">'+money(r.fund)+'</span>':NIL; }},
  rev:{t:['Revenue','Выручка','הכנסות'],num:1,desc:1,v:function(r){return usd(r.rev);},x:function(r){return r.rev?r.rev[0]+' '+r.rev[1]:'';},h:function(r){ return r.rev?'<span title="'+esc(asof(r.rev))+'">'+money(r.rev)+'</span>':NIL; }},
  up:{t:['Latest event','Последнее событие','האירוע האחרון'],desc:1,v:function(r){return r.up?isoKey(r.up[0]):null;},x:function(r){return r.up?r.up[0]+': '+r.up[1][0]:'';},h:function(r){ return r.up?'<span class="lx-ev"><span class="lx-sub">'+fdate(isoKey(r.up[0]))+'</span> '+esc(P(r.up[1]))+'</span>':NIL; }},
  kind:{t:['Kind','Вид','סוג'],v:function(r){return KORD.indexOf(r.kind);},x:function(r){return N.kind[r.kind][0];},h:function(r){ return esc(P(N.kind[r.kind])); }},
  ceo:{t:['Chief executive','Руководитель','מנכ״ל'],v:function(r){return r.ceo||null;},h:function(r,pq){ return r.ceo?b(mark(r.ceo,pq)):NIL; }},
  acc:{t:['Access to its machines','Доступ к её машинам','גישה למכונותיה'],v:function(r){return r.acc.length?Object.keys(N.acc).indexOf(r.acc[0]):null;},x:function(r){return r.acc.join('; ');},h:function(r){ return esc(Object.keys(N.acc).filter(function(a){return r.acc.indexOf(a)>=0;}).map(function(a){return P(N.acc[a][0]);}).join(', '))||NIL; }},
  arch:{t:['Architectures','Архитектуры','ארכיטקטורות'],v:function(r){return r.arch.length||null;},desc:1,x:function(r){return r.arch.join('; ');},h:function(r){ return esc(r.arch.map(function(a){return N.arch[a]?P(N.arch[a][1]):a;}).join(', '))||NIL; }},
  nb:{t:['In briefs','В обзорах','בסקירות'],tip:['technology and architecture briefs of the Atlas that name it','обзоры технологий и архитектур Атласа, где она названа','סקירות הטכנולוגיות והארכיטקטורות באטלס שמזכירות אותה'],num:1,desc:1,v:function(r){return r.nb||null;},h:function(r){ return r.nb?fmt(r.nb):NIL; }}
}};
// which columns stand in a table of a given width: in this order, while they fit (the second figure is the width a column asks for)
var SHOW={machines:[['name',250],['fam',132],['st',152],['q',78],['d',82],['acc',114],['cc',112],['e2',94],['arch',190],['codes',180],['rec',84]],companies:[['name',214],['ms',112],['fam',146],['place',140],['big',170],['fy',78],['fund',88],['emp',84],['up',250],['ceo',140],['acc',150]]};
var FULL={}; function full(kind,c){ var k=kind+c; if(FULL[k]==null)FULL[k]=(kind==='machines'?M:O).some(function(r){ var v=COLS[kind][c].v(r); return v!=null&&v!==''; }); return FULL[k]; }
var DEFSORT={machines:'st',companies:'name'};
var GROUPS={machines:['status','type','company','country','year','arch'],companies:['kind','type','country','founded']};
// ---------- facets: what the rows can be narrowed by
function fbin(y){ return y==null?'none':y<2000?'1':y<2010?'2000':y<2015?'2010':y<2020?'2015':'2020'; }
function fbinName(v){ return v==='none'?T('not found','не найдено','לא נמצא'):v==='1'?T('before 2000','до 2000','לפני 2000'):v==='2020'?T('since 2020','с 2020','מאז 2020'):{2000:'2000–2009',2010:'2010–2014',2015:'2015–2019'}[v]; }
var UB=[0,1e7,5e7,2e8,1e9];
function ubin(a){ var n=usd(a); if(n==null)return 'none'; for(var i=UB.length-1;i>=0;i--)if(n>=UB[i])return String(UB[i]); }
function ubinName(v){ if(v==='none')return T('not found','не найдено','לא נמצא'); var i=UB.indexOf(+v), m=function(n){return money([n,'USD']);}; return i===0?T('under ','до ','עד ')+m(UB[1]):i===UB.length-1?T('over ','более ','מעל ')+m(UB[i]):m(UB[i])+' – '+m(UB[i+1]); }
var HAS={code:['ran an error-correcting code','запускала код коррекции ошибок','הריצה קוד לתיקון שגיאות'],rt:['decoded in real time','декодирование в реальном времени','פענוח בזמן אמת'],e2:['two-qubit error ranked','ошибка 2Q в рейтинге','שגיאת 2Q מדורגת'],rec:['holds a record','есть рекорд','מחזיקה בשיא'],
  multi:['two or more machines in operation','две или больше машин в эксплуатации','שתי מכונות או יותר בהפעלה'],plan:['announced or planned a machine','анонсировала или планирует машину','הכריזה על מכונה או מתכננת אחת'],host:['hosts machines of others','размещает чужие машины','מארחת מכונות של אחרים']};
function keys(o){ return Object.keys(o); }
var FACETS={machines:[
  {id:'status',t:['Status','Статус','סטטוס'],of:function(r){return [ST[r.st]];},n:function(v){return P(N.st[ST.indexOf(v)]);},order:ST,pre:function(v){return '<span class="lx-dot" style="--c:'+STC[ST.indexOf(v)]+'"></span>';}},
  {id:'type',t:['Qubit type','Тип кубитов','סוג הקיוביט'],of:function(r){return [r.fam];},n:function(v){return P(N.fam[v]);},pre:function(v){return sw(FAMC[v]);}},
  {id:'access',t:['Access','Доступ','גישה'],of:function(r){return r.acc;},n:function(v){return P(N.acc[v][0]);},tip:function(v){return P(N.acc[v][1]);},order:keys(N.acc)},
  {id:'qubits',t:['Qubits','Кубиты','קיוביטים'],of:function(r){return [qbin(r.q)];},n:qlab,order:QB.slice(0,-1).map(String).concat('none'),all:1},
  {id:'company',t:['Builder','Создатель','הבונה'],of:function(r){return [r.os];},n:function(v){return OB[v]?OB[v].name:v;},find:1},
  {id:'country',t:['Country','Страна','מדינה'],of:function(r){return r.cc;},n:function(v){return P(N.cc[v]);},find:1},
  {id:'year',t:['Year','Год','שנה'],tip0:['the year of the date in the table','год даты из таблицы','השנה של התאריך בטבלה'],of:function(r){return [r.yr?String(r.yr):'none'];},n:function(v){return v==='none'?T('not stated','не указан','לא צוין'):v;},order:'desc'},
  {id:'has',t:['Results','Результаты','תוצאות'],every:1,of:function(r){ var h=[]; if(r.codes.length)h.push('code'); if(r.dec==='feed-forward'||r.dec==='real-time-throughput')h.push('rt'); if(r.e2!=null)h.push('e2'); if(r.rec)h.push('rec'); return h; },n:function(v){return P(HAS[v]);},order:['code','rt','e2','rec']},
  {id:'arch',t:['Architecture','Архитектура','ארכיטקטורה'],of:function(r){return [r.arch];},n:function(v){return N.arch[v]?P(N.arch[v][1]):v;},find:1,shut:1}
],companies:[
  {id:'type',t:['Qubit type','Тип кубитов','סוג הקיוביט'],of:function(r){return r.fam;},n:function(v){return P(N.fam[v]);},pre:function(v){return sw(FAMC[v]);}},
  {id:'kind',t:['Kind','Вид','סוג'],of:function(r){return [r.kind];},n:function(v){return P(N.kind[v]);},order:KORD},
  {id:'status',t:['Its machines','Её машины','המכונות שלה'],tip0:['companies with at least one machine of this status','компании, у которых есть хотя бы одна машина с этим статусом','חברות שיש להן לפחות מכונה אחת בסטטוס זה'],of:function(r){return ST.filter(function(_,i){return r.by[i];});},n:function(v){return P(N.st[ST.indexOf(v)]);},order:ST,pre:function(v){return '<span class="lx-dot" style="--c:'+STC[ST.indexOf(v)]+'"></span>';}},
  {id:'access',t:['Access to its machines','Доступ к её машинам','גישה למכונותיה'],of:function(r){return r.acc;},n:function(v){return P(N.acc[v][0]);},tip:function(v){return P(N.acc[v][1]);},order:keys(N.acc)},
  {id:'country',t:['Country','Страна','מדינה'],of:function(r){return r.cc;},n:function(v){return P(N.cc[v]);},find:1},
  {id:'founded',t:['Founded','Основана','הוקמה'],of:function(r){return [fbin(r.fy)];},n:fbinName,order:['2020','2015','2010','2000','1','none']},
  {id:'raised',t:['Raised','Привлекла','גייסה'],of:function(r){return [ubin(r.fund)];},n:ubinName,order:UB.map(String).reverse().concat('none')},
  {id:'has',t:['Results','Результаты','תוצאות'],every:1,of:function(r){ var h=[]; if(r.by[0]>1)h.push('multi'); if(r.ms.some(function(m){return m.codes.length;}))h.push('code'); if(r.ms.some(function(m){return m.dec==='feed-forward'||m.dec==='real-time-throughput';}))h.push('rt'); if(r.by[2]||r.by[3])h.push('plan'); if(r.host)h.push('host'); return h; },n:function(v){return P(HAS[v]);},order:['multi','code','rt','plan','host']},
  {id:'arch',t:['Architecture','Архитектура','ארכיטקטורה'],of:function(r){return r.arch;},n:function(v){return N.arch[v]?P(N.arch[v][1]):v;},find:1,shut:1}
]};
var FX={}; keys(FACETS).forEach(function(k){ FX[k]={}; FACETS[k].forEach(function(f){ FX[k][f.id]=f; }); });
var YNOW=String(M.reduce(function(a,r){ return r.st<2&&r.yr>a?r.yr:a; },0));   // the newest year with a machine in operation or demonstrated
var PRE={machines:[
  {t:['In operation','В эксплуатации','בהפעלה'],f:{status:['deployed']}},{t:['In the cloud','В облаке','בענן'],f:{access:['cloud']}},
  {t:['100 qubits and more','От 100 кубитов','מ-100 קיוביטים'],f:{qubits:['100','200','500','1000','5000','100000']}},
  {t:['Ran error-correcting codes','Запускали коды коррекции','הריצו קודים לתיקון שגיאות'],f:{has:['code']}},{t:['Decoded in real time','Декодирование в реальном времени','פענוח בזמן אמת'],f:{has:['rt']}},
  {t:['New in '+YNOW,'Новые в '+YNOW,'חדשות ב-'+YNOW],f:{status:['deployed','demonstrated'],year:[YNOW]}},{t:['Announced and planned','Анонсы и планы','הכרזות ותוכניות'],f:{status:['announced','planned']}}],
 companies:[
  {t:['On a stock exchange','На бирже','בבורסה'],f:{kind:['public']}},{t:['Machines in the cloud','Машины в облаке','מכונות בענן'],f:{access:['cloud']}},
  {t:['Several machines in operation','Несколько работающих машин','כמה מכונות בהפעלה'],f:{has:['multi']}},{t:['Ran error-correcting codes','Запускали коды коррекции','הריצו קודים לתיקון שגיאות'],f:{has:['code']}},
  {t:['Founded since 2020','Основаны с 2020','הוקמו מאז 2020'],f:{founded:['2020']}}]};
var SCOPES=[['company',['Companies','Компании','חברות']],['supplier',['Suppliers','Поставщики','ספקים']],['lab',['Laboratories and universities','Лаборатории и университеты','מעבדות ואוניברסיטאות']],['all',['All','Все','הכול']]];
// ---------- the state of one list, and its address (the part after #machines: or #companies:)
function fresh(kind){ return {kind:kind,q:'',f:{},scope:'company',sort:'',group:'',view:'table',cols:null,open:'',cmp:[],cmpOn:false,all:false,shut:{},fq:{},long:{},folded:{}}; }
function enc(s){ var p=[], list=function(a){return a.map(encodeURIComponent).join(',');};
  if(s.q)p.push('q='+encodeURIComponent(s.q)); if(s.kind==='companies'&&s.scope!=='company')p.push('scope='+s.scope);
  FACETS[s.kind].forEach(function(F){ var v=s.f[F.id]; if(v&&v.length)p.push(F.id+'='+list(v)); });
  if(s.sort)p.push('sort='+s.sort); if(s.group)p.push('group='+s.group); if(s.view!=='table')p.push('view='+s.view); if(s.cols)p.push('cols='+list(s.cols));
  if(s.cmp.length)p.push('compare='+list(s.cmp)+(s.cmpOn?'&show=compare':'')); if(s.open)p.push('open='+(s.openKind&&s.openKind!==s.kind?s.openKind+'~':'')+encodeURIComponent(s.open)); return p.join('&'); }
var DOM={}; function inUse(kind,id,v){ var key=kind+id, d=DOM[key]; if(!d){ d=DOM[key]={}; (kind==='machines'?M:O).forEach(function(r){ FX[kind][id].of(r).forEach(function(x){ d[x]=1; }); }); } return d[v]===1; }
function may(kind,id,v){ var F=FX[kind][id], in1=function(x){ return Object.prototype.hasOwnProperty.call(x||{},v); }; return inUse(kind,id,v)||(Array.isArray(F.order)&&F.order.indexOf(v)>=0)||(id==='type'&&in1(N.fam))||(id==='country'&&in1(N.cc))||(id==='company'&&in1(OB))||(id==='arch'&&in1(N.arch))||(id==='year'&&/^(?:19|20)\d\d$/.test(v)); }   // a value of an address that the filter does not know is left out; one that no row has today stays, and the list says that it is empty
function dec(kind,str){ var s=fresh(kind), un=function(v){ try{ return decodeURIComponent(v.replace(/\+/g,' ')); }catch(e){ return ''; } }, get=kind==='machines'?MB:OB;
  String(str||'').split('&').forEach(function(x){ var i=x.indexOf('='); if(i<1)return; var k=x.slice(0,i), v=x.slice(i+1), a=v.split(',').map(un).filter(Boolean);
    if(k==='q')s.q=un(v).slice(0,200); else if(k==='scope'&&SCOPES.some(function(c){return c[0]===v;}))s.scope=v; else if(FX[kind][k]){ a=a.filter(function(c){return may(kind,k,c);}); if(a.length)s.f[k]=a; }
    else if(k==='sort'&&COLS[kind][v.replace(/^-/,'')])s.sort=v; else if(k==='group'&&GROUPS[kind].indexOf(v)>=0)s.group=v; else if(k==='view'&&v==='tiles')s.view=v;
    else if(k==='cols'){ a=a.filter(function(c){return COLS[kind][c];}); if(a.length)s.cols=a; } else if(k==='compare')s.cmp=a.filter(function(c){return get[c];}).slice(0,PICK); else if(k==='show')s.cmpOn=v==='compare';
    else if(k==='open'){ var t=v.split('~'), ok=t.length>1&&(t[0]==='machines'||t[0]==='companies')?t[0]:kind, id=un(t[t.length-1]); if((ok==='machines'?MB:OB)[id]){ s.open=id; s.openKind=ok; } } }); if(s.cmp.length<2)s.cmpOn=false; return s; }
// ---------- the rows of a state
var coll={}; function collator(){ return coll[L]||(coll[L]=new Intl.Collator(L,{numeric:true,sensitivity:'base'})); }
function passes(s,r,skip){ for(var i=0,F;i<FACETS[s.kind].length;i++){ F=FACETS[s.kind][i]; var w=s.f[F.id]; if(F.id===skip||!w||!w.length)continue; var v=F.of(r), has=function(x){return v.indexOf(x)>=0;}; if(!(F.every?w.every(has):w.some(has)))return false; } return true; }
function order(s,rows,a){ var c=collator(), C=COLS[s.kind], key=s.sort.replace(/^-/,''), neg=s.sort[0]==='-', nm=function(x,y){return c.compare(x.name,y.name);};
  if(!key&&a){ return rows.sort(function(x,y){ return a.hit[y.id]-a.hit[x.id]||(s.kind==='machines'?x.st-y.st:y.ms.length-x.ms.length)||nm(x,y); }); }
  if(!key&&s.kind==='machines')return rows.sort(function(x,y){ return x.st-y.st||y.d-x.d||nm(x,y); });
  if(!key)return rows.sort(nm);
  return rows.sort(function(x,y){ var p=C[key].v(x), q=C[key].v(y), e=p==null||p==='', g=q==null||q===''; if(e||g)return e&&g?nm(x,y):e?1:-1; var d=typeof p==='number'?p-q:c.compare(p,q); return (neg?-d:d)||(key==='st'?y.d-x.d:0)||nm(x,y); }); }
function result(s){ var a=answer(s.kind,s.q), all=s.kind==='machines'?M:O; var hit=all.filter(function(r){return !a||a.hit[r.id];}), base=s.kind==='machines'||s.scope==='all'?hit:hit.filter(function(r){return scopeOf(r)===s.scope;});
  var rows=order(s,base.filter(function(r){return passes(s,r);}),a); return {a:a,pq:a&&a.pq,hit:hit,base:base,rows:rows}; }
function tally(s,F,base){ var n={}; base.forEach(function(r){ if(passes(s,r,F.every?null:F.id))F.of(r).forEach(function(v){ n[v]=(n[v]||0)+1; }); }); (s.f[F.id]||[]).forEach(function(v){ if(!n[v])n[v]=0; }); return n; }
function ordered(F,n){ var v=keys(n), c=collator(); if(F.order==='desc')return v.sort(function(x,y){ return x==='none'?1:y==='none'?-1:y<x?-1:1; }); if(F.order)return F.order.filter(function(x){return n[x]!=null;}); return v.sort(function(x,y){ return n[y]-n[x]||c.compare(F.n(x),F.n(y)); }); }
// ---------- the component
function mount(root,opts){
  var o=opts||{}, st={machines:fresh('machines'),companies:fresh('companies')}, k=o.kind||'machines', R=null, size='', uid='lx'+(++UID), E={}, pages={}, trail=[], lay=[], depth=0, lastRow='', typing=0;
  if(o.href)HREF=o.href;
  root.classList.add('lx'); if(o.page)root.classList.add('lx-page');
  function S(){ return st[k]; }
  function Q(sel,all){ return all?Array.prototype.slice.call(root.querySelectorAll(sel)):root.querySelector(sel); }
  function row(kind,id){ return (kind==='machines'?MB:OB)[id]; }
  function fits(s){ var w=root.clientWidth-(PL.fac?250:0)-26, got=['name']; SHOW[s.kind].forEach(function(c,i){ if(!full(s.kind,c[0]))return; w-=c[1]; if(i&&(w>=0||i<4))got.push(c[0]); }); return keys(COLS[s.kind]).filter(function(c){return got.indexOf(c)>=0;}); }
  function colsOf(s){ var C=COLS[s.kind], v=s.cols?s.cols.filter(function(c){return C[c];}):fits(s); if(v[0]!=='name')v=['name'].concat(v.filter(function(c){return c!=='name';})); return v; }
  function noun(s,n){ return s.kind==='machines'?nMach(n):nOrg(n,s.scope!=='company'&&s.scope!=='supplier'); }
  function ofTotal(s,n,t){ if(n===t)return noun(s,n); if(L==='he')return fmt(n)+' מתוך '+noun(s,t); if(L==='ru')return fmt(n)+' из '+fmt(t)+' '+noun(s,t).replace(/^\S+\s/,'').replace(/^машина$/,'машины').replace(/^компания$/,'компании').replace(/^организация$/,'организации').replace(/^машины$/,'машин').replace(/^компании$/,'компаний').replace(/^организации$/,'организаций'); return fmt(n)+' of '+noun(s,t); }
  // ---- the frame: everything that stays while the rows change (the search field is never drawn again while one types)
  function frame(){ var s=S(), m=s.kind==='machines', fid=uid+'-f', cid=uid+'-c';
    root.setAttribute('lang',L); root.dataset.kind=s.kind;
    root.innerHTML='<div class="lx-top"><div class="lx-r1">'+
      '<form class="lx-q" role="search">'+IC.find+'<input type="search" id="'+uid+'-q" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-controls="'+uid+'-r" aria-label="'+esc(m?T('Search the machines','Поиск по машинам','חיפוש במכונות'):T('Search the companies','Поиск по компаниям','חיפוש בחברות'))+'" placeholder="'+esc(m?T('Name, builder, country, code, >100 qubits','Название, создатель, страна, код, >100 кубитов','שם, בונה, מדינה, קוד, \u2066>100\u2069 קיוביטים'):T('Name, country, city, machine, person','Название, страна, город, машина, человек','שם, מדינה, עיר, מכונה, אדם'))+'"><button type="button" class="lx-clr" data-act="clear" hidden aria-label="'+esc(T('clear the search','очистить поиск','ניקוי החיפוש'))+'">'+IC.x+'</button></form>'+
      '<button type="button" class="lx-b lx-fb" data-act="facets" aria-controls="'+fid+'">'+IC.filter+'<span>'+T('Filters','Фильтры','סינון')+'</span><b hidden></b></button>'+
      '</div><div class="lx-scope" role="group" aria-label="'+esc(T('Which organisations','Какие организации','אילו ארגונים'))+'"></div><div class="lx-hints"></div><div class="lx-act"></div></div>'+
      '<div class="lx-mid"><div class="lx-fac" id="'+fid+'" role="group" aria-label="'+esc(T('Filters','Фильтры','סינון'))+'"></div>'+
      '<div class="lx-res" id="'+uid+'-r"><div class="lx-sum"><p role="status" aria-live="polite"></p><div class="lx-ctl">'+
      '<label class="lx-sel"><span>'+T('Sort','Порядок','מיון')+'</span><select data-set="sort"></select></label>'+
      '<label class="lx-sel lx-grp"><span>'+T('Group','Группы','קיבוץ')+'</span><select data-set="group"></select></label>'+
      '<div class="lx-seg" role="group" aria-label="'+esc(T('View','Вид','תצוגה'))+'"><button type="button" data-view="table">'+T('Table','Таблица','טבלה')+'</button><button type="button" data-view="tiles">'+T('Cards','Карточки','כרטיסים')+'</button></div>'+
      '<details class="lx-menu lx-colm"><summary class="lx-b">'+IC.cols+'<span>'+T('Columns','Столбцы','עמודות')+'</span></summary><div class="lx-pop"></div></details>'+
      '<details class="lx-menu lx-mm"><summary class="lx-b" aria-label="'+esc(T('More','Ещё','עוד'))+'" title="'+esc(T('More','Ещё','עוד'))+'">'+IC.more+'</summary><div class="lx-pop"><button type="button" data-act="link">'+IC.link+T('Copy a link to this view','Скопировать ссылку на этот вид','העתקת קישור לתצוגה זו')+'</button><button type="button" data-act="csv">'+IC.save+T('Save these rows as CSV','Сохранить эти строки в CSV','שמירת השורות כ-CSV')+'</button><button type="button" data-act="json">'+IC.save+T('Save these rows as JSON','Сохранить эти строки в JSON','שמירת השורות כ-JSON')+'</button></div></details>'+
      '</div></div><div class="lx-dist"></div><div class="lx-body" tabindex="-1"></div></div>'+
      '<section class="lx-card" id="'+cid+'" hidden></section></div><div class="lx-tray" hidden></div><div class="lx-toast" role="status" aria-live="polite"></div>';
    E={q:Q('.lx-q input'),clr:Q('.lx-clr'),fb:Q('.lx-fb'),sort:Q('[data-set=sort]'),group:Q('[data-set=group]'),seg:Q('.lx-seg'),colm:Q('.lx-colm'),colp:Q('.lx-colm .lx-pop'),scope:Q('.lx-scope'),hints:Q('.lx-hints'),act:Q('.lx-act'),fac:Q('.lx-fac'),res:Q('.lx-res'),sum:Q('.lx-sum p'),dist:Q('.lx-dist'),body:Q('.lx-body'),card:Q('.lx-card'),tray:Q('.lx-tray'),toast:Q('.lx-toast')};
    E.q.value=s.q; layout(true); }
  // ---- widths: what fits beside what
  function plan(){ var w=root.clientWidth||1100, s=S(), z=w<640?'s':w<900?'m':w<1080?'l':'xl', side=w>=900; return {z:z,side:side,fac:z==='xl'&&!s.nofac&&(!s.open||w>=1560),tiles:z==='s'||(!!s.open&&side&&w<1900)||s.view==='tiles',compact:!!s.open&&side&&w<1900}; }
  var PL={};
  function layout(force){ var p=plan(), sig=[p.z,p.side,p.fac,p.tiles,p.compact,p.tiles?0:Math.floor(root.clientWidth/40)].join(); if(sig===size&&!force)return false; size=sig; PL=p; root.dataset.w=p.z; root.classList.toggle('lx-side',p.side); root.classList.toggle('lx-hasfac',p.fac); root.classList.toggle('lx-compact',p.compact); root.classList.toggle('lx-open',!!S().open); if(p.fac)root.classList.remove('lx-facon'); return true; }
  // ---- drawing
  function keep(fn){ var a=document.activeElement, key=a&&root.contains(a)&&a.closest('[data-k]')?a.closest('[data-k]').getAttribute('data-k'):null, sel=null; if(key&&a.tagName==='INPUT'&&a.type==='search'){ sel=[a.selectionStart,a.selectionEnd]; } var top=E.fac?E.fac.scrollTop:0; fn(); if(E.fac)E.fac.scrollTop=top;
    if(key&&!document.contains(a)){ var n=Q('[data-k="'+key.replace(/["\\]/g,'\\$&')+'"]'); if(n){ n.focus({preventScroll:true}); if(sel&&n.setSelectionRange)try{ n.setSelectionRange(sel[0],sel[1]); }catch(e){} } } }
  function update(quiet){ R=result(S()); layout(); keep(function(){ drawTop(); drawFacets(); drawBody(); drawTray(); }); if(!quiet)address(); }
  function drawTop(){ var s=S(), C=COLS[s.kind], nf=0; FACETS[s.kind].forEach(function(F){ nf+=(s.f[F.id]||[]).length; });
    E.clr.hidden=!s.q; var fbn=E.fb.querySelector('b'); fbn.hidden=!nf; fbn.textContent=nf||''; E.fb.setAttribute('aria-expanded',PL.fac||root.classList.contains('lx-facon')?'true':'false');
    var cur=s.sort||'', opt=function(v,t){ return '<option value="'+v+'"'+(v===cur?' selected':'')+'>'+esc(t)+'</option>'; }, h=opt('',s.q?T('best match','лучшее совпадение','ההתאמה הטובה ביותר'):s.kind==='machines'?T('status, then newest','статус, затем новые','סטטוס, ואז החדשות'):T('name','название','שם')), seen={}; seen['']=1;
    keys(C).forEach(function(c){ if((s.kind==='companies'&&c==='name'&&!s.q)||(!full(s.kind,c)&&cur.replace(/^-/,'')!==c))return; var first=C[c].desc?'-'+c:c, second=C[c].desc?c:'-'+c, num=C[c].num||C[c].desc; seen[first]=1; h+=opt(first,P(C[c].t)+(num?C[c].desc?' ↓':' ↑':'')); if(cur===second){ seen[second]=1; h+=opt(second,P(C[c].t)+(C[c].desc?' ↑':' ↓')); } });
    E.sort.innerHTML=h;
    E.group.innerHTML='<option value="">'+esc(T('none','нет','ללא'))+'</option>'+GROUPS[s.kind].filter(function(g){ inUse(s.kind,g,''); return g===s.group||keys(DOM[s.kind+g]).length>1; }).map(function(g){ return '<option value="'+g+'"'+(g===s.group?' selected':'')+'>'+esc(P(FX[s.kind][g].t))+'</option>'; }).join('');
    Array.prototype.forEach.call(E.seg.children,function(x){ x.setAttribute('aria-pressed',x.dataset.view===s.view?'true':'false'); });
    var shown=colsOf(s); E.colp.innerHTML=keys(C).filter(function(c){ return full(s.kind,c)||shown.indexOf(c)>=0; }).map(function(c){ return '<label title="'+esc(C[c].tip?P(C[c].tip):'')+'"><input type="checkbox" data-col="'+c+'" data-k="col-'+c+'"'+(shown.indexOf(c)>=0?' checked':'')+(C[c].fix?' disabled':'')+'><span>'+esc(P(C[c].t))+'</span></label>'; }).join('')+(s.cols?'<button type="button" data-act="cols0">'+T('As it was','Как было','כפי שהיה')+'</button>':'');
    // which organisations
    if(s.kind==='companies'){ var n={}; R.hit.forEach(function(r){ var x=scopeOf(r); n[x]=(n[x]||0)+1; n.all=(n.all||0)+1; }); var any={}; O.forEach(function(r){ any[scopeOf(r)]=1; }); any.all=1;
      E.scope.innerHTML=SCOPES.filter(function(c){return any[c[0]];}).map(function(c){ return '<button type="button" data-scope="'+c[0]+'" data-k="scope-'+c[0]+'" aria-pressed="'+(s.scope===c[0])+'">'+esc(P(c[1]))+' <b>'+fmt(n[c[0]]||0)+'</b></button>'; }).join(''); E.scope.hidden=false; } else { E.scope.hidden=true; E.scope.innerHTML=''; }
    drawHints(s); drawActive(s,nf); drawSum(s); }
  function same(a,c){ var x=keys(a).filter(function(i){return a[i].length;}), y=keys(c); return x.length===y.length&&y.every(function(i){ return a[i]&&a[i].length===c[i].length&&c[i].every(function(v){return a[i].indexOf(v)>=0;}); }); }
  // while nothing is typed: ready choices; while one types: filters that the last word names
  function drawHints(s){ var h='';
    if(!s.q){ var in0=(s.kind==='machines'?M:O).filter(function(r){ return s.kind==='machines'||s.scope==='all'||scopeOf(r)===s.scope; }); h=PRE[s.kind].filter(function(p){ return in0.some(function(r){ return passes({kind:s.kind,f:p.f},r); }); }).map(function(p,i){ return '<button type="button" class="lx-chip" data-pre="'+PRE[s.kind].indexOf(p)+'" data-k="pre-'+i+'" aria-pressed="'+same(s.f,p.f)+'">'+esc(P(p.t))+'</button>'; }).join(''); }
    else { var w=norm(s.q).split(/\s+/).filter(Boolean), last=(w[w.length-1]||'').replace(/[^\p{L}\p{N}]+/gu,''), got=[]; if(last.length>1){ var all=s.kind==='machines'?M:O, base=all.filter(function(r){return s.kind==='machines'||s.scope==='all'||scopeOf(r)===s.scope;});
        FACETS[s.kind].forEach(function(F){ if(F.id==='qubits'||F.id==='year'||F.id==='founded'||F.id==='raised')return; var n=tally({kind:s.kind,f:{}},F,base); keys(n).forEach(function(v){ var nm=words(F.n(v)); if(nm.some(function(x){return x.lastIndexOf(last,0)===0;})&&(s.f[F.id]||[]).indexOf(v)<0)got.push([F,v,n[v]]); }); }); }
      got.sort(function(x,y){return y[2]-x[2];}); h=got.slice(0,6).map(function(g,i){ return '<button type="button" class="lx-chip" data-sug="'+g[0].id+'" data-v="'+esc(g[1])+'" data-k="sug-'+i+'">'+(g[0].pre?g[0].pre(g[1]):'')+'<span class="lx-sub">'+esc(P(g[0].t))+':</span> '+esc(g[0].n(g[1]))+' <b>'+fmt(g[2])+'</b></button>'; }).join(''); }
    E.hints.innerHTML=h; E.hints.hidden=!h; }
  function drawActive(s,nf){ var h=''; FACETS[s.kind].forEach(function(F){ (s.f[F.id]||[]).forEach(function(v){ h+='<button type="button" class="lx-on" data-rm="'+F.id+'" data-v="'+esc(v)+'" data-k="rm-'+F.id+'-'+esc(v)+'" title="'+esc(T('remove this filter','убрать этот фильтр','הסרת המסנן'))+'"><span>'+esc(P(F.t))+':</span> '+esc(F.n(v))+IC.x+'</button>'; }); });
    if(nf)h+='<button type="button" class="lx-t0" data-act="reset" data-k="reset">'+T('Clear all filters','Сбросить все фильтры','ניקוי כל המסננים')+'</button>'; E.act.innerHTML=h; E.act.hidden=!h; }
  function drawSum(s){ var n=R.rows.length, t=(s.kind==='machines'?M:O.filter(function(r){return s.scope==='all'||scopeOf(r)===s.scope;})).length, h='<b>'+esc(ofTotal(s,n,t))+'</b>';
    if(R.a&&R.a.fixed)h+=' <span class="lx-fix">'+(R.a.why==='keys'?T('read as typed on another keyboard: ','прочитано как набранное в другой раскладке: ','נקרא כאילו הוקלד בפריסת מקלדת אחרת: '):T('nothing matches exactly; shown for: ','точных совпадений нет, показано для: ','אין התאמה מדויקת; מוצג עבור: '))+'<bdi>«'+esc(R.a.fixed)+'»</bdi></span>';
    if(R.pq)R.pq.num.forEach(function(x){ h+=' <span class="lx-fix">'+esc(said(x))+'</span>'; });
    if(s.q){ var ok=s.kind==='machines'?'companies':'machines', oa=answer(ok,s.q), on=oa&&!oa.fixed?size1(oa.hit):0; if(on&&on<(ok==='machines'?M:O).length)h+=' <button type="button" class="lx-t0" data-go="'+ok+'" data-k="go">'+(ok==='machines'?T('In the machines: ','В машинах: ','במכונות: '):T('In the companies: ','В компаниях: ','בחברות: '))+fmt(on)+'</button>'; }
    E.sum.innerHTML=h;
    // how the rows divide: machines by status, companies by qubit type; a part is a filter
    var F=s.kind==='machines'?FX.machines.status:FX.companies.type, c={}; R.rows.forEach(function(r){ F.of(r).forEach(function(v){ c[v]=(c[v]||0)+1; }); }); var vs=ordered(F,c).filter(function(v){return c[v];}), col=function(v){ return s.kind==='machines'?STC[ST.indexOf(v)]:FAMC[v]; };
    E.dist.innerHTML=vs.length>1?vs.map(function(v){ return '<button type="button" data-fv="'+F.id+'" data-v="'+esc(v)+'" data-k="dist-'+esc(v)+'" style="--c:'+col(v)+';flex-grow:'+c[v]+'" title="'+esc(F.n(v)+': '+c[v])+'" aria-label="'+esc(F.n(v)+': '+c[v])+'"></button>'; }).join(''):''; E.dist.hidden=vs.length<2; }
  function size1(x){ return keys(x).length; }
  function drawFacets(){ var s=S(), h='<div class="lx-fh"><b>'+T('Filters','Фильтры','סינון')+'</b><button type="button" class="lx-b" data-act="facets" aria-label="'+esc(T('close the filters','закрыть фильтры','סגירת הסינון'))+'">'+IC.x+'</button></div>';
    FACETS[s.kind].forEach(function(F){ var on=s.f[F.id]||[], n=tally(s,F,R.base), vs=ordered(F,n).filter(function(v){return n[v]||on.indexOf(v)>=0;}); if(!on.length&&(vs.length<2&&!F.every||!vs.length))return;
      var shut=s.shut[F.id]==null?(!!F.shut&&!on.length):s.shut[F.id], q=norm(s.fq[F.id]||''), lim=F.all||s.long[F.id]||q?1e9:F.find?6:8, max=Math.max.apply(null,vs.map(function(v){return n[v];}).concat(1)), list=q?vs.filter(function(v){return norm(F.n(v)).indexOf(q)>=0;}):vs, vis=list.filter(function(v,i){return i<lim||on.indexOf(v)>=0;});
      h+='<details class="lx-fx" data-fx="'+F.id+'"'+(shut?'':' open')+'><summary data-k="fx-'+F.id+'"'+(F.tip0?' title="'+esc(P(F.tip0))+'"':'')+'>'+esc(P(F.t))+(on.length?' <b>'+on.length+'</b>':'')+IC.down+'</summary>'+
        (F.find&&vs.length>8?'<input type="search" class="lx-fq" data-fq="'+F.id+'" data-k="fq-'+F.id+'" value="'+esc(s.fq[F.id]||'')+'" aria-label="'+esc(P(F.t)+': '+T('find','найти','חיפוש'))+'" placeholder="'+esc(T('find','найти','חיפוש'))+'">':'')+
        '<ul>'+vis.map(function(v){ var c=on.indexOf(v)>=0; return '<li><label'+(F.tip?' title="'+esc(F.tip(v))+'"':'')+' style="--w:'+Math.round(100*n[v]/max)+'%"><input type="checkbox" data-fv="'+F.id+'" data-v="'+esc(v)+'" data-k="f-'+F.id+'-'+esc(v)+'"'+(c?' checked':'')+'>'+(F.pre?F.pre(v):'')+'<span>'+esc(F.n(v))+'</span><i>'+fmt(n[v])+'</i></label></li>'; }).join('')+(vis.length?'':'<li class="lx-nil">'+T('no such value','такого значения нет','אין ערך כזה')+'</li>')+'</ul>'+
        (list.length>vis.length?'<button type="button" class="lx-t0" data-long="'+F.id+'" data-k="long-'+F.id+'">'+T('Show all ','Показать все ','הצגת כל ה-')+list.length+'</button>':(s.long[F.id]&&list.length>(F.find?6:8)?'<button type="button" class="lx-t0" data-long="'+F.id+'" data-k="long-'+F.id+'">'+T('Show fewer','Показать меньше','הצגת פחות')+'</button>':''))+'</details>'; });
    h+='<div class="lx-ff"><button type="button" class="lx-b lx-go" data-act="facets">'+T('Show ','Показать ','הצגת ')+esc(noun(s,R.rows.length))+'</button></div>'; E.fac.innerHTML=h; }
  // ---- rows
  function groupsOf(s,rows){ if(!s.group)return [['',rows]]; var F=FX[s.kind][s.group], by={}; rows.forEach(function(r){ var v=F.of(r); (v.length?v:['']).forEach(function(x){ (by[x]=by[x]||[]).push(r); }); }); var n={}; keys(by).forEach(function(x){ n[x]=by[x].length; }); var tail=n['']; delete n['']; var v=ordered(F,n); if(tail)v.push(''); return v.map(function(x){ return [x,by[x]]; }); }
  function gname(s,v){ var F=FX[s.kind][s.group]; return v===''?T('not stated','не указано','לא צוין'):F.n(v); }
  function pick(s,r){ return '<input type="checkbox" class="lx-pk" data-pick="'+esc(r.id)+'" data-k="pk-'+esc(r.id)+'"'+(s.cmp.indexOf(r.id)>=0?' checked':'')+' aria-label="'+esc(T('compare: ','сравнить: ','השוואה: ')+r.name)+'" title="'+esc(T('compare','сравнить','השוואה'))+'">'; }
  function table(s,rows){ var C=COLS[s.kind], cs=colsOf(s), cur=s.sort.replace(/^-/,''), neg=s.sort[0]==='-', hide=s.kind==='companies'&&s.scope!=='company'&&s.scope!=='supplier';
    var h='<table class="lx-t lx-t-'+s.kind+'"><caption class="lx-sr">'+esc(ofTotal(s,rows.length,s.kind==='machines'?M.length:O.length))+'</caption><thead><tr><td class="c-pk"></td>'+cs.map(function(c){ var on=cur===c, t=c==='name'&&hide?T('Organisation','Организация','ארגון'):P(C[c].t); return '<th scope="col" class="c-'+c+(C[c].num?' num':'')+'" aria-sort="'+(on?(neg?'descending':'ascending'):'none')+'"><button type="button" data-sort="'+c+'" data-k="sort-'+c+'"'+(C[c].tip?' title="'+esc(P(C[c].tip))+'"':'')+'>'+esc(t)+'<span class="lx-ar" aria-hidden="true">'+(on?(neg?'↓':'↑'):'')+'</span></button></th>'; }).join('')+'</tr></thead>';
    groupsOf(s,rows).forEach(function(g){ var f=s.group&&s.folded[g[0]]; h+='<tbody>'+(s.group?'<tr class="lx-g"><th colspan="'+(cs.length+1)+'" scope="rowgroup"><button type="button" data-fold="'+esc(g[0])+'" data-k="fold-'+esc(g[0])+'" aria-expanded="'+!f+'">'+IC.down+esc(gname(s,g[0]))+' <b>'+g[1].length+'</b></button></th></tr>':'');
      if(!f)g[1].forEach(function(r){ h+='<tr class="lx-row'+(s.open===r.id&&(s.openKind||s.kind)===s.kind?' cur':'')+'" data-id="'+esc(r.id)+'"><td class="c-pk">'+pick(s,r)+'</td>'+cs.map(function(c){ var x=C[c].h(r,R.pq,cs,s.group==='company'); return c==='name'?'<th scope="row" class="c-name">'+x+'</th>':'<td class="c-'+c+(C[c].num?' num':'')+'">'+x+'</td>'; }).join('')+'</tr>'; }); h+='</tbody>'; });
    return h+'</table>'; }
  function tile(s,r){ var cur=s.open===r.id&&(s.openKind||s.kind)===s.kind; if(s.kind==='machines')return '<li class="lx-row lx-tile'+(cur?' cur':'')+'" data-id="'+esc(r.id)+'" style="--c:'+FAMC[r.fam]+'"><div class="lx-h">'+nameLink('machines',r,R.pq)+(r.q==null?'':'<span class="lx-big" title="'+esc(qtext(r.q))+'">'+fmt(r.q)+'<small> q</small></span>')+'</div><div class="lx-m">'+orgLink(r.os,r.org,R.pq)+(r.at&&OB[r.at[0]]?' · '+T('at ','на площадке: ','באתר: ')+orgLink(r.at[0],OB[r.at[0]].name,R.pq):'')+' · '+esc(P(N.famS[r.fam]))+(r.cc.length?' · '+esc(r.cc.map(function(c){return P(N.cc[c]);}).join(' / ')):'')+'</div><div class="lx-m">'+stTag(r.st,r.stt)+' · '+fdate(r.d)+(r.e2!=null?' · 2Q <span dir="ltr">'+ferr(r.e2)+(r.e2c?'*':'')+'</span>':'')+(r.acc[0]!=='unknown'&&r.acc[0]!=='lab'?' · '+esc(r.acc.map(function(a){return P(N.acc[a][0]);}).join(', ')):'')+'</div>'+pick(s,r)+'</li>';
    var line=[placeOf(r),r.fy?T('since ','с ','מאז ')+r.fy:'',r.emp?fmt(r.emp[0])+(r.emp[3]?'+':'')+' '+T('staff','сотр.','עובדים'):'',r.host&&!r.ms.length?T('machines of others on its site: ','чужих машин на площадке: ','מכונות של אחרים באתר: ')+r.host:'',r.fund?T('raised ','привлекла ','גייסה ')+money(r.fund):''].filter(Boolean).map(function(x){return x[0]==='<'?x:x;});
    return '<li class="lx-row lx-tile'+(cur?' cur':'')+'" data-id="'+esc(r.id)+'" style="--c:'+(FAMC[r.fam[0]]||'var(--mid)')+'"><div class="lx-h">'+nameLink('companies',r,R.pq)+(r.ms.length?'<span class="lx-big" title="'+esc(nMach(r.ms.length))+'">'+r.ms.length+'<small> '+plural(r.ms.length,['машина','машины','машин'],['machine','machines'],['מכונה','מכונות'])+'</small></span>':'')+'</div><div class="lx-m">'+line.join(' · ')+'</div>'+(r.fam.length?'<div class="lx-m lx-fams">'+r.fam.map(famTag).join(' ')+'</div>':'')+(r.big?'<div class="lx-m"><span class="lx-sub">'+esc(P(COLS.companies.big.t))+':</span> '+b(esc(r.big.name))+', '+qtext(r.big.q)+'</div>':'')+(r.up?'<div class="lx-m lx-last"><span class="lx-sub">'+fdate(isoKey(r.up[0]))+'</span> '+esc(P(r.up[1]))+'</div>':'')+(r.ms.length?bar(r.by.map(function(n,i){return [n,STC[i]];}),r.ms.length):'')+pick(s,r)+'</li>'; }
  var FIRST=30;
  function tiles(s,rows){ var cut=PL.z==='s'&&!o.page&&!s.all&&rows.length>FIRST+6, left=cut?FIRST:1e9, h=''; groupsOf(s,rows).forEach(function(g){ if(left<=0)return; var f=s.group&&s.folded[g[0]]; if(s.group)h+='<h3 class="lx-g"><button type="button" data-fold="'+esc(g[0])+'" data-k="fold-'+esc(g[0])+'" aria-expanded="'+!f+'">'+IC.down+esc(gname(s,g[0]))+' <b>'+g[1].length+'</b></button></h3>'; if(f)return; var x=g[1].slice(0,left); left-=x.length; h+='<ul class="lx-tiles">'+x.map(function(r){return tile(s,r);}).join('')+'</ul>'; });
    return h+(cut?'<p class="lx-allp"><button type="button" class="lx-b lx-go" data-act="all" data-k="all">'+T('Show all ','Показать все ','הצגת כל ה-')+fmt(rows.length)+'</button></p>':''); }
  function empty(s){ var h='<div class="lx-empty"><p><b>'+(s.q?T('Nothing found for ','Ничего не найдено по запросу ','לא נמצא דבר עבור ')+'<bdi>«'+esc(s.q)+'»</bdi>':T('No row passes these filters','Эти фильтры не проходит ни одна строка','אף שורה אינה עומדת במסננים אלה'))+'</b></p><ul>', n=0;
    FACETS[s.kind].forEach(function(F){ var on=s.f[F.id]||[]; if(!on.length)return; var c=R.base.filter(function(r){return passes(s,r,F.id);}).length; if(c){ n++; h+='<li><button type="button" class="lx-t0" data-drop="'+F.id+'">'+T('Without the filter ','Без фильтра ','ללא המסנן ')+'«'+esc(P(F.t)+': '+on.map(F.n).join(', '))+'»: '+esc(noun(s,c))+'</button></li>'; } });
    if(s.kind==='companies'&&s.scope!=='all'&&R.hit.length){ n++; h+='<li><button type="button" class="lx-t0" data-scope="all">'+T('Among all organisations: ','Среди всех организаций: ','מבין כל הארגונים: ')+fmt(R.hit.length)+'</button></li>'; }
    if(s.q){ var nf=FACETS[s.kind].some(function(F){return (s.f[F.id]||[]).length;}); if(o.find)h+='<li><button type="button" class="lx-t0" data-act="find">'+T('Search the whole Atlas','Искать во всём Атласе','חיפוש בכל האטלס')+'</button></li>'; h+='<li><button type="button" class="lx-t0" data-act="clear">'+T('Clear the search','Очистить поиск','ניקוי החיפוש')+'</button></li>'; if(nf)h+='<li><button type="button" class="lx-t0" data-act="reset">'+T('Clear all filters','Сбросить все фильтры','ניקוי כל המסננים')+'</button></li>'; } else h+='<li><button type="button" class="lx-t0" data-act="reset">'+T('Clear all filters','Сбросить все фильтры','ניקוי כל המסננים')+'</button></li>';
    return h+'</ul></div>'; }
  function drawBody(){ var s=S(), y=E.body.scrollTop; root.classList.toggle('lx-cmp',s.cmpOn); E.body.innerHTML=s.cmpOn?compare(s):!R.rows.length?empty(s):PL.tiles?tiles(s,R.rows):table(s,R.rows); E.body.scrollTop=y; }
  // ---- two to four rows side by side
  function compare(s){ var rs=s.cmp.map(function(i){return row(s.kind,i);}).filter(Boolean), C=COLS[s.kind], h='<div class="lx-cmph"><button type="button" class="lx-b" data-act="cmpoff" data-k="cmpoff">'+IC.back+T('Back to the list','К списку','חזרה לרשימה')+'</button><label class="lx-dfl"><input type="checkbox" data-dif="1" data-k="dif"'+(s.dif?' checked':'')+'>'+T('only what differs','только различия','רק ההבדלים')+'</label></div><div class="lx-cmpw"><table class="lx-ct"><thead><tr><td></td>'+rs.map(function(r){ return '<th scope="col">'+nameLink(s.kind,r)+'<button type="button" class="lx-b" data-unpick="'+esc(r.id)+'" aria-label="'+esc(T('remove from the comparison: ','убрать из сравнения: ','הסרה מן ההשוואה: ')+r.name)+'">'+IC.x+'</button></th>'; }).join('')+'</tr></thead><tbody>';
    var line=function(t,cells,plain,tip){ var d=plain.some(function(x){return x!==plain[0];}); if(!d&&s.dif)return ''; return '<tr'+(d?'':' class="same"')+'><th scope="row"'+(tip?' title="'+esc(tip)+'"':'')+'>'+esc(t)+'</th>'+cells.map(function(c){return '<td>'+c+'</td>';}).join('')+'</tr>'; };
    keys(C).forEach(function(c){ if(c==='name'||(c==='ev'))return; var cells=rs.map(function(r){return C[c].h(r);}); if(cells.every(function(x){return x===NIL;}))return; h+=line(P(C[c].t),cells,cells.map(function(x){return x.replace(/<[^>]*>/g,'');}),C[c].tip?P(C[c].tip):''); });
    if(s.kind==='machines')(N.layer||[]).forEach(function(l,i){ var cells=rs.map(function(r){ return r.tech.filter(function(t){return N.tech[t]&&N.tech[t][3]===i+1;}).map(function(t){return esc(P(N.tech[t]));}).join('<br>')||NIL; }); if(cells.some(function(x){return x!==NIL;}))h+=line(P(l),cells,cells,''); });
    return h+'</tbody></table></div>'; }
  function drawTray(){ var s=S(), n=s.cmp.length; E.tray.hidden=!n||s.cmpOn; root.classList.toggle('lx-trayon',!!n&&!s.cmpOn); if(!n)return; E.tray.innerHTML='<span class="lx-sub">'+T('To compare:','Для сравнения:','להשוואה:')+'</span>'+s.cmp.map(function(i){ var r=row(s.kind,i); return '<button type="button" class="lx-on" data-unpick="'+esc(i)+'" title="'+esc(T('remove','убрать','הסרה'))+'">'+b(esc(r.name))+IC.x+'</button>'; }).join('')+'<button type="button" class="lx-b lx-go" data-act="cmpon" data-k="cmpon"'+(n<2?' disabled':'')+'>'+(n<2?T('Choose one more','Выберите ещё одну','בחרו עוד אחת'):T('Compare ','Сравнить ','השוואת ')+n)+'</button>'; }
  // ---- the card beside the list: the record page itself, read into the panel; what the row holds is shown while it loads, and instead of it where pages cannot be read
  function load(kind,id){ var u=HREF(kind,id), abs=new URL(u,document.baseURI).href; if(pages[abs])return pages[abs];
    return (pages[abs]=fetch(abs,{credentials:'same-origin'}).then(function(r){ if(!r.ok)throw new Error('HTTP '+r.status); return r.text(); }).then(function(t){ var d=new DOMParser().parseFromString(t,'text/html'), m=d.querySelector('main.recmain'), each=function(q,f){ Array.prototype.forEach.call(m.querySelectorAll(q),f); }; if(!m)throw new Error('no card');
      each('script,style,link',function(x){ x.parentNode.removeChild(x); });
      each('[id]',function(x){ x.id='lxc-'+x.id; });
      each('[href]',function(x){ var h=x.getAttribute('href'); var v=h[0]!=='#'&&new URL(h,abs); x.setAttribute('href',!v?'#lxc-'+h.slice(1):!o.page&&v.hash&&/\/index\.html$/.test(v.pathname)&&document.getElementById(v.hash.slice(1))?v.hash:v.href); });   // a chapter of the report is a place on this very page
      each('[src]',function(x){ x.setAttribute('src',new URL(x.getAttribute('src'),abs).href); }); each('[srcset]',function(x){ x.removeAttribute('srcset'); });
      each('h1',function(x){ var n=d.createElement('h2'); n.className=x.className; n.innerHTML=x.innerHTML; x.parentNode.replaceChild(n,x); });
      var h1=m.querySelector('.rectitle'), h3=m.querySelector('.card h3'); if(h1&&h3&&h3.textContent.trim()===h1.textContent.trim())h3.parentNode.removeChild(h3);   // the page's title and the card's own heading are one name: the panel shows it once
      return m.innerHTML; }).catch(function(e){ delete pages[abs]; throw e; })); }
  function quick(kind,r){ var C=COLS[kind], h='<h2 class="rectitle">'+b(esc(r.name))+'</h2><dl class="lx-qk">'; keys(C).forEach(function(c){ if(c==='name')return; var x=C[c].h(r); if(x===NIL)return; h+='<dt>'+esc(P(C[c].t))+'</dt><dd>'+x+'</dd>'; }); return h+'</dl>'; }
  var token=0;
  function drawCard(){ var s=S(), c=E.card, kind=s.openKind||s.kind, r=s.open&&row(kind,s.open); document.documentElement.classList.toggle('lx-lock',!!r&&!PL.side||(root.classList.contains('lx-facon')&&PL.z==='s')); if(!r){ c.hidden=true; c.innerHTML=''; return; }
    var i=kind===s.kind?R.rows.indexOf(r):-1, n=R.rows.length, bt=function(act,ic,t,dis){ return '<button type="button" class="lx-b" data-act="'+act+'" data-k="c-'+act+'" aria-label="'+esc(t)+'" title="'+esc(t)+'"'+(dis?' disabled':'')+'>'+ic+'</button>'; }, my=++token;
    c.hidden=false; c.setAttribute('role',PL.side?'region':'dialog'); if(PL.side)c.removeAttribute('aria-modal'); else c.setAttribute('aria-modal','true'); c.setAttribute('aria-label',r.name);
    c.innerHTML='<div class="lx-ch">'+(trail.length?bt('back',IC.back,T('back to the previous card','к предыдущей карточке','חזרה לכרטיס הקודם')):'')+(i>=0?bt('prev',IC.up,T('previous in the list','предыдущая в списке','הקודם ברשימה'),i<1)+bt('next',IC.down,T('next in the list','следующая в списке','הבא ברשימה'),i>n-2)+'<span class="lx-pos">'+fmt(i+1)+' / '+fmt(n)+'</span>':'')+'<span class="lx-gap"></span>'+(o.map&&kind==='machines'?bt('map',IC.map,T('show on the map','показать на карте','הצגה במפה')):'')+bt('clink',IC.link,T('copy the link to this card','скопировать ссылку на карточку','העתקת קישור לכרטיס'))+'<a class="lx-b" href="'+esc(HREF(kind,r.id))+'" data-k="c-page" title="'+esc(T('open as a page','открыть отдельной страницей','פתיחה כדף'))+'" aria-label="'+esc(T('open as a page','открыть отдельной страницей','פתיחה כדף'))+'">'+IC.page+'</a>'+bt('close',IC.x,T('close the card','закрыть карточку','סגירת הכרטיס'))+'</div><div class="lx-cb" tabindex="-1"><div class="lx-wait">'+quick(kind,r)+'</div></div>';
    var box=c.querySelector('.lx-cb'); load(kind,r.id).then(function(html){ if(my!==token)return; var a=document.activeElement, had=a===box; box.innerHTML=html; if(had)box.focus({preventScroll:true}); }).catch(function(){ if(my!==token)return; box.innerHTML=quick(kind,r)+'<p><a class="lx-b lx-go" href="'+esc(HREF(kind,r.id))+'">'+T('Open the full card','Открыть полную карточку','פתיחת הכרטיס המלא')+'</a></p>'; }); }
  function see(id){ var x=Q('.lx-row.cur')||Q('.lx-row[data-id="'+id+'"]'); if(!x)return; if(!flows()){ var a=x.getBoundingClientRect(), v=E.body.getBoundingClientRect(), head=E.body.querySelector('thead'), top=v.top+(head?head.offsetHeight:0); if(a.top<top)E.body.scrollTop-=top-a.top+6; else if(a.bottom>v.bottom)E.body.scrollTop+=a.bottom-v.bottom+6; } }
  function rowLink(id){ return Q('.lx-row[data-id="'+String(id).replace(/["\\]/g,'\\$&')+'"] .lx-n'); }
  function openCard(kind,id,how){ var s=S(), was=s.open; if(!row(kind,id))return; if(how==='in'&&was)trail.push([s.openKind||s.kind,was]); else if(how!=='back')trail=[]; s.open=id; s.openKind=kind; if(kind===s.kind)lastRow=id; root.classList.remove('lx-facon'); var y=window.scrollY;
    update(true); drawCard(); address(was?'':'card'); see(id); if(!PL.side){ var x=E.card.querySelector('.lx-cb'); if(x)x.focus({preventScroll:true}); } else if(how==='row'){ var l=rowLink(id); if(l)l.focus({preventScroll:true}); } else if(how==='in'||how==='back'){ E.card.querySelector('.lx-cb').focus({preventScroll:true}); } if(window.scrollY!==y)window.scrollTo(0,y); }
  function shut(){ var s=S(), id=lastRow; s.open=''; s.openKind=''; trail=[]; update(true); drawCard(); address(); var l=rowLink(id); if(l){ see(id); l.focus({preventScroll:PL.side}); } }
  // what lies over the list (a card, the filters' sheet of a phone, the comparison) has its own entry in the history: «back» takes it off and keeps the rest as it is now
  function off(what,f){ var x=lay[depth]; if(x&&x.what===what){ history.back(); setTimeout(function(){ if(lay[depth]===x){ lay.length=depth; f(); } },250); } else f(); }
  function takeOff(what){ var s=S(); if(what==='sheet')root.classList.remove('lx-facon'); else if(what==='compare')s.cmpOn=false; else { s.open=''; s.openKind=''; trail=[]; } }
  function back(kind,str){ var hs=history.state, ours=!!hs&&hs.lx!=null, d=ours?hs.lx:0, x=lay[depth]; if(ours&&kind===k&&d<depth&&x&&E.q){ for(;depth>d;depth--)if(lay[depth])takeOff(lay[depth].what); lay.length=d+1; update(true); drawCard(); address(); var l=x.what==='card'?rowLink(lastRow):x.what==='sheet'?E.fb:null; if(l){ if(x.what==='card')see(lastRow); l.focus({preventScroll:x.what!=='card'||PL.side}); } return; }
    lay=[]; depth=d; restore(kind,str); }
  function closeCard(){ if(S().open)off('card',shut); }
  function closeSheet(){ root.classList.remove('lx-facon'); drawTop(); drawCard(); E.fb.focus({preventScroll:true}); }
  function closeCompare(){ S().cmpOn=false; update(); }
  function step(d){ var s=S(), i=R.rows.indexOf(row(s.openKind||s.kind,s.open))+d; if(R.rows[i])openCard(s.kind,R.rows[i].id,'step'); }
  // ---- the address of what is shown
  function frag(){ var x=enc(S()); return o.page?(x?'#'+x:'#'):'#'+k+(x?':'+x:''); }
  function address(over){ if(o.noaddress)return; try{ var f=frag(); if(f==='#'){ f=location.pathname+location.search; } if(over){ if(!history.state||history.state.lx!==depth)history.replaceState({lx:depth},''); history.pushState({lx:depth+1},'',f); depth++; lay.length=depth; lay[depth]={what:over}; } else history.replaceState(history.state,'',f); }catch(e){} }
  function restore(kind,str){ root.classList.remove('lx-facon'); k=kind; var keepUi=st[k]; st[k]=dec(k,str); ['shut','fq','long','folded','all','nofac'].forEach(function(x){ st[k][x]=keepUi[x]; }); trail=[]; if(st[k].open&&(st[k].openKind||k)===k)lastRow=st[k].open; if(root.dataset.kind!==k||!E.q)frame(); E.q.value=st[k].q; update(true); drawCard(); if(st[k].open)see(st[k].open); else if(lastRow&&document.activeElement===document.body){ var l=rowLink(lastRow); if(l)l.focus({preventScroll:true}); } }
  // ---- what the person does
  // new rows are read from their beginning: the list's own scroll, and on a phone the page's, where the list stands under the search field that stays
  function flows(){ return getComputedStyle(E.body).overflowY!=='auto'; }
  function top0(){ E.body.scrollTop=0; if(flows()){ var d=root.getBoundingClientRect().top-(parseFloat(getComputedStyle(root).getPropertyValue('--lx-stick'))||0); if(d<0)window.scrollTo(0,window.pageYOffset+d); } }
  function toggle(a,v){ var i=a.indexOf(v); if(i>=0)a.splice(i,1); else a.push(v); return a; }
  function setF(id,v){ var s=S(); s.f[id]=toggle((s.f[id]||[]).slice(),v); if(!s.f[id].length)delete s.f[id]; update(); top0(); }
  function toast(t){ E.toast.textContent=t; E.toast.classList.add('on'); clearTimeout(toast.t); toast.t=setTimeout(function(){ E.toast.classList.remove('on'); },2600); }
  function copy(t){ var ok=function(){ toast(T('The link is copied','Ссылка скопирована','הקישור הועתק')); }, old=function(){ var x=document.createElement('textarea'); x.value=t; x.setAttribute('readonly',''); x.style.cssText='position:fixed;top:0;opacity:0'; document.body.appendChild(x); x.select(); try{ document.execCommand('copy'); ok(); }catch(e){} document.body.removeChild(x); }; if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(ok,old); else old(); }
  function save(name,type,text){ var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([text],{type:type})); a.download=name; document.body.appendChild(a); a.click(); document.body.removeChild(a); setTimeout(function(){ URL.revokeObjectURL(a.href); },4000); }
  function record(s,r){ var C=COLS[s.kind], x={id:r.id}; keys(C).forEach(function(c){ var v=C[c].x?C[c].x(r):C[c].v(r); x[c==='name'?'name':C[c].t[0].toLowerCase().replace(/[^a-z0-9]+/g,'_')]=v==null?'':v; }); if(s.kind==='companies')x.machine_ids=r.ms.map(function(m){return m.id;}).join('; '); else { x['2q_error_is_builders_own_figure']=r.e2==null?'':r.e2c?'yes':'no'; x.run_by=r.at?r.at[1]:''; } x.page=new URL(HREF(s.kind,r.id),document.baseURI).href; return x; }
  function fname(s,ext){ return 'quantum-atlas-'+s.kind+'-'+(D.asof||'')+'.'+ext; }
  function act(a,t){ var s=S();
    if(a==='clear'){ s.q=''; E.q.value=''; E.q.focus(); update(); }
    else if(a==='reset'){ s.f={}; update(); }
    else if(a==='facets'){ if(PL.fac||(PL.z==='xl'&&(!s.open||root.clientWidth>=1560))){ s.nofac=!s.nofac; root.classList.remove('lx-facon'); update(true); } else if(root.classList.contains('lx-facon'))off('sheet',closeSheet); else { root.classList.add('lx-facon'); if(PL.z==='s')address('sheet'); E.fb.setAttribute('aria-expanded','true'); drawCard(); var x=E.fac.querySelector('input,summary,button'); if(x)x.focus({preventScroll:true}); } }
    else if(a==='link')copy(location.href.split('#')[0]+frag());
    else if(a==='clink')copy(new URL(HREF(s.openKind||s.kind,s.open),document.baseURI).href);
    else if(a==='csv'){ var rows=R.rows.map(function(r){return record(s,r);}), hd=keys(rows[0]||{id:''}), q=function(v){ v=String(v); if(/^[=+\-@\t]/.test(v)&&isNaN(+v))v="'"+v; return /[",\n;]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v; }; save(fname(s,'csv'),'text/csv;charset=utf-8','\ufeff'+[hd.join(',')].concat(rows.map(function(x){return hd.map(function(h){return q(x[h]);}).join(',');})).join('\r\n')+'\r\n'); }
    else if(a==='json')save(fname(s,'json'),'application/json',JSON.stringify({source:'Quantum Technology Atlas, edition '+D.edition+', https://doi.org/10.5281/zenodo.22674814',licence:'CC BY 4.0',data_as_of:D.asof,view:frag(),rows:R.rows.map(function(r){return record(s,r);})},null,1));
    else if(a==='cols0'){ s.cols=null; update(); } else if(a==='all'){ s.all=true; update(true); }
    else if(a==='cmpon'){ if(s.cmp.length>1){ s.cmpOn=true; update(true); address('compare'); top0(); E.body.focus({preventScroll:true}); } } else if(a==='cmpoff')off('compare',closeCompare);
    else if(a==='close')closeCard(); else if(a==='prev')step(-1); else if(a==='next')step(1); else if(a==='back'){ var p=trail.pop(); if(p)openCard(p[0],p[1],'back'); }
    else if(a==='map'){ if(o.map)o.map(s.open); } else if(a==='find'){ if(o.find)o.find(s.q); } }
  function goKind(kind){ var q=S().q; if(o.page){ location.href=HREF(kind,'index')+'#q='+encodeURIComponent(q)+(kind==='companies'?'&scope=all':''); return; } if(!o.noaddress)try{ history.pushState(null,'',location.href); }catch(e){} var t=st[kind]; t.q=q; t.f={}; if(kind==='companies')t.scope='all'; show(kind); if(o.changed)o.changed(kind); }
  function closeMenus(x){ Q('.lx-menu[open]',true).forEach(function(m){ if(m!==x)m.open=false; }); }
  root.addEventListener('click',function(e){ var t=e.target, s=S(), a=t.closest?t:t.parentNode, x; if(!a.closest('.lx-menu'))closeMenus();
    if((x=a.closest('summary'))&&x.parentNode.classList.contains('lx-menu')){ closeMenus(x.parentNode); return; }
    if((x=a.closest('a[href]'))){ if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button)return; if(x.dataset.open){ e.preventDefault(); openCard(x.dataset.kind,x.dataset.open,x.classList.contains('lx-n')?'row':S().open?'in':'other'); return; }
      if(E.card.contains(x)&&!x.classList.contains('lx-b')){ var h=x.getAttribute('href'); if(h[0]==='#'){ var y=document.getElementById(h.slice(1)); if(y&&!E.card.contains(y)){ if(!PL.side){ e.preventDefault(); takeOff('card'); update(true); drawCard(); location.hash=h; } return; }   // a chapter of this page: a card that covers the screen makes way for it, and «back» brings the card again
        e.preventDefault(); if(y){ var d=y.closest('details'); if(d)d.open=true; y.scrollIntoView({block:'start'}); } return; }
        if(o.map&&x.classList.contains('maplink')&&(s.openKind||s.kind)==='machines'){ e.preventDefault(); o.map(s.open); return; }
        var m=/\/(machine|organisation)\/([^\/?#]+)\.html(?:[?#].*)?$/.exec(x.href); if(m){ var kd=m[1]==='machine'?'machines':'companies'; if(row(kd,m[2])&&x.href.split('#')[0]===new URL(HREF(kd,m[2]),document.baseURI).href){ e.preventDefault(); openCard(kd,m[2],'in'); } } } return; }
    if((x=a.closest('button'))){ var v=x.dataset; if(v.act){ if(x.closest('.lx-menu'))closeMenus(); act(v.act,x); } else if(v.sort){ var c=COLS[s.kind][v.sort], f=c.desc?'-'+v.sort:v.sort, g=c.desc?v.sort:'-'+v.sort; s.sort=s.sort===f?g:s.sort===g?'':f; update(); } else if(v.view){ s.view=v.view; layout(true); update(); } else if(v.scope){ s.scope=v.scope; update(); top0(); }
      else if(v.pre!=null){ var p=PRE[s.kind][+v.pre]; s.f=same(s.f,p.f)?{}:JSON.parse(JSON.stringify(p.f)); update(); top0(); } else if(v.sug){ var w=s.q.trim().split(/\s+/); w.pop(); s.q=w.join(' '); E.q.value=s.q; if((s.f[v.sug]||[]).indexOf(v.v)<0)setF(v.sug,v.v); else update(); E.q.focus({preventScroll:true}); }
      else if(v.rm)setF(v.rm,v.v); else if(v.drop){ delete s.f[v.drop]; update(); } else if(v.fv)setF(v.fv,v.v); else if(v.go)goKind(v.go); else if(v.long){ s.long[v.long]=!s.long[v.long]; keep(drawFacets); } else if(v.fold!=null){ s.folded[v.fold]=!s.folded[v.fold]; keep(drawBody); } else if(v.unpick){ toggle(s.cmp,v.unpick); if(s.cmp.length<2&&s.cmpOn)off('compare',closeCompare); else update(); } return; }
    if(a.closest('input,label,select,textarea,details'))return;
    if((x=a.closest('.lx-row'))&&!String(window.getSelection()||'')){ openCard(s.kind,x.dataset.id,'row'); return; }
    if(root.classList.contains('lx-facon')&&!a.closest('.lx-fac'))off('sheet',closeSheet); });
  root.addEventListener('change',function(e){ var t=e.target, s=S(), v=t.dataset; if(v.dif){ s.dif=t.checked; keep(drawBody); } else if(v.set==='sort'){ s.sort=t.value; update(); } else if(v.set==='group'){ s.group=t.value; s.folded={}; update(); } else if(v.fv)setF(v.fv,v.v);
    else if(v.col){ var c=colsOf(s), all=keys(COLS[s.kind]); c=t.checked?c.concat(v.col):c.filter(function(x){return x!==v.col;}); c=all.filter(function(x){return c.indexOf(x)>=0;}); s.cols=c.join()===fits(s).join()?null:c; update(); }
    else if(v.pick){ if(t.checked&&s.cmp.length>=PICK){ t.checked=false; toast(T('Up to four at a time','Не больше четырёх сразу','עד ארבע בבת אחת')); return; } toggle(s.cmp,v.pick); if(s.cmp.length<2)s.cmpOn=false; keep(drawTray); address(); } });
  root.addEventListener('input',function(e){ var t=e.target, s=S(); if(t===E.q){ s.q=t.value; s.all=false; cancelAnimationFrame(typing); typing=requestAnimationFrame(function(){ update(); top0(); }); } else if(t.dataset.fq){ s.fq[t.dataset.fq]=t.value; keep(drawFacets); } });
  root.addEventListener('toggle',function(e){ var x=e.target; if(x.dataset&&x.dataset.fx)S().shut[x.dataset.fx]=!x.open; },true);
  root.addEventListener('submit',function(e){ e.preventDefault(); if(!PL.side){ E.q.blur(); return; } if(R.rows[0]&&S().q)openCard(S().kind,R.rows[0].id,'row'); });
  root.addEventListener('keydown',function(e){ var t=e.target, s=S(), key=e.key, links=function(){ return Q('.lx-body .lx-n',true); };
    if(e.isComposing||e.ctrlKey||e.metaKey||e.altKey)return;
    if(key==='Escape'){ var m=Q('.lx-menu[open]'); if(m){ m.open=false; m.querySelector('summary').focus(); } else if(root.classList.contains('lx-facon'))off('sheet',closeSheet); else if(s.open&&t!==E.q)closeCard(); else if(s.q){ act('clear'); } else if(s.open)closeCard(); else if(s.cmpOn)act('cmpoff'); else return; e.preventDefault(); e.stopPropagation(); return; }
    if(key==='Tab'&&s.open&&!PL.side&&E.card.contains(t)){ var f=Array.prototype.filter.call(E.card.querySelectorAll('a[href],button:not([disabled]),input,summary,[tabindex="0"]'),function(x){return x.offsetParent;}); if(f.length){ if(e.shiftKey&&(t===f[0]||t===E.card.querySelector('.lx-cb'))){ e.preventDefault(); f[f.length-1].focus(); } else if(!e.shiftKey&&t===f[f.length-1]){ e.preventDefault(); f[0].focus(); } } return; }
    if(t===E.q&&key==='ArrowDown'){ var l0=links()[0]; if(l0){ e.preventDefault(); l0.focus(); } return; }
    if(t.classList.contains('lx-n')&&E.body.contains(t)&&/^(ArrowDown|ArrowUp|Home|End|PageDown|PageUp)$/.test(key)){ var ls=links(), i=ls.indexOf(t), j=key==='ArrowDown'?i+1:key==='ArrowUp'?i-1:key==='Home'?0:key==='End'?ls.length-1:key==='PageDown'?Math.min(ls.length-1,i+10):Math.max(0,i-10); e.preventDefault(); if(j<0){ E.q.focus(); return; } if(ls[j]){ ls[j].focus({preventScroll:true}); var id=ls[j].dataset.open, rw=ls[j].closest('.lx-row'); if(s.open&&PL.side){ clearTimeout(step.t); step.t=setTimeout(function(){ openCard(s.kind,id,'row'); },90); } var was=Q('.lx-row.cur'); if(!flows()){ if(was)was.classList.remove('cur'); rw.classList.add('cur'); see(id); if(!s.open)rw.classList.remove('cur'); } else rw.scrollIntoView({block:'nearest'}); } return; }
    if(key==='/'&&!/^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName)){ e.preventDefault(); e.stopPropagation(); E.q.focus({preventScroll:true}); E.q.select(); return; }
    if(key.length===1&&key!==' '&&!e.defaultPrevented&&!/^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName)&&!E.card.contains(t)){ E.q.focus({preventScroll:true}); } });
  document.addEventListener('click',function(e){ if(!root.contains(e.target))closeMenus(); });
  if(window.ResizeObserver){ var ro=new ResizeObserver(function(){ if(!root.clientWidth)return; if(layout()){ update(true); drawCard(); } }); ro.observe(root); } else window.addEventListener('resize',function(){ if(layout()){ update(true); drawCard(); } });
  // the record pages are read a moment before they are asked for
  var warm=0; root.addEventListener('pointerover',function(e){ if(e.pointerType==='touch'||location.protocol==='file:')return; var x=e.target.closest&&e.target.closest('.lx-row'); clearTimeout(warm); if(x)warm=setTimeout(function(){ load(S().kind,x.dataset.id).catch(function(){}); },120); });
  if(window.MutationObserver)new MutationObserver(function(){ var l=document.documentElement.lang; if(LANGI[l]!=null&&l!==L){ L=l; QC={}; pages={}; if(E.q){ var y=E.body.scrollTop; frame(); update(true); drawCard(); E.body.scrollTop=y; if(S().open)see(S().open); } } }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  function lang(){ if(LANGI[document.documentElement.lang]!=null)L=document.documentElement.lang; }
  function show(kind,str){ lang(); lay=[]; depth=0; root.classList.remove('lx-facon'); if(!o.page&&history.state&&history.state.lx)try{ history.replaceState(null,'',location.href); }catch(e){} if(str!=null){ restore(kind,str); } else { k=kind; frame(); update(true); drawCard(); } if(!o.page)address(); }
  if(o.page){ window.addEventListener('popstate',function(){ back(k,location.hash.slice(1)); }); window.addEventListener('hashchange',function(){ if(location.hash!==frag()&&!(frag()==='#'&&!location.hash))back(k,location.hash.slice(1)); }); show(k,location.hash.slice(1)); }
  return {show:show,restore:function(kind,str){ lang(); back(kind,str); },kind:function(){return k;},frag:frag,focus:function(){ if(E.q)E.q.focus({preventScroll:true}); },root:root,state:function(){return S();},rows:function(){return R?R.rows.map(function(r){return r.id;}):[];}};
}
function style(){ if(document.getElementById('lx-css'))return; var s=document.createElement('style'); s.id='lx-css'; s.textContent=CSS; document.head.appendChild(s); }
window.__Lists.mount=function(root,opts){ style(); return mount(root,opts); };
window.__Lists.dec=dec; window.__Lists.enc=enc; window.__Lists._.result=result; window.__Lists._.fresh=fresh; window.__Lists._.FACETS=FACETS; window.__Lists._.COLS=COLS; window.__Lists._.tally=tally;
// an index of the record pages: <div data-lists="machines" data-up="../"> is replaced by the list
function boot(){ Array.prototype.forEach.call(document.querySelectorAll('[data-lists]'),function(x){ if(x.dataset.on)return; x.dataset.on='1'; var up=x.dataset.up||''; window.__Lists.page=window.__Lists.mount(x,{kind:x.dataset.lists,page:true,href:function(kind,id){ return up+(kind==='machines'?'machine/':'organisation/')+id+'.html'; }}); }); }
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot); else boot();
})();
