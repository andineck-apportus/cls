// Jede Bibelstelle ist ein gewöhnlicher Link mit data-b="MRK.4.35-MRK.4.41". Dieses Skript öffnet den Text stattdessen in einem Fenster auf der Seite.
// Ohne Skript, mit gedrückter Ctrl- oder Cmd-Taste und bei einem Fehler führt der Link nach Level Bible oder in die Lutherbibel (docs/BIBELSTELLEN.md).
{
const TEXTE=new URL('bibel/',document.currentScript.src),lager=new Map(),fremd=a=>a.hostname!=='levelbible.pages.dev';
const el=(n,p={},...k)=>{const e=document.createElement(n);for(const [x,w] of Object.entries(p))x in e?e[x]=w:e.setAttribute(x,w);e.append(...k);return e;};
const hol=k=>{if(!lager.has(k))lager.set(k,fetch(new URL(k+'.json',TEXTE)).then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).catch(e=>{lager.delete(k);throw e;}));return lager.get(k);};
// «GEN.4.3-GEN.5.2 GEN.6.1» → je Kapitel ein Ausschnitt [Buch, Kapitel, von Vers, bis Vers]
const ausschnitte=b=>b.split(' ').flatMap(t=>{const [x,y=x]=t.split('-').map(q=>q.split('.').map((z,i)=>i?+z:z)),L=[];for(let c=x[1];c<=y[1];c++)L.push([x[0],c,c===x[1]?x[2]:1,c===y[1]?y[2]:999]);return L;});
// Ein Ausschnitt beginnt oder endet oft mitten in einer Rede: fehlende Anführungszeichen am Rand ergänzen, nie eines doppelt (wie rede() in werkzeug/bibeltext.py)
const PAAR={'»':'«','›':'‹'},ZU={'«':'»','‹':'›'};
const rede=L=>{let vorn='',offen=[];
  for(const z of L.join('')){
    if(ZU[z]){if(z==='‹'&&!offen.length){vorn='«'+vorn;offen=['«'];}else if(offen.at(-1)===z)return L;offen.push(z);}
    else if(PAAR[z]){if(offen.at(-1)===PAAR[z])offen.pop();else if(!offen.length)vorn=PAAR[z]+vorn;else return L;}}
  const M=[...L];M[0]=vorn+M[0];M[M.length-1]+=offen.reverse().map(z=>ZU[z]).join('');return /«\s*«|»\s*»|‹\s*‹|›\s*›/.test(M.join(' '))?L:M;};
// Ziel in Level Bible: ein einzelner Vers führt zum Vers, eine Stelle zum Lesen ab ihrem Anfang, das ganze Kapitel zum Kapitel (wie levelbible() in werkzeug/stellen.py)
const lb=(b,ganz)=>{const [k,c,v]=b.split(' ')[0].split('-')[0].split('.');return `https://levelbible.pages.dev/#/${k}/${c}${ganz?'':!/[ -]/.test(b)?'/'+v:v>1?','+v:''}`;};
// Zitiert wird Level Bible mit dem Datum der Fassung, bei mehreren Abschnitten mit dem jüngsten: Es meint immer die letzte Fassung bis zu diesem Tag
const fassung=X=>{const d=X.flatMap(([k,K,g])=>(K.f||[]).filter(([von],i,F)=>g||von<=k[3]&&(i+1===F.length||F[i+1][0]>k[2])).map(f=>f[1])).sort().at(-1);return d?` Fassung vom ${d.split('-').reverse().join('.')}.`:'';};
let blatt,link,dran=0;
const kopf=t=>el('div',{className:'bs-kopf'},el('h2',{id:'bs-titel',tabIndex:-1,autofocus:true},t),el('button',{type:'button',className:'bs-zu','aria-label':'Schliessen',onclick:()=>blatt.close()},'×'));
const hinaus=(u,t,k='')=>el('a',{href:u,className:k},t+'\u00a0',el('span',{'aria-hidden':'true'},'↗\ufe0e'));
const zeige=(...k)=>{blatt.replaceChildren(...k);if(!blatt.open)blatt.showModal();blatt.scrollTop=0;};
// Verse als Fliesstext; mehrere Bücher bekommen je eine Zwischenüberschrift, eine Lücke ein Auslassungszeichen
function verse(T,mehrere){
  const F=document.createDocumentFragment();let p,buch='',kap=0,letzt,allein=T.length===1&&!T[0][2]&&T[0][0][2]===T[0][0][3];   // ein einzelner Vers braucht keine Nummer, sie steht im Titel
  for(const [[b,c,von,bis],K,ganz] of T){
    const V=K.v.filter(v=>ganz||v[0]>=von&&v[0]<=bis);if(!V.length)continue;const M=rede(V.map(v=>v[1]));
    if(b!==buch){if(mehrere)F.append(el('h3',{},K.k));buch=b;kap=0;}else if(letzt&&!(letzt[0]===c&&letzt[1]===V[0][0]-1)&&!(letzt[0]===c-1&&V[0][0]===1))p.append('[…] ');
    V.forEach((v,i)=>{const [d,n]=v.length>2?v.slice(2):[c,v[0]];if(d!==kap||!i&&kap===0){p=el('p');F.append(p);}
      const da=ganz&&v[0]>=von&&v[0]<=bis;p.append(el('span',da?{className:'da'}:{},allein?'':el('sup',{},d!==kap?`${d},${n}`:`${n}`),M[i]),' ');kap=d;});
    letzt=[c,V.at(-1)[0]];
    for(const [x,y,t] of K.h||[])if(V.some(v=>v[0]>=x&&v[0]<=y)||ganz||x>=von&&x<=bis)F.append(el('p',{className:'fein'},t));
  }
  return F;
}
async function oeffne(a){
  link=a;const name=a.dataset.t||a.textContent.trim(),ich=++dran;
  if(!blatt){blatt=el('dialog',{className:'bs-blatt','aria-labelledby':'bs-titel'});blatt.onclick=e=>{if(e.target===blatt)blatt.close();};blatt.onclose=()=>{dran++;};document.body.append(blatt);}
  if(fremd(a))return zeige(kopf(name),el('p',{},'Dieses Buch ist in Level Bible noch nicht übersetzt. Bis dahin kannst du die Stelle in der Lutherbibel lesen.'),el('p',{className:'bs-fuss'},hinaus(a.href,'Auf bibleserver.com lesen','kn voll')));
  const A=ausschnitte(a.dataset.b),mehrere=new Set(A.map(x=>x[0])).size>1;let n=0,ganz=false,T=[];
  const lade=async()=>{const k=A[n++];T.push([k,await hol(k[0]+'.'+k[1]),false]);};
  const zahl=()=>T.reduce((s,[k,K])=>s+K.v.filter(v=>v[0]>=k[2]&&v[0]<=k[3]).length,0);
  try{await lade();while(n<A.length&&zahl()<40)await lade();}catch{location.href=a.href;return;}
  if(ich!==dran)return;
  const male=()=>{
    const X=ganz?[...new Map(T.map(([k,K])=>[k[0]+k[1],[k,K,true]])).values()]:T,text=el('div',{className:'bs-text'},verse(X,mehrere)),fuss=el('p',{className:'bs-fuss'});
    if(n<A.length)fuss.append(el('button',{type:'button',className:'kn voll',onclick:async e=>{e.target.disabled=true;const y=blatt.scrollTop;try{await lade();}catch{n--;}male();blatt.scrollTop=y;}},'Weiterlesen'));
    else if(T.some(([k,K])=>K.v.some(v=>v[0]<k[2]||v[0]>k[3])))fuss.append(el('button',{type:'button',className:'kn leise',onclick:()=>{ganz=!ganz;male();if(ganz)blatt.querySelector('.da')?.scrollIntoView({block:'center'});}},ganz?'Nur diese Stelle':'Ganzes Kapitel'));
    fuss.append(hinaus(lb(a.dataset.b,ganz),'Hintergrund und Urtext in Level Bible'));
    zeige(kopf(name),text,fuss,el('p',{className:'fein'},'Level Bible, nah am Urtext übersetzt.'+fassung(X)+(/HERR/.test(text.textContent)?' Für Gottes Namen JHWH schreiben wir hier «der HERR».':'')));
  };
  male();
}
document.addEventListener('click',e=>{
  const a=e.target.closest?.('a[data-b]');
  if(!a||e.defaultPrevented||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||!window.HTMLDialogElement)return;
  e.preventDefault();oeffne(a);
});
// Für Stellen, die erst im Browser dazukommen (Fragen, Rätsel): [[Text, Ziel, Name, Adresse]] aus fragen.json
window.clsStellen=L=>{const F=document.createDocumentFragment();L.forEach(([t,b,n,u],i)=>{if(i)F.append('; ');F.append(el('a',{className:'bs nb',href:u||lb(b),'data-b':b,'data-t':n},t));});return F;};
}
