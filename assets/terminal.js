
const $=id=>document.getElementById(id), view=$('view')
const paths=['M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z','M3 4h18v12H3zM12 16v4m-5 0h10M7 9h10M7 12h5','M12 2v13m-5-5 5 5 5-5M3 14v7h18v-7','M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5m-9 5v10M8 4.3l9 5','M2 9h20l-3 11H5ZM6 9l4-6m8 6-4-6M9 12v5m6-5v5','M3 3v18h18M6 15l5-6 4 3 6-8m-6 0h6v6','M5 2h10l5 5v15H5zM14 2v6h6M8 12h9m-9 4h7','M2 6h5m4 0h11M2 12h12m4 0h4M2 18h3m4 0h13M7 4h4v4H7zM14 10h4v4h-4zM5 16h4v4H5z','M3 12h18m-7-7 7 7-7 7','M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z','M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2','M2 17h20M6 17a6 6 0 1 1 12 0M12 2v5M2 9l3 2m17-2-3 2M5 21h14','M3 20V8l9-5 9 5v12zM7 20V10h10v10M7 14h10','M5 9l7 7 7-7']
const icon=(i,n=19)=>`<svg width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="miter"><path d="${paths[i]}"/></svg>`
$('store').innerHTML=icon(12);$('opts').innerHTML=icon(13,16)
const pages=['营业总览','收银台','数据导入','实时库存','购物篮分析','库存与补货','分析报告','参数配置'],en=['Overview','Cashier','Import','Inventory','Basket','Replenishment','Reports','Settings']
document.querySelector('nav').innerHTML=pages.map((p,i)=>([0,4,7].includes(i)?'<div class="navlab en">'+({0:'日常业务',4:'经营分析',7:'系统'})[i]+'</div>':'')+`<button onclick="go(${i})">${icon(i,20)}<div>${p}<small>${en[i].toUpperCase()}</small></div><i>0${i+1}</i></button>`).join('')
const read=(k,v)=>{try{return localStorage.getItem(k)||v}catch{return v}},save=(k,v)=>{try{localStorage.setItem(k,v)}catch{}}
const cities={'上海':[31.23,121.47],'北京':[39.9,116.41],'广州':[23.13,113.26],'深圳':[22.54,114.06],'杭州':[30.27,120.15],'南京':[32.06,118.8],'武汉':[30.59,114.3],'成都':[30.57,104.07],'重庆':[29.56,106.55],'西安':[34.34,108.94],'哈尔滨':[45.8,126.53],'乌鲁木齐':[43.82,87.62]}
let city=read('qsCity','上海'),mode=read('qsMode','深色'),page=0,period=0
const pad=n=>String(n).padStart(2,'0'),hm=n=>pad(Math.floor(n/60))+':'+pad(n%60)
function sun(d){
 let [lat,lon]=cities[city],t=2*Math.PI/365*((Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-Date.UTC(d.getUTCFullYear(),0,1))/86400000),s=Math.sin,c=Math.cos,R=Math.PI/180
 let eq=229.18*(.000075+.001868*c(t)-.032077*s(t)-.014615*c(2*t)-.040849*s(2*t))
 let dec=.006918-.399912*c(t)+.070257*s(t)-.006758*c(2*t)+.000907*s(2*t)-.002697*c(3*t)+.00148*s(3*t)
 let half=4*Math.acos((c(90.833*R)-s(lat*R)*s(dec))/(c(lat*R)*c(dec)))/R,noon=1200-4*lon-eq
 return [Math.round(noon-half),Math.round(noon+half)]
}
function update(){
 let d=new Date(Date.now()+28800000),minutes=d.getUTCHours()*60+d.getUTCMinutes(),[rise,set]=sun(d)
 $('clock').textContent=d.toISOString().slice(0,10).replaceAll('-','.')+'　'+hm(minutes)
 document.body.classList.toggle('day',mode==='浅色'||mode==='自动'&&minutes>=rise&&minutes<set)
 if($('times'))$('times').textContent='日出 '+hm(rise)+'　　 日落 '+hm(set)
}
function change(m,open=true){
 mode=m;update();if(bridge)bridge.theme(m,city)
 $('theme').innerHTML=['深色','浅色','自动'].map((k,i)=>`<button class="${mode===k?'active':''}" onclick="change('${k}')">${icon(i+9,15)}${k}</button>`).join('')
 $('suninfo').classList.remove('open');if(m==='自动'&&open)solarPanel()
}
function solarPanel(){
 $('suninfo').innerHTML=`<div class="row between"><b>日出日落</b><small>UTC +08:00</small></div><select aria-label="选择城市" onchange="city=this.value; bridge.theme(mode,city);update()">${Object.keys(cities).map(k=>'<option '+(city===k?'selected':'')+'>'+k+'</option>').join('')}</select><div id="times" class="ac"></div><p class="mut">按所选城市估算，日出切浅色，日落切深色。</p><button class="primary" style="margin-top:12px" onclick="change('自动',false)">${mode==='自动'?'完成':'启用自动切换'}</button>`
 $('suninfo').classList.toggle('open');update()
}
document.addEventListener('click',e=>{if(!e.target.closest('header,button[onclick="solarPanel()"]'))$('suninfo').classList.remove('open')})
setInterval(update,15000);window.addEventListener('focus',update)
const title=(cn,us)=>'<h2>'+cn+'<small>'+us+'</small></h2>',btn=(txt,action,cls='')=>`<button class="${cls}" onclick="${action}">${txt}</button>`,table=(cols,rows)=>`<table><thead><tr>${cols.split(' ').map(h=>'<th>'+h+'</th>').join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}</tbody></table>`
function home(){
return `<section class="hero"><div class="kicker">01　/　OPERATIONS OVERVIEW</div><h1>今日营业<span class="seal">千斯</span></h1><div class="row">${btn('进入收银台'+icon(8),'go(1)','primary')}${btn('实时库存','go(3)','ghost')}</div><div class="stamp">+　QS — 01　 /　 CENTRAL DEPOT</div></section>
<section class="metrics">${[['今日销售额','SALES',amount(db.days.at(-1)),''],['成交小票','ORDERS',db.orders,'单'],['在库总量','STOCK',stock,'件'],['待补货','RESTOCK',urgent.size,'种']].map(([k,e,n,u],i)=>`<div class="metric"><p>${k}<small>/ ${e}</small></p>${i===0?'<em>¥</em>':''}<strong class="${i===3?'warn':''}">${n}</strong><span>${u}</span></div>`).join('')}</section>
<div class="grid"><section class="block trend"><div class="row between">${title('销售趋势','SALES TREND')}<div class="row tabs" id="period"></div></div><div class="row legend" id="legend"></div><div class="chart" id="chart"></div></section>
<section class="block"><div class="row between">${title('补货预警','RESTOCK')}${btn('查看全部'+icon(8,16),'go(5)','blank mut')}</div><div class="listhead"><span>商品名称</span><span>预计可售天数</span></div>${db.supply.filter(s=>s.urgent).slice(0,5).map(s=>`<div class="stockrow"><span>${escapeText(s.name)}</span><i><b style="width:${Math.max(2,Math.min(100,s.left*20))}%"></b></i><span>${Math.max(0,s.left)} 天</span></div>`).join('')||'<p class="desc">暂无补货预警</p>'}</section></div>`
}
function chart(p){
 period=p
 $('period').innerHTML=['今日','近 7 天','近 30 天'].map((n,i)=>btn(n,'chart('+i+')',p===i?'active':'')).join('')
 $('legend').innerHTML='<span><b></b>销售额（元）</span><span><b></b>'+['昨日','上周同期','上期'][p]+'</span>'
 const n=p===1?7:30
 const a=p?db.days.slice(-n):db.hours[1], b=p?db.days.slice(-2*n,-n):db.hours[0]
 let w=$('chart').clientWidth-70,h=$('chart').clientHeight-45, max=4*Math.max(1,Math.ceil(Math.max(...a,...b)/4)),X=i=>46+w*i/(a.length-1),Y=v=>19+h*(1-v/max),points=data=>data.map((v,i)=>X(i)+','+Y(v)).join(' ')
 let s='<defs><linearGradient id="gr" x2="0" y2="1"><stop stop-color="var(--chart)" stop-opacity=".26"/><stop offset="1" stop-color="var(--chart)" stop-opacity="0"/></linearGradient></defs>'
 for(let i=0;i<=4;i++){let v=i*max/4;s+=`<path d="M46 ${Y(v)}h${w}" stroke="var(--line)" stroke-dasharray="3 4"/><text x="35" y="${Y(v)+4}" text-anchor="end">${v.toLocaleString('en-US')}</text>`}
 s+=`<polygon points="46,${19+h} ${points(a)} ${46+w},${19+h}" fill="url(#gr)"/><polyline points="${points(b)}" stroke="var(--mut)" stroke-dasharray="5 5" fill="none" opacity=".75"/><polyline points="${points(a)}" stroke="var(--chart)" stroke-width="2.3" fill="none"/>`
 a.forEach((v,i)=>{
 let d=new Date(Date.parse(db.date)-86400000*(a.length-1-i)),label=p?pad(d.getUTCMonth()+1)+'/'+pad(d.getUTCDate()):pad(i)+':00'
 if(!(i%[4,1,5][p])||i===a.length-1)s+=`<text y="${h+41}" x="${X(i)}" text-anchor="middle">${label}</text>`
 s+=`<circle cx="${X(i)}" cy="${Y(v)}" r="${i===a.length-1?4:2.4}" fill="var(--panel)" stroke="var(--chart)" stroke-width="2"><title>${label}　¥ ${v}</title></circle>`
 })
 $('chart').innerHTML='<svg fill="var(--mut)" style="font:10px var(--mono)">'+s+'</svg>'
}
function startPage(){
return `<section class="start"><div class="kicker">01　/　WAREHOUSE TERMINAL</div><h1>千斯仓储<span class="seal">千斯</span></h1><div class="largeen">QIANSI <small> /　 智能仓储管理系统</small></div><div class="row">${btn('进入工作台'+icon(8,24),'go(0)','primary')}${btn(icon(1)+' 快速收银','go(1)','secondary')}</div><div class="stamp">＋　中央仓　 /　 CENTRAL DEPOT　　01 — 01</div></section>
<section class="startbar"><div><b><span class="dot"></span> v${version}</b><i>本地模式</i><small>QIANSI　/　WAREHOUSE TERMINAL</small></div>
${[['使用教程','USER GUIDE','guide()'],['检查更新','CHECK UPDATE','checkUpdate()'],['导入数据','IMPORT DATA','go(2)']].map(([n,e,a])=>btn('<div>'+n+'<small>'+e+'</small></div>'+icon(8),a)).join('')}</section><section class="row between bottom"><div class="row"><div class="stripe"></div><small>QIANSI　 /　 LOCAL WORKSPACE</small></div><span class="mut">本地数据　 ·　 SQLITE</span></section>`
}
const headerLeft=document.querySelector('header>div'),breadcrumb=headerLeft.innerHTML,logo=document.querySelector('.brand')
logo.classList.add('brandbutton');logo.title='返回首页';logo.onclick=()=>go(-1)
function go(i){
 document.body.classList.toggle('landing',i===-1)
 headerLeft.innerHTML=i===-1?logo.outerHTML:btn('首页','go(-1)','blank homeback')+breadcrumb
 $('suninfo').classList.remove('open')

 page=i;document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('on',i===j));if(i>=0)$('crumb').textContent=pages[i]
 if(i>=0&&!db){view.innerHTML='<div class="page">正在读取本地账本…</div>';return}
 if(i===4&&!rules)bridge.refresh('rules')
 view.className='';view.innerHTML=i<0?startPage():i?sub(i):home();window.scrollTo(0,0)
 if(i===1||i===3)list();if(i===1)ticket();if(!i)chart(period)
 void view.offsetHeight;view.className='move'
}
window.addEventListener('resize',()=>{if(!page&&db)chart(period)})
