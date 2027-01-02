const btn=document.getElementById('langToggle');
let lang=localStorage.getItem('atlasdesk-lang')||'en';
function applyLang(){
document.querySelectorAll('[data-en]').forEach(el=>{el.textContent=el.dataset[lang];});
document.querySelectorAll('[data-ph-en]').forEach(el=>{el.placeholder=el.dataset[lang==='en'?'phEn':'phEs'];});
document.documentElement.lang=lang;
if(btn)btn.textContent=lang==='en'?'ES':'EN';
localStorage.setItem('atlasdesk-lang',lang);
}
if(btn)btn.addEventListener('click',()=>{lang=lang==='en'?'es':'en';applyLang();});
applyLang();
