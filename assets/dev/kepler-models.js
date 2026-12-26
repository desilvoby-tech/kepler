(()=>{
const box=document.querySelector('[data-ke-models]');
if(!box)return;
const input=box.querySelector('input'),brand=box.querySelector('select'),grid=box.querySelector('.km-grid'),count=box.querySelector('output'),more=box.querySelector('button'),detail=box.querySelector('details');
const norm=s=>s.toLowerCase().replace(/[^a-zа-яё0-9]/gi,'');
const el=(tag,txt)=>{const a=document.createElement(tag);a.textContent=txt;return a};
const cache=new Map();
const payload=box.dataset.keModels;
const loadPhoto=async(r,im)=>{
 let path=r[3];
 if(typeof path==='number'){
  const n=Math.floor(path/800);
  if(!cache.has(n))cache.set(n,fetch('/assets/dev/'+payload.slice(0,-5)+'.'+n+'.json?v=2').then(r=>r.json()));
  path=(await cache.get(n))[path%800];
 }
 if(typeof path==='string'&&path)im.src='https://imgproxy.onliner.by/'+path;
 else im.hidden=true;
};
const photo=r=>{const im=new Image();im.loading='lazy';im.alt=r[1];im.referrerPolicy='no-referrer';loadPhoto(r,im).catch(()=>im.hidden=true);im.onerror=()=>im.hidden=true;return im};
let all=[],filtered=[],limit=12;
function choose(r){
 detail.querySelector('summary').textContent='Ремонт '+r[1]+' в Гомеле';
 detail.querySelector('.km-view').replaceChildren(photo(r));
 detail.open=true;const u=new URL(location.href);u.searchParams.set('model',r[2]);history.replaceState(null,'',u);detail.scrollIntoView({block:'center'});
}
function show(){
 const q=norm(input.value);
 filtered=all.filter(r=>(!brand.value||r[0]===brand.value)&&norm(r[0]+r[1]).includes(q));
 count.textContent=filtered.length?'Найдено моделей и вариантов — '+filtered.length:'По этому запросу ничего не найдено. Уточните модель по телефону.';
 grid.replaceChildren();
 for(const r of filtered.slice(0,limit)){
  const a=el('button','');a.type='button';a.append(photo(r),el('span',r[1]));a.onclick=()=>choose(r);grid.append(a);
 }
 more.hidden=filtered.length<=limit;
}
more.onclick=()=>{limit+=12;show()};
brand.onchange=input.oninput=()=>{limit=12;detail.open=false;const u=new URL(location.href);u.searchParams.delete('model');history.replaceState(null,'',u);show()};
fetch('/assets/dev/'+box.dataset.keModels+'?v=2').then(r=>r.json()).then(data=>{
 all=data;for(const b of [...new Set(all.map(r=>r[0]))].sort())brand.add(new Option(b,b));
 const pre=box.dataset.keBrand;if(pre&&[...brand.options].some(o=>o.value===pre))brand.value=pre;show();box.hidden=false;const id=new URL(location.href).searchParams.get('model');const active=id&&all.find(r=>r[2]===id);if(active)choose(active);
}).catch(()=>{box.hidden=true})
})();