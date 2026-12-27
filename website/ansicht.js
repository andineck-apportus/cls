// Steht direkt im Seitenkopf, damit die Seite nicht zuerst in der falschen Ansicht aufblitzt.
{
const R=document.documentElement,M=matchMedia('(prefers-color-scheme:dark)'),geraet=()=>M.matches?'dunkel':'hell';
const zeige=a=>{R.dataset.ansicht=a;document.querySelector('meta[name=theme-color]').content=a==='dunkel'?'#1f1f1f':'#cd0067';document.dispatchEvent(new Event('cls-ansicht'));};
const wahl=()=>{try{return localStorage.getItem('cls-ansicht');}catch{}};
const los=()=>{const w=wahl();zeige(w==='hell'||w==='dunkel'?w:geraet());};
// Wer wieder die Ansicht des Geräts wählt, folgt ihm auch künftig.
window.clsAnsicht=a=>{try{a===geraet()?localStorage.removeItem('cls-ansicht'):localStorage.setItem('cls-ansicht',a);}catch{}zeige(a);};
M.addEventListener('change',los);addEventListener('pageshow',e=>{if(e.persisted)los();});addEventListener('storage',e=>{if(e.key==='cls-ansicht')los();});los();
}
