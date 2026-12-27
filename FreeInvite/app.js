const $=id=>document.getElementById(id), esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const q=new URLSearchParams(location.search),p=q.get('p')||'xiaodou'
const api=location.hostname==='k.a6no1.cn'?'https://game.a6no1.cn/FreeInvite/':'./'
let en=(q.get('lang')||localStorage.getItem('fi-language')||'zh')==='en', last='',timer
const t=(a,b)=>en?b:a
function toast(msg){clearTimeout(timer);let o=document.querySelector('output');o.textContent=msg;o.hidden=false;timer=setTimeout(()=>o.hidden=true,3600)}
function language(){
document.documentElement.lang=t('zh-CN','en')
document.querySelectorAll('[data-en]').forEach(a=>{a.dataset.zh??=a.textContent;a.textContent=t(a.dataset.zh,a.dataset.en)})
$('lang').textContent=t('EN','中文')
}
language()
$('lang').onclick=()=>{localStorage.setItem('fi-language',t('en','zh'));q.set('lang',t('en','zh'));location.search=q}
$('choose').onclick=()=>document.querySelector('dialog').showModal()
$('closeBox').onclick=()=>document.querySelector('dialog').close()
const route=id=>'?'+new URLSearchParams({p:id,lang:t('zh','en')})
$('share').onclick=async()=>{
const url=location.origin+location.pathname+route(p)
try{await navigator.clipboard.writeText(url);toast(t('产品链接已复制','Link copied'))}catch{prompt(t('复制链接','Copy link'),url)}}
function render(d){
const {product,products,me,name,follow,position,ready,waiting,returned,claimed,leaders,preview,login}=d
const xd=product.id==='xiaodou',title=xd?t('小豆 AI','Xiaodou AI'):product.name
$('title').textContent=title
document.title=title+t(' 免费邀请码',' free invites')+' · FreeInvite'
if(!xd)$('desc').textContent=t('领取一枚邀请码，体验后把新的机会传给下一位。','Claim an invite, try the product and pass a new invite on.')
$('choose').textContent=title+'　⌄'
$('list').innerHTML=products.map(x=>'<a href="./'+route(x.id)+'">'+esc(en&&x.id==='xiaodou'?'Xiaodou AI':x.name)+(x.id===product.id?'　✓':'　→')+'</a>').join('')
$('status').textContent=ready?t('可领取 '+ready+' 枚',ready+' available'):t('排队开放 · 前方 '+waiting+' 人','Waitlist open · '+waiting+' waiting')
$('stats').innerHTML=t(['已发放','已回传','排队中'],['Claimed','Returned','Waiting']).map((x,i)=>'<span>'+x+'<b>'+[claimed,returned,waiting][i]+'</b></span>').join('')
$('leaders').textContent=leaders.length?leaders.map(n=>t('成员 #','Member #')+n).join('　·　'):t('还没有回传记录。','No contributions yet.')
$('guide').innerHTML=(en?(xd?['Open Xiaodou and tap Settings in the upper right.','Choose “Invite friends to try Xiaodou”.','Copy your new code and submit it here.']:['Open the product.','Find the invite section.','Copy your new invite and submit it here.']):product.guide.split('|')).map(g=>'<li>'+esc(g)+'</li>').join('')
const key=JSON.stringify([me,name,follow,position,ready,waiting,login])
if(last===key)return
last=key
const btn=(id,s)=>'<button class=btn data-act="'+id+'">'+s+'</button>'
let h=''
if(!name){
 h=login?'<a class=btn href="'+api+'login'+route(p)+'">𝕏　'+(ready?t('使用 X 登录领取','Sign in with X to claim'):t('使用 X 登录排队','Sign in with X to join'))+'　↗</a><p>'+t('每个账号限领一次。X 授权包含帖子读取权限，本站只查询 ID 和用户名。','One invite per account. X lists post access, but we only request your ID and username.')+'</p>':preview?btn('demo',t('本地体验登录','Try demo')):t('登录暂不可用，请稍后再试。','Sign-in unavailable. Please try again later.')
}else{
 h='<b>@'+esc(name)+'</b>　<button data-act="logout">'+t('退出','Sign out')+'</button>'
 if(!me)h+=follow?btn('join',ready?t('领取邀请码','Claim invitation'):t('加入队列','Join waitlist')):'<p><a target=_blank href="https://x.com/AIPMAndy">'+t('去 X 关注 Andy ↗','Follow Andy on X ↗')+'</a>　'+t('回来后手动确认','Confirm here when done')+'</p>'+btn('follow',t('我已关注','I follow Andy'))
 else if(!me.code)h+='<h3>'+t('排队编号 #','Queue #')+me.n+'</h3>'+t('前面还有 '+(position-1)+' 人，排到后自动发码。',(position-1)+' ahead of you. Your code will appear here automatically.')
 else{
 const url=xd&&/^[A-Za-z0-9]{6}$/.test(me.code)?'https://activity.doubao.com/ug/invite-share/M-'+me.code:product.url
 h+='<h3>'+t('你的邀请码','Your invitation')+'</h3><code>'+esc(me.code)+'</code>'+btn('copy',t('复制','Copy'))+(url?'<a href="'+esc(url)+'" rel=noreferrer target=_blank>'+t('前往激活 ↗','Activate ↗')+'</a>':'')+(me.back?'<p>'+t('已回传，谢谢分享！','Submitted. Thanks for sharing!')+'</p>':'<input id=code placeholder="'+t('激活后粘贴新码','Paste your new invite')+'">'+btn('return',t('回传新码','Pass it on')))
 }}
const draft=$('code')?.value
$('panel').innerHTML=h+(preview?'<p>'+t('本机体验 · 独立测试数据','Demo · isolated data')+'</p>':'')
if(draft&&$('code'))$('code').value=draft
$('panel').onclick=async e=>{const a=e.target.dataset.act;if(!a)return
if(a==='copy'){try{await navigator.clipboard.writeText(me.code);toast(t('已复制','Copied'))}catch{toast(t('请手动复制','Copy manually'))}return}
let code=$('code')?.value.trim()
if(xd&&code)code=(code.match(/(?:M-|邀请码[：:]\s*)([A-Za-z0-9]{6})\b/)?.[1]||code).toUpperCase()
e.target.disabled=true;await sync(a,{code});e.target.disabled=false}
}
let seq=0
async function sync(action,body={}){
const n=++seq
try{
const r=await fetch(api+(action||'state')+route(p),{credentials:'include',...(action?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})})
const data=await r.json()
if(data.error)throw Error(t(data.error,'Request failed. Check your code or sign in again.'))
if(action)return sync()
if(n===seq)render(data)
}catch(e){const msg=e.message==='Failed to fetch'?t('网络连接失败，正在重试','Connection lost. Retrying…'):e.message;if(!last)$('panel').textContent=msg;toast(msg)}}
sync();setInterval(()=>{if(!document.hidden)sync()},15000)
document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync()})
if(q.has('auth')){toast(t('登录未完成，请重试。','Sign-in incomplete. Please retry.'));history.replaceState(null,'',route(p))}
