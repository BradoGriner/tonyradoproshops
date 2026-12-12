{
const H=JSON.parse(document.getElementById('hours').textContent)
const p=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).map(x=>[x.type,x.value]))
const md=p.month+'-'+p.day,hm=p.hour+':'+p.minute
const day=new Date(Date.UTC(+p.year,p.month-1,+p.day)).getUTCDay()
const summer=md>=H.summerStart&&md<=H.summerEnd
let t=(summer?H.summer:H.winter)[day]
if(!summer&&day===0&&md>H.sundayEnds&&md<H.summerStart)t=null
const f=s=>{let[h,m]=s.split(':').map(Number);return(h%12||12)+(m?':'+String(m).padStart(2,'0'):'')+(h<12?' am':' pm')}
const el=document.getElementById('today')
el.textContent=!t?'Closed today':hm<t[0]?`Open today ${f(t[0])} to ${f(t[1])}`:hm<t[1]?`Open now until ${f(t[1])}`:'Closed for the night'
document.querySelector(`table[data-s="${summer?'summer':'winter'}"] tr[data-d~="${day}"]`)?.classList.add('now')
for(const x of document.querySelectorAll('.rel')){const d=x.dataset.d;if(d>`${p.year}-${md}`)x.textContent='Comes out '+new Date(d+'T12:00').toLocaleDateString('en-US',{month:'long',day:'numeric'})}
const form=document.getElementById('ask')
if(form){
  const item=new URLSearchParams(location.search).get('item')
  if(item)form.elements.product.value=item.slice(0,120)
  form.addEventListener('submit',async e=>{
    e.preventDefault()
    const v=n=>form.elements[n].value.trim(),say=t=>document.getElementById('sent').textContent=t,b=form.querySelector('button')
    b.disabled=true;say('Sending...')
    try{
      const r=await fetch('/thanks',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(form)).toString()})
      if(!r.ok)throw 0
      location.href='/thanks'
    }catch{
      b.disabled=false
      say('That didn’t send. Your email app should open with the message ready instead. If it doesn’t, please call the shop.')
      location.href=`mailto:${form.dataset.mail}?subject=${encodeURIComponent('Do you have: '+v('product'))}&body=${encodeURIComponent(`${v('message')}\n\nName: ${v('name')}\nPhone: ${v('phone')}${v('email')?'\nEmail: '+v('email'):''}`)}`
    }
  })
}
}
{
const f=document.querySelector('.filter')
if(f){f.hidden=false;f.onclick=e=>{const b=e.target.closest('button');if(!b)return
  for(const x of f.children)x.setAttribute('aria-pressed',x===b)
  for(const a of document.querySelectorAll('.rack article'))a.hidden=!!b.dataset.b&&a.dataset.b!==b.dataset.b}}
}
{
const g=document.querySelector('.logos')
if(g)g.onclick=e=>{const b=e.target.closest('button');if(!b)return
  const n=b.dataset.b,m=document.getElementById('maker');let k=0
  for(const x of g.children)x.setAttribute('aria-pressed',x===b)
  for(const a of document.querySelectorAll('.rack article')){a.hidden=n?a.dataset.b!==n:!('home' in a.dataset);k+=!a.hidden}
  document.getElementById('showing').textContent=n?n+(k?` (${k})`:''):'New on the wall'
  document.getElementById('none').hidden=k>0
  m.hidden=!n;if(n){m.href=b.dataset.link;m.textContent=`Visit ${n}’s website`}}
}
{
const m=document.querySelector('.map')
const load=()=>{const f=document.createElement('iframe');f.title='Map to the pro shop inside Laurel Lanes';f.referrerPolicy='strict-origin-when-cross-origin';f.src=m.dataset.src;m.replaceChildren(f)}
const watch=()=>new IntersectionObserver((x,o)=>{if(x.some(i=>i.isIntersecting)){o.disconnect();load()}},{rootMargin:'300px'}).observe(m)
if(m)document.readyState==='complete'?watch():addEventListener('load',watch)
}
