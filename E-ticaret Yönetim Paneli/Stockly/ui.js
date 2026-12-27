const $=s=>document.querySelector(s), main=$('main'), dialog=$('dialog')
let en=localStorage.lang==='en', dark=localStorage.mode==='dark', page=0, offset=0, data, filter=''
const t=(a,b)=>en?b:a, locale=()=>t('tr-TR','en-GB')
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const money=n=>'₺'+n.toLocaleString(locale())
const date=(s,options={day:'numeric',month:'short'})=>new Date(s+'T12:00').toLocaleDateString(locale(),options)
const total=()=>Object.values(data.week).reduce((a,b)=>a+b,0)
const active=()=>data.orders.filter(o=>data.statuses.indexOf(o.status)<2)
const low=()=>data.products.filter(p=>p.stock<10).sort((a,b)=>a.stock-b.stock)
function tr(s){
 const values=[...data.defaults,...data.categories,...data.statuses]
 const labels=['Wireless gaming headset','Mechanical RGB keyboard','Ergonomic office chair','Steel travel mug 500 ml','Laptop cooling stand','Electronics','Office','Accessories','Clothing','Preparing','Shipped','Delivered','Cancelled']
 return en?labels[values.indexOf(s)]??s:s
}
function photo(p){
 const i=data.defaults.indexOf(p.name), k=i<0?5:i
 return p.photo?`<img class="photo" src="data:image/webp;base64,${p.photo}" alt="">`:
 `<div class="photo" style="background-position:${k%3*50}% ${k>2?100:0}%"></div>`
}
async function api(path,body={}){
 const r=await fetch('/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({offset,...body})})
 if(!r.ok)throw Error(String(r.status))
 return r.json()
}
async function load(path='state',body={}){
 try{data=await api(path,body);if(path==='order'){offset=0;filter=''}dialog.close();render()}
 catch(e){if(path==='status')render();if(e.message==='409')return alert(t('Yeterli stok yok veya ürün arşivlenmiş.','Insufficient stock or archived product.'));alert(t('İşlem tamamlanamadı. Verileri ve bağlantıyı kontrol edin.','Action failed. Check your data and connection.'))}
}
function go(n){page=n;filter='';render()}
function language(){en=!en;localStorage.lang=t('tr','en');render()}
function mode(){dark=!dark;localStorage.mode=dark?'dark':'light';document.documentElement.classList.toggle('dark',dark)}
function render(){
 document.title='Stockly · '+t('Mağaza Paneli','Store Dashboard')
 document.documentElement.lang=t('tr','en')
 document.documentElement.classList.toggle('dark',dark)
 const pages=t(['Genel bakış','Ürünler','Siparişler','Asistan'],['Overview','Products','Orders','Assistant'])
 $('header').innerHTML=`<nav><div class="logo"><img src="${document.querySelector('link[rel=icon]').href}" width="40" height="40" alt="">Stockly</div><div>${pages.map((x,i)=>`<button class="${page===i?'active':''}" onclick="go(${i})">${x}</button>`).join('')}</div><div><button onclick="language()">${t('EN','TR')}</button><button onclick="mode();render()" aria-label="${t('Tema','Theme')}">${dark?'☀':'☾'}</button></div></nav>`
 main.innerHTML=`<div class="row title"><h1>${pages[page]}</h1>${page===1?`<button class="primary" onclick="edit()">＋ ${t('Ürün ekle','Add product')}</button>`:page===2?`<button class="primary" onclick="newOrder()">＋ ${t('Sipariş ekle','Add order')}</button>`:page===0?period():''}</div>`+[overview,catalog,orders,assistant][page]()
}
function period(){
 const days=Object.keys(data.week)
 return `<div class="row"><button onclick="offset--;load()">‹</button><b>${date(days[0])} – ${date(days[6])} ${days[6].slice(0,4)}</b><button onclick="offset++;load()" ${offset>=0?'disabled':''}>›</button></div>`
}
function overview(){
 const days=Object.entries(data.week), max=Math.max(1,...Object.values(data.week))
 const stats=[[t('Haftalık ciro','Weekly revenue'),money(total())],[t('Aktif sipariş','Active orders'),active().length],[t('Ürün çeşidi','Products'),data.products.length],[t('Kritik stok','Low stock'),low().length]]
 return `<div class="cards">${stats.map(([s,n])=>`<section>${s}<strong>${n}</strong></section>`).join('')}</div>
 <div class="grid"><section><h2>${t('Günlük ciro','Daily revenue')}</h2><small>${t('Seçili hafta · İptal edilenler hariç','Selected week · Excludes cancelled orders')}</small>
 <div class="chart">${days.map(([d,n])=>`<div class="day" title="${date(d)} · ${money(n)}"><b>${n?money(n):'0'}</b><div class="bar ${n===max?'peak':''}" style="height:${n/max*75}%"></div><small>${date(d,{weekday:'short'})}</small></div>`).join('')}</div>
 <small>${t('Başlangıç haftası son sipariş tarihine göre seçilir.','The initial week follows the latest order date.')}</small></section>
 <section><h2>${t('En çok satanlar','Best sellers')}</h2><small>${t('Tüm zamanlar','All time')}</small>${data.products.filter(p=>p.sold).slice(0,5).map(p=>`<div class="row item"><div class="name">${photo(p)}${esc(tr(p.name))}</div><b>${p.sold}</b></div>`).join('')||empty()}</section></div>
 <section><div class="row"><h2>${t('Son siparişler','Recent orders')}</h2><button onclick="go(2)">${t('Tümünü gör','View all')} →</button></div>${orderList(false)}</section>`
}
function empty(){return `<p class="item">${t('Kayıt yok.','No records.')}</p>`}
function catalog(){
 return `<section class="catalog">${data.products.map(p=>`<div class="row item"><div class="name">${photo(p)}<div><b>${esc(tr(p.name))}</b><small>URN-${p.id} · ${tr(p.category)} · ${p.sold} ${t('satış','sold')}</small></div></div><b>${money(p.price)}</b><span class="${p.stock<10?'warn':'tag'}">${t('Stok','Stock')} · ${p.stock}</span><button onclick="edit(${p.id})">${t('Düzenle','Edit')}</button></div>`).join('')||empty()}</section>`
}
const options=(list,current)=>list.map(x=>`<option value="${esc(x)}" ${x===current?'selected':''}>${esc(tr(x))}</option>`).join('')
function edit(id){
 const p=data.products.find(x=>x.id===id)||{name:'',price:500,stock:20}
 dialog.innerHTML=`<form><div class="row"><h2>${id?t('Ürünü düzenle','Edit product'):t('Yeni ürün','New product')}</h2><button type="button" onclick="dialog.close()">×</button></div>
 <label>${t('Ürün adı','Product name')}<input name="name" required maxlength="120" value="${esc(tr(p.name))}"></label>
 <label>${t('Kategori','Category')}<select name="category">${options(data.categories,p.category)}</select></label>
 <div class="row"><label>${t('Fiyat','Price')} (₺)<input type="number" required name="price" min="1" value="${p.price}"></label><label>${t('Stok','Stock')}<input type="number" required name="stock" min="0" value="${p.stock}"></label></div>
 <input hidden type="file" id="upload" accept="image/png,image/jpeg,image/webp" onchange="$('#filename').textContent=this.files[0]?.name||''"><button type="button" onclick="$('#upload').click()">${t('Görsel seç','Choose image')}</button> <small id="filename">PNG, JPG, WebP · 5 MB</small>
 ${p.photo?`<label class="row">${t('Görseli kaldır','Remove image')}<input style="width:auto" type="checkbox" name="clear"></label>`:''}
 <div class="actions"><button class="primary">${t('Kaydet','Save')}</button>${id?`<button type="button" class="warn" id="remove">${t('Ürünü sil','Delete product')}</button>`:''}</div></form>`
 if(id)$('#remove').onclick=()=>{if(confirm(t('Ürün katalogdan silinsin mi?','Remove product from catalog?')))load('remove',{id})}
 $('form').onsubmit=async e=>{
  e.preventDefault()
  const d=Object.fromEntries(new FormData(e.target)),file=$('#upload').files[0]
  if(d.name===tr(p.name))d.name=p.name
  if(file){
   if(file.size>5242880)return alert(t('En fazla 5 MB','Maximum 5 MB'))
   d.image=await new Promise(resolve=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(file)})
  }
  load('save',{...d,id})
 }
 dialog.showModal()
}
function newOrder(){
 const items=data.products.filter(p=>p.stock>0)
 if(!items.length)return alert(t('Stokta ürün yok.','No products in stock.'))
 dialog.innerHTML=`<form><div class="row"><h2>${t('Yeni sipariş','New order')}</h2><button type="button" onclick="dialog.close()">×</button></div>
 <label>${t('Müşteri adı','Customer name')}<input name="customer" maxlength="100" required pattern=".*\\S.*" autofocus></label>
 <label>${t('Ürün','Product')}<select name="pid">${items.map(p=>`<option value="${p.id}">${esc(tr(p.name))} · ${money(p.price)} · URN-${p.id}</option>`).join('')}</select></label>
 <label>${t('Adet','Quantity')}<input type="number" name="qty" min="1" value="1" required></label>
 <div class="row"><small id="available"></small><b id="amount"></b></div>
 <div class="actions"><button class="primary">${t('Sipariş oluştur','Create order')}</button></div></form>`
 const f=dialog.querySelector('form'), {customer,pid,qty}=f.elements
 function preview(){
  const p=items[pid.selectedIndex]
  qty.max=Math.min(100000,p.stock)
  $('#available').textContent=t('Stok','Available')+' · '+p.stock
  $('#amount').textContent=t('Toplam','Total')+' · '+money(p.price*Number(qty.value))
 }
 f.oninput=preview
 preview()
 f.onsubmit=async e=>{
  e.preventDefault()
  const button=f.querySelector('.primary')
  if(button.disabled)return
  button.disabled=true
  await load('order',{customer:customer.value,pid:pid.value,qty:Number(qty.value)})
  button.disabled=false
 }
 dialog.showModal()
}
function orders(){
 return `<section><div class="row"><select onchange="filter=this.value;render()"><option value="">${t('Tüm durumlar','All statuses')}</option>${options(data.statuses,filter)}</select></div>${orderList(true)}</section>`
}
function orderList(all){
 return data.orders.map((o,i)=>!all&&i>=5||all&&filter&&filter!==o.status?'':`<div class="row item"><div class="name"><div><b>${esc(o.customer)}</b><small>${esc(o.code)} · ${date(o.day)} · ${esc(tr(o.product))}${o.quantity?' × '+o.quantity:''}</small></div></div><b>${money(o.amount)}</b>${all?`<select onchange="load('status',{code:data.orders[${i}].code,status:this.value})">${options(data.statuses,o.status)}</select>`:`<span class="tag">${tr(o.status)}</span>`}</div>`).join('')||empty()
}
function assistant(){
 const prompts=t(['Hangi ürünler azalıyor?','En çok ne sattı?','Haftalık ciro nedir?','Kampanya öner','Sipariş özeti'],['Which items are low?','Best seller?','Weekly revenue?','Suggest a promotion','Order summary'])
 return `<section class="assist"><div class="row"><h2>${t('Mağaza asistanı','Store assistant')}</h2><span class="tag">${data.connected?'Gemini 3.5 Flash-Lite':t('Yerel analiz','Local analysis')}</span></div>
 <p class="muted">${t('Stok, satış, ciro ve siparişler için bir soru seç veya yaz.','Choose a question or ask about inventory, sales, revenue or orders.')}</p>
 <div class="actions">${prompts.map((q,i)=>`<button onclick="ask(this.textContent,${i})">${q}</button>`).join('')}</div>
 <div class="answer" id="answer">${local(0)}</div>
 <form onsubmit="event.preventDefault();data.connected?cloud(this.querySelector('button')):ask($('#question').value)"><div class="actions"><input id="question" maxlength="1500" required placeholder="${t('Sorunu yaz…','Ask a question…')}"><button class="primary">${t('Sor','Ask')} →</button></div></form>
 <small>${data.connected?t('Sor düğmesi soruyu, ürün bilgilerini, haftalık ciroyu ve sipariş sayılarını Gemini’ye gönderir. Hazır sorular yerelde çalışır.','Ask sends your question, catalog, weekly revenue and order counts to Gemini. Quick answers run locally.'):''}</small></section>`
}
function local(i){
 const p=data.products[0], list=low(), week=Object.keys(data.week)
 if(i===0)return list.length?t('Önce bu ürünleri tamamla','Restock these products first')+' ( < 10 )\n'+list.map(x=>tr(x.name)+' · '+x.stock).join('\n'):t('Kritik stok yok.','No low stock.')
 if(i===1)return p?.sold?tr(p.name)+' · '+p.sold+t(' adet satıldı.',' units sold.'):t('Satış bulunamadı.','No sales.')
 if(i===2)return date(week[0])+' – '+date(week[6])+' · '+money(total())+t(' (iptaller hariç)',' (excluding cancellations)')
 if(i===3){
  const candidate=data.products.filter(x=>x.stock>=10).pop()
  return candidate?tr(candidate.name)+' · '+candidate.stock+t(' adet stokta. Stoku yeterli ürünler arasında en az satılan bu ürün için paket kampanyası dene.',' in stock. Try a bundle for this slowest seller among adequately stocked products.'):t('Kampanya öncesi stokları tamamla.','Restock before running a campaign.')
 }
 if(i===4)return data.statuses.map(s=>tr(s)+' · '+data.orders.filter(o=>o.status===s).length).join('\n')
 return t('Bu soruyu yerel analizle yanıtlayamıyorum. Yukarıdan bir konu seç veya Gemini kullan.','Local analysis cannot answer this. Choose a topic above or use Gemini.')
}
function ask(q,i){
 const text=q.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
 const match=data.products.find(p=>[tr(p.name),p.name,'urn-'+p.id].some(x=>text.includes(x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,''))))
 $('#answer').textContent=match?tr(match.name)+' · '+money(match.price)+' · '+match.stock+t(' stokta',' in stock')+' · '+match.sold+t(' satış',' sold'):local(i??[/stok|tedarik|stock|inventory|azal|low/,/satt|satan|satıs|satis|best|seller|sales/,/ciro|gelir|revenue|income/,/kampanya|indirim|discount|promotion|campaign/,/siparis|order|kargo/].findIndex(r=>r.test(text)))
}
async function cloud(btn){
 const question=$('#question').value.trim(),out=$('#answer')
 if(!question)return
 btn.disabled=true;out.textContent='Gemini …'
 try{out.textContent='Gemini · '+(await api('ask',{question,en})).answer}
 catch{out.textContent=t('Gemini yanıt vermedi. Anahtarı, kotayı ve bağlantıyı kontrol et. Yerel analiz kullanılabilir.','Gemini unavailable. Check your key, quota and connection. Local analysis is available.')}
 finally{btn.disabled=false}
}
load()




