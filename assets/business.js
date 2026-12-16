let bridge,version,db,rules=null,paying=false,cart=new Map()
const escapeText=value=>{const el=document.createElement('span');el.textContent=String(value);return el.innerHTML}
const amount=x=>x.toLocaleString('zh-CN',{minimumFractionDigits:2,maximumFractionDigits:2})
function tool(i){
 if(i===1)bridge.cashier(JSON.stringify([...cart].map(([id,x])=>[id,x.count,x.price])))
 else bridge.tools(i)
}
function guide(){tool(8)}
function checkUpdate(){tool(9)}
function info(t,d){
 $('dt').textContent=t
 $('dd').textContent=d
 const dialog=document.querySelector('dialog')
 if(!dialog.open)dialog.showModal()
}
function ticket(){
 let total=0, lines=[]
 for(const [key,item] of cart){
  const {name,count,price}=item
  total+=price*count
  const n=lines.length
  lines.push([escapeText(name),btn('−','adjust('+n+',-1)')+'　'+count+'　'+btn('+','adjust('+n+',1)'),amount(price*count)])
 }
 $('ticket').innerHTML=title('本单小票','TICKET / '+lines.length)+
 '<div class="scroll">'+table('商品 数量 小计',lines)+(lines.length?'':'<p class="desc">从左侧添加商品或扫码录入</p>')+'</div>'+
 '<div style="margin-top:auto"><div class="row between" style="padding:26px 0">应收合计<strong>¥ '+amount(total)+'</strong></div>'+
 btn('结账 '+icon(8),'checkout()','pay')+'</div>'
 $('ticket').querySelector('.pay').disabled=paying||!lines.length
}
function checkout(){
 if(paying||!cart.size)return
 paying=true;ticket()
 bridge.checkout(JSON.stringify([...cart].map(([id,x])=>[id,x.count,x.price])))
}
function adjust(n,delta){
 if(paying)return
 const id=[...cart.keys()][n],item=cart.get(id)
 if(delta>0)return add(db.products.findIndex(p=>p.id===id))
 if(--item.count<=0)cart.delete(id)
 ticket()
}
function add(i){
 if(paying||page!==1)return
 const p=db.products[i]
 if(!p)return info('商品未找到','请核对商品编号或刷新库存。')
 const item=cart.get(p.id)||{...p,count:0}
 if(item.price!==p.price)return info('价格已变化','请先移除旧商品再添加。')
 if(item.count+1>p.stock)return info('库存不足',p.name+' 当前可售 '+p.stock+' 件。')
 item.count++;cart.set(p.id,item);ticket()
}
function scan(input){
 if(input.value.trim())bridge.scan(input.value,id=>{
  if(page!==1)return
  add(db.products.findIndex(p=>p.id===id));input.value='';list()
 })
}
function list(q=''){
 let rows=[]
 q=q.trim().toLowerCase()
 db.products.forEach((p,i)=>{
  if(![p.name,p.id,p.category].some(v=>v.toLowerCase().includes(q)))return
  rows.push([escapeText(p.id),escapeText(p.name),...(page===1?[]:[escapeText(p.category)]),'¥ '+amount(p.price),p.stock,
    page===1?btn('＋ 加入','add('+i+')','blank ac'):urgent.has(p.id)?'<span class="warn">待补货</span>':'正常'])
 })
 $('products').innerHTML=table(page===1?'编号 商品 单价 库存 操作':'编号 商品名称 品类 售价 库存 状态',rows)+
 (rows.length?'':'<p class="desc">没有匹配商品。可在实时库存中建档，或导入商品档案。</p>')
}
function entry(a,b,c){return `<div class="entry row between"><div><b>${a}</b><small>${b}</small></div>${c}</div>`}
const model={ses:'指数平滑',holt_winters:'周季节模型',weighted:'加权移动平均',croston_sba:'间歇需求'}
const actions=['','扫码与批量收银','导入与校验','编辑与库存流水','规则参数与图表','补货参数与分类','生成报告与历史','模型与业务参数']
function sub(i){
 let body=''
 if(i===1||i===3)body='<div class="'+(i===1?'grid':'')+'"><div class="block"><div class="row between">'+title(i===1?'商品目录':'库存明细','PRODUCTS')+
 '<input type="search" placeholder="搜索商品名或编号" oninput="list(this.value)" '+(i===1?'onkeydown="if(event.key===\'Enter\')scan(this)"':'')+'></div><div class="scroll" id="products"></div></div>'+(i===1?'<div class="block ticket" id="ticket"></div>':'')+'</div>'
 if(i===2)body='<div class="grid"><div class="block">'+title('导入业务数据','IMPORT')+['商品档案','销售小票','库存快照'].map((e,j)=>entry(e,['PRODUCTS','RECEIPTS','INVENTORY'][j],btn('选择文件','tool('+(10+j)+')'))).join('')+'</div><div class="block">'+title('演示样本','SAMPLES')+['日常便利店','周末高峰店','低频长尾店'].map((e,j)=>entry(e,['36 SKU','60 SKU','102 SKU'][j],'<span class="badge">'+[8402,8446,3593][j]+' 单</span>')).join('')+'<p class="mut">在导入与校验中可载入当前账本对应的示例数据。</p></div></div>'
 if(i===4)body='<div class="block">'+title('关联规则','MARKET BASKET')+'<div class="scroll" id="rules">'+ruleTable()+'</div></div>'
 if(i===5)body='<div class="block">'+title('补货建议','REPLENISHMENT')+'<div class="scroll">'+table('编号 商品名称 在库 日均销量 可售天数 预测模型 建议补货量',db.supply.map(s=>[escapeText(s.id),escapeText(s.name),s.stock,s.daily,s.daily?Math.max(0,s.left)+' 天':'—',model[s.model],'<b class="'+(s.urgent?'warn':'')+'">'+s.qty+' 件</b>']))+(db.supply.length?'':'<p class="desc">请先导入库存与小票。</p>')+'</div></div>'
 if(i===6)body='<div class="grid"><div class="block">'+title('今日经营简报','DAILY REPORT')+'<p class="desc">本日共完成 '+db.orders+' 单，销售额 ¥ '+amount(db.days.at(-1))+'。</p>'+entry('01　库存风险',urgent.size+' 种商品已达补货点',btn('查看建议','go(5)'))+entry('02　关联陈列','分析同单购买的商品',btn('查看规则','go(4)'))+'</div><div class="block">'+title('经营指标','SUMMARY')+entry('客单价','PER ORDER',db.orders?'¥ '+amount(db.days.at(-1)/db.orders):'—')+entry('库存总量','ON HAND',stock+' 件')+'</div></div>'
 if(i===7)body='<div class="block">'+title('界面偏好','APPEARANCE')+entry('外观模式','可随时在顶部工具栏切换','<div class="row">'+['深色','浅色','自动'].map(m=>btn(m,"change('"+m+"')")).join('')+'</div>')+entry('日出日落','使用所选城市在本地估算',btn('设置城市','solarPanel()'))+entry('页面切换动效','背景展开、斜向扫光与分层入场',motionOptions())+entry('模型服务','Ollama / DeepSeek / OpenAI',btn('配置 API','tool(13)'))+'</div>'
 return `<div class="page"><div class="kicker">0${i+1}　/　${en[i].toUpperCase()}</div><div class="row between"><h1>${pages[i]}</h1>${btn(actions[i]+' ↗','tool('+i+')')}</div>${body}</div>`
}
function ruleTable(){
 if(!rules)return '<p class="desc">正在分析小票…</p>'
 return rules.length?table('前件 后件 支持度 置信度 提升度 增量毛利',rules.map(row=>row.map(escapeText))):'<p class="desc">暂无符合阈值的关联规则。</p>'
}
let urgent,stock
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
let motionMode='auto'
function syncMotion(){
 document.body.classList.toggle('still',motionMode==='off'||(motionMode==='auto'&&reduced.matches))
}
function motionChoice(choice){
 motionMode=choice
 syncMotion()
 bridge.motion(choice)
 go(7)
}
reduced.addEventListener('change',syncMotion)
function motionOptions(){
 return '<div class="row">'+[['auto','跟随系统'],['on','开启'],['off','关闭']].map(([k,v])=>btn(v,"motionChoice('"+k+"')",motionMode===k?'primary':'')).join('')+'</div>'
}
function resumeTerminal(fromCashier){
 if(fromCashier)bridge.ticket(raw=>{
  cart=new Map(JSON.parse(raw).map(p=>[p.sku_id,{name:p.sku_name,count:p.qty,price:p.unit_price}]))
  if(page===1)ticket()
 })
 bridge.settings(raw=>{
  const [m,c]=JSON.parse(raw);city=c;change(m,false)
  rules=null;bridge.refresh('overview')
 })
}
function receive(k,raw){
 const value=JSON.parse(raw)
 if(k==='overview'){
  db=value;urgent=new Set(db.supply.filter(s=>s.urgent).map(s=>s.id))
  stock=db.products.reduce((a,p)=>a+p.stock,0).toLocaleString('zh-CN')
  if(page>=0)go(page)
 }else if(k==='rules'){
  rules=value;if(page===4)$('rules').innerHTML=ruleTable()
 }else{
  paying=false
  if(k==='paid'){cart.clear();rules=null;bridge.refresh('overview');info('结账成功','订单 '+value+' 已写入，库存已扣减。')}
  if(k==='error')info('操作未完成',value)
  if(page===1&&$('ticket'))ticket()
 }
}
new QWebChannel(qt.webChannelTransport,ch=>{
 bridge=ch.objects.desktop
 bridge.result.connect(receive)
 bridge.settings(raw=>{
  const [m,c,v,effect]=JSON.parse(raw);motionMode=effect;syncMotion();city=c;version=v;change(m,false);go(-1);bridge.refresh('overview')
 })
})

setInterval(()=>{
 if(db && db.date!==new Date().toLocaleDateString('sv-SE'))bridge.refresh('overview')
},60000)
