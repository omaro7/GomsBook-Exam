(()=>{
 const defaults={theme:'system',size:'normal',motion:true,swipe:true}
 const root=document.documentElement,media=matchMedia('(prefers-color-scheme: dark)')
 let saved=defaults,preview=defaults,dialog,form,saving=false
 function apply(value){
   preview=value
   root.dataset.theme=value.theme==='system'?(media.matches?'dark':'light'):value.theme
   root.dataset.size=value.size
   root.dataset.motion=value.motion?'on':'off'
   root.dataset.swipe=value.swipe?'on':'off'
 }
 apply(defaults)
 media.addEventListener('change',()=>apply(preview))
 window.addEventListener('display-profile',event=>{
   saved={...defaults,...event.detail}
   if(!dialog?.open)apply(saved)
 })
 function init(){
   dialog=document.createElement('dialog')
   dialog.id='displayDialog'
   dialog.setAttribute('aria-labelledby','displayHeading')
   dialog.innerHTML='<form><h2 id="displayHeading">화면 설정</h2>'+
   '<fieldset><legend>화면 모드</legend>'+options('theme',{system:'기기 설정',light:'밝게',dark:'어둡게'})+'</fieldset>'+
   '<fieldset><legend>글자 크기</legend>'+options('size',{normal:'기본',large:'크게',larger:'더 크게'})+'</fieldset>'+
   '<div class="demo">감리사 기출문제 학습<br><small>문제 이미지는 눌러서 확대하세요.</small></div>'+
   '<label class="toggle">좌우로 밀어 문제 이동<input type="checkbox" name="swipe"></label>'+
   '<label class="toggle">화면 전환 효과<input type="checkbox" name="motion"></label>'+
   '<p role="status"></p><div class="displayActions"><button type="button">취소</button><button type="submit">저장</button></div></form>'
   document.body.append(dialog)
   form=dialog.querySelector('form')
   form.querySelector('button').onclick=()=>dialog.close()
   dialog.oncancel=e=>{if(saving)e.preventDefault()}
   dialog.onclose=()=>apply(saved)
   form.onchange=()=>apply(values())
   form.onsubmit=save
 }
 function options(name,items){
   return Object.entries(items).map(([key,title])=>'<label><input type="radio" name="'+name+'" value="'+key+'"><span>'+title+'</span></label>').join('')
 }
 function values(){
   const fields=form.elements
   return {theme:fields.theme.value,size:fields.size.value,swipe:fields.swipe.checked,motion:fields.motion.checked}
 }
 let account=''
 document.addEventListener('click',e=>{
   const trigger=e.target.closest('[data-display]')
   if(!trigger)return
   if(!dialog)init()
   account=trigger.dataset.user||''
   for(const [key,val] of Object.entries(saved)){
     if(typeof val==='boolean')form.elements[key].checked=val
     else form.elements[key].value=val
   }
   form.querySelector('p').textContent=account?'계정에 저장되어 다른 기기에서도 적용됩니다.':'로그인 전에는 이 페이지에서만 적용됩니다.'
   dialog.showModal()
 })
 async function save(e){
   e.preventDefault()
   if(saving)return
   const value=values()
   saving=true;form.inert=true
   try{
     if(account){
       const r=await fetch('/auditor/api/v1/learner/practice',{method:'POST',headers:{'Content-Type':'application/json','X-Learner-Request':'1','X-Learner-Account':account},body:JSON.stringify({action:'display',...value})})
       if(!r.ok)throw Error()
     }
     saved=value;apply(saved);dialog.close()
   }catch{form.querySelector('p').textContent='저장 실패 · 로그인 상태를 확인하고 다시 시도하세요.'}
   finally{saving=false;form.inert=false}
 }
})()
