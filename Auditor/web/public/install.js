if('serviceWorker' in navigator && location.port!=='18081')navigator.serviceWorker.register('/sw.js').catch(()=>{})
let installEvent
window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();installEvent=event})
document.addEventListener('click',async event=>{
 if(!event.target.closest('[data-install]'))return
 if(installEvent){await installEvent.prompt();installEvent=null;return}
 alert('아이폰은 Safari 공유 메뉴에서 홈 화면에 추가를 선택하세요. 안드로이드는 Chrome 메뉴에서 앱 설치 또는 홈 화면에 추가를 선택하세요. 휴대폰에서 서버에 접속할 수 있는 HTTPS 주소가 필요합니다.')
})