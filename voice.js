// A short-lived interaction. No recording or speech is started by navigation.
const subject={probability:'Probability',mean:'Grouped mean'}
function labelForTopic(t){
 if(subject[t])return subject[t]
 const e=typeof catalogEntry==='function'?catalogEntry(t):null
 return e?'Ch '+e.chapter_num+' · '+e.short_title:t
}
function planCourse(p){
 if(!p||!Array.isArray(p.blocks)||!p.blocks.length)return null
 return p.course||(String(p.blocks[0].topic||'').startsWith('c12-')?'c12':'c10')
}
const voiceLive=()=>s.mode!=='Offline mock' && isSecureContext
const canRecord=()=>voiceLive()&&Boolean(navigator.mediaDevices?.getUserMedia&&window.AudioContext)
const voiceStatus=()=>voiceLive()?'Live · Sarvam Saaras v4 and Bulbul v4 Flash (Ritu tutor) · English teaching, English or Hindi input.':'Offline · Type requests and play built-in English clips. Live voice needs a secure connection and a configured service.'
let mic,player,buffer,job,turn=0,draftPlan,latestLine,coachTopic,waiting=false
let adultCourse=null,adultChapters=[],adultMinutes=10,adultCount=2,adultStyle='guided',adultIndep=false,adultReview=false,adultDraftText=''
let adultConsent=false,callPhase='entry',callCaptions=true,callMuted=false,callSheet=null,callMood='idle',callIdleMood='idle'
let callCaption='',callSub='Ready',callLastLine=null,callLastAudio=null,callLang='en-IN'
let callInitState='checking',callMicState='unknown',callLog=[],callConsentPrompt=false,callBufferUrl=''
let callEpoch=0,callConsentRole=null,callConsentChoice='',callGuardianChecked=false,callConsentPurpose='live'
let callDraftText='',callDraftKind='',callLivePhase='idle',callLiveMsg='',callLiveError='',callLiveRemaining=30
let callBatchRole=null
let playCtx=null,playGain=null,playRaf=0,playSamples=null,callParallaxBound=null
let liveState=null,liveGen=0,liveConsentOpen=false,liveLang='en-IN'
let voiceSkelTimer=0,lastVoiceAction=null,lastVoiceArgs=null

const ICON={
  phone:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/></svg>',
  end:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 15.5c4.5-4 10.5-4 15 0l1.5-2.5c-5-4.5-13-4.5-18 0l1.5 2.5Z" fill="currentColor" stroke="none"/><path d="M3 13l1.5 2.5m15 0L21 13" stroke-width="2"/></svg>',
  mic:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4m-4 0h8"/></svg>',
  stop:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="3" fill="currentColor"/></svg>',
  type:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 10h2m2 0h2m2 0h2M7 14h10"/></svg>',
  replay:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.3-5.6L4 8.7"/><path d="M4 4v5h5"/></svg>',
  vol:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4Z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>',
  mute:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4Z"/><path d="M16 9l5 6m0-6-5 6"/></svg>',
  cc:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10.5 10.2a2 2 0 1 0 0 3.6M16.5 10.2a2 2 0 1 0 0 3.6"/></svg>',
  back:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
  gear:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-1.8-.3 1.6 1.6 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.6 1.6 0 0 0-1-1.5 1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.6 1.6 0 0 0 .3-1.8 1.6 1.6 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.6 1.6 0 0 0 1.5-1 1.6 1.6 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.6 1.6 0 0 0 1.8.3H9a1.6 1.6 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.6 1.6 0 0 0 1 1.5 1.6 1.6 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0-.3 1.8V9a1.6 1.6 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1Z"/></svg>'
}

function esc(str){
  return String(str??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
}
function scallopRing(){
  const n=16,cx=130,cy=130,rOuter=121,rInner=106
  let d=''
  for(let i=0;i<n;i++){
    const a1=(i*2*Math.PI)/n,a2=((i+0.5)*2*Math.PI)/n,a3=((i+1)*2*Math.PI)/n
    const x1=cx+rInner*Math.cos(a1),y1=cy+rInner*Math.sin(a1)
    const xc=cx+rOuter*Math.cos(a2),yc=cy+rOuter*Math.sin(a2)
    const x2=cx+rInner*Math.cos(a3),y2=cy+rInner*Math.sin(a3)
    d+=(i?'':'M'+x1.toFixed(1)+' '+y1.toFixed(1))+'Q'+xc.toFixed(1)+' '+yc.toFixed(1)+' '+x2.toFixed(1)+' '+y2.toFixed(1)
  }
  return '<svg class="call-scallop'+(callInitState==='checking'?' spin':'')+'" viewBox="0 0 260 260" aria-hidden="true"><path d="'+d+'Z" fill="#fffdf6" stroke="#f7cc52" stroke-width="5"/><path d="'+d+'Z" fill="none" stroke="#8bc7aa" stroke-width="2" transform="translate(130 130) scale(.925) translate(-130 -130)"/></svg>'
}
function pipCallSvg(){return $('#pip-call').innerHTML}
function callBgSvg(){return $('#call-bg').innerHTML}
function currentBlock(q){
 const p=s.plan.value, b=p?.blocks.find(x=>x.topic===s.topic)
 if(!b)return false
 const id=q.item||q.id
 const i=id.startsWith('C12-')?Number(id.split('-').pop().slice(1))-1:Number(id.slice(1))-1
 return i>=b.start&&i<b.start+b.assigned
}
function planStyle(q){return currentBlock(q)&&s.plan.value.style}
function noClues(q){return currentBlock(q)&&s.plan.value.independent}
function describe(p){
 const style={visual:'Visual example',guided:'Step by step',concise:'Short recap'}[p.style]
 return p.blocks.map(b=>b.minutes+' min · '+esc(labelForTopic(b.topic))+' ('+b.assigned+')').join(' → ')+'<br>'+style+' · '+p.count+(p.independent?' unhinted':' guided')+' question'+(p.count===1?'':'s')+(p.review?' · Optional review tomorrow':'')
}
function voiceConsentToggle(){
 return '<label class="consentCheck"><input type="checkbox" id="adultConsentBox" data-consent="1"'+(adultConsent?' checked':'')+'><span>Adult voice consent: I am an adult and everyone recorded agrees to send clips to Sarvam for transcription.</span></label>'
}
function voiceEntry(){
 return '<div class="voiceEntry"><button class="callCta" data-do="call">'+ICON.phone+'Call Pip</button><button class="studyCta" data-do="study"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4m-4 0h8"/></svg>Study</button></div>'
}
function studentAssignedPlanBanner(){
 const p=s?.plan?.value
 if(!p||!Array.isArray(p.blocks)||!p.blocks.length)return ''
 const curCourse=s.course||'c10'
 const blocks=p.blocks.filter(b=>(String(b.topic||'').startsWith('c12-')?'c12':'c10')===curCourse)
 if(!blocks.length)return ''
 const nextBlock=blocks.find(b=>{
  const e=typeof catalogEntry==='function'?catalogEntry(b.topic):null
  return !e||e.attempted<e.review_index
 })||blocks[0]
 const e=typeof catalogEntry==='function'?catalogEntry(nextBlock.topic):null
 const btnText=e&&e.attempted>0?'Continue →':'Start →'
 const style={visual:'Visual',guided:'Guided',concise:'Short'}[p.style]||'Guided'
 return '<div class="assigned-banner" role="region" aria-label="Today’s assigned plan">'
  +'<div class="assigned-body"><span class="assigned-label">Today’s assigned plan</span>'
  +'<div class="assigned-text">'+blocks.map(b=>esc(labelForTopic(b.topic))+' ('+b.minutes+'m)').join(' · ')+' · '+style+'</div></div>'
  +'<button type="button" class="assigned-cta" data-do="plan-start" data-topic="'+esc(nextBlock.topic)+'">'+btnText+'</button>'
  +'</div>'
}
function openAdultLiveConsent(){
 if(place!=='adult'||!canRecord()||liveState||waiting||mic)return
 liveConsentOpen=true
 renderLiveUI('idle')
 $('#liveConsentCard')?.scrollIntoView({block:'nearest'})
}
function transport(){return '<div class="row player" hidden><button data-v="pause">Pause</button><button data-v="replay">Replay</button><button data-v="stop">Stop</button></div>'}
function voiceFeedback(q){
 const line=q.correct?'cheer':q.hint?(s.topic==='mean'?'weight':'count'):'retry'
 return '<div class="listenback"><button data-v="clip" data-line="'+line+'">▷ Hear Pip</button> '+(!q.work&&!noClues(q)&&q.hinted<2?'<button data-do="study">Ask for a clue</button>':'')+'<div id="speechStatus" role="status"></div>'+transport()+'</div>'
}
function adultLiveHtml(){
 if(!canRecord()){
  return '<div class="liveBox liveOff"><p class="muted"><b>Live dictation unavailable here.</b> Type your lesson request below. Live streaming needs a secure HTTPS or localhost connection and a configured speech service.</p></div>'
 }
 return '<div class="liveBox" id="liveBox">'
  +'<div class="liveBar">'
  +'<button type="button" class="liveCta" data-l="open" id="liveOpenBtn">'+ICON.mic+'<span>Live dictation</span></button>'
  +'<button type="button" class="liveStopBtn" data-l="stop" id="liveStopBtn" hidden>'+ICON.stop+'<span>Stop</span></button>'
  +'<button type="button" class="liveCancelBtn" data-l="cancel" id="liveCancelBtn" hidden>Cancel</button>'
  +'<span class="liveTimer" id="liveTimer" hidden>30s left</span>'
  +'</div>'
  +'<div class="liveConsent" id="liveConsentCard" hidden role="region" aria-label="Live dictation consent">'
  +'<p><b>Before starting the microphone:</b> your adult speech is streamed live to Sarvam (<code>saaras:v4</code>) while you speak. Adults only — no background listening and no child or other-person audio. Max 30 seconds. Stop or cancel anytime.</p>'
  +'<label class="liveLangRow">Spoken language <select id="liveLang"><option value="en-IN"'+(liveLang==='en-IN'?' selected':'')+'>English (India)</option><option value="hi-IN"'+(liveLang==='hi-IN'?' selected':'')+'>Hindi</option></select></label>'
  +'<div class="row"><button type="button" class="primary" data-l="confirm-start">Start live dictation</button><button type="button" data-l="dismiss-consent">Cancel</button></div>'
  +'</div>'
  +'<div class="liveActive" id="liveActiveWrap" hidden>'
  +'<div class="liveBadge" id="liveStateBadge" role="status" aria-live="polite">Connecting…</div>'
  +'<canvas width="480" height="44" id="liveMeter" aria-hidden="true"></canvas>'
  +'</div>'
  +'<div class="liveReadout" id="liveReadout" hidden aria-live="polite" aria-label="Live transcript status">'
  +'<div class="liveRow" id="liveFinalRow" hidden><span class="liveTag final">Finalized</span><span id="liveFinalText"></span></div>'
  +'<div class="liveRow" id="livePartialRow" hidden><span class="liveTag partial">Partial · updating</span><span id="livePartialText"></span></div>'
  +'</div>'
  +'<div class="liveError" id="liveError" role="alert" hidden></div>'
  +'</div>'
}
function syncAdultDefaults(){
 const cur=s?.course||'c10'
 if(!adultCourse){adultCourse=cur}
 const valid=(s?.catalog||[]).filter(c=>c.course===adultCourse).map(c=>c.topic)
 adultChapters=adultChapters.filter(t=>valid.includes(t))
 if(!adultChapters.length&&valid.length){
  const pick=valid.includes(s.topic)?s.topic:valid[0]
  adultChapters=[pick]
 }
}
function adultBuilderHtml(){
 syncAdultDefaults()
 const courseList=(s?.catalog||[]).filter(c=>c.course===adultCourse)
 const maxAvail=adultChapters.reduce((sum,t)=>{
  const e=courseList.find(c=>c.topic===t)
  return sum+(e?Math.max(0,e.review_index-e.attempted):0)
 },0)
 const orderHtml=adultChapters.length?'<div class="adult-order"><small>Selected order:</small>'+adultChapters.map((t,i)=>{
  return '<div class="adult-order-row"><span>'+(i+1)+'. '+esc(labelForTopic(t))+'</span>'
   +'<div class="adult-order-btns"><button type="button" data-v="ch-up" data-i="'+i+'"'+(i===0?' disabled':'')+' aria-label="Move up">↑</button>'
   +'<button type="button" data-v="ch-dn" data-i="'+i+'"'+(i===adultChapters.length-1?' disabled':'')+' aria-label="Move down">↓</button></div></div>'
 }).join('')+'</div>':''
 const chChecks=courseList.map(c=>{
  const checked=adultChapters.includes(c.topic)
  const avail=Math.max(0,c.review_index-c.attempted)
  const ev=c.attempted===0?'Not measured yet':c.attempted+'/'+c.total+' attempted · '+c.correct+' first-try'
  return '<label class="adult-ch-opt'+(checked?' on':'')+'"><input type="checkbox" data-adult-ch="'+esc(c.topic)+'"'+(checked?' checked':'')+'>'
   +'<span class="adult-ch-info"><strong>'+esc(labelForTopic(c.topic))+'</strong>'
   +'<small>'+esc(ev)+' · '+(c.status==='ready'?'Ready':'Partial')+' · '+avail+' open</small></span></label>'
 }).join('')
 return '<div class="adult-builder">'
  +'<div class="adult-course-row" role="group" aria-label="Course for plan">'
  +'<button type="button" data-v="adult-course" data-course="c10" class="'+(adultCourse==='c10'?'active':'')+'">Class 10 · Maths</button>'
  +'<button type="button" data-v="adult-course" data-course="c12" class="'+(adultCourse==='c12'?'active':'')+'">Class 12 · Maths (041)</button>'
  +'</div>'
  +'<p class="muted">Choose supported chapters only (unmeasured chapters show “Not measured yet”, never 0% mastery).</p>'
  +'<div class="adult-ch-grid">'+chChecks+'</div>'
  +orderHtml
  +'<div class="adult-opts-grid">'
  +'<label>Minutes / chapter<input type="number" id="adultMin" min="1" max="60" value="'+adultMinutes+'"></label>'
  +'<label>Questions (open: '+maxAvail+')<input type="number" id="adultCount" min="1" max="'+Math.max(1,Math.min(12,maxAvail))+'" value="'+Math.min(adultCount,Math.max(1,maxAvail))+'"></label>'
  +'<label>Style<select id="adultStyle"><option value="guided"'+(adultStyle==='guided'?' selected':'')+'>Guided</option><option value="visual"'+(adultStyle==='visual'?' selected':'')+'>Visual</option><option value="concise"'+(adultStyle==='concise'?' selected':'')+'>Concise</option></select></label>'
  +'</div>'
  +'<div class="adult-toggles"><label><input type="checkbox" id="adultIndep"'+(adultIndep?' checked':'')+'>Independent (no hints)</label>'
  +'<label><input type="checkbox" id="adultReview"'+(adultReview?' checked':'')+'>Optional tomorrow review</label></div>'
  +'<button type="button" data-v="preview-structured" class="primary"'+(maxAvail===0||!adultChapters.length?' disabled':'')+'>Preview selected plan</button>'
  +'</div>'
}
function voiceScreen(){
 const adult=place==='adult'
 if(adult){
  return '<div class="row"><button data-do="home" class="backVoice" aria-label="Back to student view">← Back to student view</button><button data-do="me">Settings / Me</button></div>'
   +'<section class="panel voicePanel"><div id="character" class="voiceHead">'+pip('think')+'<div><span class="tag">Adult / Teacher mode · No login</span><h2>Plan a study block</h2></div></div>'
   +'<p>Self-confirmed local planning — no separate authenticated teacher account. Plans persist across updates and grade switches until you change or reset them.</p>'
   +adultBuilderHtml()
   +'<hr class="adult-sep"><h3>Or dictate / type a plan request</h3>'
   +adultLiveHtml()
   +(canRecord()?'<details id="micPanel"><summary>Batch recording (record &amp; send)</summary><p>Adults only. Record your own voice with everyone’s permission. Up to 30 seconds stay here until you choose Send.</p><label>Spoken language <select id="language"><option value="en-IN">English (India)</option><option value="hi-IN">Hindi</option></select></label><div class="row"><button data-v="record" class="primary">Start recording</button><button data-v="finish" hidden>Stop recording</button><button data-v="cancel" hidden>Cancel</button></div><canvas width="480" height="60" id="meter" hidden></canvas><div id="recorded"></div></details>':'')
   +'<div id="speechStatus" role="status"></div><label for="utterance">Editable transcript / typed request</label><textarea rows="3" id="utterance" autocomplete="off" maxlength="400" placeholder="'+(adultCourse==='c12'?'10 minutes matrices, 5 minutes determinants, 2 questions':'10 minutes probability, 5 minutes grouped mean, visual example then two no-hint questions, optional tomorrow review')+'">'+esc(adultDraftText)+'</textarea>'
   +'<div class="row"><button data-v="example">Use example</button><button data-v="ask">Preview typed/dictated</button></div><div id="reply"></div>'+transport()+'</section>'
   +(s.plan.version?'<section class="panel"><h3>Confirmed plan · v'+s.plan.version+'</h3><p>'+(s.plan.value?describe(s.plan.value):'Plan cleared')+'</p><button data-v="undo">Undo plan</button> <button data-v="reset">Reset plan</button></section>':'')
 }
 const sampleButtons=isC12()
  ?'<div class="row"><button data-v="sample" data-topic="c12-ch03">Matrices</button><button data-v="sample" data-topic="c12-ch07">Integrals</button><button data-v="sample" data-topic="c12-ch13">Bayes</button></div>'
  :'<div class="row"><button data-v="sample" data-topic="probability">Probability</button><button data-v="sample" data-topic="mean">Grouped mean</button></div>'
 return '<div class="row"><button data-do="home" class="backVoice" aria-label="Return to student trail">← Student trail</button></div>'+
 '<section class="panel voicePanel"><div id="character" class="voiceHead">'+pip('think')+'<div><span class="tag">Talk or type · '+esc(courseLabel(s.course))+'</span><h2>What shall we study?</h2></div></div>'+
 sampleButtons+
 (canRecord()?'<details id="micPanel"><summary>Use my microphone</summary><p>Adults only. Record your own voice with everyone’s permission. Up to 30 seconds stay here until you choose Send.</p><label>Spoken language <select id="language"><option value="en-IN">English (India)</option><option value="hi-IN">Hindi</option></select></label><div class="row"><button data-v="record" class="primary">Start recording</button><button data-v="finish" hidden>Stop recording</button><button data-v="cancel" hidden>Cancel</button></div><canvas width="480" height="60" id="meter" hidden></canvas><div id="recorded"></div></details>':'<p class="muted">Typing mode · Microphone unavailable here. Listen with built-in clips.</p>')+
 '<div id="speechStatus" role="status"></div><label for="utterance">Ask Pip</label><textarea rows="2" id="utterance" autocomplete="off" maxlength="400" placeholder="'+(isC12()?'Ask about matrices, integrals, vectors, LPP, or Bayes theorem':'Teach me probability, or ask for a hint')+'"></textarea>'+
 '<button data-v="ask" class="primary">Ask Pip →</button><div id="reply"></div>'+transport()+'</section>'
}

/* ── Shared audio & media lifecycle ───────────────────────────────── */
function stopEnvelope(){
 if(playRaf){cancelAnimationFrame(playRaf);playRaf=0}
 const st=$('#callStage')
 if(st){st.style.setProperty('--mouth-open','0')}
}
function closePlayCtx(){
 stopEnvelope()
 if(playCtx){try{playCtx.close().catch(()=>{})}catch{}playCtx=null;playGain=null;playSamples=null}
}
function statusVoice(message,state=''){
 const label=$('#speechStatus')
 if(label)label.textContent=message
 const shape=$('#character')||$('.feedback')
 if(shape)shape.dataset.mood=state
 if(place==='call'){
  callMood=state||'idle'
  if(message!==undefined&&message!=='')callCaption=message
  updateCallUI()
 }
}
function stopMedia(){
 if(!mic)return
 clearTimeout(mic.timer);cancelAnimationFrame(mic.frame)
 mic.stream?.getTracks().forEach(t=>t.stop())
 mic.source?.disconnect();mic.node?.disconnect()
 mic.context?.close().catch(()=>{})
 mic=null
}
function stopPlayer(){
 stopEnvelope()
 if(player){player.onplaying=null;player.onended=null;player.onpause=null;player.onerror=null;player.pause();player.src='';player=null}
 closePlayCtx()
 const controls=$('.player')
 if(controls)controls.hidden=true
}
function unbindParallax(){
 if(callParallaxBound){
  document.removeEventListener('pointermove',callParallaxBound)
  callParallaxBound=null
 }
}
function clearVoiceSkel(){
 if(voiceSkelTimer){clearTimeout(voiceSkelTimer);voiceSkelTimer=0}
}
function voiceReplySkeleton(label){
 return '<div class="soft drawer skel-card" aria-busy="true">'
  +'<div class="skel-status-row"><span role="status">'+esc(label)+'</span><button type="button" class="skel-cancel" data-v="cancel-req">Cancel</button></div>'
  +'<span class="skel skel-title"></span>'
  +'<span class="skel skel-line w90"></span>'
  +'<span class="skel skel-line w60"></span>'
  +'<span class="skel skel-btn"></span>'
  +'</div>'
}
function voiceInlineSkeleton(label){
 return '<div class="skel-inline" aria-busy="true">'
  +'<div class="skel-bars"><span role="status" class="muted" style="font-size:13px;font-weight:850">'+esc(label)+'</span><span class="skel skel-line w90" style="margin:6px 0 0"></span></div>'
  +'<button type="button" class="skel-cancel" data-v="cancel-req">Cancel</button>'
  +'</div>'
}
function stopVoice(){
 teardownLive(true)
 clearVoiceSkel()
 turn++;job?.abort('cancel');job=null;waiting=false;stopMedia();stopPlayer();unbindParallax()
 buffer=null;callBufferUrl='';draftPlan=null;latestLine=null;coachTopic=null
 callConsentPrompt=false;callBatchRole=null
 callLivePhase='idle';callLiveMsg=''
 const controls=$('#recorded')
 if(controls){controls.replaceChildren();micButtons('idle')}
 const st=$('#speechStatus')
 if(st){st.textContent='';st.removeAttribute('aria-busy')}
 const rp=$('#reply')
 if(rp)rp.removeAttribute('aria-busy')
 const ch=$('#character')||$('.feedback')
 if(ch&&ch.dataset)ch.dataset.mood=''
 if(place==='call'){
  callMood=callPhase==='entry'?callIdleMood:'idle'
  callSub=callPhase==='entry'?entryStatusText():readySubText()
  updateCallUI()
 }
}
function clearCallTransient(){
 callDraftText='';callDraftKind=''
 callLivePhase='idle';callLiveMsg='';callLiveError='';callLiveRemaining=30
 callConsentPrompt=false;callConsentRole=null;callConsentChoice='';callGuardianChecked=false;callConsentPurpose='live'
 callBatchRole=null
 buffer=null;callBufferUrl=''
}
function resetCallState(){
 callEpoch++
 clearCallTransient()
 callLog=[];callLastAudio=null;callLastLine=null;callSheet=null
 callMood='idle'
}
function micButtons(state){
 for(const [act,show] of Object.entries({record:state==='idle',finish:state==='recording',cancel:state!=='idle'})){
  const b=$('[data-v="'+act+'"]');if(b)b.hidden=!show
 }
 if($('#meter'))$('#meter').hidden=state!=='recording'
 if($('#language'))$('#language').disabled=state!=='idle'
 if($('#utterance'))$('#utterance').disabled=state!=='idle'
}
function makeWav(chunks){
 const length=Math.min(480000,chunks.reduce((n,c)=>n+c.length,0))
 const bytes=new ArrayBuffer(44+length*2),v=new DataView(bytes)
 for(const [at,str] of [[0,'RIFF'],[8,'WAVEfmt '],[36,'data']])for(let j=0;j<str.length;j++)v.setUint8(at+j,str.charCodeAt(j))
 for(const [at,n] of [[4,36+2*length],[16,16],[24,16000],[28,32000],[40,2*length]])v.setUint32(at,n,true)
 for(const [at,n] of [[20,1],[22,1],[32,2],[34,16]])v.setUint16(at,n,true)
 let i=0
 for(const chunk of chunks)for(const val of chunk)if(i<length)v.setInt16(44+2*i++,Math.min(1,Math.max(-1,val))*32767,true)
 return new Blob([bytes],{type:'audio/wav'})
}
async function record(inCall=false,role='adult'){
 stopVoice()
 const id=turn,myCallEpoch=callEpoch
 mic={chunks:[],inCall,role};
 if(inCall)callBatchRole=role
 if(!inCall)micButtons('waiting')
 callSub='Waiting for mic…';statusVoice('Waiting for microphone permission…','think')
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1},video:false})
  if(id!==turn||document.hidden||(inCall&&(myCallEpoch!==callEpoch||place!=='call'))){stream.getTracks().forEach(t=>t.stop());return}
  mic.stream=stream
  const ctx=mic.context=new AudioContext({sampleRate:16000})
  if(ctx.sampleRate!==16000)throw Error('rate')
  await ctx.resume()
  if(id!==turn||document.hidden||(inCall&&(myCallEpoch!==callEpoch||place!=='call'))){stream.getTracks().forEach(t=>t.stop());try{ctx.close().catch(()=>{})}catch{};return}
  const source=mic.source=ctx.createMediaStreamSource(stream)
  const node=mic.node=ctx.createScriptProcessor(2048,1,1)
  source.connect(node);node.connect(ctx.destination)
  const meter=inCall?$('#callMeter'):$('#meter')
  const pen=meter?.getContext('2d')
  node.onaudioprocess=e=>{
   if(turn!==id||!mic||(inCall&&myCallEpoch!==callEpoch))return
   const chunk=e.inputBuffer.getChannelData(0).slice()
   mic.chunks.push(chunk)
   if(pen&&!reduce.matches){
    const w=meter.width,h=meter.height,mid=h/2
    pen.clearRect(0,0,w,h);pen.strokeStyle='#1e5b43';pen.lineWidth=inCall?2.5:3;pen.beginPath()
    const step=Math.max(1,Math.floor(chunk.length/w))
    for(let i=0;i<w;i++)pen.lineTo(i,mid+Math.max(-mid+2,Math.min(mid-2,chunk[i*step]*mid*2.8)))
    pen.stroke()
   }
   if(mic.chunks.length>=235)finish()
  }
  stream.getTracks()[0].onended=()=>{if(id===turn&&mic&&(!inCall||myCallEpoch===callEpoch))finish()}
  mic.timer=setTimeout(finish,30000)
  mic.active=true
  if(!inCall)micButtons('recording')
  callSub='Listening'
  statusVoice(inCall?'Listening · Tap Stop when you finish.':'Listening · Stop when ready','listening')
 }catch{
  if(id===turn&&(!inCall||myCallEpoch===callEpoch)){
   stopVoice()
   if(inCall)callMicState='denied'
   callSub='Type mode'
   statusVoice(inCall?'Microphone unavailable or blocked. Type your message instead — no live captions active.':'Microphone unavailable. You can type instead.','puzzled')
   if(inCall)openCallSheet('chat')
  }
 }
}
function finish(){
 if(!mic)return
 const inCall=mic.inCall,role=mic.role||'adult',myCallEpoch=callEpoch
 const blob=makeWav(mic.chunks)
 stopMedia()
 if(inCall&&myCallEpoch!==callEpoch)return
 if(blob.size<8044){
  if(!inCall)micButtons('idle')
  if(inCall)callBatchRole=null
  callSub=readySubText()
  statusVoice('That was very short. Try again or type.','puzzled')
  return
 }
 buffer=blob
 if(!inCall){
  micButtons('ready')
  statusVoice('Recording stopped. Review or cancel.')
  $('#recorded').innerHTML='<audio controls aria-label="Review your recording"></audio><p>Send this adult recording to Sarvam for transcription? The app keeps no copy. Provider processing applies.</p><button data-v="send">Send to transcribe</button>'
  const audio=$('#recorded audio')
  const reader=new FileReader()
  reader.onload=()=>{if(buffer===blob&&audio.isConnected)audio.src=reader.result}
  reader.readAsDataURL(blob)
  return
 }
 callBatchRole=role
 callBufferUrl=''
 const reader=new FileReader()
 reader.onload=()=>{if(buffer===blob&&myCallEpoch===callEpoch&&place==='call'){callBufferUrl=reader.result;updateCallSheet()}}
 reader.readAsDataURL(blob)
 callSub='Review clip'
 statusVoice('Recording ready. Review, then choose Send audio to transcribe.','idle')
 openCallSheet('chat')
}
async function requestVoice(action,args={},quiet=false){
 if(waiting)return
 clearVoiceSkel()
 const id=turn,myCallEpoch=callEpoch,inCall=place==='call',raw=action==='listen'
 const showCardSkel=(action==='preview'||action==='study')&&!inCall&&$('#reply')
 const showInlineSkel=(action==='listen'||action==='speak')&&!inCall&&$('#speechStatus')
 lastVoiceAction=action;lastVoiceArgs=args
 waiting=true;job=new AbortController()
 const controller=job
 const timer=setTimeout(()=>controller.abort('timeout'),21000)
 const langEl=inCall?$('#callLang'):$('#language')
 const lang=langEl?.value||callLang
 const listenRole=inCall&&callBatchRole==='student'?'student':'adult'
 const listenHeaders=listenRole==='student'
  ?{'Content-Type':'audio/wav','X-Voice-Consent':'guardian-send','X-Guardian-Present':'true','X-Language':lang}
  :{'Content-Type':'audio/wav','X-Voice-Consent':'adult-send','X-Language':lang}
 if(!quiet){callSub='Thinking…';statusVoice('Pip is thinking…','think')}
 if(inCall)updateCallUI()
 if(showCardSkel){
  const label=action==='preview'?'Preparing plan preview…':'Pip is preparing an answer…'
  voiceSkelTimer=setTimeout(()=>{
   if(id===turn&&waiting&&$('#reply')){
    $('#reply').innerHTML=voiceReplySkeleton(label)
    $('#reply').scrollIntoView({block:'nearest'})
   }
  },120)
 }else if(showInlineSkel){
  const label=action==='listen'?'Transcribing adult recording…':'Generating Ritu voice audio…'
  voiceSkelTimer=setTimeout(()=>{
   if(id===turn&&waiting&&$('#speechStatus'))$('#speechStatus').innerHTML=voiceInlineSkeleton(label)
  },120)
 }
 try{
  const r=await fetch(raw?'/listen':'/voice',{method:'POST',signal:controller.signal,headers:{'X-Recall':'v2',...(raw?listenHeaders:{'Content-Type':'application/json'})},body:raw?buffer:JSON.stringify({action,...args})})
  const data=await r.json()
  if(id!==turn||(inCall&&myCallEpoch!==callEpoch))return
  clearVoiceSkel()
  if(!r.ok)throw Error(data.error)
  if(!inCall)statusVoice('')
  return data
 }catch(e){
  if(id===turn&&(!inCall||myCallEpoch===callEpoch)){
   clearVoiceSkel()
   const cancelled=e==='cancel'||controller.signal.reason==='cancel'
   const timedOut=e==='timeout'||e?.name==='TimeoutError'||controller.signal.reason==='timeout'
   if(cancelled){
    callSub=readySubText()
    if(showCardSkel&&$('#reply'))$('#reply').replaceChildren()
    statusVoice('Cancelled.','idle')
    return
   }
   const msg=timedOut?'Timed out. Try typing instead or retry.':(e?.message||'Request failed. Please retry.')
   callSub='Try typing'
   if(showCardSkel&&$('#reply')){
    $('#reply').innerHTML='<div class="voice-retry-box" role="alert"><p>'+esc(msg)+'</p>'+(action==='preview'||action==='study'?'<button type="button" data-v="retry-ask">Retry</button>':'')+'</div>'
   }
   statusVoice(msg,'puzzled')
  }
 }finally{
  clearTimeout(timer)
  clearVoiceSkel()
  if(id===turn&&(!inCall||myCallEpoch===callEpoch)){waiting=false;job=null;if(inCall)updateCallUI()}
 }
}
function invalidate(){
 draftPlan=null;latestLine=null;coachTopic=null
 if($('#reply'))$('#reply').replaceChildren()
 stopPlayer()
}
function studyResponse(data){
 const box=$('#reply')
 if(data.intent==='hint'){
  const a=latest()
  if(a&&!a.work&&!noClues(a)&&a.hinted<2){
   change('home');play(a);run('hint',{item:a.item})
  }else box.textContent='Try a puzzle first. Hints are available on a missed practice question, before its solution.'
  return
 }
 coachTopic=data.topic;latestLine=data.line
 const clipBtn=data.has_clip!==false&&data.line?'<button data-v="clip" data-line="'+data.line+'">▷ Listen</button> ':''
 box.innerHTML='<div class="soft drawer"><h3>'+esc(labelForTopic(data.topic))+'</h3><p id="caption"></p>'+clipBtn+'<button data-v="go">Open chapter →</button>'+
 (voiceLive()&&data.line?'<details><summary>Natural voice</summary>Send only this prepared English explanation to Sarvam Bulbul v4 Flash.<button data-v="speak">Send and read aloud</button></details>':'')+'</div>'
 $('#caption').textContent=data.caption;box.scrollIntoView({block:'nearest'})
}
function setupCallEnvelope(audio){
 closePlayCtx()
 if(!window.AudioContext&&!window.webkitAudioContext)return
 try{
  const Ctx=window.AudioContext||window.webkitAudioContext
  playCtx=new Ctx()
  const src=playCtx.createMediaElementSource(audio)
  const analyser=playCtx.createAnalyser()
  analyser.fftSize=256
  analyser.smoothingTimeConstant=0.52
  playGain=playCtx.createGain()
  playGain.gain.value=callMuted?0:1
  src.connect(analyser)
  analyser.connect(playGain)
  playGain.connect(playCtx.destination)
  playSamples=new Uint8Array(analyser.frequencyBinCount)
  const tick=()=>{
   if(player!==audio||audio.paused||audio.ended){stopEnvelope();return}
   if(!reduce.matches){
    analyser.getByteTimeDomainData(playSamples)
    let sum=0
    for(let i=0;i<playSamples.length;i++){const d=(playSamples[i]-128)/128;sum+=d*d}
    const rms=Math.sqrt(sum/playSamples.length)
    const level=Math.min(1,Math.max(0,(rms-0.012)*8.2))
    const st=$('#callStage')
    if(st)st.style.setProperty('--mouth-open',level.toFixed(3))
   }
   playRaf=requestAnimationFrame(tick)
  }
  playCtx.resume().catch(()=>{})
  playRaf=requestAnimationFrame(tick)
 }catch{closePlayCtx()}
}
async function audioResponse(data,afterMood='idle'){
 if(!data||liveState||mic)return
 stopPlayer()
 const inCall=place==='call',myCallEpoch=callEpoch
 const audio=player=new Audio('data:'+data.mime+';base64,'+data.audio)
 if(inCall){
  callLastAudio=data
  audio.muted=false
  setupCallEnvelope(audio)
  if(!playGain)audio.muted=callMuted
 }else{
  const pc=$('.player')
  if(pc){pc.hidden=false;$('[data-v=pause]').textContent='Pause'}
 }
 audio.onplaying=()=>{
  if(player!==audio||(inCall&&myCallEpoch!==callEpoch))return
  callSub='Speaking'
  statusVoice(data.caption,'speaking')
  if(inCall&&playCtx&&!playRaf)setupCallEnvelope(audio)
 }
 audio.onended=()=>{
  if(player!==audio||(inCall&&myCallEpoch!==callEpoch))return
  stopEnvelope()
  callSub=readySubText()
  statusVoice(data.caption,inCall?afterMood:'')
  const pb=$('[data-v=pause]');if(pb)pb.textContent='Resume'
 }
 audio.onpause=()=>{
  if(player!==audio||audio.ended||(inCall&&myCallEpoch!==callEpoch))return
  stopEnvelope()
  callSub='Paused'
  statusVoice(data.caption,inCall?'idle':'')
 }
 audio.onerror=()=>{
  if(player!==audio||(inCall&&myCallEpoch!==callEpoch))return
  stopEnvelope()
  callSub='Audio unavailable'
  statusVoice('Playback unavailable. Read the caption instead.','puzzled')
 }
 try{await audio.play()}catch{
  if(player===audio&&(!inCall||myCallEpoch===callEpoch)){
   stopEnvelope()
   callSub='Tap Replay'
   statusVoice(inCall?data.caption+' (Tap Replay to hear Pip.)':'Tap Replay to listen.','idle')
  }
 }
}

/* ── Call Pip screens & state ─────────────────────────────────────── */
function callFallbackReason(){
 if(!isSecureContext)return 'Live dictation needs HTTPS or localhost. Use typing and built-in English clips here.'
 if(s.mode==='Offline mock')return 'Offline mock mode · No live speech service here. Type your message and play built-in English clips.'
 if(!navigator.mediaDevices?.getUserMedia||!window.AudioContext)return 'This browser does not support microphone capture. Type your message below.'
 if(callMicState==='denied')return 'Microphone blocked. Type your message below — no live captions active.'
 return ''
}
function entryStatusText(){
 if(callInitState==='checking')return 'Checking audio & session…'
 if(callMicState==='denied')return 'Mic blocked · Typing & clips ready'
 if(!isSecureContext)return 'HTTP mode · Live mic needs HTTPS/localhost'
 if(s.mode==='Offline mock')return 'Mock mode · Typing & built-in clips'
 if(!canRecord())return 'Mic unsupported · Typing & clips ready'
 return 'Ready · Live captions (consent needed)'
}
function readySubText(){
 if(callMicState==='denied')return 'Type mode'
 if(!isSecureContext||s.mode==='Offline mock')return 'Typed fallback'
 if(!canRecord())return 'Type mode'
 return 'Turn-based'
}
function moodLabel(m){
 return {listening:'Listening',speaking:'Speaking',think:'Thinking…',cheer:'Nice work!',puzzled:'Let’s try again',encourage:'Keep going'}[m]||'Ready'
}
function dotClass(){
 if(mic?.active||(liveState?.surface==='call'&&callLivePhase==='active'))return 'rec'
 if(player&&!player.paused&&!player.ended)return 'speak'
 if(waiting||(liveState?.surface==='call'&&(callLivePhase==='connecting'||callLivePhase==='stopping')))return 'think'
 if(voiceLive()&&callMicState!=='denied')return 'live'
 return 'off'
}
function startCallEntry(){
 resetCallState()
 stopVoice()
 callPhase='entry'
 callInitState='checking'
 callMicState='unknown'
 const a=latest()
 if(a?.correct){callIdleMood='cheer';callCaption='Nice work on your last check! Ready to talk about '+labelForTopic(s.topic)+'?'}
 else if(a&&!a.work){callIdleMood='encourage';callCaption='Good try! Want a clue or a quick recap?'}
 else{callIdleMood='idle';callCaption='Hi, I’m Pip! Tap Speak for live captions (with consent), or open Chat to type.'}
 callMood=callIdleMood
 change('call')
 inspectCallCaps()
}
async function inspectCallCaps(){
 const id=turn,myCallEpoch=callEpoch
 let micPerm='prompt'
 try{
  if(!voiceLive()||!navigator.mediaDevices?.getUserMedia||!window.AudioContext){
   micPerm='unavailable'
  }else if(navigator.permissions?.query){
   const st=await navigator.permissions.query({name:'microphone'})
   micPerm=st.state
  }
 }catch{micPerm='prompt'}
 if(id!==turn||myCallEpoch!==callEpoch||place!=='call')return
 callMicState=micPerm
 callInitState='ready'
 callSub=callPhase==='entry'?entryStatusText():readySubText()
 updateCallUI()
}
function callScreen(){
 const prog=progress()
 const tot=totalItems()
 const pill=isC12()?'Ch '+s.chapter_meta.chapter_num+' · '+prog+'/'+tot:labelForTopic(s.topic)+' · '+prog+'/'+tot
 const entryPills=isC12()
  ?['c12-ch03','c12-ch07','c12-ch13'].map(t=>'<button data-c="topic" data-topic="'+t+'" aria-pressed="'+(s.topic===t)+'">'+esc(labelForTopic(t).replace(/^Ch \d+ · /,''))+'</button>').join('')
  :'<button data-c="topic" data-topic="probability" aria-pressed="'+(s.topic==='probability')+'">Probability</button>'
   +'<button data-c="topic" data-topic="mean" aria-pressed="'+(s.topic==='mean')+'">Grouped mean</button>'
 if(callPhase==='entry'){
  return '<section class="call-screen" aria-label="Call Pip entry">'
   +'<div class="call-bg">'+callBgSvg()+'</div>'
   +'<div class="call-top">'
   +'<button class="call-icon-btn" data-c="back" aria-label="Return to trail">'+ICON.back+'</button>'
   +'<div class="call-status-pill"><span class="call-dot '+dotClass()+'"></span><span>'+esc(pill)+'</span></div>'
   +'<button class="call-icon-btn" data-c="settings" aria-label="Call settings">'+ICON.gear+'</button>'
   +'</div>'
   +'<div class="call-entry" data-mood="'+(callMood==='cheer'?'cheer':'idle')+'">'
   +'<div class="call-ring-wrap">'+scallopRing()+'<div class="call-avatar-circle">'+pipCallSvg()+'</div></div>'
   +'<h1>Pip</h1>'
   +'<p class="call-entry-sub">Maths buddy · '+esc(courseLabel(s.course))+'</p>'
   +'<div class="call-entry-badge" id="callEntryStatus" role="status"><span class="call-dot '+dotClass()+'"></span><span>'+esc(entryStatusText())+'</span></div>'
   +'<div class="call-topic-pills">'+entryPills+'</div>'
   +'</div>'
   +'<div class="call-entry-dock">'
   +'<button class="call-start-btn" data-c="start">'+ICON.phone+'Start call</button>'
   +'<div class="call-entry-actions">'
   +'<div class="call-round-label"><button class="call-round" data-c="cc" aria-label="Toggle captions" aria-pressed="'+callCaptions+'">'+ICON.cc+'</button><span>Captions</span></div>'
   +'<div class="call-round-label"><button class="call-round end" data-c="end" aria-label="End call">'+ICON.end+'</button><span>End call</span></div>'
   +'</div></div>'
   +'<div id="callSheetHost"></div>'
   +'</section>'
 }
 const useMic=canRecord()&&callMicState!=='denied'
 const isLiveBusy=liveState?.surface==='call'&&(callLivePhase==='connecting'||callLivePhase==='active'||callLivePhase==='stopping')
 const isLiveActive=liveState?.surface==='call'&&callLivePhase==='active'
 const isRec=Boolean(mic?.active)||isLiveBusy
 const hasReview=Boolean(buffer||callDraftText)
 const mainLabel=isRec?'Stop':hasReview?'Review':useMic?'Speak':'Type'
 const mainClass='call-mic-btn'+(isLiveActive||mic?.active?' recording':isLiveBusy?' thinking':hasReview?' pending':'')
 const mainIcon=isRec?ICON.stop:hasReview?ICON.cc:useMic?ICON.mic:ICON.type
 const canStartConsent=callConsentChoice==='adult'||(callConsentChoice==='student'&&callGuardianChecked)
 const consentHint=callConsentPurpose==='batch'
  ?'Record up to 30s locally, then confirm before sending to Sarvam for transcription. No background listening.'
  :'Speech streams live to Sarvam (<code>saaras:v4</code>) while you speak (max 30s, no background listening). Edit before sending — no auto-grading or auto-plan.'
 const consentBtnLabel=callConsentPurpose==='batch'?'Allow & record':'Allow & start live'
 return '<section class="call-screen" aria-label="Call with Pip">'
  +'<div class="call-bg">'+callBgSvg()+'</div>'
  +'<div class="call-top">'
  +'<button class="call-icon-btn" data-c="back" aria-label="Leave call and return to trail">'+ICON.back+'</button>'
  +'<div class="call-status-pill" id="callStatusPill"><span class="call-dot '+dotClass()+'"></span><span>'+esc(pill)+'</span></div>'
  +'<button class="call-icon-btn" data-c="settings" aria-label="Call settings">'+ICON.gear+'</button>'
  +'</div>'
  +'<div class="call-stage" id="callStage" data-mood="'+esc(callMood)+'">'
  +'<div class="call-mood-chip" id="callMoodChip" role="status">'+esc(moodLabel(callMood))+'</div>'
  +'<div class="call-pip-wrap">'+pipCallSvg()+'</div>'
  +'<div class="call-overlay">'
  +'<div class="call-meter-wrap" id="callMeterWrap" hidden><span>Listening</span><canvas id="callMeter" width="320" height="32"></canvas></div>'
  +'<div class="call-live-wrap" id="callLiveWrap" hidden>'
  +'<div class="call-live-head">'
  +'<span class="liveBadge" id="callLiveBadge" role="status" aria-live="polite">Connecting…</span>'
  +'<span class="liveTimer" id="callLiveTimer">30s left</span>'
  +'<button type="button" class="call-cancel-inline" data-c="live-cancel" id="callLiveCancelBtn">Cancel</button>'
  +'</div>'
  +'<canvas id="callLiveMeter" width="320" height="30" aria-hidden="true"></canvas>'
  +'<div class="liveReadout call-live-readout" id="callLiveReadout" hidden aria-live="polite" aria-label="Live captions">'
  +'<div class="liveRow" id="callLiveFinalRow" hidden><span class="liveTag final">Finalized</span><span id="callLiveFinalText"></span></div>'
  +'<div class="liveRow" id="callLivePartialRow" hidden><span class="liveTag partial">Partial · updating</span><span id="callLivePartialText"></span></div>'
  +'</div>'
  +'</div>'
  +'<div class="liveError call-live-error" id="callLiveError" role="alert" hidden></div>'
  +'<div class="call-consent-bar" id="callConsentBar" role="region" aria-label="Voice permission"'+(callConsentPrompt?'':' hidden')+'>'
  +'<div class="call-consent-copy">'+consentHint+'</div>'
  +'<div class="call-consent-roles" role="radiogroup" aria-label="Who is speaking?">'
  +'<label class="call-role-opt"><input type="radio" name="callRole" value="adult"'+(callConsentChoice==='adult'?' checked':'')+'><span>I’m an adult speaking</span></label>'
  +'<label class="call-role-opt"><input type="radio" name="callRole" value="student"'+(callConsentChoice==='student'?' checked':'')+'><span>Learner / student speaking</span></label>'
  +'</div>'
  +'<label class="call-guardian-check" id="callGuardianRow"'+(callConsentChoice==='student'?'':' hidden')+'>'
  +'<input type="checkbox" id="callGuardianConfirm"'+(callGuardianChecked?' checked':'')+'>'
  +'<span>I am the responsible guardian/adult, I am present, and I authorize this learner’s voice for this turn only.</span>'
  +'</label>'
  +'<div class="row"><button type="button" data-c="consent-go" id="callConsentGo" class="primary"'+(canStartConsent?'':' disabled')+'>'+consentBtnLabel+'</button><button type="button" data-c="consent-cancel">Type instead</button></div>'
  +'</div>'
  +'<div class="call-caption" id="callCaptionBox"'+(callCaptions?'':' hidden')+'>'
  +'<div class="call-caption-body"><small id="callCaptionTag">'+esc(callSub)+'</small><span id="callCaptionText">'+esc(callCaption)+'</span>'
  +'<div class="call-skel-wrap" id="callSkelWrap" hidden aria-hidden="true"><span class="skel skel-line w90"></span><span class="skel skel-line w60"></span></div></div>'
  +'<button class="call-cancel-inline" id="callCancelReq" data-c="cancel-req" hidden>Cancel</button>'
  +'<button class="call-caption-btn" data-c="chat" aria-label="Open transcript and typing">Chat</button>'
  +'</div></div></div>'
  +'<div class="call-dock"><div class="call-dock-row">'
  +'<div class="call-dock-item"><button class="call-dock-btn" data-c="replay" aria-label="Replay Pip audio">'+ICON.replay+'</button><span>Replay</span></div>'
  +'<div class="call-dock-item"><button class="call-dock-btn" data-c="mute" aria-label="Mute audio" aria-pressed="'+callMuted+'">'+(callMuted?ICON.mute:ICON.vol)+'</button><span>'+(callMuted?'Muted':'Sound')+'</span></div>'
  +'<div class="call-dock-item main-cta"><button class="'+mainClass+'" data-c="speak" aria-label="'+esc(mainLabel)+'">'+mainIcon+'</button><span id="callMainLabel">'+mainLabel+'</span></div>'
  +'<div class="call-dock-item"><button class="call-dock-btn" data-c="cc" aria-label="Toggle captions" aria-pressed="'+callCaptions+'">'+ICON.cc+'</button><span>CC</span></div>'
  +'<div class="call-dock-item"><button class="call-dock-btn end" data-c="end" aria-label="End call">'+ICON.end+'</button><span>End</span></div>'
  +'</div></div>'
  +'<div id="callSheetHost"></div>'
  +'</section>'
}
function callMounted(){
 unbindParallax()
 if(place!=='call')return
 if(!reduce.matches&&matchMedia('(pointer:fine)').matches){
  callParallaxBound=e=>{
   const el=$('.call-screen')
   if(!el)return
   const x=((e.clientX/innerWidth)-0.5)*14
   const y=((e.clientY/innerHeight)-0.5)*10
   el.style.setProperty('--px',x.toFixed(1)+'px')
   el.style.setProperty('--py',y.toFixed(1)+'px')
  }
  document.addEventListener('pointermove',callParallaxBound,{passive:true})
 }
 updateCallSheet()
}
function updateCallUI(){
 if(place!=='call')return
 const entry=$('#callEntryStatus')
 if(entry){
  entry.innerHTML='<span class="call-dot '+dotClass()+'"></span><span>'+esc(entryStatusText())+'</span>'
  const sc=$('.call-scallop')
  if(sc)sc.classList.toggle('spin',callInitState==='checking')
  const cc=$('[data-c=cc]')
  if(cc)cc.setAttribute('aria-pressed',String(callCaptions))
  return
 }
 const st=$('#callStage')
 if(st)st.dataset.mood=callMood
 const chip=$('#callMoodChip')
 if(chip)chip.textContent=moodLabel(callMood)
 const pill=$('#callStatusPill')
 if(pill)pill.innerHTML='<span class="call-dot '+dotClass()+'"></span><span>'+esc(isC12()?'Ch '+s.chapter_meta.chapter_num+' · '+progress()+'/'+totalItems():labelForTopic(s.topic)+' · '+progress()+'/'+totalItems())+'</span>'
 const box=$('#callCaptionBox')
 if(box)box.hidden=!callCaptions
 const tag=$('#callCaptionTag')
 if(tag)tag.textContent=callSub
 const txt=$('#callCaptionText')
 if(txt)txt.textContent=callCaption
 const skw=$('#callSkelWrap')
 if(skw)skw.hidden=!waiting
 const ccr=$('#callCancelReq')
 if(ccr)ccr.hidden=!waiting
 const boxAttr=$('#callCaptionBox')
 if(boxAttr){if(waiting)boxAttr.setAttribute('aria-busy','true');else boxAttr.removeAttribute('aria-busy')}
 const mw=$('#callMeterWrap')
 if(mw)mw.hidden=!mic?.active
 renderCallLiveUI()
 const cb=$('#callConsentBar')
 if(cb){
  cb.hidden=!callConsentPrompt
  const copy=cb.querySelector('.call-consent-copy')
  if(copy){
   copy.innerHTML=callConsentPurpose==='batch'
    ?'Record up to 30s locally, then confirm before sending to Sarvam for transcription. No background listening.'
    :'Speech streams live to Sarvam (<code>saaras:v4</code>) while you speak (max 30s, no background listening). Edit before sending — no auto-grading or auto-plan.'
  }
  cb.querySelectorAll('input[name="callRole"]').forEach(el=>{el.checked=el.value===callConsentChoice})
  const gr=$('#callGuardianRow'),gc=$('#callGuardianConfirm'),go=$('#callConsentGo')
  if(gr)gr.hidden=callConsentChoice!=='student'
  if(gc)gc.checked=callGuardianChecked
  if(go){
   go.disabled=!(callConsentChoice==='adult'||(callConsentChoice==='student'&&callGuardianChecked))
   go.textContent=callConsentPurpose==='batch'?'Allow & record':'Allow & start live'
  }
 }
 const muteBtn=$('[data-c=mute]')
 if(muteBtn){
  muteBtn.setAttribute('aria-pressed',String(callMuted))
  muteBtn.innerHTML=callMuted?ICON.mute:ICON.vol
  muteBtn.nextElementSibling.textContent=callMuted?'Muted':'Sound'
 }
 const ccBtn=$('[data-c=cc]')
 if(ccBtn)ccBtn.setAttribute('aria-pressed',String(callCaptions))
 const mainBtn=$('[data-c=speak]')
 const mainLbl=$('#callMainLabel')
 if(mainBtn&&mainLbl){
  const useMic=canRecord()&&callMicState!=='denied'
  const isLiveBusy=liveState?.surface==='call'&&(callLivePhase==='connecting'||callLivePhase==='active'||callLivePhase==='stopping')
  const isLiveActive=liveState?.surface==='call'&&callLivePhase==='active'
  const isRec=Boolean(mic?.active)||isLiveBusy
  const hasReview=Boolean(buffer||callDraftText)
  const label=isRec?'Stop':hasReview?'Review':useMic?'Speak':'Type'
  mainBtn.className='call-mic-btn'+(isLiveActive||mic?.active?' recording':isLiveBusy?' thinking':hasReview?' pending':'')
  mainBtn.disabled=Boolean(liveState?.surface==='call'&&callLivePhase==='stopping')
  mainBtn.innerHTML=isRec?ICON.stop:hasReview?ICON.cc:useMic?ICON.mic:ICON.type
  mainBtn.setAttribute('aria-label',label)
  mainLbl.textContent=label
 }
}
function renderCallLiveUI(){
 const wrap=$('#callLiveWrap'),badge=$('#callLiveBadge'),timerEl=$('#callLiveTimer')
 const readout=$('#callLiveReadout'),finRow=$('#callLiveFinalRow'),finTxt=$('#callLiveFinalText')
 const partRow=$('#callLivePartialRow'),partTxt=$('#callLivePartialText'),errEl=$('#callLiveError')
 const meter=$('#callLiveMeter')
 const st=liveState?.surface==='call'?liveState:null
 const showWrap=Boolean(st&&(callLivePhase==='connecting'||callLivePhase==='active'||callLivePhase==='stopping'))
 if(wrap)wrap.hidden=!showWrap
 if(badge&&callLiveMsg)badge.textContent=callLiveMsg
 if(timerEl)timerEl.textContent=Math.max(0,Math.ceil(callLiveRemaining))+'s left'
 if(meter)meter.hidden=reduce.matches||callLivePhase!=='active'
 if(readout){
  if(st){
   const fin=liveFinalText(st),part=st.partial.text||''
   readout.hidden=!fin&&!part
   if(finRow&&finTxt){finRow.hidden=!fin;finTxt.textContent=fin}
   if(partRow&&partTxt){partRow.hidden=!part;partTxt.textContent=part}
  }else{
   readout.hidden=true
  }
 }
 if(errEl){
  if(callLiveError){
   errEl.textContent=callLiveError
   const actions=document.createElement('div')
   actions.className='row call-fallback-actions'
   const typeBtn=document.createElement('button')
   typeBtn.type='button';typeBtn.dataset.c='fallback-type';typeBtn.textContent='Type message'
   actions.append(typeBtn)
   if(canRecord()){
    const batchBtn=document.createElement('button')
    batchBtn.type='button';batchBtn.dataset.c='fallback-batch';batchBtn.textContent='Record & send (batch)'
    actions.append(batchBtn)
   }
   errEl.append(actions)
   errEl.hidden=false
  }else{
   errEl.textContent=''
   errEl.hidden=true
  }
 }
}
function openCallSheet(mode){
 callSheet=mode
 updateCallSheet()
}
function updateCallSheet(){
 const host=$('#callSheetHost')
 if(!host)return
 if(!callSheet){host.replaceChildren();return}
 if(callSheet==='settings'){
  const opts=(s.catalog||[]).map(c=>'<option value="'+esc(c.topic)+'"'+(s.topic===c.topic?' selected':'')+'>'+(c.course==='c12'?'C12 ':'C10 ')+esc(c.short_title)+'</option>').join('')
  host.innerHTML='<div class="call-sheet-backdrop" data-c="backdrop"><div class="call-sheet" role="dialog" aria-label="Call settings">'
   +'<div class="call-sheet-head"><h2>Call settings</h2><button class="call-sheet-close" data-c="close-sheet" aria-label="Close settings">×</button></div>'
   +'<div class="call-setting-row"><label>Chapter <select id="callTopic" data-call-topic="1">'+opts+'</select></label>'
   +(voiceLive()?'<label>Spoken language <select id="callLang"><option value="en-IN"'+(callLang==='en-IN'?' selected':'')+'>English (India)</option><option value="hi-IN"'+(callLang==='hi-IN'?' selected':'')+'>Hindi</option></select></label>':'')
   +'</div>'
   +'<div class="call-setting-row">'+voiceConsentToggle()+'<small>Live captions require per-call permission and max 30 seconds per turn. Learner/student speech is allowed only when a responsible adult/guardian explicitly authorizes and is present. Transcripts stay in memory for this call only.</small></div>'
   +'<div class="call-setting-row"><div class="row"><button data-c="goto-study">Study chat</button><button data-c="end">Trail</button></div></div>'
   +'</div></div>'
  return
 }
 const logHtml=callLog.length
  ?callLog.map((item,idx)=>'<div class="call-bubble '+item.who+'"><small>'+(item.who==='pip'?'Pip':'You')+'</small>'+esc(item.text)+(item.line?'<br><button data-c="play-turn" data-line="'+esc(item.line)+'">▷ Play clip</button>':'')+(idx===callLog.length-1&&item.topic?' <button data-c="goto-puzzle">Open chapter →</button>':'')+'</div>').join('')
  :'<p class="muted">'+(isC12()?'Ask about any supported Class 12 chapter (e.g. matrices, determinants, integrals, vectors, LPP, Bayes). Excluded topics are flagged honestly.':'Ask about probability, complement, grouped mean, or your next hint.')+' Transcripts stay in memory for this call only.</p>'
 const batchWho=callBatchRole==='student'?'learner/guardian-authorized':'adult'
 const reviewHtml=buffer?'<div class="call-review"><b>Recorded audio ready</b><audio controls aria-label="Review your recording" src="'+callBufferUrl+'"></audio><p>Send this '+batchWho+' clip to Sarvam for transcription? No copy is kept by Recall.</p><div class="row"><button class="primary" data-c="send-audio">Send audio to transcribe</button><button data-c="discard-audio">Discard</button></div></div>':''
 const draftBanner=callDraftKind==='final'
  ?'<div class="call-draft-banner final" role="status"><span class="liveTag final">Finalized</span><span>Review or edit your transcript, then tap Send to tutor. Nothing is graded automatically.</span><button type="button" data-c="discard-draft">Discard</button></div>'
  :callDraftKind==='partial'
  ?'<div class="call-draft-banner partial" role="status"><span class="liveTag partial">Partial only</span><span>Unfinalized caption — check and edit before tapping Send to tutor.</span><button type="button" data-c="discard-draft">Discard</button></div>'
  :callDraftKind==='batch'
  ?'<div class="call-draft-banner final" role="status"><span class="liveTag final">Batch transcript</span><span>Review or edit, then tap Send to tutor.</span><button type="button" data-c="discard-draft">Discard</button></div>'
  :callDraftKind==='empty'
  ?'<div class="call-draft-banner empty" role="status"><span>No speech detected. Type below or try Speak again.</span></div>'
  :''
 const fallbackReason=callFallbackReason()
 const liveNote=fallbackReason?'<p class="muted call-fallback-note">'+esc(fallbackReason)+'</p>':''
 const ttsHtml=voiceLive()&&callLastLine?'<details><summary>Natural voice (Sarvam Bulbul v4 Flash)</summary><p class="muted">Send only this prepared English line to Sarvam.</p><button data-c="natural-tts">Send and read aloud</button></details>':''
 host.innerHTML='<div class="call-sheet-backdrop" data-c="backdrop"><div class="call-sheet" role="dialog" aria-label="Transcript and typing">'
  +'<div class="call-sheet-head"><h2>Transcript &amp; typing</h2><button class="call-sheet-close" data-c="close-sheet" aria-label="Close transcript">×</button></div>'
  +liveNote
  +reviewHtml
  +draftBanner
  +'<div class="call-log" id="callLog">'+logHtml+'</div>'
  +'<div class="call-chips">'
  +(isC12()
    ?'<button data-c="prompt" data-q="Matrices">Matrices</button><button data-c="prompt" data-q="Integrals">Integrals</button><button data-c="prompt" data-q="Bayes theorem">Bayes</button><button data-c="prompt" data-q="Give me a hint">Hint</button>'
    :'<button data-c="prompt" data-q="Teach me probability">Probability</button><button data-c="prompt" data-q="Explain complement">Complement</button><button data-c="prompt" data-q="Teach me grouped mean">Grouped mean</button><button data-c="prompt" data-q="Give me a hint">Hint</button>')
  +'</div>'
  +'<div class="call-form"><textarea id="callUtterance" rows="2" maxlength="400" autocomplete="off" placeholder="Type or edit your transcript…"></textarea><button class="primary" data-c="send-text">Send to tutor</button></div>'
  +ttsHtml
  +'</div></div>'
 const inp=$('#callUtterance');if(inp&&callDraftText)inp.value=callDraftText
 const log=$('#callLog');if(log)log.scrollTop=log.scrollHeight
}
function endCall(){
 resetCallState()
 stopVoice()
 if(history.state?.call)history.back()
 else change('home','back')
}
async function submitCallText(raw){
 const text=raw.trim()
 if(!text||waiting||mic||liveState)return
 const myCallEpoch=callEpoch
 stopPlayer()
 callDraftText='';callDraftKind='';callLiveError=''
 callLog.push({who:'user',text})
 updateCallSheet()
 const data=await requestVoice('study',{text,course:isC12()?'c12':'c10'})
 if(!data||myCallEpoch!==callEpoch||place!=='call')return
 if(data.intent==='hint'){
  const a=latest()
  if(a&&!a.work&&!noClues(a)&&a.hinted<2){
   endCall()
   setTimeout(()=>{play(a);run('hint',{item:a.item})},60)
   return
  }
  const msg='Try a puzzle first! Hints unlock after a missed practice question, before its solution.'
  callLog.push({who:'pip',text:msg})
  callSub='Hint tip'
  statusVoice(msg,'encourage')
  updateCallSheet()
  return
 }
 callLastLine=data.line||null
 latestLine=data.line||null
 coachTopic=data.topic
 callLog.push({who:'pip',text:data.caption,line:data.line||null,topic:data.topic})
 callSub=labelForTopic(data.topic)
 statusVoice(data.caption,'idle')
 updateCallSheet()
 if(data.has_clip!==false&&data.line){
  const clip=await requestVoice('clip',{line:data.line},true)
  if(clip&&myCallEpoch===callEpoch&&place==='call')await audioResponse(clip,'idle')
 }
}

/* ── Event listeners ──────────────────────────────────────────────── */
function resampleTo16k(samples,inputRate){
 if(inputRate===16000){
  const out=new Float32Array(samples.length)
  for(let i=0;i<samples.length;i++)out[i]=Number.isFinite(samples[i])?Math.max(-1,Math.min(1,samples[i])):0
  return out
 }
 if(!Number.isFinite(inputRate)||inputRate<=0)throw Error('rate')
 const ratio=inputRate/16000
 const outLen=Math.max(1,Math.floor(samples.length/ratio))
 const out=new Float32Array(outLen)
 for(let i=0;i<outLen;i++){
  const pos=i*ratio
  const i0=Math.floor(pos)
  const i1=Math.min(samples.length-1,i0+1)
  const frac=pos-i0
  const s0=Number.isFinite(samples[i0])?samples[i0]:0
  const s1=Number.isFinite(samples[i1])?samples[i1]:0
  out[i]=Math.max(-1,Math.min(1,s0+(s1-s0)*frac))
 }
 return out
}
function floatToPcm16(floats){
 const bytes=new ArrayBuffer(floats.length*2)
 const view=new DataView(bytes)
 for(let i=0;i<floats.length;i++){
  const v=Math.max(-1,Math.min(1,floats[i]))
  view.setInt16(i*2,v<0?v*32768:v*32767,true)
 }
 return new Uint8Array(bytes)
}
function liveFinalText(st){
 return [...st.finals.entries()].sort((a,b)=>a[0]-b[0]).map(x=>x[1]).filter(Boolean).join(' ')
}
function composeLiveText(st){
 const fin=liveFinalText(st)
 const part=st.partial.text||''
 return [st.baseText,fin,part].filter(Boolean).join(' ').slice(0,400)
}
function renderLiveUI(phase,msg=''){
 const openBtn=$('#liveOpenBtn'),stopBtn=$('#liveStopBtn'),cancelBtn=$('#liveCancelBtn')
 const timerEl=$('#liveTimer'),consentCard=$('#liveConsentCard'),activeWrap=$('#liveActiveWrap')
 const badge=$('#liveStateBadge'),readout=$('#liveReadout'),finRow=$('#liveFinalRow'),finTxt=$('#liveFinalText')
 const partRow=$('#livePartialRow'),partTxt=$('#livePartialText'),errEl=$('#liveError'),ta=$('#utterance')
 if(consentCard)consentCard.hidden=!liveConsentOpen
 if(openBtn){openBtn.hidden=phase==='connecting'||phase==='active'||phase==='stopping';openBtn.disabled=liveConsentOpen}
 if(stopBtn){stopBtn.hidden=!(phase==='active'||phase==='connecting');stopBtn.disabled=phase==='stopping'}
 if(cancelBtn)cancelBtn.hidden=!(phase==='active'||phase==='connecting'||phase==='stopping')
 if(timerEl)timerEl.hidden=!(phase==='active'||phase==='stopping')
 if(activeWrap)activeWrap.hidden=!(phase==='connecting'||phase==='active'||phase==='stopping')
 if(badge&&msg)badge.textContent=msg
 if(ta)ta.readOnly=phase==='connecting'||phase==='active'||phase==='stopping'
 const micPanel=$('#micPanel')
 if(micPanel&&phase==='active')micPanel.open=false
 if(errEl){
  if(phase==='error'&&msg){
   errEl.textContent=msg
   errEl.hidden=false
   if(canRecord()){
    const btn=document.createElement('button')
    btn.type='button'
    btn.dataset.l='use-batch'
    btn.textContent='Use batch recording instead'
    errEl.append(' ',btn)
   }
  }else if(phase!=='error'){
   errEl.textContent=''
   errEl.hidden=true
  }
 }
 if(readout&&liveState){
  const fin=liveFinalText(liveState)
  const part=liveState.partial.text||''
  readout.hidden=!fin&&!part
  if(finRow&&finTxt){finRow.hidden=!fin;finTxt.textContent=fin}
  if(partRow&&partTxt){partRow.hidden=!part;partTxt.textContent=part}
 }else if(readout&&phase==='idle'){
  readout.hidden=true
 }
 const ch=$('#character')
 if(ch)ch.dataset.mood=phase==='active'?'listening':phase==='connecting'||phase==='stopping'?'think':phase==='error'?'puzzled':''
}
function stopLiveMedia(st){
 if(!st)return
 clearTimeout(st.maxTimer)
 clearInterval(st.tickTimer)
 clearTimeout(st.pollTimer)
 st.sendQueue.length=0
 st.pcm.length=0
 if(st.node){try{st.node.onaudioprocess=null;st.node.disconnect()}catch{}}
 if(st.source){try{st.source.disconnect()}catch{}}
 if(st.stream){
  st.stream.getTracks().forEach(t=>{try{t.onended=null}catch{}try{t.stop()}catch{}})
 }
 st.stream=null
 st.node=null;st.source=null
 if(st.context){try{st.context.close().catch(()=>{})}catch{}st.context=null}
}
function applyLiveEvents(st,events){
 for(const ev of events){
  if(ev.type==='final'){
   st.finals.set(ev.utterance_idx,ev.text)
   if(st.partial.idx===ev.utterance_idx)st.partial={idx:null,text:''}
  }else if(ev.type==='partial'){
   if(!st.finals.has(ev.utterance_idx)){
    st.partial={idx:ev.utterance_idx,text:ev.text}
   }
  }else if(ev.type==='notice'&&ev.message){
   statusVoice(ev.message,'')
  }
 }
 if(st.surface==='call'){
  updateCallUI()
  return
 }
 const ta=$('#utterance')
 if(ta)ta.value=composeLiveText(st)
}
function sendLiveStopBeacon(streamId,cancel,keepalive=false){
 if(!streamId)return
 fetch('/live/stop',{method:'POST',keepalive:Boolean(keepalive),headers:{'Content-Type':'application/json','X-Recall':'v2'},body:JSON.stringify({stream_id:streamId,cancel})}).catch(()=>{})
}
function teardownLive(cancel=false,keepalive=false){
 liveConsentOpen=false
 if(!liveState)return
 const st=liveState
 liveState=null
 liveGen++
 st.abort?.abort()
 stopLiveMedia(st)
 if(st.streamId&&!st.done)sendLiveStopBeacon(st.streamId,cancel,keepalive)
 if(cancel){
  if(st.surface==='call'){
   callLivePhase='idle'
   callLiveMsg=''
   callLiveRemaining=30
   callDraftText=''
   callDraftKind=''
   updateCallUI()
   return
  }
  const ta=$('#utterance')
  if(ta){ta.value=st.baseText;ta.readOnly=false}
  renderLiveUI('idle')
 }
}
async function drainLiveQueue(st,gen){
 if(st.draining)return
 st.draining=true
 try{
  while(gen===liveGen&&st===liveState&&st.sendQueue.length&&!st.stopRequested){
   if(st.surface==='call'&&st.callEpoch!==callEpoch)return
   const chunk=st.sendQueue.shift()
   const r=await fetch('/live/append',{
    method:'POST',signal:st.abort.signal,
    headers:{'Content-Type':'application/octet-stream','X-Recall':'v2','X-Voice-Consent':st.consentHeader,'X-Stream-Id':st.streamId,'X-Seq':String(st.seq)},
    body:chunk
   })
   if(gen!==liveGen||st!==liveState||(st.surface==='call'&&st.callEpoch!==callEpoch))return
   const data=await r.json().catch(()=>({}))
   if(!r.ok)throw Error(data.error||'Audio stream rejected.')
   st.seq++
   if(data.limit_reached){stopLiveDictation();return}
  }
 }catch(e){
  if(gen===liveGen&&st===liveState&&e.name!=='AbortError'&&(st.surface!=='call'||st.callEpoch===callEpoch)){
   failLiveDictation(e.message||'Live dictation interrupted. Type or try batch recording.')
  }
 }finally{st.draining=false}
}
function pushLiveSamples(st,gen,floatSamples){
 if(gen!==liveGen||st!==liveState||st.stopRequested||(st.surface==='call'&&st.callEpoch!==callEpoch))return
 for(let i=0;i<floatSamples.length;i++)st.pcm.push(floatSamples[i])
 while(st.pcm.length>=1600){
  const frame=st.pcm.splice(0,1600)
  if(st.sendQueue.length>=25){
   failLiveDictation('Connection fell behind. Type or try batch recording.')
   return
  }
  st.sendQueue.push(floatToPcm16(frame))
 }
 drainLiveQueue(st,gen)
}
async function pollLiveLoop(st,gen){
 while(gen===liveGen&&st===liveState&&!st.done){
  if(st.surface==='call'&&st.callEpoch!==callEpoch)return
  try{
   const r=await fetch('/live/poll',{
    method:'POST',signal:st.abort.signal,
    headers:{'Content-Type':'application/json','X-Recall':'v2'},
    body:JSON.stringify({stream_id:st.streamId,since:st.cursor})
   })
   if(gen!==liveGen||st!==liveState||(st.surface==='call'&&st.callEpoch!==callEpoch))return
   const data=await r.json().catch(()=>({}))
   if(!r.ok)throw Error(data.error||'Live dictation ended.')
   if(Array.isArray(data.events)&&data.events.length){
    st.cursor=Math.max(st.cursor,...data.events.map(e=>e.id||0))
    applyLiveEvents(st,data.events)
    if(!st.stopRequested){
     if(st.surface==='call'){
      callLivePhase='active'
      callLiveMsg='Listening · Partial'
      updateCallUI()
     }else{
      renderLiveUI('active','Listening · Live')
     }
    }
   }
   if(typeof data.remaining_s==='number'){
    if(st.surface==='call'){
     callLiveRemaining=data.remaining_s
     const el=$('#callLiveTimer');if(el)el.textContent=Math.max(0,Math.ceil(data.remaining_s))+'s left'
    }else{
     const timerEl=$('#liveTimer')
     if(timerEl)timerEl.textContent=Math.max(0,Math.ceil(data.remaining_s))+'s left'
    }
   }
   if(data.done){
    st.done=true
    if(data.status==='error'&&!st.stopRequested){
     failLiveDictation(data.error||'Live dictation interrupted. Type or try batch recording.')
     return
    }
    finishLiveUI(st,data.reason)
    return
   }
  }catch(e){
   if(gen!==liveGen||st!==liveState||(st.surface==='call'&&st.callEpoch!==callEpoch))return
   if(e.name==='AbortError')return
   failLiveDictation(e.message||'Live dictation lost connection. Type or try batch recording.')
   return
  }
 }
}
function finishLiveUI(st,reason){
 if(st.surface==='call'&&st.callEpoch!==callEpoch){stopLiveMedia(st);return}
 stopLiveMedia(st)
 const fin=liveFinalText(st)
 const part=st.partial.text||''
 if(st.surface==='call'){
  const combined=composeLiveText(st)
  callDraftText=combined
  callDraftKind=fin?'final':part?'partial':'empty'
  callLivePhase='done'
  callLiveMsg=''
  callLiveError=''
  callLiveRemaining=0
  liveState=null
  const msg=reason==='max_duration'?'30-second limit reached. Edit your transcript, then tap Send to tutor.':
   fin?'Finalized · Edit before tapping Send to tutor.':
   part?'Stopped · Unfinalized caption — check and edit before sending.':
   'Stopped · No speech detected. Type below or try Speak again.'
  callSub=fin?'Check final':part?'Check partial':'Type or retry'
  statusVoice(msg,fin?'idle':'puzzled')
  openCallSheet('chat')
  updateCallUI()
  const inp=$('#callUtterance');if(inp){inp.value=callDraftText;inp.focus()}
  return
 }
 const ta=$('#utterance')
 if(ta){ta.value=composeLiveText(st);ta.readOnly=false}
 const readout=$('#liveReadout'),finRow=$('#liveFinalRow'),finTxt=$('#liveFinalText'),partRow=$('#livePartialRow'),partTxt=$('#livePartialText')
 if(readout){
  readout.hidden=!fin&&!part
  if(finRow&&finTxt){finRow.hidden=!fin;finTxt.textContent=fin}
  if(partRow&&partTxt){partRow.hidden=!part;partTxt.textContent=part}
 }
 const msg=reason==='max_duration'?'30-second limit reached. Review or edit your text, then preview the plan.':
  fin?'Finalized · Review or edit your text before previewing the plan.':
  part?'Stopped · Check unfinalized text or edit before previewing.':
  'Stopped · No speech detected. Try again or type your request.'
 liveState=null
 renderLiveUI('done',msg)
 statusVoice(msg,fin?'cheer':'')
 if(ta)ta.focus()
}
function failLiveDictation(message){
 const st=liveState
 if(!st)return
 liveGen++
 st.abort?.abort()
 stopLiveMedia(st)
 if(st.streamId&&!st.done)sendLiveStopBeacon(st.streamId,true)
 if(st.surface==='call'){
  const keep=liveFinalText(st)
  liveState=null
  if(st.callEpoch!==callEpoch)return
  callLivePhase='error'
  callLiveMsg=''
  callLiveError=message
  callConsentRole=null;callConsentChoice='';callGuardianChecked=false
  if(keep){callDraftText=keep;callDraftKind='final'}
  callSub='Live unavailable'
  statusVoice(message,'puzzled')
  updateCallUI()
  return
 }
 const ta=$('#utterance')
 if(ta){
  const keep=liveFinalText(st)
  ta.value=[st.baseText,keep].filter(Boolean).join(' ').slice(0,400)
  ta.readOnly=false
 }
 liveState=null
 renderLiveUI('error',message)
 statusVoice(message,'puzzled')
}
async function stopLiveDictation(){
 const st=liveState
 if(!st||st.stopRequested)return
 st.stopRequested=true
 const gen=liveGen
 const savedFrames=st.pcm.length>=2?st.pcm.splice(0,Math.min(8000,st.pcm.length)):[]
 const savedQueue=st.sendQueue.slice()
 stopLiveMedia(st)
 if(st.surface==='call'){
  callLivePhase='stopping'
  callLiveMsg='Finalizing…'
  updateCallUI()
 }else{
  renderLiveUI('stopping','Finalizing…')
 }
 // Wait for any in-flight drainLiveQueue fetch so sequence numbers stay strictly ordered.
 const drainDeadline=Date.now()+2000
 while(gen===liveGen&&st===liveState&&st.draining&&Date.now()<drainDeadline){
  await new Promise(res=>setTimeout(res,25))
 }
 // Flush remaining partial PCM frames (even byte count) before sending stop.
 if(gen===liveGen&&st===liveState&&(st.surface!=='call'||st.callEpoch===callEpoch)){
  const flushQueue=[...savedQueue]
  if(savedFrames.length>=2)flushQueue.push(floatToPcm16(savedFrames))
  const flushDeadline=Date.now()+2000
  while(gen===liveGen&&st===liveState&&flushQueue.length&&Date.now()<flushDeadline){
   const chunk=flushQueue.shift()
   try{
    const r=await fetch('/live/append',{
     method:'POST',signal:st.abort.signal,
     headers:{'Content-Type':'application/octet-stream','X-Recall':'v2','X-Voice-Consent':st.consentHeader,'X-Stream-Id':st.streamId,'X-Seq':String(st.seq)},
     body:chunk
    })
    if(!r.ok)break
    st.seq++
   }catch{break}
  }
 }
 if(gen!==liveGen||st!==liveState||(st.surface==='call'&&st.callEpoch!==callEpoch))return
 try{
  const r=await fetch('/live/stop',{
   method:'POST',signal:st.abort.signal,
   headers:{'Content-Type':'application/json','X-Recall':'v2'},
   body:JSON.stringify({stream_id:st.streamId,cancel:false})
  })
  const data=await r.json().catch(()=>({}))
  if(gen!==liveGen||st!==liveState||(st.surface==='call'&&st.callEpoch!==callEpoch))return
  if(data.done){
   if(Array.isArray(data.events)&&data.events.length){
    const fresh=data.events.filter(e=>(e.id||0)>st.cursor)
    if(fresh.length){st.cursor=Math.max(st.cursor,...fresh.map(e=>e.id||0));applyLiveEvents(st,fresh)}
   }
   st.done=true;finishLiveUI(st,data.reason);return
  }
 }catch{}
 // Let pollLiveLoop collect remaining final events up to 5s.
 const endWait=Date.now()+5000
 while(gen===liveGen&&st===liveState&&!st.done&&Date.now()<endWait){
  if(st.surface==='call'&&st.callEpoch!==callEpoch)return
  await new Promise(res=>setTimeout(res,120))
 }
 if(gen===liveGen&&st===liveState&&!st.done&&(st.surface!=='call'||st.callEpoch===callEpoch)){
  st.done=true
  finishLiveUI(st,'client_stop')
 }
}
async function startLiveDictation(surface='adult',opts={}){
 const expectedPlace=surface==='call'?'call':'adult'
 if(place!==expectedPlace||liveState||mic)return
 if(surface==='adult')invalidate()
 liveConsentOpen=false
 stopPlayer();stopMedia()
 const gen=++liveGen
 const myCallEpoch=callEpoch
 const role=surface==='call'?(opts.role==='student'?'student':'adult'):'adult'
 const guardianPresent=surface==='call'&&role==='student'&&opts.guardianPresent===true
 if(surface==='call'&&role==='student'&&!guardianPresent)return
 const consentHeader=role==='student'?'guardian-send':'adult-send'
 const baseText=surface==='call'?'':($('#utterance')?.value||'').trim()
 const lang=surface==='call'?($('#callLang')?.value||callLang):($('#liveLang')?.value||liveLang)
 if(surface==='call'){callLang=lang;callLiveError='';callLiveRemaining=30;callDraftText='';callDraftKind=''}
 else liveLang=lang
 const st={
  surface,role,guardianPresent,consentHeader,callEpoch:myCallEpoch,
  baseText,lang,streamId:null,seq:0,cursor:0,pcm:[],sendQueue:[],
  finals:new Map(),partial:{idx:null,text:''},done:false,stopRequested:false,
  draining:false,abort:new AbortController(),stream:null,context:null,source:null,node:null,
  maxTimer:0,tickTimer:0,pollTimer:0,startedAt:Date.now(),maxDurationS:30
 }
 liveState=st
 const setLiveStatus=(phase,msg,mood)=>{
  if(surface==='call'){
   callLivePhase=phase;callLiveMsg=msg;callSub=phase==='active'?'Live · Partial':'Connecting…'
   callMood=mood;updateCallUI()
  }else{
   renderLiveUI(phase,msg);statusVoice(msg,mood)
  }
 }
 setLiveStatus('connecting','Waiting for microphone permission…','think')
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true},video:false})
  if(gen!==liveGen||document.hidden||place!==expectedPlace||(surface==='call'&&myCallEpoch!==callEpoch)){stream.getTracks().forEach(t=>t.stop());return}
  st.stream=stream
  const Ctx=window.AudioContext||window.webkitAudioContext
  const ctx=st.context=new Ctx({sampleRate:16000})
  await ctx.resume()
  if(gen!==liveGen||document.hidden||place!==expectedPlace||(surface==='call'&&myCallEpoch!==callEpoch)){stopLiveMedia(st);return}
  setLiveStatus('connecting','Connecting to Sarvam live…','think')
  const startPayload=surface==='call'
   ?(role==='student'
     ?{intent:'call_pip',role:'student',consent:true,guardian_present:true,language:lang}
     :{intent:'call_pip',role:'adult',consent:true,language:lang})
   :{role:'adult',consent:true,language:lang}
  const r=await fetch('/live/start',{
   method:'POST',signal:st.abort.signal,
   headers:{'Content-Type':'application/json','X-Recall':'v2','X-Voice-Consent':consentHeader},
   body:JSON.stringify(startPayload)
  })
  const data=await r.json().catch(()=>({}))
  if(gen!==liveGen||document.hidden||place!==expectedPlace||(surface==='call'&&myCallEpoch!==callEpoch)){
   if(r.ok&&data.stream_id)sendLiveStopBeacon(data.stream_id,true,true)
   stopLiveMedia(st);return
  }
  if(!r.ok)throw Error(data.error||'Live dictation is unavailable right now. Type or try batch recording.')
  st.streamId=data.stream_id
  st.maxDurationS=data.max_duration_s||30
  st.startedAt=Date.now()
  if(surface==='call')callLiveRemaining=st.maxDurationS
  const source=st.source=ctx.createMediaStreamSource(stream)
  const node=st.node=ctx.createScriptProcessor(2048,1,1)
  const meter=$(surface==='call'?'#callLiveMeter':'#liveMeter'),pen=meter?.getContext('2d')
  node.onaudioprocess=e=>{
   if(gen!==liveGen||st!==liveState||st.stopRequested||(surface==='call'&&myCallEpoch!==callEpoch))return
   const raw=e.inputBuffer.getChannelData(0)
   const resampled=resampleTo16k(raw,ctx.sampleRate)
   if(pen&&!reduce.matches){
    const w=meter.width,h=meter.height,mid=h/2
    pen.clearRect(0,0,w,h);pen.strokeStyle='#1e5b43';pen.lineWidth=2.5;pen.beginPath()
    const step=Math.max(1,Math.floor(resampled.length/w))
    for(let i=0;i<w;i++)pen.lineTo(i,mid+Math.max(-mid+2,Math.min(mid-2,resampled[i*step]*mid*2.8)))
    pen.stroke()
   }
   pushLiveSamples(st,gen,resampled)
  }
  source.connect(node);node.connect(ctx.destination)
  stream.getTracks()[0].onended=()=>{if(gen===liveGen&&st===liveState&&!st.stopRequested&&(surface!=='call'||myCallEpoch===callEpoch))stopLiveDictation()}
  st.maxTimer=setTimeout(()=>{if(gen===liveGen&&st===liveState&&(surface!=='call'||myCallEpoch===callEpoch))stopLiveDictation()},st.maxDurationS*1000)
  st.tickTimer=setInterval(()=>{
   const left=Math.max(0,Math.ceil(st.maxDurationS-(Date.now()-st.startedAt)/1000))
   if(surface==='call'){
    callLiveRemaining=left
    const el=$('#callLiveTimer');if(el)el.textContent=left+'s left'
   }else{
    const el=$('#liveTimer');if(el)el.textContent=left+'s left'
   }
  },250)
  if(surface==='call'){
   callLivePhase='active';callLiveMsg='Listening · Live';callSub='Live · Partial';callMood='listening'
   statusVoice('Listening live · Partial captions appear below. Tap Stop to finalize and edit.','listening')
   updateCallUI()
  }else{
   renderLiveUI('active','Listening · Live')
   statusVoice('Listening live · Speak clearly, then tap Stop.','listening')
  }
  pollLiveLoop(st,gen)
 }catch(e){
  if(gen===liveGen&&st===liveState&&(surface!=='call'||myCallEpoch===callEpoch)){
   if(surface==='call'&&e.name==='NotAllowedError')callMicState='denied'
   failLiveDictation(e.name==='NotAllowedError'?'Microphone blocked. Type your message instead — no live captions active.':(e.message||'Could not start live dictation. Type or try batch recording.'))
  }
 }
}

document.addEventListener('change',e=>{
 if(e.target.id==='liveLang'){liveLang=e.target.value;return}
 if(e.target.dataset.adultCh){
  const t=e.target.dataset.adultCh
  if(e.target.checked){if(!adultChapters.includes(t))adultChapters.push(t)}
  else adultChapters=adultChapters.filter(x=>x!==t)
  invalidate();draw('keep');return
 }
 if(e.target.id==='adultMin'){adultMinutes=Math.max(1,Math.min(60,Number(e.target.value)||10));invalidate();return}
 if(e.target.id==='adultCount'){adultCount=Math.max(1,Math.min(12,Number(e.target.value)||1));invalidate();return}
 if(e.target.id==='adultStyle'){adultStyle=e.target.value;invalidate();return}
 if(e.target.id==='adultIndep'){adultIndep=e.target.checked;invalidate();return}
 if(e.target.id==='adultReview'){adultReview=e.target.checked;invalidate();return}
 if(e.target.name==='callRole'){
  callConsentChoice=e.target.value
  if(callConsentChoice!=='student')callGuardianChecked=false
  updateCallUI()
  return
 }
 if(e.target.id==='callGuardianConfirm'){
  callGuardianChecked=e.target.checked
  updateCallUI()
  return
 }
 if(e.target.dataset.consent==='1'){
  adultConsent=e.target.checked
  document.querySelectorAll('[data-consent="1"]').forEach(el=>{if(el!==e.target)el.checked=adultConsent})
  return
 }
 if(e.target.id==='callLang'){callLang=e.target.value;return}
 if(e.target.dataset.callTopic==='1'){
  const next=e.target.value
  resetCallState();stopVoice();topic.value=next
  run('state').then(()=>{if(place==='call')updateCallUI()})
  return
 }
})
document.addEventListener('input',e=>{
 if(e.target.id==='callUtterance'){callDraftText=e.target.value;return}
 if(e.target.id==='utterance'){if(place==='adult')adultDraftText=e.target.value;if(waiting){turn++;job?.abort();waiting=false}invalidate();statusVoice('')}
})
document.addEventListener('keydown',e=>{
 if(e.key==='Enter'&&!e.shiftKey&&e.target.id==='callUtterance'){
  e.preventDefault();submitCallText(e.target.value)
 }
 if(e.key==='Escape'&&place==='call'){
  if(callSheet){callSheet=null;updateCallSheet()}
  else if(callConsentPrompt){callConsentPrompt=false;updateCallUI()}
 }
})
document.addEventListener('click',async e=>{
 const cb=e.target.closest('[data-c]')
 if(cb&&place==='call'){
  const act=cb.dataset.c
  if(act==='backdrop'&&e.target!==cb)return
  if(act==='end'||act==='back'){endCall();return}
  if(act==='start'){
   stopPlayer()
   callPhase='active'
   callMood=callIdleMood
   callSheet=null
   callSub=readySubText()
   draw('enter')
   callMood=callIdleMood
   updateCallUI()
   return
  }
  if(act==='cc'){callCaptions=!callCaptions;updateCallUI();return}
  if(act==='mute'){
   callMuted=!callMuted
   if(playGain)playGain.gain.value=callMuted?0:1
   else if(player)player.muted=callMuted
   updateCallUI()
   return
  }
  if(act==='close-sheet'||act==='backdrop'){callSheet=null;updateCallSheet();return}
  if(act==='cancel-req'){if(job){job.abort('cancel');job=null;waiting=false;callSub=readySubText();statusVoice('Cancelled.','idle');updateCallUI()}return}
  if(act==='settings'){callSheet=callSheet==='settings'?null:'settings';updateCallSheet();return}
  if(act==='chat'){callSheet=callSheet==='chat'?null:'chat';updateCallSheet();if(callSheet==='chat')$('#callUtterance')?.focus();return}
  if(act==='topic'){
   const next=cb.dataset.topic
   if(next!==s.topic){
    stopVoice()
    topic.value=next
    await run('state')
    updateCallUI()
   }
   return
  }
  if(act==='consent-cancel'){callConsentPrompt=false;callConsentPurpose='live';updateCallUI();openCallSheet('chat');$('#callUtterance')?.focus();return}
  if(act==='consent-go'){
   const role=callConsentChoice
   const ok=role==='adult'||(role==='student'&&callGuardianChecked)
   if(!ok)return
   const purpose=callConsentPurpose
   callConsentRole=role
   callConsentPrompt=false
   callLiveError=''
   updateCallUI()
   if(purpose==='batch'){record(true,role);return}
   startLiveDictation('call',{role,guardianPresent:role==='student'})
   return
  }
  if(act==='live-cancel'){
   teardownLive(true)
   callConsentRole=null;callConsentChoice='';callGuardianChecked=false
   callLiveError=''
   callSub=readySubText()
   statusVoice('Live dictation cancelled. Transcript discarded.','idle')
   updateCallUI()
   return
  }
  if(act==='fallback-type'){
   callLiveError=''
   callLivePhase='idle'
   updateCallUI()
   openCallSheet('chat')
   $('#callUtterance')?.focus()
   return
  }
  if(act==='fallback-batch'){
   callLiveError=''
   callLivePhase='idle'
   callConsentPurpose='batch'
   callConsentPrompt=true
   updateCallUI()
   return
  }
  if(act==='discard-draft'){
   callDraftText='';callDraftKind=''
   const inp=$('#callUtterance');if(inp)inp.value=''
   updateCallSheet();updateCallUI()
   return
  }
  if(act==='speak'){
   if(liveState?.surface==='call'){stopLiveDictation();return}
   if(mic){if(mic.active)finish();else stopVoice();return}
   if(waiting)return
   if(buffer||callDraftText){openCallSheet('chat');if(callDraftText)$('#callUtterance')?.focus();return}
   if(!canRecord()||callMicState==='denied'){openCallSheet('chat');$('#callUtterance')?.focus();return}
   stopPlayer()
   if(!callConsentRole){
    callConsentPurpose='live'
    callConsentPrompt=true
    updateCallUI()
    return
   }
   startLiveDictation('call',{role:callConsentRole,guardianPresent:callConsentRole==='student'})
   return
  }
  if(act==='discard-audio'){buffer=null;callBufferUrl='';callBatchRole=null;callSub=readySubText();statusVoice('Recording discarded.','idle');updateCallSheet();updateCallUI();return}
  if(act==='send-audio'&&buffer){
   if(waiting)return
   const id=turn,myCallEpoch=callEpoch
   const data=await requestVoice('listen')
   if(id!==turn||myCallEpoch!==callEpoch||place!=='call')return
   buffer=null;callBufferUrl='';callBatchRole=null
   if(data){
    callDraftText=data.transcript
    callDraftKind='batch'
    callSub='Check transcript'
    statusVoice('Review or edit your words, then tap Send to tutor.','idle')
   }
   updateCallSheet()
   if(data){const inp=$('#callUtterance');if(inp){inp.value=callDraftText;inp.focus()}}
   updateCallUI()
   return
  }
  if(act==='replay'){
   if(waiting||mic||liveState)return
   if(callLastAudio){await audioResponse(callLastAudio,'idle');return}
   const line=callLastLine||s.topic
   const clip=await requestVoice('clip',{line},true)
   if(clip&&place==='call'&&!liveState&&!mic)await audioResponse(clip,'idle')
   return
  }
  if(act==='play-turn'){
   if(waiting||mic||liveState)return
   const line=cb.dataset.line
   const clip=await requestVoice('clip',{line},true)
   if(clip&&place==='call'&&!liveState&&!mic)await audioResponse(clip,line==='cheer'?'cheer':line==='retry'?'encourage':'idle')
   return
  }
  if(act==='natural-tts'&&callLastLine){
   if(waiting||mic||liveState)return
   const clip=await requestVoice('speak',{line:callLastLine,consent:true})
   if(clip&&place==='call'&&!liveState&&!mic)await audioResponse(clip,'idle')
   return
  }
  if(act==='prompt'){
   if(waiting||mic||liveState)return
   callSheet='chat';updateCallSheet()
   await submitCallText(cb.dataset.q)
   return
  }
  if(act==='send-text'){
   const inp=$('#callUtterance')
   if(inp)await submitCallText(inp.value)
   return
  }
  if(act==='goto-puzzle'){
   const next=coachTopic||s.topic
   resetCallState();stopVoice()
   if(next===s.topic){change('home');play();return}
   topic.value=next;topic.onchange();return
  }
  if(act==='goto-study'){resetCallState();stopVoice();change('study');return}
  if(act==='goto-adult'){resetCallState();stopVoice();change('adult');return}
  return
 }

 const lb=e.target.closest('[data-l]')
 if(lb&&place==='adult'){
  const la=lb.dataset.l
  if(la==='open'){if(liveState||waiting||mic)return;liveConsentOpen=true;renderLiveUI('idle');return}
  if(la==='dismiss-consent'){liveConsentOpen=false;renderLiveUI('idle');return}
  if(la==='confirm-start'){startLiveDictation();return}
  if(la==='stop'){stopLiveDictation();return}
  if(la==='cancel'){teardownLive(true);statusVoice('Live dictation cancelled.');return}
  if(la==='use-batch'){const mp=$('#micPanel');if(mp){mp.open=true;mp.scrollIntoView({block:'nearest'})};return}
  return
 }

 const b=e.target.closest('[data-v]')
 if(!b||busy)return
 const a=b.dataset.v
 if(a==='cancel-req'){if(job){job.abort('cancel');job=null;clearVoiceSkel();waiting=false;if($('#reply'))$('#reply').replaceChildren();statusVoice('Cancelled.','idle')}return}
 if(a==='cancel'){stopVoice();statusVoice('Stopped.');return}
 if(a==='stop'){stopPlayer();statusVoice('Stopped.');return}
 if(waiting||liveState)return
 if(a==='adult-course'){
  adultCourse=b.dataset.course
  adultChapters=[]
  invalidate();draw('keep');return
 }
 if(a==='ch-up'||a==='ch-dn'){
  const idx=Number(b.dataset.i)
  const swap=a==='ch-up'?idx-1:idx+1
  if(swap>=0&&swap<adultChapters.length){
   const tmp=adultChapters[idx];adultChapters[idx]=adultChapters[swap];adultChapters[swap]=tmp
   invalidate();draw('keep')
  }
  return
 }
 if(a==='preview-structured'&&place==='adult'){
  invalidate()
  const payload={role:'adult',course:adultCourse,chapters:adultChapters.slice(),minutes:Number($('#adultMin')?.value)||adultMinutes,count:Number($('#adultCount')?.value)||adultCount,style:$('#adultStyle')?.value||adultStyle,independent:Boolean($('#adultIndep')?.checked),review:Boolean($('#adultReview')?.checked)}
  const data=await requestVoice('preview',payload)
  if(!data)return
  draftPlan=data
  $('#reply').innerHTML='<div class="soft drawer"><h3>Check your plan</h3>'+describe(data.value)+'<p>Numbers in brackets are remaining items assigned per chapter. Timings are suggestions. Confirming never alters student scores or notes.</p><button class="primary" data-v="confirm">I’m the adult · Confirm plan</button></div>'
  $('#reply').scrollIntoView({block:'nearest'})
  return
 }
 if(a==='retry-ask'){
  const adult=place==='adult'
  const text=$('#utterance')?.value||(lastVoiceArgs?.text||adultDraftText||'')
  const payload=adult?(lastVoiceArgs?.chapters?{role:'adult',...lastVoiceArgs}:{role:'adult',course:adultCourse||s.course,text}):{text,course:s.course}
  const data=await requestVoice(adult?'preview':'study',payload)
  if(!data)return
  if(!adult)return studyResponse(data)
  draftPlan=data
  $('#reply').innerHTML='<div class="soft drawer"><h3>Check your plan</h3>'+describe(data.value)+'<p>Numbers in brackets are remaining items assigned per chapter. Timings are suggestions. Confirming never alters student scores or notes.</p><button class="primary" data-v="confirm">I’m the adult · Confirm plan</button></div>'
  $('#reply').scrollIntoView({block:'nearest'})
  return
 }
 if(a==='finish'){finish();return}
 if(mic)return
 if(a==='record'){liveConsentOpen=false;if(place==='adult')renderLiveUI('idle');invalidate();return record(false)}
 if(a==='send'&&buffer){
  $('#recorded audio')?.pause()
  const id=turn
  const data=await requestVoice('listen')
  if(id!==turn)return
  buffer=null;$('#recorded').replaceChildren();micButtons('idle')
  if(data){$('#utterance').value=data.transcript;if(place==='adult')adultDraftText=data.transcript;statusVoice('Check these words. Edit them before continuing.');$('#utterance').focus()}
  return
 }
 if(buffer)return
 if(a==='sample'||a==='example'){
  invalidate()
  const txt=a==='example'
   ?(adultCourse==='c12'?'10 minutes matrices, 5 minutes determinants, visual example then 2 no-hint questions, optional tomorrow review':'10 minutes probability, 5 minutes grouped mean, visual example then two no-hint questions, optional tomorrow review')
   :'Teach me '+labelForTopic(b.dataset.topic)
  $('#utterance').value=txt
  if(place==='adult')adultDraftText=txt
  return
 }
 if(a==='ask'){
  invalidate()
  const adult=place==='adult'
  const text=$('#utterance').value
  if(adult)adultDraftText=text
  const payload=adult?{role:'adult',course:adultCourse||s.course,text}:{course:s.course,text}
  const data=await requestVoice(adult?'preview':'study',payload)
  if(!data)return
  if(!adult)return studyResponse(data)
  draftPlan=data
  $('#reply').innerHTML='<div class="soft drawer"><h3>Check your plan</h3>'+describe(data.value)+'<p>Numbers in brackets are remaining items assigned per chapter. Timings are suggestions. Confirming never alters student scores or notes.</p><button class="primary" data-v="confirm">I’m the adult · Confirm plan</button></div>'
  $('#reply').scrollIntoView({block:'nearest'})
 }
 if(['confirm','undo','reset'].includes(a)&&place==='adult'){
  if(a==='confirm'&&!draftPlan)return
  const data=await requestVoice(a,{role:'adult',...(a==='confirm'?{approved:true,token:draftPlan.token}:{version:s.plan.version})})
  if(data){s.plan=data;change('adult');statusVoice('Plan updated. Your scores have not changed.','cheer')}
 }
 if(a==='go'||a==='topic'){
  const next=a==='go'?coachTopic:b.dataset.topic
  if(next===s.topic){change('home');play();return}
  topic.value=next;topic.onchange()
 }
 if(a==='clip'||a==='speak'){
  stopPlayer()
  await audioResponse(await requestVoice(a,{line:a==='speak'?latestLine:b.dataset.line,...(a==='speak'?{consent:true}:{})}))
 }
 if(player&&(a==='pause'||a==='replay')){
  if(a==='replay')player.currentTime=0
  if(a==='pause'&&!player.paused){player.pause();b.textContent='Resume'}
  else{player.play().catch(()=>{});$('[data-v=pause]').textContent='Pause'}
 }
})
document.addEventListener('visibilitychange',()=>{
 if(document.hidden){
  if(place==='call'){teardownLive(true,true);resetCallState();updateCallUI();updateCallSheet()}
  else teardownLive(true,true)
  stopVoice()
 }
})
window.addEventListener('pagehide',()=>{
 if(place==='call'){teardownLive(true,true);resetCallState()}
 else teardownLive(true,true)
 stopVoice()
})
document.addEventListener('toggle',e=>{if(e.target.id==='micPanel'&&!e.target.open)stopVoice()},true)
run('state')
