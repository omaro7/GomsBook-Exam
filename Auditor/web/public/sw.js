self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()))
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()))
self.addEventListener('fetch',event=>{
 const url=new URL(event.request.url)
 if(event.request.mode==='navigate'&&['/auditor/','/practice/'].includes(url.pathname))
 event.respondWith(fetch(event.request).catch(()=>new Response('<meta charset="utf-8"><meta name="viewport" content="width=device-width"><h2>감리사 학습</h2><p>서버에 연결할 수 없습니다. 연결을 확인하고 다시 시도하세요.</p><button onclick="location.reload()">다시 시도</button>',{headers:{'Content-Type':'text/html;charset=utf-8'}})))
})