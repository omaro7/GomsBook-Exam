import {useState} from 'react';
import {useLearner} from '../learner/Account';
import {calendar,queues} from './engine';
import './repetition.css';
export default function TodayReview({onCards,onQuestions}:{onCards:(ids:string[])=>void;onQuestions:(ids:string[])=>void}){
 const learner=useLearner(),plan=learner.plan, q=queues(plan);const [expanded,setExpanded]=useState(false),[err,setErr]=useState(''),[busy,setBusy]=useState(false);
 const reload=async()=>{setBusy(true);setErr('');try{await learner.refresh()}catch(e){setErr(String(e))}finally{setBusy(false)}};
 return <section className="sr-panel" aria-labelledby="sr-title"><div className="sr-head"><div><small>개인 맞춤 반복학습 · 한국시간</small><h2 id="sr-title">오늘의 복습</h2><small>{plan.today}</small></div><button disabled={busy} onClick={()=>void reload()}>새로 조회</button></div>{err&&<p role="alert">{err}</p>}<div className="sr-grid">{[{label:'복습 예정·연체',ids:q.due,action:onCards},{label:'새 카드',ids:q.fresh,action:onCards},{label:'오답 문제',ids:q.wrong,action:onQuestions}].map(x=><div key={x.label}><small>{x.label}</small><strong>{x.ids.length}</strong><button disabled={!x.ids.length||busy} onClick={()=>x.action(x.ids)}>학습 시작</button></div>)}</div><p className="sr-note">복습 예정일이 지난 카드부터 먼저 학습합니다. 오답은 최신 공부 결과 기준입니다.</p><button aria-expanded={expanded} onClick={()=>setExpanded(v=>!v)}>{expanded?'복습 일정 닫기':'향후 30일 복습 일정 보기'}</button>{expanded&&<><div className="sr-calendar">{calendar(plan).map(d=><div key={d.day} className={d.count?'has-due':''}><small>{d.day.slice(5).replace('-','/')}</small><strong>{d.count}</strong></div>)}</div><small>오늘 복습 대상은 위 목록에 별도 표시됩니다. 향후 일정은 현재 평가 기준이며 변경될 수 있습니다.</small></>}</section>
}
