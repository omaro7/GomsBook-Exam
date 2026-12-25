import {emptyPlan,type Plan} from '../repetition/engine';
import {createContext,useContext,useEffect,useRef,useState,type ReactNode} from 'react';
import {request,setAccount,loadQuestions,loadRecords,loadRepetition,type Question,type Saved} from './client';
import './account.css';
const empty:Saved={study:{favorites:[],records:{}},cards:{},history:{events:[],truncated:false}};
const Context=createContext<{questions:Question[];saved:Saved;plan:Plan;refresh:(reloadQuestions?:boolean)=>Promise<void>;username:string;logout:()=>Promise<void>}|null>(null);
export function useLearner(){const c=useContext(Context);if(!c)throw Error('학습자 세션 없음');return c;}
export default function Account({children}:{children:ReactNode}){
 const [user,setUser]=useState(''),[ready,setReady]=useState(false),[loaded,setLoaded]=useState(false),[questions,setQuestions]=useState<Question[]>([]),[saved,setSaved]=useState<Saved>(empty),[plan,setPlan]=useState<Plan>(emptyPlan),[error,setError]=useState(''),[name,setName]=useState(''),[password,setPassword]=useState(''),[register,setRegister]=useState(false),[busy,setBusy]=useState(false);
 const generation=useRef(0);
 useEffect(()=>{request<{username:string}>('/auth/me').then(x=>{setAccount(x.username);setUser(x.username)}).catch(()=>{}).finally(()=>setReady(true))},[]);
 const refresh=async(reloadQuestions=false)=>{const g=generation.current;const [data,p,q]=await Promise.all([loadRecords(),loadRepetition(),reloadQuestions?loadQuestions():Promise.resolve(null)]);if(g===generation.current){setSaved(data);setPlan(p);if(q)setQuestions(q.items)}};
 const fetchAll=async()=>{const g=generation.current;setLoaded(false);setError('');try{const [q,r,p]=await Promise.all([loadQuestions(),loadRecords(),loadRepetition()]);if(g===generation.current){setQuestions(q.items);setSaved(r);setPlan(p);setLoaded(true)}}catch(e){if(g===generation.current)setError(String(e))}};
 useEffect(()=>{if(user)void fetchAll()},[user]);
 const logout=async()=>{try{await request('/auth/logout','POST');generation.current++;setAccount('');window.dispatchEvent(new CustomEvent("display-profile",{detail:{}}));setUser('');setLoaded(false);setQuestions([]);setSaved(empty);setPlan(emptyPlan);setError('');setPassword('')}catch(e){setError(String(e));throw e}};
 async function submit(){if(busy)return;setBusy(true);setError('');try{if(register){await request('/auth/register','POST',{username:name,password});setRegister(false);setError('가입 완료. 로그인하세요.')}else{const x=await request<{username:string}>('/auth/login','POST',{username:name,password});generation.current++;setAccount(x.username);setUser(x.username)}setPassword('')}catch(e){setError(String(e))}finally{setBusy(false)}}
 if(!ready)return <main className="account-panel">세션 확인 중...</main>;
 if(!user)return <main className="account-panel"><a href="/auditor/" className="logo"><span className="mark">G</span>GomsBook EXAM</a><h1>정보시스템 감리사</h1><p>계정으로 학습 기록을 저장하고 다른 기기에서 이어서 학습하세요.</p><p><a href="/practice/">공개 기출문제 바로 풀기 →</a></p><h2>{register?'회원가입':'로그인'}</h2><form onSubmit={e=>{e.preventDefault();void submit()}}><label>아이디<input autoComplete="username" value={name} required onChange={e=>setName(e.target.value)}/></label><label>비밀번호<input type="password" autoComplete={register?'new-password':'current-password'} required minLength={register?12:1} value={password} onChange={e=>setPassword(e.target.value)}/></label>{register&&<small>영문·숫자·_.- 4~64자 / 비밀번호 12자 이상</small>}<button className="study-primary" disabled={busy}>{register?'회원가입':'로그인'}</button></form>{error&&<p role="status">{error}</p>}<button className="study-link" onClick={()=>{setRegister(v=>!v);setError('')}}>{register?'로그인으로 돌아가기':'회원가입'}</button><a href="/auditor/admin/">관리자 사이트</a></main>;
 if(!loaded)return <main className="account-panel"><h2>학습 데이터 조회</h2>{error?<><p role="alert">{error}</p><button onClick={()=>void fetchAll()}>다시 조회</button></>:<p>공개 문제 및 학습 기록 조회 중...</p>}<button onClick={()=>void logout().catch(()=>{})}>로그아웃</button></main>;
 return <Context.Provider value={{questions,saved,plan,refresh,username:user,logout}}>{children}{error&&<p role="alert">{error}</p>}</Context.Provider>;
}
