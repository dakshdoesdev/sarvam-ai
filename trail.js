'use strict'
const $=s=>document.querySelector(s), view=$('#view'), topic=$('#topic')
const mobile=matchMedia('(max-width:820px)'), reduce=matchMedia('(prefers-reduced-motion:reduce)')
const days=()=>new Date().toDateString()
const titles={probability:['Chance','Complement','Equivalent fractions','New situation','Later recall'],mean:['Class marks','Frequencies','Weighted mean','New situation','Later recall']}
const names={guided:'Step by step',concise:'Short recap',null:'Original explanation'}
const date=t=>new Date(t*1000).toLocaleString()
const pip=(m='')=>'<div class="'+m+'">'+$('#pip').innerHTML+'</div>'
const dice='<svg class="dice" viewBox="0 0 110 88" aria-hidden="true"><ellipse cx="57" cy="75" rx="48" ry="9" fill="#B9DFC8"/>'+[0,1].map(i=>'<g transform="translate('+(i?'69 47) rotate(17)':'35 31) rotate(-23)')+'"><rect x="-23" y="-23" width="46" height="46" rx="10" fill="#fffdf5" stroke="#233350" stroke-width="3"/>'+[[-11,-11],[11,11],[0,0],...(i?[[11,-11],[-11,11]]:[])].map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3" fill="#233350"/>').join('')+'</g>').join('')+'</svg>'
const calcArt='<svg class="dice" viewBox="0 0 110 88" aria-hidden="true"><ellipse cx="55" cy="75" rx="44" ry="9" fill="#B9DFC8"/><path d="M18 66 Q48 64 56 40 T92 16" fill="none" stroke="#233350" stroke-width="4" stroke-linecap="round"/><path d="M18 66 H94 M24 14 V70" fill="none" stroke="#233350" stroke-width="2.6" stroke-linecap="round"/><path d="M56 40 V66 H78 V25 Q66 32 56 40Z" fill="#f7cc52" fill-opacity=".65" stroke="#233350" stroke-width="2"/></svg>'
const courseOf=t=>String(t||'').startsWith('c12-')?'c12':'c10'
const isC12=()=>s?.course==='c12'
const totalItems=()=>s?.total_items||5
const reviewIndex=()=>s?.review_index||4
const phaseLabel=p=>({diagnostic:'First attempt',practice:'Independent check · no hints',transfer:'Transfer · changed context · no hints',review:'Later recall · unseen · no hints',retry:'Retry'})[p]||'First attempt'
const phaseChip=p=>({diagnostic:'Diagnostic',practice:'Practice',transfer:'Transfer',review:'Due review',done:'Complete'})[p]||'Step'
let s,place='home',open=false,result=null,busy=false,epoch=0,proposal=null,local={},saved=true,mark=0
let booted=false,stateAbort=null,previewAbort=null,skelTimer=0,previewSkelTimer=0
let lastFailedTopic=null,lastPreviewText='',pendingOpenLive=false
let lastTopicByCourse={c10:'probability',c12:'c12-ch01'}
const SKEL_DELAY=120
const escHtml=str=>String(str??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
function catalogEntry(t){return (s?.catalog||[]).find(c=>c.topic===t)||null}
function courseLabel(c){return c==='c12'?'Class 12 · Maths (041)':'Class 10 · Maths'}
function topicTitle(t){const e=catalogEntry(t);return e?e.short_title:(t==='mean'?'Grouped mean':t==='probability'?'Probability':t)}
function finishSplash(){
 if(booted)return
 booted=true
 const sp=$('#splash')
 document.body.classList.remove('is-booting')
 if(!sp)return
 if(reduce.matches){sp.hidden=true;return}
 sp.classList.add('is-done')
 setTimeout(()=>{if(sp)sp.hidden=true},240)
}
function failSplash(msg){
 const sp=$('#splash')
 if(!sp)return
 sp.hidden=false
 sp.classList.remove('is-done')
 sp.classList.add('has-error')
 const st=$('#splashStatus'),err=$('#splashError'),em=$('#splashErrorMsg')
 if(st)st.textContent='Could not load Recall'
 if(em)em.textContent=msg||'Connection failed. Please retry.'
 if(err)err.hidden=false
}
function resetSplashLoading(){
 const sp=$('#splash')
 if(!sp)return
 sp.classList.remove('has-error')
 const st=$('#splashStatus'),err=$('#splashError')
 if(st)st.textContent='Loading your trail…'
 if(err)err.hidden=true
}
function trailSkeleton(targetTopic){
 const label=topicTitle(targetTopic)
 const count=courseOf(targetTopic)==='c12'?6:5
 return '<div class="grid" aria-busy="true" aria-label="Loading '+escHtml(label)+'">'
  +'<div class="map">'
  +'<div class="skel-status-row"><span role="status">Loading '+escHtml(label)+'…</span><button type="button" class="skel-cancel" data-do="cancel-load">Cancel</button></div>'
  +'<span class="skel skel-pill"></span>'
  +'<div class="course"><span class="skel skel-title"></span><span class="skel skel-line w60"></span><span class="skel skel-line w90"></span><span class="skel skel-btn"></span></div>'
  +'<div class="skel-path">'+Array.from({length:count},()=>'<span class="skel skel-row"></span>').join('')+'</div>'
  +'</div>'
  +'<section class="paper"><span class="skel skel-title" style="margin:8px auto"></span><span class="skel skel-circle"></span><span class="skel skel-line w75" style="margin:14px auto"></span><span class="skel skel-btn"></span></section>'
  +'</div>'
}
function previewSkeletonHtml(label,cancelAction){
 return '<div class="soft drawer skel-card" aria-busy="true">'
  +'<div class="skel-status-row"><span role="status">'+escHtml(label)+'</span><button type="button" class="skel-cancel" data-do="'+cancelAction+'">Cancel</button></div>'
  +'<span class="skel skel-title"></span>'
  +'<span class="skel skel-line w90"></span>'
  +'<span class="skel skel-line w60"></span>'
  +'<span class="skel skel-btn"></span>'
  +'</div>'
}
function errorRetryHtml(msg,retryAction){
 return '<div class="retry-box" role="alert"><p>'+escHtml(msg)+'</p><button type="button" data-do="'+retryAction+'">Retry</button></div>'
}
function clearSkelTimers(){
 if(skelTimer){clearTimeout(skelTimer);skelTimer=0}
 if(previewSkelTimer){clearTimeout(previewSkelTimer);previewSkelTimer=0}
}
const first=()=>s.attempts.filter(a=>a.phase!=='retry')
const latest=()=>s.attempts.at(-1)
const key=()=> 'pip-v1-'+s.namespace
function say(text){$('#announce').textContent=text}
function warn(text){$('#error').textContent=text}
function read(){
 try{
  const x=JSON.parse(localStorage.getItem(key())||'{}')
  if(!x||Array.isArray(x)||typeof x!=='object')throw Error()
  local={}
  for(const [k,v] of Object.entries(x)){
   if(typeof v!=='string')continue
   if(k==='nick')local[k]=v.slice(0,20)
   else if(k==='course'&&(v==='c10'||v==='c12'))local[k]=v
   else if(k==='time'||k==='dismiss'||k==='probability'||k==='mean'||/^c12-ch(?:0[1-9]|1[0-3])$/.test(k))local[k]=v.slice(0,2000)
  }
  if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(local.time))delete local.time
  saved=true
 }catch{local={};saved=false;warn('Browser storage unavailable or invalid. Notes and settings are not saved.')}
}
function save(){
 try{localStorage.setItem(key(),JSON.stringify(local));saved=true;warn('');return true}
 catch{saved=false;warn('Not saved. Browser storage is unavailable.');return false}
}
function progress(){return first().length}
function dueText(){
 const tot=totalItems(),rev=reviewIndex()
 if(progress()>=tot)return 'All '+tot+' attempted · See your results'
 if(s.due)return s.current?'Later recall is ready':'Review opens '+date(s.due)
 return 'Later recall opens 24 hours after item '+rev
}
function reminder(){
 const box=$('#reminder')
 if(!box)return
 const show=local.time&&local.dismiss!==days()&&new Date().toTimeString().slice(0,5)>=local.time&&s.current
 box.innerHTML=show?'<div class="soft row">Fancy one puzzle? <button data-do="dismiss">Maybe tomorrow</button></div>':''
}
function wheel(q){
 const [total,good]=q.prompt.match(/\d+/g).map(Number)
 const xy=(a,r)=>[118+r*Math.sin(a),126-r*Math.cos(a)]
 let slices=''
 for(let i=0;i<total;i++){
  const a=i*2*Math.PI/total,b=(i+1)*2*Math.PI/total
  const [x,y]=xy((a+b)/2,68)
  slices+='<path class="slice '+(i<good?'green':'')+'" fill="'+(i<good?'#b9dfc8':'#f7cc52')+'" d="M118 126L'+xy(a,101)+'A101 101 0 0 1 '+xy(b,101)+'Z"/><text stroke="none" fill="#233350" x="'+x+'" y="'+(y+6)+'" font-size="17" font-weight="1000" text-anchor="middle">'+(i<good?'G':'Y')+'</text>'
 }
 return '<svg class="wheel" viewBox="0 0 236 238" aria-hidden="true" stroke="#233350" stroke-width="2.6" stroke-linejoin="round">'+slices+'<circle cx="118" cy="126" r="8" fill="#fff"/><path d="M103 8H133L118 37Z" fill="#ffcb39"/></svg>'
}
function matrixHtml(mat,bars=false){
 const cls=bars?'det-box':'mat-box'
 return '<span class="'+cls+'" role="img" aria-label="'+(bars?'determinant':'matrix')+'">'+mat.map(r=>'<span class="mat-row">'+r.map(v=>'<span>'+escHtml(v)+'</span>').join('')+'</span>').join('')+'</span>'
}
function c12Diagram(d){
 if(!d)return ''
 if(d.type==='matrix_pair'){
  return '<div class="diag-card diag-mat"><div><small>A =</small>'+matrixHtml(d.a)+'</div><span class="diag-op">'+escHtml(d.op)+'</span><div><small>B =</small>'+matrixHtml(d.b)+'</div></div>'
 }
 if(d.type==='matrix_single'){
  return '<div class="diag-card diag-mat"><span class="diag-op">'+escHtml(d.label||'')+'</span>'+matrixHtml(d.a,Boolean(d.bars))+'</div>'
 }
 if(d.type==='relation'){
  const pts=[[60,84],[140,30],[220,84]]
  const edges=d.edges.map(([a,b])=>{
   const [x1,y1]=pts[a],[x2,y2]=pts[b]
   if(a===b){return '<path d="M'+(x1-10)+' '+(y1-16)+' C'+(x1-22)+' '+(y1-44)+','+(x1+22)+' '+(y1-44)+','+(x1+10)+' '+(y1-16)+'" fill="none" stroke="#4f8f71" stroke-width="2.2" marker-end="url(#arr)"/>'}
   const dx=x2-x1,dy=y2-y1,len=Math.hypot(dx,dy),ux=dx/len,uy=dy/len
   const sx=x1+ux*20,sy=y1+uy*20,ex=x2-ux*22,ey=y2-uy*22
   const off=a<b?-8:8,nx=-uy*off,ny=ux*off
   return '<path d="M'+sx+' '+sy+' Q'+((sx+ex)/2+nx)+' '+((sy+ey)/2+ny)+' '+ex+' '+ey+'" fill="none" stroke="#233350" stroke-width="2.2" marker-end="url(#arr)"/>'
  }).join('')
  const nodes=d.nodes.map((n,i)=>{const [x,y]=pts[i];return '<circle cx="'+x+'" cy="'+y+'" r="18" fill="#fff0c6" stroke="#233350" stroke-width="2.5"/><text x="'+x+'" y="'+(y+6)+'" text-anchor="middle" font-size="16" font-weight="1000" fill="#233350">'+escHtml(n)+'</text>'}).join('')
  return '<svg class="c12-svg" viewBox="0 0 280 120" aria-label="Directed graph of relation R"><defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#233350"/></marker></defs>'+edges+nodes+'</svg>'
 }
 if(d.type==='invtrig'){
  return '<svg class="c12-svg" viewBox="0 0 280 130" aria-label="Principal value branch of inverse sine"><rect x="85" y="18" width="110" height="94" rx="6" fill="#e6f3e8"/><line x1="20" y1="65" x2="260" y2="65" stroke="#85929e" stroke-width="1.5"/><line x1="140" y1="8" x2="140" y2="122" stroke="#85929e" stroke-width="1.5"/><path d="M85 110 C112 104 128 84 140 65 C152 46 168 26 195 20" fill="none" stroke="#233350" stroke-width="3.2" stroke-linecap="round"/><circle cx="85" cy="110" r="4" fill="#f7cc52" stroke="#233350" stroke-width="2"/><circle cx="195" cy="20" r="4" fill="#f7cc52" stroke="#233350" stroke-width="2"/><text x="74" y="122" font-size="11" font-weight="800" fill="#233350">−1</text><text x="190" y="122" font-size="11" font-weight="800" fill="#233350">+1</text><text x="145" y="24" font-size="11" font-weight="800" fill="#1d4a35">π/2</text><text x="145" y="114" font-size="11" font-weight="800" fill="#1d4a35">−π/2</text></svg>'
 }
 if(d.type==='area'){
  const shapes={
   line:'<polygon points="40,104 190,104 190,26" fill="#f7cc52" fill-opacity=".68" stroke="#233350" stroke-width="2.5"/><text x="184" y="118" font-size="11" font-weight="800" fill="#233350">x=3</text><text x="130" y="42" font-size="11" font-weight="900" fill="#233350">y=2x</text>',
   parabola:'<path d="M40,104 Q115,100 190,22 L190,104 Z" fill="#b9dfc8" fill-opacity=".9" stroke="#233350" stroke-width="2.5"/><text x="182" y="118" font-size="11" font-weight="800" fill="#233350">x=3</text><text x="122" y="42" font-size="11" font-weight="900" fill="#233350">y=x²</text>',
   circle:'<path d="M120,104 L200,104 A80,80 0 0 0 120,24 Z" fill="#f7cc52" fill-opacity=".68" stroke="#233350" stroke-width="2.5"/><text x="195" y="118" font-size="11" font-weight="800" fill="#233350">r=4</text><text x="148" y="64" font-size="11" font-weight="900" fill="#233350">Q1</text>',
   ellipse:'<ellipse cx="140" cy="64" rx="82" ry="44" fill="#b9dfc8" fill-opacity=".85" stroke="#233350" stroke-width="2.5"/><text x="224" y="68" font-size="11" font-weight="800" fill="#233350">a=3</text><text x="132" y="15" font-size="11" font-weight="800" fill="#233350">b=2</text>'
  }
  return '<svg class="c12-svg" viewBox="0 0 280 128" aria-label="Area under '+escHtml(d.shape)+'"><line x1="28" y1="104" x2="255" y2="104" stroke="#6c7a89" stroke-width="1.6"/><line x1="40" y1="14" x2="40" y2="116" stroke="#6c7a89" stroke-width="1.6"/>'+(shapes[d.shape]||'')+'</svg>'
 }
 if(d.type==='vector2d'){
  return '<svg class="c12-svg" viewBox="0 0 280 128" aria-label="Vector 3i minus 4j"><defs><marker id="varr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#233350"/></marker></defs><line x1="30" y1="26" x2="250" y2="26" stroke="#85929e" stroke-width="1.5"/><line x1="90" y1="12" x2="90" y2="118" stroke="#85929e" stroke-width="1.5"/><polyline points="90,26 168,26 168,104" fill="none" stroke="#4f8f71" stroke-width="2" stroke-dasharray="5 4"/><line x1="90" y1="26" x2="165" y2="101" stroke="#233350" stroke-width="3.2" marker-end="url(#varr)"/><text x="122" y="20" font-size="12" font-weight="900" fill="#1d4a35">+3î</text><text x="174" y="70" font-size="12" font-weight="900" fill="#1d4a35">−4ĵ</text><text x="106" y="78" font-size="12" font-weight="900" fill="#233350">|a|=?</text></svg>'
 }
 if(d.type==='skew3d'){
  return '<svg class="c12-svg" viewBox="0 0 280 120" aria-label="Two skew lines separated by perpendicular distance"><line x1="35" y1="90" x2="220" y2="90" stroke="#233350" stroke-width="3" stroke-linecap="round"/><line x1="90" y1="56" x2="215" y2="24" stroke="#4f8f71" stroke-width="3" stroke-linecap="round"/><line x1="145" y1="90" x2="145" y2="42" stroke="#e3a821" stroke-width="2.5" stroke-dasharray="5 3"/><circle cx="145" cy="90" r="4" fill="#f7cc52" stroke="#233350" stroke-width="2"/><circle cx="145" cy="42" r="4" fill="#f7cc52" stroke="#233350" stroke-width="2"/><text x="153" y="72" font-size="12" font-weight="900" fill="#8b5f00">d = ?</text><text x="40" y="108" font-size="11" font-weight="800" fill="#233350">L₁ (z=0)</text><text x="170" y="20" font-size="11" font-weight="800" fill="#1d4a35">L₂ (z=1)</text></svg>'
 }
 if(d.type==='lpp'){
  const sx=x=>36+x*(196/d.max_x),sy=y=>110-y*(90/d.max_y)
  const pts=d.poly.map(([x,y])=>sx(x).toFixed(1)+','+sy(y).toFixed(1)).join(' ')
  const [ox,oy]=d.opt||[0,0]
  const labels=d.poly.map(([x,y])=>'<circle cx="'+sx(x)+'" cy="'+sy(y)+'" r="4" fill="'+(x===ox&&y===oy?'#f4b324':'#233350')+'"/><text x="'+(sx(x)+5)+'" y="'+(sy(y)-5)+'" font-size="10.5" font-weight="900" fill="#233350">('+x+','+y+')</text>').join('')
  return '<svg class="c12-svg" viewBox="0 0 280 130" aria-label="Feasible region polygon"><line x1="28" y1="110" x2="250" y2="110" stroke="#6c7a89" stroke-width="1.6"/><line x1="36" y1="14" x2="36" y2="118" stroke="#6c7a89" stroke-width="1.6"/><polygon points="'+pts+'" fill="#b9dfc8" fill-opacity=".8" stroke="#233350" stroke-width="2.2"/>'+labels+'</svg>'
 }
 if(d.type==='bayes'){
  return '<svg class="c12-svg" viewBox="0 0 280 120" aria-label="Two-bag probability tree"><line x1="30" y1="60" x2="120" y2="30" stroke="#233350" stroke-width="2.2"/><line x1="30" y1="60" x2="120" y2="90" stroke="#233350" stroke-width="2.2"/><line x1="120" y1="30" x2="225" y2="18" stroke="#4f8f71" stroke-width="2.2"/><line x1="120" y1="30" x2="225" y2="44" stroke="#85929e" stroke-width="1.8"/><line x1="120" y1="90" x2="225" y2="76" stroke="#4f8f71" stroke-width="2.2"/><line x1="120" y1="90" x2="225" y2="104" stroke="#85929e" stroke-width="1.8"/><circle cx="30" cy="60" r="5" fill="#f7cc52" stroke="#233350" stroke-width="2"/><text x="58" y="34" font-size="11" font-weight="900" fill="#233350">'+escHtml(d.a_label)+'</text><text x="58" y="96" font-size="11" font-weight="900" fill="#233350">'+escHtml(d.b_label)+'</text><text x="230" y="22" font-size="11" font-weight="900" fill="#1d4a35">R '+escHtml(d.pa_r)+'</text><text x="230" y="48" font-size="10" font-weight="700" fill="#465671">B</text><text x="230" y="80" font-size="11" font-weight="900" fill="#1d4a35">R '+escHtml(d.pb_r)+'</text><text x="230" y="108" font-size="10" font-weight="700" fill="#465671">B</text></svg>'
 }
 return ''
}
function diagram(q){
 if(isC12()||q.diagram)return c12Diagram(q.diagram)
 if((q.item||q.id)[0]==='P')return q.prompt.includes('spinner')?wheel(q):''
 const [a,b,c,d,f,g]=q.prompt.match(/\d+/g).map(Number)
 return '<table><tr><th>Interval</th><td>['+a+', '+b+')</td><td>['+c+', '+d+')</td></tr><tr><th>Frequency</th><td>'+f+'</td><td>'+g+'</td></tr></table>'
}
function courseSwitcher(){
 const cur=isC12()?'c12':'c10'
 return '<div class="course-switch" role="tablist" aria-label="Select course">'
  +'<button type="button" role="tab" aria-selected="'+(cur==='c10')+'" data-do="course" data-course="c10" class="'+(cur==='c10'?'active':'')+'">Class 10 · Maths</button>'
  +'<button type="button" role="tab" aria-selected="'+(cur==='c12')+'" data-do="course" data-course="c12" class="'+(cur==='c12'?'active':'')+'">Class 12 · Maths (041)</button>'
  +'</div>'
}
function class12UnitsMap(){
 const meta=s.courses?.c12
 if(!meta)return ''
 const dueList=(s.catalog||[]).filter(c=>c.course==='c12'&&c.review_ready)
 const dueHtml=dueList.length?'<div class="due-strip" role="region" aria-label="Reviews due now"><strong>Due now:</strong> '+dueList.map(c=>'<button type="button" data-do="pick-topic" data-topic="'+c.topic+'">Ch '+c.chapter_num+' · '+escHtml(c.short_title)+' →</button>').join(' ')+'</div>':''
 const unitsHtml=meta.units.map(u=>{
  const chs=(s.catalog||[]).filter(c=>c.course==='c12'&&c.unit_id===u.id)
  return '<section class="unit-block" aria-label="Unit '+u.num+': '+escHtml(u.title)+'">'
   +'<div class="unit-head"><h3>Unit '+u.num+' · '+escHtml(u.title)+'</h3><span class="unit-marks">'+u.marks+' marks</span></div>'
   +'<div class="ch-grid">'+chs.map(c=>{
    const active=c.topic===s.topic
    const statusCls=c.status==='ready'?'ready':'partial'
    const statusTxt=c.status==='ready'?'Ready':'Partial'
    const progTxt=c.review_ready?'Due review ready':c.attempted===0?'Not started':c.attempted+'/'+c.total+' attempted · '+c.correct+' first-try'
    return '<button type="button" class="ch-card'+(active?' selected':'')+'" data-do="pick-topic" data-topic="'+c.topic+'">'
     +'<div class="ch-top"><span class="ch-num">Ch '+c.chapter_num+'</span><span class="ch-status '+statusCls+'">'+statusTxt+'</span></div>'
     +'<div class="ch-title">'+escHtml(c.short_title)+'</div>'
     +'<div class="ch-meta">'+c.objectives_covered+'/'+c.objectives_total+' objectives · '+escHtml(progTxt)+'</div>'
     +'<div class="ch-bar"><i style="width:'+Math.round((c.attempted/c.total)*100)+'%"></i></div>'
     +'</button>'
   }).join('')+'</div></section>'
 }).join('')
 return dueHtml+'<div class="course-map-head"><span>All 13 chapters · 6 official CBSE units</span><small>'+meta.theory_marks+' theory + '+meta.internal_marks+' internal</small></div>'
  +unitsHtml
  +'<div class="syllabus-note"><p><strong>Official 2026–27 scope:</strong> '+escHtml(meta.weight_note)+' Sample board-aligned checks — not full syllabus mastery.</p>'
  +'<div class="source-links"><a href="'+escHtml(meta.syllabus_url)+'" target="_blank" rel="noreferrer">CBSE 041 PDF (#page=7) ↗</a>'
  +'<a href="'+escHtml(meta.part1_url)+'" target="_blank" rel="noreferrer">NCERT Part I ↗</a>'
  +'<a href="'+escHtml(meta.part2_url)+'" target="_blank" rel="noreferrer">NCERT Part II ↗</a></div>'
  +'<details><summary>Excluded old-syllabus topics</summary><ul>'+meta.excluded.map(x=>'<li>'+escHtml(x)+'</li>').join('')+'</ul></details></div>'
}
function map(){
 const n=progress(),tot=totalItems(),right=first().filter(a=>a.correct).length
 const planBanner=typeof studentAssignedPlanBanner==='function'?studentAssignedPlanBanner():''
 const c12=isC12()
 const chMeta=s.chapter_meta
 const introTag=c12?'Class 12 · Maths (041) · Unit '+chMeta.unit_num:'Class 10 · Maths'
 const heroDesc=c12?escHtml(chMeta.short_title)+' · '+n+' of '+tot+' attempted · '+right+' first-try':n+' of '+tot+' attempted · '+right+' correct on first try'
 const statusChip=c12?'<span class="ch-status '+(chMeta.status==='ready'?'ready':'partial')+'">'+(chMeta.status==='ready'?'Ready':'Partial · '+chMeta.objectives.filter(o=>o.status==='covered').length+'/'+chMeta.objectives.length+' obj')+'</span>':''
 const stepList=c12
  ?Array.from({length:tot},(_,i)=>{
   const a=first()[i],active=i===n&&s.current
   const label=a?.item_title||(i===n&&s.current?.title)||['Diagnostic 1','Diagnostic 2','Diagnostic 3','Independent check','Changed-context transfer','Unseen 24h review'][i]||('Item '+(i+1))
   const pTag=i<3?'Diagnostic':i===3?'Practice':i===4?'Transfer':'Review'
   const tag=a||active?'button':'div'
   return '<li style="--i:'+i+'" class="line '+(a?'past':active?'active':'locked')+'"><span class="number">'+(a?.correct?'✓':i+1)+'</span><'+tag+' data-do="step" data-i="'+i+'">'+escHtml(label)+'<small>'+(a?(a.correct?'First try':'Attempted'):active?'Up next · '+pTag:pTag+' · Locked')+'</small></'+tag+'></li>'
  }).join('')
  :titles[s.topic].map((name,i)=>{
   const a=first()[i],active=i===n&&s.current
   const tag=a||active?'button':'div'
   return '<li style="--i:'+i+'" class="line '+(a?'past':active?'active':'locked')+'"><span class="number">'+(a?.correct?'✓':i+1)+'</span><'+tag+' data-do="step" data-i="'+i+'">'+name+'<small>'+(a?(a.correct?'First try':'Attempted'):active?'Up next →':'Locked')+'</small></'+tag+'></li>'
  }).join('')
 const topicQuick=!c12?'<div class="c10-topics"><button type="button" data-do="pick-topic" data-open="0" data-topic="probability" class="'+(s.topic==='probability'?'active':'')+'">Probability</button><button type="button" data-do="pick-topic" data-open="0" data-topic="mean" class="'+(s.topic==='mean'?'active':'')+'">Grouped mean</button></div>':''
 return '<div class="map">'+courseSwitcher()
  +'<div class="intro"><div><h1 id="greeting">Ready to learn?</h1><span class="tag">'+introTag+'</span></div>'+pip(n>=tot?'finish':'')+'</div>'
  +'<div id="reminder"></div>'
  +planBanner
  +voiceEntry()
  +topicQuick
  +'<div class="course"><div class="row"><div><div class="hero-meta-row"><h2>'+escHtml(s.title)+'</h2>'+statusChip+'</div>'+heroDesc+'</div>'+(c12?calcArt:dice)+'</div>'
  +'<div role="progressbar" aria-label="Items attempted" aria-valuenow="'+n+'" aria-valuemin="0" aria-valuemax="'+tot+'" class="track"><i style="width:'+Math.round((n/tot)*100)+'%"></i></div>'
  +'<button class="primary" data-do="start">'+(s.current?(n?'Continue':'Start '+(c12?'chapter':'trail'))+' &nbsp; →':'See my attempts')+'</button></div>'
  +(c12?class12UnitsMap():'')
  +'<div class="trailHeading"><span>'+(c12?'Chapter trail · '+tot+' checks':'Your 5-step trail')+'</span><small>'+n+'/'+tot+' attempted</small></div>'
  +'<ol class="path">'+stepList+'</ol><div class="due"><svg><use href="#calendar"/></svg>'+dueText()+'</div></div>'
}
function form(q,retry){
 const kind=q.kind||'fraction'
 if(kind==='choice'){
  const opts=q.options||[]
  return '<form id="answer" data-kind="choice"><fieldset><legend class="sr">Choose one option</legend>'
   +'<div class="choices c12-choices">'+opts.map(o=>'<label class="pick pick-wide"><input name="choice" type="radio" value="'+escHtml(o.id)+'"><span>'+escHtml(o.label)+'</span></label>').join('')+'</div>'
   +'<button class="primary">'+(retry?'Check retry':'Check answer')+'</button></fieldset></form>'
 }
 if(kind==='tuple'){
  const labels=q.tuple_labels||['x','y']
  return '<form id="answer" data-kind="tuple"><fieldset><legend class="sr">Enter values</legend>'
   +'<div class="tuple-grid">'+labels.map((lbl,i)=>'<label class="tuple-cell"><span>'+escHtml(lbl)+'</span><input inputmode="text" name="t'+i+'" maxlength="20" placeholder="0" autocomplete="off"></label>').join('')+'</div>'
   +'<button class="primary">'+(retry?'Check retry':'Check answer')+'</button></fieldset></form>'
 }
 if(kind==='matrix2'){
  return '<form id="answer" data-kind="matrix2"><fieldset><legend class="sr">Enter 2 by 2 matrix entries</legend>'
   +'<div class="matrix-input-wrap"><div class="matrix-input-grid">'
   +['r1c1','r1c2','r2c1','r2c2'].map(n=>'<input aria-label="'+n+'" name="'+n+'" maxlength="12" placeholder="0" autocomplete="off">').join('')
   +'</div></div>'
   +'<button class="primary">'+(retry?'Check retry':'Check answer')+'</button></fieldset></form>'
 }
 const legacyChoices=q.choices||[]
 return '<form id="answer" data-kind="fraction"><fieldset><legend class="sr">Select or type one answer</legend>'+
 (legacyChoices.length?'<div class="choices">'+legacyChoices.map(c=>'<label class="pick"><input name="choice" type="radio" value="'+c+'"><span>'+c+'</span></label>').join('')+'</div>':'')+
 '<input aria-label="Exact answer" name="exact" maxlength="24" placeholder="'+(q.placeholder||(legacyChoices.length?'Or type a fraction or decimal':'Type a fraction or decimal'))+'" autocomplete="off"><button class="primary">'+(retry?'Check retry':'Check answer')+'</button></fieldset></form>'
}
function feedback(q){
 const retry=!q.work
 const next=s.current?'<button class="primary" data-do="next">Next item →</button>':'<button class="primary" data-do="home">Back to '+(isC12()?'course map':'trail')+'</button>'
 const detail=q.legacy?'Earlier version':q.phase==='retry'?(q.hinted?'Guided retry':'Retry'):phaseLabel(q.phase)
 let text='<div class="feedback '+(q.correct?'':'warm nudge')+'">'+pip(q.correct?'cheer':retry?(q.hint?'encourage':'puzzled'):'tryagain')+'<div><h3>'+(q.correct?'That’s right!':retry?(q.hint?'Give it another go':'Hmm, let’s rethink'):'Let’s check the reasoning')+'</h3>'+detail+' · '+(q.correct?'Correct':'Incorrect')+'</div></div>'
 if(!isC12())text+=voiceFeedback(q)
 if(q.signal)text+='<p class="signal-note">Possible pattern · '+escHtml(q.signal)+'</p>'
 if(retry){
  if(q.hint)text+='<div class="drawer">'+(q.selected?'Another way':'Pip’s clue '+q.hinted)+' · '+escHtml(q.hint)+'</div>'
  if(q.hinted<2&&!noClues(q))text+='<button class="hint" data-do="hint">'+pip('think')+(q.hint?'Another clue':'Ask Pip for a hint')+' →</button>'
  if(!noClues(q)&&q.hinted===1&&s.mode!=='Offline mock')text+='<details><summary>Try a different clue</summary><p>Send two prepared clues only. Sarvam chooses one. No notes or answers are sent.</p><button data-do="coach">Send clues to Sarvam</button></details>'
  return text+form(q,true)+'<button class="plain" data-do="reveal">Show solution and end retry</button>'
 }
 const parts=q.work.split('. ')
 const lessonStyle=planStyle(q)||s.style
 const work=lessonStyle==='guided'?'<ol>'+parts.map(x=>'<li>'+escHtml(x)+'</li>').join('')+'</ol>':lessonStyle==='concise'?'<p>'+escHtml(parts.at(-1))+'</p><details><summary>See all steps</summary>'+escHtml(q.work)+'</details>':'<p>'+escHtml(q.work)+'</p>'
 return text+'<div class="drawer"><b>'+(lessonStyle==='visual'?'Visual example':names[lessonStyle])+'</b>'+(lessonStyle==='visual'?diagram(q):'')+work+'<a href="'+escHtml(s.source)+'" target="_blank" rel="noreferrer">NCERT concept ↗</a></div>'+next+'<button class="plain" data-do="me">Change explanation style</button>'
}
function itemIndex(q){
 const id=q.item||q.id
 if(id.startsWith('C12-'))return Number(id.split('-').pop().slice(1))-1
 return Number(id.slice(1))-1
}
function lesson(){
 if(!result&&latest()&&!latest().work)result=latest()
 const q=result||s.current
 const tot=totalItems()
 if(!q)return '<section class="paper">'+pip('finish')+'<h2>'+dueText()+'</h2>'+evidence()+'<button data-do="home">Back to '+(isC12()?'course map':'trail')+'</button></section>'
 const i=itemIndex(q)
 const heading=isC12()?(q.item_title||q.title||('Check '+(i+1))):titles[s.topic][i]
 const prompt=(q.item||q.id)==='P1'?'A fair spinner has 3 green wedges out of 8 equal wedges. What’s the chance of green?':q.prompt
 const independent=i>=3||noClues(q)
 return '<section class="paper"><div class="lessonHead"><button class="back" data-do="home" aria-label="Back to trail">←</button><div><h2>'+escHtml(heading)+'</h2><span class="tag">'+phaseChip(q.phase)+' · '+(i+1)+' of '+tot+'</span><div class="barpip" aria-label="'+progress()+' attempted"><i style="width:'+Math.round((progress()/tot)*100)+'%"></i></div></div></div>'+
 (independent?'<p class="indep-note">'+escHtml(phaseLabel(q.phase||'practice'))+'</p>':'')+
 (!result||!q.work?diagram(q):'')+'<h3 class="question">'+escHtml(prompt)+'</h3>'+
 (q.prompt.includes('spinner')&&!q.work?'<small>G = green · Y = yellow</small>':'')+
 (result?feedback(q):form(q,false)+(i<3&&!noClues(q)?'<div class="hint">'+pip('think')+'Hints unlock after a try</div>':''))+'</section>'
}
function evidence(){
 if(!s.attempts.length)return '<h3>My attempts</h3><p>Not measured yet. Opening a chapter adds no score.</p>'
 return '<h3>My attempts</h3><p>Opening a puzzle adds no score.</p>'+s.attempts.map(a=>'<p>'+escHtml(a.item)+' · '+(a.legacy?'Earlier version':a.phase==='retry'?'Retry':phaseChip(a.phase))+' · '+(a.correct?'Correct':'Incorrect')+(a.hinted?' · Clue '+a.hinted:'')+(a.revealed?' · Solution shown':'')+'</p>').join('')
}
function library(){
 if(isC12()&&s.chapter_meta){
  const m=s.chapter_meta
  const chList=(s.catalog||[]).filter(c=>c.course==='c12')
  const objs=m.objectives.map(o=>'<li class="obj-item '+o.status+'"><span class="obj-dot"></span>'+escHtml(o.label)+' <small>'+(o.status==='covered'?'Practiced':'Coming next')+'</small></li>').join('')
  return '<h1>Library · Class 12 (041)</h1>'
   +'<section class="panel"><div class="hero-meta-row"><span class="tag">Unit '+m.unit_num+' · '+escHtml(m.unit_title)+'</span><span class="ch-status '+(m.status==='ready'?'ready':'partial')+'">'+(m.status==='ready'?'Ready':'Partial')+'</span></div>'
   +'<h2>'+escHtml(m.title)+'</h2>'
   +m.explanation.map(p=>'<p>'+escHtml(p)+'</p>').join('')
   +'<div class="drawer"><b>'+escHtml(m.worked_example.title)+'</b><p>'+escHtml(m.worked_example.problem)+'</p><ol>'+m.worked_example.steps.map(x=>'<li>'+escHtml(x)+'</li>').join('')+'</ol></div>'
   +'<h3>Curriculum objectives</h3><ul class="obj-list">'+objs+'</ul>'
   +(m.excluded_note?'<p class="muted"><strong>Syllabus note:</strong> '+escHtml(m.excluded_note)+'</p>':'')
   +'<button data-do="start" class="primary">Open chapter checks →</button></section>'
   +'<section class="panel"><h2>Official sources</h2>'
   +'<a class="resource" target="_blank" rel="noreferrer" href="'+escHtml(m.source)+'">NCERT '+escHtml(m.part)+' · '+escHtml(m.title)+' ↗</a>'
   +'<a class="resource" target="_blank" rel="noreferrer" href="'+escHtml(m.syllabus_url)+'">CBSE Class XII Maths (041) Syllabus 2026–27 ↗</a>'
   +'<small>All explanations, worked examples, and exercises are original.</small></section>'
   +'<section class="panel"><h2>Browse all 13 chapters</h2><div class="lib-ch-list">'+chList.map(c=>'<button type="button" data-do="pick-topic" data-topic="'+c.topic+'" class="'+(c.topic===s.topic?'active':'')+'">Ch '+c.chapter_num+' · '+escHtml(c.short_title)+'</button>').join('')+'</div></section>'
 }
 const prob=s.topic==='probability'
 const video=prob?'7NPnxGjcBks':'WWXZFw_c6O4'
 return '<h1>Library</h1><section class="panel"><span class="tag">'+s.title+'</span><h2>One idea to try</h2>'+
 (prob?'<p>Give each equally likely outcome a place in your list. Mark only those that count. The chance is the marked count divided by the size of the whole list.</p><p>A fair coin tossed twice gives HH, HT, TH, TT. Exactly one head occurs in HT and TH, so the chance is 2/4 = 1/2. For the opposite event subtract from 1.</p>':
 '<p>A class mark stands in for the values inside an interval. Use its midpoint once for each observation. That gives an estimate, because you don’t know each original value.</p><p>For [0, 4) and [4, 8), use 2 and 6. With frequencies 1 and 3, the estimate is (2 + 18) / 4 = 5. The right endpoint belongs to the next interval.</p>')+
 '<button data-do="start" class="primary">Try the trail →</button></section><section class="panel"><h2>Explore the topic</h2><a class="resource" target="_blank" rel="noreferrer" href="'+s.source+'">NCERT · Class 10 · '+(prob?'14 Probability':'13 Statistics')+' ↗</a><a class="resource" target="_blank" rel="noreferrer" href="https://www.youtube.com/watch?v='+video+'">'+(prob?'Introduction to Theoretical Probability [Hindi] | Probability | Grade 10 | Khan Academy':'Mean of Grouped Data [Hindi]| Statistics| Class 10| Mathematics| KA')+' ↗</a><small>Khan Academy India · Hindi · Opens YouTube</small></section>'
}
function notes(){
 return '<h1>My notes</h1><section class="panel"><span class="tag">'+escHtml(courseLabel(s.course))+'</span><label for="note">'+escHtml(s.title)+' · In my own words</label><textarea id="note" rows="8" maxlength="2000" placeholder="What would you explain to a friend?"></textarea><p>Only in this browser, isolated per chapter. Use invented examples, no personal details. Never sent to Sarvam.</p><button class="primary" data-do="saveNote">Save note</button><p id="noteStatus" role="status"></p></section>'
}
function me(){
 const p=s.plan?.value,ver=s.plan?.version||0
 const planChip=p?'<span class="adultPlanChip confirmed">Confirmed · v'+ver+'</span>':ver?'<span class="adultPlanChip cleared">Cleared · v'+ver+'</span>':'<span class="adultPlanChip">No plan set</span>'
 return '<h1>Me &amp; Settings</h1>'
  +'<section class="panel adult-settings-entry" aria-label="Adult and Teacher mode"><div class="adultCardTop"><span class="section-eyebrow adult">Adult / Teacher mode</span>'+planChip+'</div><h2>Plan &amp; assign study blocks</h2><p>Self-confirmed local planning mode — no separate authenticated teacher account. Select Class 10 or Class 12 chapters, dictate with consent, preview, edit, confirm, or undo.</p><button type="button" class="primary" data-do="adult">Open Adult / Teacher mode →</button></section>'
  +'<section class="panel"><h2>Voice &amp; privacy</h2><p>'+voiceStatus()+'</p><p>Record only your own adult voice. You choose when to send it. Audio and transcripts are not saved by this app. Sarvam processes submitted clips. Use synthetic examples only.</p>'+voiceConsentToggle()+'</section>'
  +'<section class="panel"><h2>On this browser</h2><label>Made-up nickname only<input id="nick" maxlength="20" autocomplete="off"></label><label><input type="checkbox" id="remind">Show a gentle daily reminder</label><input aria-label="Reminder time" type="time" id="when"><p>Only on the open trail after your chosen time. No notifications.</p><button data-do="saveMe">Save settings</button><span id="settingsStatus" role="status"></span></section>'
  +'<section class="panel"><span class="tag">'+s.mode+'</span><h2>'+escHtml(s.title)+' · '+names[s.style]+'</h2><p>Choose how worked solutions appear. Other chapters stay separate.</p>'
  +(!latest()?'<p>Try an item first to link a preference to an attempt.</p>':'<label>Teaching request<textarea id="request" rows="2" maxlength="400" placeholder="Mujhe steps mein samjhao"></textarea></label><div class="row"><button data-do="steps">Try steps</button><button data-do="short">Try short</button></div><p>'+(s.mode==='Offline mock'?'Offline keyword preview. No external request.':'Live preview sends only this synthetic request and chapter ID to Sarvam. No names, notes or answers.')+'</p><button data-do="preview" class="primary">Preview change</button><div id="proposal"></div>')
  +(s.events.length?'<details><summary>Version history</summary>'+s.events.map(e=>'<p>v'+e.version+' · '+e.action+' · '+names[e.style]+' · '+e.source+(e.evidence?' · Attempt #'+e.evidence:'')+' · '+date(e.time)+'</p>').join('')+'<button data-do="undo">Undo latest</button> '+(s.style?'<button data-do="revoke">Revoke</button>':'')+'</details>':'')
  +'</section><section class="panel">'+evidence()+'</section><section class="panel"><h3>Local demonstration</h3><p>Use synthetic examples only. Attempts and approved settings are stored on the laptop. Notes and nickname stay in this browser profile. No cloud sync.</p><button class="danger" data-do="delete">Delete local profile</button></section>'
}
function draw(motion='enter'){
 stopVoice()
 document.body.classList.toggle('in-call',place==='call')
 const before=$('.course')?.getBoundingClientRect()
 const old=mark
 const idx=place==='adult'?3:['study','call'].includes(place)?0:['home','library','notes','me'].indexOf(place)
 $('#pill').style.setProperty('--n',idx)
 $('#pill').style.transform='translateX('+idx*100+'%)'
 document.querySelectorAll('nav button').forEach((b,i)=>{if(i===idx)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')})
 view.innerHTML=place==='home'?'<div class="grid '+(open?'open':'')+'">'+map()+lesson()+'</div>':place==='call'?callScreen():'<div class="single">'+({notes,me,library,study:voiceScreen,adult:voiceScreen})[place]()+'</div>'
 if($('#greeting')&&local.nick){$('#greeting').textContent='Hi, '+local.nick+'!';$('#greeting').classList.toggle('long',local.nick.length>9)}
 if($('#note'))$('#note').value=local[s.topic]||''
 if($('#nick')){
  $('#nick').value=local.nick||''
  $('#when').value=local.time||'18:00'
  $('#remind').checked=!!local.time
 }
 reminder()
 mark=progress()
 if(place==='call'){callMounted();return}
 if(place==='adult'&&pendingOpenLive){
  pendingOpenLive=false
  if(typeof openAdultLiveConsent==='function')openAdultLiveConsent()
 }
 if(!reduce.matches){
  const el=$('.single')||(mobile.matches&&!open?$('.map'):$('.paper'))
  const reverse=motion==='back',enter=motion==='open'
  const dx=motion==='next'?48:reverse?-26:enter?25:0
  const dy=enter&&before?.height?Math.max(-85,Math.min(85,before.top-el.getBoundingClientRect().top)):12
  el.animate([{opacity:.25,transform:'translate('+dx+'px,'+dy+'px) scale('+(enter?.84:reverse?.94:.99)+')'},{opacity:1,transform:'none'}],{duration:enter||reverse?360:250,easing:'cubic-bezier(.18,.92,.3,1.1)'})
  if($('.track i')&&mark>old)for(const bar of document.querySelectorAll('.track i,.barpip i'))bar.animate([{transform:'scaleX('+old/mark+')'},{transform:'scaleX(1)'}],{duration:380,easing:'ease-out'})
 }
 if(motion!=='keep'){
  window.scrollTo(0,0)
  view.focus({preventScroll:true})
 }
}
function change(page,motion='enter'){
 epoch++;place=page;open=false;result=null;proposal=null
 if(page==='call'){if(!history.state?.call)history.pushState({call:true},'',location.pathname)}
 else if(mobile.matches&&history.state?.puzzle)history.replaceState(null,'',location.pathname)
 draw(motion)
}
function play(a=null,motion='open'){
 if(mobile.matches&&!open)history.pushState({puzzle:true},'',location.pathname)
 place='home';open=true;result=a;draw(motion)
}
window.onpopstate=()=>{
 if(place==='call'&&typeof resetCallState==='function')resetCallState()
 if(s)change('home','back')
}
let seq=0
async function run(action,args={}){
 if(busy&&action!=='state')return
 if(action==='state'){
  if(stateAbort){stateAbort.abort();stateAbort=null}
  clearSkelTimers()
  if(!booted)resetSplashLoading()
 }
 if(action==='preview'){
  if(previewAbort){previewAbort.abort();previewAbort=null}
  if(previewSkelTimer){clearTimeout(previewSkelTimer);previewSkelTimer=0}
  lastPreviewText=args.text||''
 }
 const id=++seq,rev=epoch,selected=args.topic||topic.value
 const isState=action==='state',isPreview=action==='preview'
 const controller=new AbortController()
 if(isState)stateAbort=controller
 if(isPreview)previewAbort=controller
 const timeoutId=setTimeout(()=>controller.abort('timeout'),25000)
 busy=true
 warn('')
 const trigger=document.activeElement
 if(action==='delete')topic.disabled=true
 if(trigger?.tagName==='BUTTON'&&trigger.closest('main')){
  trigger.disabled=true
  trigger.setAttribute('aria-busy','true')
 }
 say('Working…')
 if(isState&&booted){
  skelTimer=setTimeout(()=>{
   if(id===seq&&rev===epoch&&busy){view.innerHTML=trailSkeleton(selected)}
  },SKEL_DELAY)
 }
 if(isPreview&&$('#proposal')){
  previewSkelTimer=setTimeout(()=>{
   if(id===seq&&rev===epoch&&$('#proposal')){
    $('#proposal').innerHTML=previewSkeletonHtml('Previewing style change…','cancel-preview')
    $('#proposal').scrollIntoView({block:'nearest'})
   }
  },SKEL_DELAY)
 }
 try{
  const res=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Recall':'v2'},
   body:JSON.stringify({topic:selected,action,...args}),signal:controller.signal})
  const data=await res.json()
  if(id!==seq&&!data.deleted)return
  if(!res.ok)throw Error(data.error)
  if(data.deleted){
   try{localStorage.removeItem(key())}catch{window.alert('Server profile deleted. Browser data could not be cleared. Clear site data manually.')}
   location.reload();return
  }
  if(action==='preview'){
   if(previewSkelTimer){clearTimeout(previewSkelTimer);previewSkelTimer=0}
   if(rev!==epoch||!$('#proposal')||$('#request').value!==args.text)return
   proposal=data
   $('#proposal').innerHTML='<div class="soft drawer">Inferred · Unsaved<br>'+names[s.style]+' → '+names[data.style]+'<p>Attempt #'+data.evidence+' · '+data.source+'</p><button data-do="confirm">Confirm</button> <button data-do="discard">Discard</button></div>'
   say('Preview ready')
   return
  }
  const prev=s?.namespace
  s=data
  topic.value=s.topic
  lastTopicByCourse[s.course]=s.topic
  lastFailedTopic=null
  if(prev!==s.namespace)read()
  if(saved){local.course=s.course;save()}
  if(rev!==epoch){if(place==='home'){result=null;draw()}finishSplash();return}
  if(['answer','hint','coach','retry','reveal'].includes(action)){
   result=latest()
   draw(['hint','coach'].includes(action)?'keep':'feedback')
   say(result.hint||(result.correct?'Correct':'Check the feedback'))
   if(['hint','coach'].includes(action)){const drawer=$('.drawer');drawer.tabIndex=-1;drawer.focus({preventScroll:true});drawer.scrollIntoView({block:'nearest'})}
  }else{
   proposal=null;result=null
   draw(action==='state'?'enter':'keep')
   say(action==='state'?'Ready':'Preference updated')
   if(isState)finishSplash()
  }
 }catch(e){
  if(id===seq&&rev===epoch){
   const timedOut=e==='timeout'||e?.name==='TimeoutError'||controller.signal.reason==='timeout'
   const cancelled=e==='cancel'||controller.signal.reason==='cancel'
   if(cancelled){
    if(isState&&s){topic.value=s.topic;draw('keep');say('Loading cancelled')}
    if(isPreview&&$('#proposal')){$('#proposal').replaceChildren();say('Preview cancelled')}
    return
   }
   const msg=timedOut?'Request timed out. Please retry.':(e?.message||'Connection failed. Please retry.')
   if(isState&&!booted){
    failSplash(msg)
    return
   }
   if(isState&&s){
    lastFailedTopic=selected
    topic.value=s.topic
    draw('keep')
    $('#error').innerHTML=errorRetryHtml(msg,'retry-topic')
    $('#error').scrollIntoView({block:'nearest'})
    return
   }
   if(isPreview&&$('#proposal')){
    $('#proposal').innerHTML=errorRetryHtml(msg,'retry-preview')
    $('#proposal').scrollIntoView({block:'nearest'})
    return
   }
   if(s)topic.value=s.topic
   warn(msg)
   $('#error').scrollIntoView({block:'nearest'})
  }
 }finally{
  clearTimeout(timeoutId)
  if(isState&&skelTimer){clearTimeout(skelTimer);skelTimer=0}
  if(isPreview&&previewSkelTimer){clearTimeout(previewSkelTimer);previewSkelTimer=0}
  if(isState&&stateAbort===controller)stateAbort=null
  if(isPreview&&previewAbort===controller)previewAbort=null
  if(action==='delete')topic.disabled=false
  if(id===seq)busy=false
  if(trigger?.isConnected&&trigger.hasAttribute('aria-busy')){trigger.disabled=false;trigger.removeAttribute('aria-busy')}
 }
}
$('#splashRetry')?.addEventListener('click',()=>run('state'))
topic.onchange=()=>{stopVoice();epoch++;open=false;place='home';result=null;proposal=null;run('state')}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-do]')
 if(!b)return
 const act=b.dataset.do
 if(act==='cancel-load'){stateAbort?.abort('cancel');return}
 if(act==='cancel-preview'){previewAbort?.abort('cancel');return}
 if(act==='retry-topic'){
  const t=lastFailedTopic||topic.value
  topic.value=t;warn('');run('state',{topic:t});return
 }
 if(act==='retry-preview'){
  if($('#request'))run('preview',{text:$('#request').value||lastPreviewText})
  return
 }
 if(!s||topic.disabled)return
 if(['home','library','notes','me'].includes(act)){
  if(act==='home'&&open&&mobile.matches&&history.state?.puzzle){history.back();return}
  change(act,act==='home'?'back':'enter');return
 }
 if(busy)return
 if(act==='course'){
  const nextCourse=b.dataset.course
  if(nextCourse===s.course)return
  const target=lastTopicByCourse[nextCourse]||(nextCourse==='c12'?'c12-ch01':'probability')
  stopVoice();epoch++;open=false;place='home';result=null;proposal=null
  topic.value=target;run('state',{topic:target});return
 }
 if(act==='pick-topic'){
  const next=b.dataset.topic
  if(next===s.topic){if(place==='library')return draw('enter');return play(latest()&&!latest().work?latest():null)}
  stopVoice();epoch++
  const openSheet=place!=='library'&&b.dataset.open!=='0'
  open=openSheet
  if(openSheet){
   place='home'
   if(mobile.matches&&!history.state?.puzzle)history.pushState({puzzle:true},'',location.pathname)
  }
  result=null;proposal=null
  topic.value=next;run('state',{topic:next});return
 }
 if(act==='plan-start'){
  const next=b.dataset.topic
  if(!next)return
  if(next===s.topic){return play(latest()&&!latest().work?latest():null)}
  stopVoice();epoch++;open=true;place='home';result=null;proposal=null
  if(mobile.matches&&!history.state?.puzzle)history.pushState({puzzle:true},'',location.pathname)
  topic.value=next;run('state',{topic:next});return
 }
 if(['adult','adult-live','study','call'].includes(act)){
  if(act==='call'){startCallEntry();return}
  if(act==='adult-live'){pendingOpenLive=true;return change('adult')}
  return change(act)
 }
 if(act==='start')return play(latest()&&!latest().work?latest():null)
 if(act==='next')return play(null,'next')
 if(act==='step'){
  const a=first()[Number(b.dataset.i)]
  if(!a&&latest()&&!latest().work)return play(latest())
  return play(a?s.attempts.filter(x=>x.item===a.item).at(-1):null)
 }
 if(act==='saveNote'){
  local[s.topic]=$('#note').value
  $('#noteStatus').textContent=save()?'Saved on this browser.':'Not saved.'
 }
 if(act==='saveMe'){
  local.nick=$('#nick').value.trim().slice(0,20)
  local.time=$('#remind').checked?$('#when').value:''
  local.dismiss=''
  $('#settingsStatus').textContent=save()?' Saved.':' Not saved.'
 }
 if(act==='dismiss'){local.dismiss=days();save();reminder()}
 if(['hint','coach','reveal'].includes(act))run(act,{item:result.item})
 if(act==='delete'&&window.confirm('Delete this profile, all Class 10 & 12 attempts, browser notes and nickname?'))run('delete')
 if(act==='undo'||act==='revoke')run(act,{version:s.events.length})
 if(act==='steps'||act==='short'){
  $('#request').value=act==='steps'?'Mujhe steps mein samjhao':'Ab short explanation chahiye'
  $('#request').dispatchEvent(new Event('input',{bubbles:true}))
 }
 if(act==='preview')run(act,{text:$('#request').value})
 if(act==='confirm'&&proposal)run(act,{token:proposal.token})
 if(act==='discard')run(act)
})
view.oninput=e=>{
 if(e.target.id==='request'){proposal=null;$('#proposal').replaceChildren()}
 if(e.target.name==='choice'&&$('#answer')?.elements.exact)$('#answer').elements.exact.value=''
 if(e.target.name==='exact')document.querySelectorAll('.pick input').forEach(r=>r.checked=false)
 if(e.target.closest('#answer'))$('.wheel')?.classList.toggle('marked',!!$('.pick input:checked'))
}
view.onsubmit=e=>{
 e.preventDefault()
 if(busy)return
 const f=e.target
 const kind=f.dataset.kind||'fraction'
 const a=f.elements
 let value=''
 if(kind==='choice'){
  value=a.choice?.value||''
  if(!value){warn('Select one option first.');return}
 }else if(kind==='tuple'){
  const vals=[]
  for(let i=0;i<6;i++){
   if(!a['t'+i])break
   const v=a['t'+i].value.trim()
   if(!v){warn('Fill in every coordinate.');a['t'+i].focus();return}
   vals.push(v)
  }
  value=vals.join(',')
 }else if(kind==='matrix2'){
  const r1c1=a.r1c1.value.trim(),r1c2=a.r1c2.value.trim(),r2c1=a.r2c1.value.trim(),r2c2=a.r2c2.value.trim()
  if(!r1c1||!r1c2||!r2c1||!r2c2){warn('Fill in all 4 matrix entries.');return}
  value=r1c1+','+r1c2+';'+r2c1+','+r2c2
 }else{
  value=(a.exact?.value||'').trim()||a.choice?.value||''
  if(!value){warn('Select an answer or type a fraction or decimal.');a.exact?.focus();return}
 }
 run(result?'retry':'answer',{item:result?result.item:s.current.id,answer:value})
}
window.addEventListener('storage',e=>{
 if(!s)return
 if(e.key===key()&&e.newValue===null)location.reload()
})
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()})
setInterval(()=>{
 if(!s||busy||document.hidden)return
 reminder()
 if(s.due&&!s.current&&progress()===reviewIndex()&&Date.now()/1000>=s.due&&place==='home')run('state')
},30000)
topic.value='probability'
