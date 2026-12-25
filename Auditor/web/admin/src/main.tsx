import {useEffect,useState} from 'react';
import type {FormEvent} from 'react';
import {createRoot} from 'react-dom/client';
import Issues from './Issues';
import Catalog from './Catalog';
import Extraction from './Extraction';
import QuestionBank from './QuestionBank';
import Knowledge from './Knowledge';
import FlashcardAdmin from './FlashcardAdmin';
import Publishing from './Publishing';
import {request} from './client';
import '../../src/style.css';
import './admin.css';
import './workspace.css';
import './controls.css';
const auth='/auditor/api/v1/admin/auth';
type User={username:string};
function App(){
 const [user,setUser]=useState<User|null>(null),[ready,setReady]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[page,setPage]=useState('dashboard');
 const [status,setStatus]=useState<Record<string,string>|null>(null);
 useEffect(()=>{const expired=()=>{setUser(null);setError('세션이 만료되었습니다. 다시 로그인하세요.');};window.addEventListener('admin-session-expired',expired);request<User>(`${auth}/me`,undefined,false).then(setUser).catch(()=>{}).finally(()=>setReady(true));return()=>window.removeEventListener('admin-session-expired',expired);},[]);
 useEffect(()=>{if(user&&page==='dashboard')request<Record<string,string>>('/auditor/api/v1/system/status').then(setStatus).catch(e=>setError(String(e)));},[user,page]);
 async function login(e:FormEvent<HTMLFormElement>){e.preventDefault();const data=new FormData(e.currentTarget);setBusy(true);setError('');try{setUser(await request<User>(`${auth}/login`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:data.get('username'),password:data.get('password')})},false));setPage('dashboard');}catch(e){setError(String(e));}finally{setBusy(false);}}
 async function logout(){setBusy(true);setError('');try{await request(`${auth}/logout`,{method:'POST'});setUser(null);setStatus(null);}catch(e){setError(String(e));}finally{setBusy(false);}}
 if(!ready)return <main>인증 상태 확인 중...</main>;
 if(!user)return <main className="login-shell"><article className="login-card"><p className="eyebrow">GOMSBOOK / EXAM</p><h1>Auditor 관리자 로그인</h1><form className="admin-form" onSubmit={login}><label>관리자 ID<input name="username" autoComplete="username" maxLength={64} required/></label><label>비밀번호<input name="password" type="password" autoComplete="current-password" maxLength={256} required/></label><button className="primary" disabled={busy}>{busy?'로그인 중':'로그인'}</button></form>{error&&<p role="alert" className="extract-error">{error}</p>}<a href="/auditor/">학습 사이트로 이동</a></article></main>;
 return <><header className="admin-header"><div className="identity"><b aria-hidden="true">G</b><h1>GomsBook <span>EXAM</span></h1><small>Auditor Admin</small></div><div className="account"><span>{user.username} · v0.10.0</span><button disabled={busy} onClick={()=>void logout()}>로그아웃</button></div></header><div className="admin-layout"><nav aria-label="관리 메뉴"><button aria-current={page==='dashboard'?'page':undefined} onClick={()=>{if(!['catalog','manual','file','review','bank','generateKnowledge','reviewKnowledge','terms','flashcards'].includes(page)||window.confirm('저장하지 않은 입력은 사라집니다. 이동하시겠습니까?'))setPage('dashboard');}}>대시보드</button><span className="nav-label">문제 관리</span>{([['catalog','문항 통합 조회'],['manual','직접 등록'],['file','일괄 등록'],['review','추출 및 검토'],['bank','문제은행']] as const).map(([id,label])=><button key={id} aria-current={page===id?'page':undefined} onClick={()=>{if(page===id||!['catalog','manual','file','review','bank','generateKnowledge','reviewKnowledge','terms','flashcards'].includes(page)||window.confirm('메뉴를 이동하면 저장하지 않은 입력은 사라집니다. 이동하시겠습니까?'))setPage(id);}}>{label}</button>)}<span className="nav-label">AI 지식 관리</span>{([['issues','문항 오류 신고'],['generateKnowledge','AI 해설 생성'],['reviewKnowledge','해설 검토 및 승인'],['terms','전문용어 사전']] as const).map(([id,label])=><button key={id} aria-current={page===id?'page':undefined} onClick={()=>{if(page===id||window.confirm('메뉴 이동 시 미저장 입력은 사라집니다.'))setPage(id);}}>{label}</button>)}<span className="nav-label">암기카드 관리</span><button aria-current={page==='flashcards'?'page':undefined} onClick={()=>{if(page==='flashcards'||window.confirm('메뉴 이동 시 미저장 입력은 사라집니다.'))setPage('flashcards')}}>암기카드 등록 및 관리</button><span className="nav-label">PDF 발행</span><button aria-current={page==='publishing'?'page':undefined} onClick={()=>{if(page==='publishing'||window.confirm('메뉴 이동 시 미저장 입력은 사라집니다.'))setPage('publishing')}}>문제집 및 해설집</button><a href="/auditor/">학습 사이트</a></nav><main className="admin-main">{error&&<p role="alert" className="extract-error">{error}</p>}<div hidden={page!=='dashboard'}><h2>운영 상태</h2><div className="cards">{['api','database','worker'].map(key=><article key={key}><strong>{key}</strong><span>{status?.[key]??'확인 중'}</span></article>)}</div><p>문제 등록 및 검토 메뉴에서 원본을 업로드하거나 직접 입력할 수 있습니다.</p></div>{(['manual','file','review'] as const).map(mode=><div key={mode} hidden={page!==mode}>{page===mode&&<Extraction mode={mode}/>}</div>)}{page==='catalog'&&<Catalog/>}{page==='bank'&&<QuestionBank/>}{page==='issues'&&<Issues/>}{['generateKnowledge','reviewKnowledge','terms'].includes(page)&&<Knowledge key={page} mode={page}/>}{page==='flashcards'&&<FlashcardAdmin/>}{page==='publishing'&&<Publishing/>}</main></div></>;
}
createRoot(document.getElementById('root')!).render(<App/>);
