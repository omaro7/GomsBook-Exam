export async function request<T>(url:string,init?:RequestInit, notify=true):Promise<T>{
 const headers=new Headers(init?.headers); if(init?.method && !['GET','HEAD'].includes(init.method.toUpperCase())) headers.set('X-Admin-Request','1');
 const r=await fetch(url,{...init,headers,credentials:'same-origin',cache:'no-store'});
 if(r.status===401 && notify) window.dispatchEvent(new Event('admin-session-expired'));
 if(!r.ok){const e=await r.json().catch(()=>({detail:`HTTP ${r.status}`}));throw new Error(typeof e.detail==='string'?e.detail:JSON.stringify(e.detail));}
 return r.json();
}
