// Alles funktioniert auch ohne Skript; es ergänzt Ansicht, Suche, Fragenwechsel, Häkchen und die Abdeckung nach Alter.
{
const WURZEL=new URL('./',document.currentScript.src).href,$=(s,w=document)=>w.querySelector(s),$$=(s,w=document)=>[...w.querySelectorAll(s)];
// Bibelstellen: Das Fenster und der Text darin kommen von Level Bible (docs/BIBELSTELLEN.md). Hier stehen nur unsere Worte dafür. Lädt es nicht, bleiben es gewöhnliche Links
document.addEventListener('DOMContentLoaded',()=>window.LevelBible?.set({texts:{link:'Hintergrund und Urtext in Level Bible',lord:'Für Gottes Namen JHWH schreiben wir hier «der HERR».',missing:'Diese Stelle gibt es in Level Bible nicht.'}}));
// Stellen, die erst im Browser dazukommen (Fragen, Rätsel): [[Text, Ziel, Name, Adresse]] aus fragen.json, gleich wie marke() in werkzeug/stellen.py
const stellen=L=>L.flatMap(([t,b,n,u],i)=>{const a=document.createElement('a');a.className='bs nb';a.href=u;a.dataset.b=b;a.dataset.t=n;a.textContent=t;return i?['; ',a]:[a];});
// Hell oder dunkel: Ohne Wahl gilt die Einstellung des Geräts (setzt website/ansicht.js im Seitenkopf)
const A=$('.ansicht');
if(A){
  const nenne=()=>{const t=document.documentElement.dataset.ansicht==='dunkel'?'Helle Ansicht':'Dunkle Ansicht';A.setAttribute('aria-label',t);A.title=t;};
  A.onclick=()=>window.clsAnsicht(document.documentElement.dataset.ansicht==='dunkel'?'hell':'dunkel');
  document.addEventListener('cls-ansicht',nenne);nenne();
}
// Mitlesen: Knopf für Rückmeldungen nur auf Geräten, auf denen ein Einladungslink geöffnet wurde (website/mitlesen.js)
{let da=$('#mitlesen');try{da=da||localStorage.getItem('cls-mitlesen');}catch{}
if(da){const c=document.createElement('link'),j=document.createElement('script');c.rel='stylesheet';c.href=WURZEL+'mitlesen.css';j.src=WURZEL+'mitlesen.js';document.head.append(c,j);}}
// Startseite: zufällige Frage aus dem ganzen Fundus. Das Gerät merkt sich, welche schon dran waren; sind alle durch, beginnt es neu gemischt. Auf einem neuen Gerät kommen zuerst sechs Fragen, die man ohne Vorwissen raten kann.
const F=$('#fragen');
if(F){
  const zeig=$('#zeig'),a=$('#antwort'),lies=()=>{try{return JSON.parse(localStorage.getItem('cls-fragen')||'[]');}catch{return [];}};
  let war=lies();if(!Array.isArray(war))war=[];
  const zu=x=>{a.hidden=x;zeig.setAttribute('aria-expanded',!x);zeig.textContent=x?'Antwort zeigen':'Antwort verbergen';};
  const zieh=L=>{
    let neu=L.filter(q=>!war.includes(q.i));if(!neu.length){war=war.slice(-Math.min(20,L.length>>1));neu=L.filter(q=>!war.includes(q.i));}
    const q=neu[Math.floor(Math.random()*neu.length)];war.push(q.i);try{localStorage.setItem('cls-fragen',JSON.stringify(war));}catch{}return q;};
  const setze=q=>{$('#frage').textContent=q.f||'Welche Geschichte ist das?';male3($('#drei'),q.z,'');$('#loesung').textContent=q.a+(q.z?'.':'');$('#ort').replaceChildren(...stellen(q.b));$('#mehr').href=q.u;$('#mehr').textContent=q.z?'Zur Geschichte':q.t;zu(true);};
  const da=()=>F.classList.add('da');
  $$('.nurjs').forEach(e=>e.hidden=false);zu(true);zeig.onclick=()=>zu(!a.hidden);
  fetch('fragen.json').then(r=>r.json()).then(A=>{const L=A,leicht=L.filter(q=>q.f&&q.g!=='g'&&/[,:].* oder /.test(q.f));const dran=()=>war.length<6&&leicht.length>9?leicht:L;setze(zieh(dran()));$('#naechste').onclick=()=>setze(zieh(dran()));}).catch(()=>$('#naechste').hidden=true).finally(da);
}
// Suche: andere Schreibweisen und bekannte Namen von Geschichten; Fragewörter zählen nicht
const ANDERS={goliath:'goliat',ruth:'rut',esther:'ester',moses:'mose',elias:'elija',elia:'elija',elisa:'elischa',jonas:'jona',ijob:'hiob',elisabeth:'elisabet',elsbeth:'elisabet',bethlehem:'betlehem',nazareth:'nazaret',gethsemane:'getsemani',kapernaum:'kafarnaum',golgatha:'golgota',noemi:'noomi',hiskia:'hiskija',josia:'joschija',ezechiel:'hesekiel',kohelet:'prediger',apokalypse:'offenbarung',genesis:'1. mose',exodus:'2. mose',levitikus:'3. mose',numeri:'4. mose',deuteronomium:'5. mose',sprichworter:'spruche',
  weihnachten:'jesus geboren',krippe:'jesus geboren',christkind:'jesus geboren','heilige drei konige':'sterndeuter','drei konige':'sterndeuter','weisen aus dem morgenland':'sterndeuter',ostern:'grab',auferstehung:'grab',karfreitag:'kreuz',kreuzigung:'kreuz',grundonnerstag:'passa',abendmahl:'mahl',eucharistie:'mahl',herrenmahl:'mahl',kommunion:'mahl',erstkommunion:'mahl',sintflut:'flut',regenbogen:'bogen wolken',turmbau:'turm babel','barmherziger samariter':'samaritaner','barmherzige samariter':'samaritaner',samariter:'samaritaner','alterer bruder':'altere bruder','verlorener sohn':'jungere sohn','verlorene sohn':'jungere sohn','vater unser':'vaterunser',unservater:'vaterunser','unser vater':'vaterunser','zehn gebote':'gebote','10 gebote':'gebote',schabbat:'sabbat',pessach:'passa',paradies:'eden',taufe:'getauft',konfirmation:'getauft',firmung:'pfingsten',advent:'gabriel',palmsonntag:'einzug','dreikonigstag':'sterndeuter',dreikonige:'sterndeuter',pascha:'passa',pfingstsonntag:'pfingsten',auffahrt:'himmelfahrt','christi himmelfahrt':'himmelfahrt',heiligabend:'jesus geboren',ostersonntag:'grab',ostermontag:'grab',pfingstmontag:'pfingsten',dreikonig:'sterndeuter',epiphanie:'sterndeuter',paschafest:'passa','adam und eva':'garten eden'};
const FRAGEWORT=/ (wer|was|wo|wie|wann|warum|ist|war|sind|waren|heisst|hat|ein|eine|einen|der|die|das|den|dem|von|vom|und|uber|geschichte)(?= )/g;
const anders=(q,n)=>{for(const k in ANDERS)q=q.replace(` ${k} `,n(ANDERS[k]));const o=q.replace(FRAGEWORT,'');return o.trim()?o:q;};
// Entdecken: suchen und nach Teil der Bibel filtern
const S=$('#suche');
if(S){
  const G=$$('.gruppe'),K=$$('.wahl button'),norm=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,''),anfang=S.dataset.anfang?' ':'',glatt=t=>anfang?norm(t).replace(/[^a-z0-9]+/g,' '):norm(t);   // bei Personen zählt nur der Wortanfang: «Maria» findet nicht «Samaria»
  const E=G.flatMap(g=>$$('li[data-t]',g).map(li=>({li,g,t:anfang+glatt(li.dataset.t),n:li.dataset.n?' '+glatt(li.dataset.n).replace(/[^a-z0-9]+/g,' ')+' ':''}))),AB=$('#auchbei');let auch=false;let teil=new URLSearchParams(location.search).get('teil')||'';
  const los=()=>{
    const w=anders(` ${glatt(S.value).trim()} `,t=>` ${glatt(t)} `).split(/\s+/).filter(Boolean);let z=0,rest=0;const ja=e=>(!teil||e.g.id===teil||(e.li.dataset.g||'').split(' ').includes(teil))&&w.every(x=>e.t.includes(anfang+x)),heisst=e=>w.every(x=>e.n.includes(' '+x+' ')),nurName=AB&&w.length&&!auch&&E.some(e=>ja(e)&&heisst(e));
    for(const e of E){const j=ja(e),zeig=j&&(!nurName||heisst(e));e.li.hidden=!zeig;z+=zeig;rest+=j&&!zeig;}
    if(AB){AB.hidden=!rest;AB.textContent=`Kommt auch bei ${rest} anderen vor`;}
    for(const g of G){g.hidden=!$$('li',g).some(li=>!li.hidden);const d=g.matches('.klapp')&&$('details',g);if(d)d.open=!!(w.length||teil);}
    for(const k of K)k.setAttribute('aria-pressed',k.dataset.g===teil);
    const bf=$('.bogenfeld');if(bf){teil?bf.dataset.teil=teil:delete bf.dataset.teil;$$('.bo',bf).forEach(b=>b.classList.toggle('an',b.dataset.g===teil));}
    const s=$('#stand');s.textContent=z?`${z} ${z===1?s.dataset.eins||'Impuls':s.dataset.viele||'Impulse'}`:'Nichts gefunden. Versuch es mit einem Namen, einem Ort oder einem Buch der Bibel.';
  };
  for(const k of K)k.onclick=()=>{teil=k.dataset.g;los();};
  if(!K.some(k=>k.dataset.g===teil))teil='';S.oninput=()=>{auch=false;los();};if(AB)AB.onclick=()=>{auch=true;los();};$('.suche').hidden=false;$$('.wahl.nurjs').forEach(e=>e.hidden=false);los();
}
// Karte: den Weg Station für Station gehen
const RE=$('#reise');
if(RE&&$('#vor',RE)){
  const L=$$('.halte>li',RE),N=e=>(e.dataset.n||'').split(',').map(Number),T=$$('svg [data-n]',RE),FI=$$('figure[data-n]',RE),hier=$('p.hier',RE),vor=$('#vor'),rueck=$('#rueck');let k=0;
  const geh=n=>{
    k=n;RE.classList.toggle('unterwegs',k>0);
    for(const e of T){const z=N(e);e.classList.toggle('an',z.some(x=>x<=k));e.classList.remove('jetzt');if(z.includes(k)){void e.getBoundingClientRect();e.classList.add('jetzt');}}
    FI.forEach(f=>f.classList.toggle('jetzt',N(f).includes(k)));const F=FI.find(f=>f.classList.contains('jetzt'));if(k&&F&&F.getBoundingClientRect().top<0)F.scrollIntoView();   // zwei Karten: unterwegs nur die, auf der man gerade steht
    L.forEach((l,i)=>l.classList.toggle('jetzt',i+1===k));hier.textContent='';
    if(k){const b=document.createElement('b');b.textContent=`${k} von ${L.length}: ${$('h2',L[k-1]).firstChild.textContent}`;hier.append(b,$('p',L[k-1]).textContent);const g=$('.im a',L[k-1]);if(g){const a=document.createElement('a');a.href=g.href;a.textContent='Diese Geschichte lesen: '+g.textContent;hier.append(a);}}
    vor.textContent=!k?'Losgehen':k<L.length?'Weiter':'Nochmals von vorn';rueck.hidden=!k;};
  vor.onclick=()=>geh(k<L.length?k+1:0);rueck.onclick=()=>geh(k-1);$('.gang',RE).hidden=false;
  for(const e of T)e.addEventListener('click',()=>{const z=N(e);geh(z.find(x=>x>k)||z[0]);});
  const m=location.hash.match(/^#s(\d+)$/);if(m&&+m[1]<=L.length)geh(+m[1]);   // die Sprungmarken stehen über der Karte
}
// Leseplan: suchen über alle Abschnitte von 0 bis 15
const PS=$('#plansuche');
if(PS){
  // «1. Mose» wird zu einem Wort, «Psalm 23» sucht Buch und Kapitel zusammen
  const norm=t=>' '+t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9|]+/g,' ').trim()+' ',buch=t=>norm(t).replace(/ (\d) (?=mo|sam|kon|chr|kor|the|tim|pet|joh)/g,' $1'),f=$('input',PS),st=$('.stand',PS),L=$('.treffer',PS);let X;
  const holen=()=>X||=fetch(WURZEL+'leseplan.json').then(r=>r.json()).then(D=>D.map(d=>({d,t:norm(d[0]),n:buch(d[3]),i:norm(d[4])})));
  const hat=(t,w,ganz)=>w instanceof RegExp?w.test(t):t.includes(ganz?w+' ':w);
  // Rang: ganzes Wort im Titel, ganzer Name, Wortanfang im Titel, Wortanfang im Namen, im Inhalt
  const RANG=[(e,w)=>hat(e.t,w,1),(e,w)=>hat(e.t,w,1)||hat(e.n,w,1),(e,w)=>hat(e.t,w),(e,w)=>hat(e.t,w)||hat(e.n,w),(e,w)=>hat(e.t,w)||hat(e.n,w)||hat(e.i,w)];
  // Nachschlagen (Mensch, Buch, Fest, Karte) steht nach den Geschichten, bei «Wer ist …?» davor
  let zuerst=false;const rang=e=>e[0]*2+(e[1][5]?zuerst&&e[0]<2?-9:1:0);
  const los=async()=>{
    const roh=buch(f.value),q=anders(roh,buch),wer=/^ wer /.test(roh),W=(q.match(/ \d?[a-z]+ \d+(?= )| \S+/g)||[]).map(w=>{const m=w.match(/^( \d?[a-z]+) (\d+)$/);return m?new RegExp(m[1].replace(/psalmen$/,'psalm')+'[a-z]* '+m[2]+' '):w;});
    zuerst=wer;$('#alle').hidden=!!W.length;if(!W.length){st.textContent='';L.replaceChildren();return;}
    let D;try{D=await holen();}catch{X=null;st.textContent='Die Suche braucht gerade eine Verbindung zum Internet.';return;}
    if(roh!==buch(f.value))return;
    const T=D.map(e=>[RANG.findIndex(g=>W.every(w=>g(e,w))),e.d]).filter(e=>e[0]>=0).sort((a,b)=>rang(a)-rang(b));
    st.textContent=T.length?`${T.length} Treffer${T.length>60?', die ersten 60 stehen hier':''}`:'Nichts gefunden. Versuch es mit einem Namen, einem Ort oder einem Buch der Bibel.';
    L.replaceChildren(...T.slice(0,60).map(([,d])=>{const l=document.createElement('li'),a=document.createElement('a'),b=document.createElement('b'),s=document.createElement('span');a.href=d[2];b.textContent=d[0];s.textContent=d[1];a.append(b,s);l.append(a);return l;}));};
  f.oninput=los;f.onfocus=()=>holen().catch(()=>X=null);PS.hidden=false;const von=new URLSearchParams(location.search).get('q');if(von&&!f.value)f.value=von;if(f.value)los();
}
// Vom Leseplan in die Welt der Bibel und wieder zurück: Das Fenster merkt sich die letzte Geschichte
try{
  const wo=location.href.slice(WURZEL.length);
  if(/^leseplan\/\d+\/[^/]+\//.test(wo))sessionStorage.setItem('cls-zurueck',JSON.stringify([location.href.split('#')[0],$('h1').textContent]));
  else if(wo.startsWith('welt/')){const z=JSON.parse(sessionStorage.getItem('cls-zurueck')||'null');if(z&&z[0].startsWith(WURZEL)){const p=document.createElement('p'),a=document.createElement('a');p.className='zurueck';a.href=z[0];a.textContent='Zurück zu: '+z[1];p.append(a);$('main').append(p);}}
  else if(!/^(entdecken|lesepfade)\/./.test(wo))sessionStorage.removeItem('cls-zurueck');
}catch{}
// Elf Schritte: Was war zuerst?
const ZU=$('#zuerst');
if(ZU){
  const D=JSON.parse($('script',ZU).textContent),P=$('.paar',ZU),l=$('.loes',ZU),n=$('button.kn',ZU);let alt=[];
  const neu=()=>{let a,b;do{a=D[Math.random()*D.length|0];b=D[Math.random()*D.length|0];}while(a[0]===b[0]||alt.includes(a)||alt.includes(b));alt=[a,b];
    l.textContent='';n.hidden=true;const frueh=a[0]<b[0]?a:b;
    P.replaceChildren(...[a,b].map(x=>{const k=document.createElement('button');k.type='button';k.textContent=x[1];
      k.onclick=()=>{[...P.children].forEach((e,i)=>{const y=[a,b][i],m=document.createElement('small');e.disabled=true;e.classList.toggle('ja',y===frueh);m.textContent=`Schritt ${y[0]}: ${y[3]} (${y[2]})`;e.append(m);});
        const q=document.createElement('a');q.href='#'+frueh[4];q.textContent='Zum Schritt\u00a0'+frueh[0];l.append((x===frueh?'Genau, das war früher. ':'Es war andersherum. Knifflig! '),q);n.hidden=false;};
      return k;}));};
  n.onclick=()=>{neu();$('button',P).focus();};neu();ZU.hidden=false;
}
// Rätselkasten: zufällig aus allen Rätseln dieser Sammlung
for(const Q of $$('.quiz')){
  const V=Q.dataset.q.split(','),wurzel=new URL('../../',location.href);
  fetch(new URL('fragen.json',wurzel)).then(r=>r.json()).then(A=>{
    const L=A.filter(q=>V.some(v=>q.i.startsWith(v)));let R=[];const d=$('details',Q),n=$('button',Q);
    n.onclick=()=>{if(!R.length)R=[...L].sort(()=>Math.random()-.5);const q=R.pop();d.open=false;$('.gross',Q).textContent=q.f;$('p b',d).textContent=q.a;$('.ort',d).replaceChildren(...stellen(q.b));const a=$('.mehr',d);a.textContent=q.t==='Wer ist wer?'?'Mehr dazu':q.t;a.href=new URL(q.u,wurzel);};
    n.onclick();n.hidden=false;}).catch(()=>{});
}
// Wer von einem Rätsel oder Link kommt, sieht den Eintrag offen
const zielauf=()=>{let z;try{z=location.hash.length>1&&document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch{}const d=z&&z.matches('.leute>li,.festkarten>li,.buchkarten>li')&&($('details.fach',z)||$('details',z));if(d)d.open=true;};
addEventListener('hashchange',zielauf);zielauf();
// Leseplan: Häkchen bleiben auf diesem Gerät
const H=$$('.karte input,.gelesen input');
if(H.length){
  let da=new Set();try{da=new Set(JSON.parse(localStorage.getItem('cls-gelesen')||'[]'));}catch{}
  const zahl=r=>{if(!r)return;const i=$$('input',r),n=i.filter(x=>x.checked).length;$('.zahl',r).textContent=n?`${n} von ${i.length} gelesen`:`${i.length} Abschnitt${i.length>1?'e':''}`;};
  for(const i of H){i.checked=da.has(i.value);i.onchange=()=>{da[i.checked?'add':'delete'](i.value);try{localStorage.setItem('cls-gelesen',JSON.stringify([...da]));}catch{}zahl(i.closest('.reihe'));};}
  $$('.reihe').forEach(zahl);
  // «Überrasch uns»: ein zufälliger Abschnitt, lieber einer, der noch nicht dran war
  const z=$('#zufall');
  if(z){z.hidden=false;z.onclick=()=>{const K=$$('.reihe .karte:not([data-h])'),N=K.filter(k=>!$('input',k).checked),W=N.length?N:K;location.href=$('a',W[Math.floor(Math.random()*W.length)]).href;};}
}
// Vers zum Mitnehmen: Wörter verstecken und wieder antippen
const M=$('#vers');
if(M){
  const b=$('blockquote',M),weg=$('#weg'),her=$('#her'),T=b.textContent.split(/(\s+)/);b.textContent='';
  const W=T.map(t=>{if(/^\s*$/.test(t)){b.append(t);return null;}const m=t.match(/^([«‹(]*)(.*?)([.,;:!?»›)]*)$/),s=document.createElement('span');s.textContent=m[2];b.append(m[1],s,m[3]);return s;}).filter(Boolean);
  const zu=new Set(),stand=()=>{her.hidden=!zu.size;weg.hidden=zu.size===W.length;weg.textContent=zu.size?'Noch mehr verstecken':'Wörter verstecken';};
  const auf=i=>{const s=document.createElement('span');s.textContent=W[i].textContent;W[i].replaceWith(s);W[i]=s;zu.delete(i);};
  const deck=i=>{const k=document.createElement('button');k.type='button';k.className='w';k.textContent=W[i].textContent;k.setAttribute('aria-label','Verstecktes Wort zeigen');k.onclick=()=>{auf(i);stand();};W[i].replaceWith(k);W[i]=k;zu.add(i);};
  weg.onclick=()=>{const R=W.map((_,i)=>i).filter(i=>!zu.has(i));for(let n=Math.max(1,Math.ceil(W.length/4));n&&R.length;n--)deck(R.splice(Math.floor(Math.random()*R.length),1)[0]);stand();if(weg.hidden)her.focus();};
  her.onclick=()=>{[...zu].forEach(auf);stand();weg.focus();};
  $('.nurjs',M).hidden=false;
}
// Rätsel: Fragen und Geschichten, die man an drei Zeichen erkennt
const SVG='http://www.w3.org/2000/svg',male3=(e,Z,r)=>{e.textContent='';for(const z of Z||[]){const s=document.createElementNS(SVG,'svg'),u=document.createElementNS(SVG,'use');s.setAttribute('aria-hidden','true');u.setAttribute('href',`${r}zeichensatz.svg#${z}`);s.append(u);e.append(s);}};
const misch=L=>{for(let i=L.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[L[i],L[j]]=[L[j],L[i]];}return L;};
const loese=(e,q,r)=>{const a=document.createElement('a');a.href=r+q.u;a.textContent=q.z?'Zur Geschichte':q.t;const o=document.createElement('span');o.className='wo';o.append(...stellen(q.b),' · ',a);e.textContent=q.a+(q.z?'.':'');e.append(o);};
const RU=$('#runde');
if(RU)fetch('../fragen.json').then(r=>r.json()).then(A=>{
  const P=$('.spiel',RU),auf=$('#auf'),wtr=$('#weiter'),L=$('.loes',P),K=$$('.wahl button',RU);let R=[],n=0,wer='';
  const zeige=()=>{const q=R[n];$('.wo',P).textContent=`Rätsel ${n+1} von ${R.length}`;$('.gross',P).textContent=q.f||'Welche Geschichte ist das?';male3($('.bild',P),q.z,'../');L.textContent='';auf.hidden=false;wtr.textContent=n+1<R.length?'Nächstes Rätsel':'Neue Runde';};
  const neu=()=>{const B=A.filter(q=>!wer||(q.g?q.g===wer||q.g==='m':wer==='g'));const Z=misch(B.filter(q=>q.z)),F=misch(B.filter(q=>q.f));R=misch([...Z.slice(0,2),...F.slice(0,Z.length>1?3:5-Z.length)]);n=0;zeige();};
  auf.onclick=()=>{loese(L,R[n],'../');auf.hidden=true;wtr.focus();};wtr.onclick=()=>{if(++n<R.length)zeige();else neu();};
  for(const k of K)k.onclick=()=>{wer=k.dataset.w;K.forEach(x=>x.setAttribute('aria-pressed',x===k));neu();};
  $('.fest',RU).hidden=true;P.hidden=false;$('.wahl',RU).hidden=false;neu();
}).catch(()=>{});
// Abdeckung: bis zu welchem Alter, im Plan oder nur, was auf diesem Gerät als gelesen abgehakt ist
const T=$('#abdeckung');
if(T){
  const {v:V,n:N,a:P}=JSON.parse(T.textContent),K=Object.keys(V),gesamt=K.reduce((s,k)=>s+V[k].reduce((a,b)=>a+b),0),tsd=n=>n<1e4?String(n):String(n).replace(/\B(?=(\d{3})+$)/g,'’');
  // je Abschnitt: Kapitel → Verse
  for(const p of P)for(const n of [3,5])p[n]=p[n].map(u=>{const [a,b]=u.split('-'),[k,c,x]=a.split('.'),[,d,y]=(b||a).split('.');return [k,+c,+x,+d,+y];});
  let da=new Set();try{da=new Set(JSON.parse(localStorage.getItem('cls-gelesen')||'[]'));}catch{}
  const pro=(n,m)=>(n&&n/m<.01?'unter 1':Math.round(100*n/m))+' %',Z=new Map($$('.buecher li').map(li=>[li.dataset.b,{li,i:$$('.kap i',li),s:$('h3 span',li)}])),R=new Map($$('.tab tbody tr').map(r=>[r.dataset.b,r.cells])),B=$$('.regler button'),S=$$('.sicht button');
  let bis=+B.at(-1).dataset.a,sicht=new URLSearchParams(location.search).get('sicht')==='gelesen'?'gelesen':'mehr',wo;
  const sammle=(bis,sicht)=>{
    const w=new Map();
    for(const [a,id,t,st,u,mz] of P){if(a>bis||(sicht==='gelesen'&&!da.has(id)))continue;
      // v: alle Verse, l: nur die aus den Lesetexten
      for(const [L,lese] of [[st,true],[sicht==='mehr'?mz:[],false]])for(const [k,c,x,d,y] of L)for(let q=c;q<=d;q++){const n=V[k][q-1],s=k+'.'+q;if(!w.has(s))w.set(s,{v:new Set(),l:new Set(),t:new Map()});const e=w.get(s);for(let z=q===c?x:1;z<=(q===d?y:n);z++){e.v.add(z);if(lese)e.l.add(z);}if(lese||!e.t.has(id))e.t.set(id,[a,t,u]);}}
    return w;};
  const summe=w=>[...w.values()].reduce((s,e)=>s+e.v.size,0);
  const male=()=>{
    wo=sammle(bis,sicht);const n=summe(wo),b=new Set([...wo.keys()].map(s=>s.slice(0,3)));
    for(const [z,x,m,t] of [['b',b.size,K.length,'Büchern'],['k',wo.size,K.reduce((s,k)=>s+V[k].length,0),'Kapiteln'],['v',n,gesamt,'Versen']]){$(`#z-${z}p`).textContent=pro(x,m);$('#z-'+z).textContent=`${tsd(x)} von ${tsd(m)} ${t}`;}
    for(const k of K){const {i,s}=Z.get(k),L=V[k];let m=0,kap=0;L.forEach((g,c)=>{const e=wo.get(k+'.'+(c+1)),x=e?e.v.size:0,l=e?e.l.size:0,z=n=>!n?0:n===g?10:Math.min(9,Math.max(1,Math.round(10*n/g)));m+=x;kap+=!!x;const p=x>l?Math.min(9,z(l)):z(l);i[c].style.setProperty('--p',p);i[c].style.setProperty('--q',x>l?Math.min(10,Math.max(z(x),p+1)):p);});
      const g=L.reduce((a,b)=>a+b);s.textContent=pro(m,g);const r=R.get(k);r[1].textContent=tsd(m);r[3].textContent=`${kap} von ${L.length}`;}
    for(const x of B){x.classList.toggle('an',+x.dataset.a<=bis);x.setAttribute('aria-pressed',+x.dataset.a===bis);}
    for(const x of S)x.setAttribute('aria-pressed',x.dataset.s===sicht);$('#l-mehr').hidden=sicht!=='mehr';$('#l-voll').textContent=sicht==='gelesen'?'gelesen':'Lesetext';$('#l-leer').textContent=sicht==='gelesen'?'noch nicht gelesen':'kommt nicht vor';
    const E=$('#z-s'),h=P.filter(p=>da.has(p[1])&&p[0]<=bis).length;E.hidden=false;E.innerHTML=sicht==='mehr'?'Alles, was im Leseplan vorkommt, samt den Stellen unter «Mehr dazu».':sicht==='plan'?'Nur die Abschnitte, die der Leseplan zum Lesen vorschlägt.':(h?`Ihr habt im <a href="../">Leseplan</a> ${h===1?'einen Abschnitt':h+' Abschnitte'} abgehakt.`:P.some(p=>da.has(p[1]))?`Bis Alter ${bis} ist noch nichts abgehakt.`:'Hier ist noch nichts abgehakt. Setzt im <a href="../">Leseplan</a> bei einem Abschnitt den Haken, dann füllt sich hier eure Bibel.')+' Die Haken sind nur auf diesem Gerät gespeichert.';};
  for(const b of B)b.onclick=()=>{bis=+b.dataset.a;weg();male();};
  for(const b of S)b.onclick=()=>{sicht=b.dataset.s;weg();male();};
  $('.sicht').hidden=false;
  // Sprechblase je Kapitel: beim Darüberfahren, beim Antippen bleibt sie stehen
  const O=document.createElement('div');O.className='blase';O.hidden=true;document.body.append(O);let fest=null;
  const weg=()=>{O.hidden=true;fest=null;$$('.kap i.da').forEach(i=>i.classList.remove('da'));};
  const zeigK=(i,halt)=>{
    const li=i.closest('li'),k=li.dataset.b,c=[...i.parentNode.children].indexOf(i)+1,e=wo.get(k+'.'+c),g=V[k][c-1];O.textContent='';
    const b=document.createElement('b');b.textContent=`${N[k]} ${c}`;O.append(b,e?`${e.v.size} von ${g} Versen${e.v.size>e.l.size?e.l.size?`, davon ${e.v.size-e.l.size} unter «Mehr dazu»`:' unter «Mehr dazu»':''}`:sicht==='gelesen'?'Noch nicht gelesen':bis<+B.at(-1).dataset.a?`Kommt bis Alter ${bis} nicht vor`:'Kommt im Leseplan nicht vor');
    if(e){const u=document.createElement('ul'),T=[...e.t];for(const [id,[a,t,s]] of T.slice(0,6)){const l=document.createElement('li'),x=document.createElement('a');x.href=`../${a}/${s}/`;x.textContent=`Alter ${a}: ${t}`;l.append(x);u.append(l);}if(T.length>6){const l=document.createElement('li');l.textContent=`und ${T.length-6} weitere`;u.append(l);}O.append(u);}
    O.hidden=false;O.style.pointerEvents=halt?'auto':'none';const r=i.getBoundingClientRect(),w=O.offsetWidth,hh=O.offsetHeight,D=document.documentElement;
    O.style.left=Math.max(16,Math.min(D.clientWidth-w-16,r.left+r.width/2-w/2))+scrollX+'px';O.style.top=(r.top>hh+14?r.top-hh-10:r.bottom+10)+scrollY+'px';
    $$('.kap i.da').forEach(x=>x.classList.remove('da'));if(halt)i.classList.add('da');};
  const F=$('#buecher'),K1=e=>e.target.closest('.kap i');
  F.addEventListener('pointerover',e=>{if(e.pointerType==='mouse'&&!fest){const i=K1(e);i?zeigK(i):weg();}});F.addEventListener('pointerleave',()=>{if(!fest)weg();});
  document.addEventListener('click',e=>{if(O.contains(e.target))return;const i=F.contains(e.target)&&K1(e);if(i&&i!==fest){zeigK(i,true);fest=i;}else weg();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')weg();});
  male();
}
}
