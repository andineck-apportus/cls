// Rückmeldungen von eingeladenen Mitlesenden. Wird nur geladen, wenn auf diesem Gerät ein Code gespeichert ist oder auf der Seite mitlesen/ (docs/MITLESEN.md).
{
const WURZEL=new URL('./',document.currentScript.src),$=(s,w=document)=>w.querySelector(s),$$=(s,w=document)=>[...w.querySelectorAll(s)];
const hol=(k,x)=>{try{return JSON.parse(localStorage.getItem(k))??x;}catch{return x;}},leg=(k,x)=>{try{x==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(x));}catch{}};
const el=(n,a={},...k)=>{const e=document.createElement(n);for(const [x,y] of Object.entries(a))x in e&&x!=='role'?e[x]=y:e.setAttribute(x,y);e.append(...k.filter(x=>x!=null));return e;};
const ARTEN=[['falsch','Stimmt nicht'],['stoert','Stört oder verwirrt'],['fehlt','Hier fehlt etwas'],['gut','Das ist gut']];
const STAND={neu:'Angekommen',uebernommen:'Eingearbeitet',teilweise:'Zum Teil eingearbeitet',nicht:'Nicht übernommen'};
let ich=hol('cls-mitlesen',null);
const ruf=async(pfad,o={},code=ich&&ich.code)=>{
  const r=await fetch(new URL('api/'+pfad,WURZEL),{...o,headers:{authorization:'Bearer '+code,...(o.body?{'content-type':'application/json'}:{})}}),d=await r.json().catch(()=>null);
  if(!r.ok||!d)throw Object.assign(new Error(d&&d.fehler||'Gerade keine Verbindung.'),{status:d?r.status:0});return d;};
// Was nicht gesendet werden konnte, bleibt auf dem Gerät und geht beim nächsten Seitenaufruf hinaus. Die Kennung verhindert, dass etwas doppelt ankommt.
const sende=async()=>{
  let W=hol('cls-mitlesen-wartet',[]);
  for(const r of [...W]){
    try{await ruf('rueckmeldungen',{method:'POST',body:JSON.stringify(r)});}
    catch(e){if(!e.status||e.status===429||e.status>=500||e.status===401)throw e;leg('cls-mitlesen-entwurf',r);W=W.filter(x=>x!==r);leg('cls-mitlesen-wartet',W);throw e;}
    W=W.filter(x=>x!==r);leg('cls-mitlesen-wartet',W);
  }};

/* ---------- Knopf und Blatt auf jeder Seite ---------- */
let knopf,blatt,jetzt;
const seite=()=>'/'+location.href.split(/[?#]/)[0].slice(WURZEL.href.length).replace(/index\.html$/,''),seitentitel=()=>($('h1')||{}).textContent?.trim()||document.title;
const kurz=(t,n)=>t.length>n?t.slice(0,n).replace(/\s+\S*$/,'')+' …':t;
function baue(){
  if(knopf)return;
  knopf=el('button',{className:'ml-knopf',type:'button'},'Rückmeldung');
  // Vor dem Antippen nachsehen, ob Text markiert ist: Danach hebt der Browser die Markierung auf
  let markiert='';knopf.onpointerdown=()=>{markiert=String(getSelection()).trim();};
  knopf.onclick=()=>{const m=markiert||String(getSelection()).trim();markiert='';oeffne(m);};
  blatt=el('dialog',{className:'ml-blatt','aria-labelledby':'ml-titel'});document.body.append(knopf,blatt);
  blatt.addEventListener('close',()=>{if(knopf&&!(jetzt&&jetzt.sucht))knopf.focus({preventScroll:true});});
}
const merke=()=>leg('cls-mitlesen-entwurf',jetzt&&(jetzt.text||jetzt.art)?{seite:jetzt.seite,titel:jetzt.titel,zitat:jetzt.zitat,art:jetzt.art,text:jetzt.text}:null);
function oeffne(zitat=''){
  const alt=hol('cls-mitlesen-entwurf',null);
  jetzt=alt&&alt.seite===seite()?{...alt,zitat:zitat||alt.zitat}:{seite:seite(),titel:seitentitel(),zitat,art:'',text:''};
  zeichne();
}
function zeichne(meldung=''){
  const t=el('textarea',{id:'ml-text',rows:5,maxLength:4000,value:jetzt.text,placeholder:'Ein Satz genügt. Wenn du magst: Wie wäre es besser?'}),stand=el('p',{className:'ml-stand',role:'status'},meldung);
  t.oninput=()=>{jetzt.text=t.value;merke();};
  const arten=el('div',{className:'ml-art',role:'group','aria-label':'Was für eine Rückmeldung ist es? Du kannst es auch weglassen.'},...ARTEN.map(([k,n])=>{const b=el('button',{type:'button','aria-pressed':String(jetzt.art===k)},n);b.onclick=()=>{jetzt.art=jetzt.art===k?'':k;$$('button',arten).forEach((x,i)=>x.setAttribute('aria-pressed',ARTEN[i][0]===jetzt.art));merke();};return b;}));
  const wahl=el('button',{type:'button',className:'ml-link',onclick:suche},jetzt.zitat?'Andere Stelle':'Eine Stelle antippen');
  const wo=el('div',{className:'ml-wo'},jetzt.zitat?el('blockquote',{},kurz(jetzt.zitat,180)):el('p',{},'Zur ganzen Seite: ',el('b',{},jetzt.titel)),wahl);
  if(jetzt.zitat)wo.append(el('button',{type:'button',className:'ml-link',onclick:()=>{jetzt.zitat='';merke();zeichne();}},'Ganze Seite'));
  const los=el('button',{type:'submit',className:'ml-senden'},'Senden');
  const f=el('form',{},el('div',{className:'ml-kopf'},el('h2',{id:'ml-titel'},'Was möchtest du uns sagen?'),el('button',{type:'button',className:'ml-zu','aria-label':'Schliessen',onclick:()=>blatt.close()},'×')),wo,arten,el('label',{htmlFor:'ml-text'},'Deine Rückmeldung'),t,stand,el('div',{className:'ml-fuss'},los,el('a',{href:new URL('mitlesen/#deine',WURZEL).href},'Deine Rückmeldungen')));
  f.onsubmit=async e=>{
    e.preventDefault();jetzt.text=t.value.trim();
    if(!jetzt.text&&jetzt.art!=='gut'){stand.textContent='Schreib bitte ein paar Worte dazu.';t.focus();return;}
    los.disabled=true;stand.textContent='Wird gesendet …';
    const {seite,titel,zitat,art,text}=jetzt;leg('cls-mitlesen-wartet',[...hol('cls-mitlesen-wartet',[]),{seite,titel,zitat,art,text,kennung:kennung()}]);leg('cls-mitlesen-entwurf',null);
    try{await sende();danke('Danke, ist angekommen.','Wir lesen jede Rückmeldung. Was daraus geworden ist, siehst du unter «Deine Rückmeldungen».');}
    catch(x){
      if(x.status===400||x.status===413){los.disabled=false;stand.textContent=x.message;merke();}
      else if(x.status===401)danke('Dein Code gilt nicht mehr.','Der Text ist noch auf diesem Gerät. Bitte die Person, die dich eingeladen hat, um einen neuen Link. Danach geht er von selbst hinaus.');
      else danke('Noch nicht gesendet.',(x.status?x.message+' ':'Gerade ist keine Verbindung da. ')+'Dein Text ist auf diesem Gerät gespeichert und geht beim nächsten Seitenaufruf von selbst hinaus.');}
  };
  blatt.replaceChildren(f);if(!blatt.open)blatt.showModal();if(!matchMedia('(pointer:coarse)').matches)t.focus();
}
const kennung=()=>crypto.randomUUID?crypto.randomUUID():[...crypto.getRandomValues(new Uint8Array(16))].map(b=>b.toString(16).padStart(2,'0')).join('');
function danke(h,p){
  jetzt=null;const w=el('button',{type:'button',className:'ml-senden',onclick:()=>blatt.close()},'Weiterlesen');
  blatt.replaceChildren(el('div',{className:'ml-danke'},el('h2',{id:'ml-titel'},h),el('p',{role:'status'},p),el('div',{className:'ml-fuss'},w,el('button',{type:'button',className:'ml-link',onclick:()=>oeffne()},'Noch etwas sagen'))));w.focus();
}
// Eine Stelle antippen: Das Blatt geht zu, der nächste Tipp auf einen Text wählt ihn aus. Links und Knöpfe tun solange nichts.
function suche(){
  jetzt.sucht=true;blatt.close();knopf.hidden=true;let da=null;
  const ab=el('button',{type:'button'},'Abbrechen'),leiste=el('div',{className:'ml-leiste',role:'status'},'Tippe auf die Stelle, um die es geht. ',ab);document.body.append(leiste);document.body.classList.add('ml-sucht');ab.focus({preventScroll:true});
  const ziel=e=>{if(!(e.target instanceof Element)||!e.target.closest('main,.feld,footer'))return null;const z=e.target.closest('p,li,h1,h2,h3,h4,blockquote,summary,td,th,dt,dd,figcaption,label,button,figure,a');return z&&!z.closest('.ml-leiste')?z:null;};
  const zeig=z=>{if(da)da.classList.remove('ml-da');da=z;if(z)z.classList.add('ml-da');},ueber=e=>{if(e.pointerType==='mouse')zeig(ziel(e));};
  const fertig=()=>{zeig(null);leiste.remove();document.body.classList.remove('ml-sucht');knopf.hidden=false;document.removeEventListener('click',tipp,true);document.removeEventListener('pointerover',ueber,true);document.removeEventListener('keydown',taste,true);delete jetzt.sucht;zeichne();};
  const tipp=e=>{e.preventDefault();e.stopPropagation();if(leiste.contains(e.target))return fertig();const z=ziel(e);if(!z)return;
    const t=(z.innerText||z.textContent||'').replace(/\s+/g,' ').trim()||(z.querySelector('[aria-label]')||z).getAttribute('aria-label')||'Bild';jetzt.zitat=t.slice(0,1500);merke();fertig();};
  const taste=e=>{if(e.key==='Escape'){e.preventDefault();fertig();}};
  document.addEventListener('click',tipp,true);document.addEventListener('pointerover',ueber,true);document.addEventListener('keydown',taste,true);
}

/* ---------- Seite mitlesen/ ---------- */
const S=$('#mitlesen');
if(S){
  const form=$('#ml-anmelden'),feld=$('input',form),meld=$('.stand',form),glatt=c=>c.toUpperCase().replace(/[^A-Z0-9]/g,''),mal=c=>c.slice(0,4)+'-'+c.slice(4);
  const zeige=()=>{
    form.hidden=!!ich;$('#ml-offen').hidden=!ich;$('#ml-gruss').textContent=ich?'Schön, dass du mitliest':'Mitlesen';if(!ich)return;
    $$('[data-rolle]',S).forEach(e=>e.hidden=e.dataset.rolle!==ich.rolle);$('#ml-deincode').textContent=mal(ich.code);baue();lade();};
  const lade=async()=>{
    const L=$('#ml-liste'),st=$('#ml-listenstand');st.textContent='Wird geladen …';
    try{
      await sende().catch(()=>{});const {rueckmeldungen:R}=await ruf('rueckmeldungen'),W=hol('cls-mitlesen-wartet',[]);
      st.textContent=R.length||W.length?'':'Noch keine. Sobald du etwas schreibst, steht es hier, samt unserer Antwort.';
      L.replaceChildren(...W.map(r=>karte({...r,stand:'wartet'})),...R.map(karte));
    }catch(e){if(e.status===401){ich=null;leg('cls-mitlesen',null);zeige();meld.textContent='Dieser Code gilt nicht mehr. Bitte die Person, die dich eingeladen hat, um einen neuen Link.';}else st.textContent=e.status?e.message:'Gerade keine Verbindung. Deine Rückmeldungen siehst du, sobald du wieder online bist.';}};
  const karte=r=>{
    const l=el('li',{},el('p',{className:'ml-st '+r.stand},r.stand==='wartet'?'Wartet auf Verbindung':STAND[r.stand]||r.stand),el('a',{href:new URL(r.seite.slice(1),WURZEL).href},r.titel||r.seite),r.zitat?el('blockquote',{},kurz(r.zitat,160)):null,el('p',{},r.text||'Das ist gut.'),r.antwort?el('p',{className:'ml-antwort'},el('b',{},'Unsere Antwort: '),r.antwort):null);
    if(r.id){const w=el('button',{type:'button',className:'ml-link'},'Löschen');let sicher=false;w.onclick=async()=>{if(!sicher){sicher=true;w.textContent='Wirklich löschen?';return;}w.disabled=true;try{await ruf('rueckmeldungen/'+r.id,{method:'DELETE'});l.remove();}catch(e){w.disabled=false;w.textContent=e.message;}};l.append(w);}
    return l;};
  const an=async c=>{
    meld.textContent='';c=glatt(c);if(c.length!==8){meld.textContent='Ein Code hat acht Zeichen, zum Beispiel ABCD-2345.';return;}
    try{const d=await ruf('ich',{},c);ich={code:c,rolle:d.rolle,nummer:d.nummer};leg('cls-mitlesen',ich);zeige();}
    catch(e){if(!ich||ich.code!==c){ich=null;zeige();}meld.textContent=e.status?e.message:'Gerade keine Verbindung. Versuch es gleich nochmals.';}};
  form.onsubmit=e=>{e.preventDefault();an(feld.value);};
  $('#ml-ende').onclick=()=>{leg('cls-mitlesen',null);leg('cls-mitlesen-entwurf',null);ich=null;if(knopf){knopf.remove();blatt.remove();knopf=null;}zeige();feld.value='';scrollTo(0,0);};
  // Der Code kommt hinter dem # an: So steht er in keinem Protokoll eines Servers. Danach verschwindet er aus der Adresszeile.
  const ausLink=()=>{const c=glatt(decodeURIComponent(location.hash.slice(1).replace(/%(?![0-9a-f]{2})/gi,'')));if(c.length!==8||/^#[a-z]+$/.test(location.hash))return false;history.replaceState(null,'',location.pathname);feld.value=mal(c);an(c);return true;};
  addEventListener('hashchange',ausLink);if(!ausLink())zeige();
}else if(ich){baue();if(hol('cls-mitlesen-wartet',[]).length)sende().catch(()=>{});}
}
