import {useEffect,useState} from 'react'
import {request} from './learner/client'
import './dashboard.css'
type Profile={years:number[];display?:object;now:number;reviews:Record<string,{due:number}>;latest:Record<string,{subject:string;correct:boolean;choices:number[];attempted?:boolean}>,stars:object,notes?:object,last?:string,active?:{year:number}}
export default function Dashboard(){
 const [p,set]=useState<Profile>(),[failed,fail]=useState(false)
 useEffect(()=>{const load=()=>request<Profile>('/practice','POST',{action:'sync'}).then(v=>{set(v);fail(false);window.dispatchEvent(new CustomEvent("display-profile",{detail:v.display||{}}))}).catch(()=>fail(true))
 void load();window.addEventListener('pageshow',load);return()=>window.removeEventListener('pageshow',load)},[])
 const rows=Object.values(p?.latest||{}),done=rows.filter(r=>r.attempted??r.choices.length>0).length
 const total=(p?.years||[]).reduce((n,y)=>n+(y<2010?100:120),0)
 const items=[['미풀이',total-done,'new'],['오답노트',rows.filter(r=>!r.correct).length,'wrong'],['즐겨찾기',Object.keys(p?.stars||{}).length,'stars'],['암기노트',Object.keys(p?.notes||{}).length,'notes']]
 const pct=total?100*done/total:0
 const due=Object.values(p?.reviews||{}).filter(r=>r.due<=Number(p?.now)).length
 const groups=new Map<string,number[]>()
 for(const r of rows){const g=groups.get(r.subject)||[0,0];g[0]+=Number(r.correct);g[1]++;groups.set(r.subject,g)}
 const icons=['M5 3h14v18H5z M9 8h6 M9 12h6 M9 16h3','M12 3a9 9 0 1 0 .01 0 M9 9l6 6 M15 9l-6 6','M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z','M14 4H4v16h16V10 M9 15l1-4 9-9 3 3-9 9z']
 return <section className="personal">
 <div className="today"><div><small>정보시스템감리사　 /　 2004–2026</small>
 <h1>{p?.active?p.active.year+'년 모의고사 진행 중':p?.last?'이어서 학습하세요':'기출문제 학습'}</h1>
 <p>{failed?'기록 조회 실패 · 새로고침하세요':p?'풀이 완료 '+done.toLocaleString()+' / '+total.toLocaleString()+'문항':'학습 기록 확인 중…'}</p>
 <a href="/practice/?mode=resume">{p?.active?'시험 계속하기':p?.last?p.last.replace('-','년 ')+'번 이어풀기':'2026년 1번부터 풀기'}　→</a></div>
 <div className="dial" style={{background:'conic-gradient(#58eac6 '+pct+'%,#ffffff32 0)'}}><div><b>{p?Number(pct.toFixed(pct>0&&pct<0.1||pct>99.9&&pct<100?2:1))+'%':'–'}</b><small>학습 진도</small></div></div></div>
   <div className="groupHead"><h2>감리 및 사업관리</h2><a href="/auditor/theory/">이론 · 예상문제 →</a></div>
 <div className="links"><a href="/auditor/theory/#calculations">CPM · PERT · EVM 계산 심화 →</a></div>
 <div className="groupHead"><h2>소프트웨어공학</h2><a href="/auditor/theory/software-engineering/">이론 · 예상문제 →</a></div>
 <div className="groupHead"><h2>데이터베이스</h2><a href="/auditor/theory/database/">이론 · 예상문제 →</a></div>
 <div className="groupHead"><h2>시스템구조</h2><a href="/auditor/theory/system-architecture/">이론 · 예상문제 →</a></div>
 <div className="groupHead"><h2>보안</h2><a href="/auditor/theory/security/">이론 · 예상문제 →</a></div>
 <h2>내 문제은행</h2>
 <div className="tiles">{items.map(([label,value,mode],i)=><a key={mode} href={'/practice/?mode='+mode}><svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true"><path d={icons[i]}/></svg><span>{label}</span><strong>{p?value.toLocaleString():'–'}</strong></a>)}</div>
 {!p?.active&&<div className="focusLinks"><a href="/practice/?mode=repeat">오답 반복 <b>{p?due:'–'}문항</b> →</a><a href="/practice/?mode=weak">취약 과목 집중　→</a></div>}
 <div className="groupHead"><h2>과목별 정답률</h2><a href="/practice/?mode=stats">학습 통계 →</a></div>
 <div className="rates">{!groups.size?<span>첫 문제를 풀면 과목별 결과가 표시됩니다.</span>:[...groups].map(([name,[ok,total]])=><div key={name}><span>{name}</span><progress aria-label={name} max={total} value={ok}/><b>{Math.round(ok*100/total)}%</b></div>)}</div>
 <div className="links"><a href="/practice/">연도별 학습</a><a href="/practice/?mode=setup">모의고사</a><button data-install="">앱 설치</button></div>
 <small>미응답은 미풀이 수에 포함됩니다.</small></section>
}
