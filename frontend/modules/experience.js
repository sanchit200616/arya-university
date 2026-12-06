/* Public experience enhancements. No transcript persistence or automatic microphone access. */
function enhanceExperience(){
 const form=document.getElementById('chatForm');
 if(form && !document.getElementById('voiceTools')){
  const tools=document.createElement('div');tools.id='voiceTools';tools.className='experience-tools';
  const status=document.createElement('span');status.setAttribute('role','status');
  const button=(label,action)=>{const b=document.createElement('button');b.type='button';b.className='btn';b.textContent=label;b.onclick=action;tools.append(b);return b;};
  const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  let recognition;
  const mic=button('Speak',()=>{
   if(recognition){recognition.abort();recognition=null;return;}
   if(!confirm('Your browser may send audio to its speech provider. Use fictional information only. Continue?'))return;
   const r=new Recognition();recognition=r;r.lang=({hi:'hi-IN',hinglish:'hi-IN',es:'es-ES',fr:'fr-FR',ar:'ar-SA',zh:'zh-CN',de:'de-DE',ja:'ja-JP'})[document.getElementById('chatLanguage').value]||'en-IN';
   r.onresult=e=>{const input=document.getElementById('chatInput');if(input)input.value=e.results[0][0].transcript;};
   r.onerror=()=>{status.textContent='Speech unavailable; please type.';};r.onend=()=>{recognition=null;mic.textContent='Speak';};
   try{r.start();mic.textContent='Stop microphone';}catch{recognition=null;status.textContent='Microphone unavailable.';}
  });mic.disabled=!Recognition;
  window.addEventListener('hashchange',()=>{recognition?.abort();window.speechSynthesis?.cancel();},{once:true});
  const read=button('Read last answer',()=>{const p=document.querySelector('#chat .bubble.assistant:last-child p');if(!p)return;const u=new SpeechSynthesisUtterance(p.textContent);u.lang=document.documentElement.lang;const voice=speechSynthesis.getVoices().find(v=>v.localService&&v.lang.startsWith(u.lang));if(!voice){status.textContent='No local voice available.';return;}u.voice=voice;speechSynthesis.cancel();speechSynthesis.speak(u);});read.disabled=!window.speechSynthesis;
  button('Stop reading',()=>window.speechSynthesis?.cancel());tools.append(status);form.after(tools);
 }
 if(/^#\/?programmes\/?$/.test(location.hash)&&!document.getElementById('interestFinder')){
  const target = app.querySelector('#programmes');
if (!target) return;
  const panel=document.createElement('section');panel.id='interestFinder';panel.className='card experience-panel';panel.innerHTML='<h2>Find your academic pathway</h2><p>Explore by interest, then check official demo eligibility. Do not enter personal information.</p><form><label>Academic interest <input required minlength="2" maxlength="160" placeholder="e.g. software engineering"></label><button class="btn primary">Find programmes</button></form><div role="status"></div>';
  target.before(panel);panel.querySelector('form').onsubmit=async e=>{e.preventDefault();const out=panel.querySelector('[role=status]');out.textContent='Searching…';try{const r=await api('/discovery/recommendations',{method:'POST',body:JSON.stringify({interest:panel.querySelector('input').value})});out.replaceChildren();for(const p of r.recommendations){const a=document.createElement('a');a.href='#/programme/'+p.id;a.textContent=p.name+' — '+p.school;const line=document.createElement('p');line.append(a);out.append(line);}if(!r.recommendations.length)out.textContent='No matching programmes. Try another interest.';}catch{out.textContent='Recommendations unavailable.';}};
 }
}
new MutationObserver(enhanceExperience).observe(app,{childList:true,subtree:true});enhanceExperience();
if('serviceWorker' in navigator && window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});
