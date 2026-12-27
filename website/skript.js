// Alles funktioniert auch ohne Skript; es ergänzt Ansicht, Suche, Fragenwechsel, Häkchen und die Abdeckung nach Alter.
{
const $=(s,w=document)=>w.querySelector(s),$$=(s,w=document)=>[...w.querySelectorAll(s)];
// Hell oder dunkel: Ohne Wahl gilt die Einstellung des Geräts (setzt website/ansicht.js im Seitenkopf)
const A=$('.ansicht');
if(A){
  const nenne=()=>{const t=document.documentElement.dataset.ansicht==='dunkel'?'Helle Ansicht':'Dunkle Ansicht';A.setAttribute('aria-label',t);A.title=t;};
  A.onclick=()=>window.clsAnsicht(document.documentElement.dataset.ansicht==='dunkel'?'hell':'dunkel');
  document.addEventListener('cls-ansicht',nenne);nenne();
}
// Startseite: zufällige Frage aus dem ganzen Fundus. Das Gerät merkt sich, welche schon dran waren; sind alle durch, beginnt es neu gemischt.
const F=$('#fragen');
if(F){
  const zeig=$('#zeig'),a=$('#antwort'),lies=()=>{try{return JSON.parse(localStorage.getItem('cls-fragen')||'[]');}catch{return [];}};
  let war=lies();if(!Array.isArray(war))war=[];
  const zu=x=>{a.hidden=x;zeig.setAttribute('aria-expanded',!x);zeig.textContent=x?'Antwort zeigen':'Antwort verbergen';};
  const zieh=L=>{
    let neu=L.filter(q=>!war.includes(q.i));if(!neu.length){war=war.slice(-Math.min(20,L.length>>1));neu=L.filter(q=>!war.includes(q.i));}
    const q=neu[Math.floor(Math.random()*neu.length)];war.push(q.i);try{localStorage.setItem('cls-fragen',JSON.stringify(war));}catch{}return q;};
  const setze=q=>{$('#frage').textContent=q.f;$('#loesung').textContent=q.a;$('#mehr').href=q.u;$('#mehr').textContent=q.s+' · '+q.t;zu(true);};
  const da=()=>F.classList.add('da');
  $$('.nurjs').forEach(e=>e.hidden=false);zu(true);zeig.onclick=()=>zu(!a.hidden);
  fetch('fragen.json').then(r=>r.json()).then(L=>{setze(zieh(L));$('#naechste').onclick=()=>setze(zieh(L));}).catch(()=>$('#naechste').hidden=true).finally(da);
}
// Entdecken: suchen und nach Teil der Bibel filtern
const S=$('#suche');
if(S){
  const G=$$('.gruppe'),K=$$('.wahl button'),norm=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const E=G.flatMap(g=>$$('li',g).map(li=>({li,g,t:norm(li.dataset.t)})));let teil=new URLSearchParams(location.search).get('teil')||'';
  const los=()=>{
    const w=norm(S.value).split(/\s+/).filter(Boolean);let z=0;
    for(const e of E){const ja=(!teil||e.g.id===teil)&&w.every(x=>e.t.includes(x));e.li.hidden=!ja;z+=ja;}
    for(const g of G)g.hidden=!$$('li',g).some(li=>!li.hidden);
    for(const k of K)k.setAttribute('aria-pressed',k.dataset.g===teil);
    $('#stand').textContent=z?`${z} ${z===1?'Impuls':'Impulse'}`:'Nichts gefunden. Versuch es mit einem Namen, einem Ort oder einem Buch der Bibel.';
  };
  for(const k of K)k.onclick=()=>{teil=k.dataset.g;los();};
  if(!G.some(g=>g.id===teil))teil='';S.oninput=los;$('.suche').hidden=false;los();
}
// Leseplan: Häkchen bleiben auf diesem Gerät
const H=$$('.reihe input');
if(H.length){
  let da=new Set();try{da=new Set(JSON.parse(localStorage.getItem('cls-gelesen')||'[]'));}catch{}
  const zahl=r=>{const i=$$('input',r);$('.zahl',r).textContent=`${i.filter(x=>x.checked).length} von ${i.length} gelesen`;};
  for(const i of H){i.checked=da.has(i.value);i.onchange=()=>{da[i.checked?'add':'delete'](i.value);try{localStorage.setItem('cls-gelesen',JSON.stringify([...da]));}catch{}zahl(i.closest('.reihe'));};}
  $$('.reihe').forEach(zahl);
  const alle=$('#alle'),D=$$('.mehr');
  if(alle&&D.length){alle.hidden=false;alle.onclick=()=>{const auf=!D.every(d=>d.open);D.forEach(d=>d.open=auf);nenn();};const nenn=()=>alle.textContent=D.every(d=>d.open)?'Alle zuklappen':'Alle aufklappen';D.forEach(d=>d.addEventListener('toggle',nenn));nenn();}
}
// Abdeckung: bis zu welchem Alter, im Plan oder nur, was abgehakt ist
const T=$('#abdeckung');
if(T){
  const {v:V,n:N,a:P}=JSON.parse(T.textContent),K=Object.keys(V),gesamt=K.reduce((s,k)=>s+V[k].reduce((a,b)=>a+b),0),tsd=n=>n<1e4?String(n):String(n).replace(/\B(?=(\d{3})+$)/g,'’');
  // je Abschnitt: Kapitel → Verse
  for(const p of P)p[3]=p[3].map(u=>{const [a,b]=u.split('-'),[k,c,x]=a.split('.'),[,d,y]=(b||a).split('.');return [k,+c,+x,+d,+y];});
  let da=new Set();try{da=new Set(JSON.parse(localStorage.getItem('cls-gelesen')||'[]'));}catch{}
  const pro=(n,m)=>(n&&n/m<.01?'unter 1':Math.round(100*n/m))+' %',Z=new Map($$('.buecher li').map(li=>[li.dataset.b,{li,i:$$('.kap i',li),s:$('h3 span',li)}])),R=new Map($$('.tab tbody tr').map(r=>[r.dataset.b,r.cells])),B=$$('.regler button'),S=$$('.sicht button');
  let bis=+B.at(-1).dataset.a,sicht=new URLSearchParams(location.search).get('sicht')==='gelesen'?'gelesen':'plan',wo;
  const sammle=(bis,sicht)=>{
    const w=new Map();
    for(const [a,id,t,st] of P){if(a>bis||(sicht==='gelesen'&&!da.has(id)))continue;
      for(const [k,c,x,d,y] of st)for(let q=c;q<=d;q++){const n=V[k][q-1],s=k+'.'+q;if(!w.has(s))w.set(s,{v:new Set(),t:new Map()});const e=w.get(s);for(let z=q===c?x:1;z<=(q===d?y:n);z++)e.v.add(z);e.t.set(id,[a,t]);}}
    return w;};
  const summe=w=>[...w.values()].reduce((s,e)=>s+e.v.size,0);
  const male=()=>{
    wo=sammle(bis,sicht);const n=summe(wo),b=new Set([...wo.keys()].map(s=>s.slice(0,3)));
    $('#z-p').textContent=pro(n,gesamt);$('#z-v').textContent=`${tsd(n)} von ${tsd(gesamt)} Versen`;$('#z-k').textContent=wo.size;$('#z-b').textContent=b.size;
    for(const k of K){const {i,s}=Z.get(k),L=V[k];let m=0,kap=0;L.forEach((g,c)=>{const e=wo.get(k+'.'+(c+1)),x=e?e.v.size:0;m+=x;kap+=!!x;i[c].style.setProperty('--p',!x?0:x===g?10:Math.min(9,Math.max(1,Math.round(10*x/g))));});
      const g=L.reduce((a,b)=>a+b);s.textContent=pro(m,g);const r=R.get(k);r[1].textContent=tsd(m);r[3].textContent=`${kap} von ${L.length}`;}
    for(const x of B){x.classList.toggle('an',+x.dataset.a<=bis);x.setAttribute('aria-pressed',+x.dataset.a===bis);}
    for(const x of S)x.setAttribute('aria-pressed',x.dataset.s===sicht);};
  for(const b of B)b.onclick=()=>{bis=+b.dataset.a;weg();male();};
  for(const b of S)b.onclick=()=>{sicht=b.dataset.s;weg();male();};
  $('.sicht').hidden=false;
  // Sprechblase je Kapitel: beim Darüberfahren, beim Antippen bleibt sie stehen
  const O=document.createElement('div');O.className='blase';O.hidden=true;document.body.append(O);let fest=null;
  const weg=()=>{O.hidden=true;fest=null;$$('.kap i.da').forEach(i=>i.classList.remove('da'));};
  const zeigK=(i,halt)=>{
    const li=i.closest('li'),k=li.dataset.b,c=[...i.parentNode.children].indexOf(i)+1,e=wo.get(k+'.'+c),g=V[k][c-1];O.textContent='';
    const b=document.createElement('b');b.textContent=`${N[k]} ${c}`;O.append(b,e?`${e.v.size} von ${g} Versen`:sicht==='gelesen'?'Noch nicht abgehakt':bis<+B.at(-1).dataset.a?`Kommt bis Alter ${bis} nicht vor`:'Kommt im Leseplan nicht vor');
    if(e){const u=document.createElement('ul'),T=[...e.t];for(const [id,[a,t]] of T.slice(0,6)){const l=document.createElement('li'),x=document.createElement('a');x.href=`../${a}/#${id}`;x.textContent=`Alter ${a}: ${t}`;l.append(x);u.append(l);}if(T.length>6){const l=document.createElement('li');l.textContent=`und ${T.length-6} weitere`;u.append(l);}O.append(u);}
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
