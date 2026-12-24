(()=>{
const box=document.querySelector('[data-ke-models]');
if(!box)return;
const input=box.querySelector('input'),brand=box.querySelector('select'),grid=box.querySelector('.km-grid'),count=box.querySelector('output'),more=box.querySelector('button'),detail=box.querySelector('details');
const norm=s=>s.toLowerCase().replace(/[^a-zа-яё0-9]/gi,'');
const el=(tag,txt)=>{const a=document.createElement(tag);a.textContent=txt;return a};
const photo=r=>{const im=new Image();im.loading='lazy';im.alt=r[1];im.referrerPolicy='no-referrer';im.src='https://imgproxy.onliner.by/'+r[3];im.onerror=()=>im.hidden=true;return im};
let all=[],filtered=[],limit=12;
function choose(r){
 detail.querySelector('summary').textContent='Ремонт '+r[1]+' в Гомеле';
 detail.querySelector('.km-view').replaceChildren(photo(r));
 detail.open=true;detail.scrollIntoView({block:'center'});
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
brand.onchange=input.oninput=()=>{limit=12;detail.open=false;show()};
fetch('/assets/dev/'+box.dataset.keModels).then(r=>r.json()).then(data=>{
 all=data;for(const b of [...new Set(all.map(r=>r[0]))].sort())brand.add(new Option(b,b));
 show();box.hidden=false;
}).catch(()=>{box.hidden=true})
})();