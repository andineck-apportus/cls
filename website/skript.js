// Alles funktioniert auch ohne Skript; es ergänzt Ansicht, Suche, Fragenwechsel und Häkchen.
{
const $=(s,w=document)=>w.querySelector(s),$$=(s,w=document)=>[...w.querySelectorAll(s)];
// Hell oder dunkel: Ohne Wahl gilt die Einstellung des Geräts (setzt website/ansicht.js im Seitenkopf)
const A=$('.ansicht');
if(A){
  const nenne=()=>{const t=document.documentElement.dataset.ansicht==='dunkel'?'Helle Ansicht':'Dunkle Ansicht';A.setAttribute('aria-label',t);A.title=t;};
  A.onclick=()=>window.clsAnsicht(document.documentElement.dataset.ansicht==='dunkel'?'hell':'dunkel');
  document.addEventListener('cls-ansicht',nenne);nenne();
}
// Startseite: Antwort und nächste Frage
const F=$('#fragen');
if(F){
  const L=JSON.parse(F.textContent),zeig=$('#zeig'),a=$('#antwort');let n=0;
  const setze=()=>{const q=L[n];$('#frage').textContent=q.f;$('#aus').textContent=q.s;$('#loesung').textContent=q.a;$('#mehr').href=q.u;$('#mehr').textContent='Zum Impuls: '+q.t;zu(true);};
  const zu=x=>{a.hidden=x;zeig.setAttribute('aria-expanded',!x);zeig.textContent=x?'Antwort zeigen':'Antwort verbergen';};
  $$('.nurjs').forEach(e=>e.hidden=false);zu(true);
  zeig.onclick=()=>zu(!a.hidden);$('#naechste').onclick=()=>{n=(n+1)%L.length;setze();};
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
}
}
