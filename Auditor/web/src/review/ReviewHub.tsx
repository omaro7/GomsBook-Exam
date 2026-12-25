import {useState} from 'react';
import {useLearner} from '../learner/Account';
import {favorite,cardRecord} from '../learner/client';
import {useCatalog} from '../flashcards/catalog';
import {questionRows,cardRows} from './engine';
import type {ReviewMode} from './engine';
import './review.css';
const subjects=['전체 과목','감리 및 사업관리','소프트웨어 공학','데이터베이스','시스템 구조','보안'];
const modes:{id:ReviewMode;label:string}[]=[{id:'questions',label:'즐겨찾기 문제'},{id:'cards',label:'즐겨찾기 카드'},{id:'wrong',label:'오답노트'},{id:'unanswered',label:'시험 미응답'},{id:'hard',label:'어려운 카드'}];
export default function ReviewHub({initialMode,initialCategory="전체 과목",onHome,onQuestions,onCards}:{initialMode:ReviewMode;initialCategory?:string;onHome:()=>void;onQuestions:(ids:string[],mode:ReviewMode)=>void;onCards:(ids:string[],mode:ReviewMode)=>void}){
 const catalog=useCatalog(),cards=catalog.cards;
 const [mode,setMode]=useState(initialMode),[category,setCategory]=useState(initialCategory),[year,setYear]=useState(2026),[selected,setSelected]=useState<string[]>([]),[error,setError]=useState('');
 const learner=useLearner(),samples=learner.questions,study=learner.saved.study,ratings=learner.saved.cards,exam=learner.saved.exam??{};
 const [busy,setBusy]=useState(false);
 const isCard=mode==='cards'||mode==='hard',isFavorite=mode==='questions'||mode==='cards';
 const questions=questionRows(samples,study,exam,mode,category,year),flash=cardRows(cards,ratings,mode,category,year);
 const rows=isCard?flash.map(c=>({id:c.id,title:c.term,desc:`관련 문제 ${c.questionNo}번`,category:c.category})):questions.map(q=>({id:q.questionId,title:`${q.questionNo}번. ${q.question}`,desc:mode==='unanswered'?'최근 제출 시험 · 미응답':mode==='wrong'?[study.records[q.questionId]?.correct===false?'공부 오답':'',exam[q.questionId]?.choice!=null&&exam[q.questionId]?.correct===false?'시험 오답':''].filter(Boolean).join(' · '):'저장한 문제',category:q.category}));
 const ids=rows.map(r=>r.id),chosen=ids.filter(id=>selected.includes(id));
 const launch=(list:string[])=>{if(list.length)(isCard?onCards:onQuestions)(list,mode)};
 async function remove(list:string[]){if(!list.length||!isFavorite||busy)return;setBusy(true);setError('');try{for(const id of list){if(isCard)await cardRecord(id,{favorite:false});else{const q=samples.find(x=>x.questionId===id);if(q)await favorite(q,false)}}setSelected(old=>old.filter(id=>!list.includes(id)))}catch(e){setError(String(e))}finally{try{await learner.refresh()}catch(e){setError(String(e))}setBusy(false)}}
 return <section className="review-shell"><div className="review-head"><div><small>2026 A형 · 계정 학습 기록</small><h1>즐겨찾기 및 복습</h1></div><button onClick={onHome}>홈</button></div><p className="review-muted">공개된 DB 문항 및 카드의 계정별 기록입니다. 제출된 모의고사의 최신 결과를 포함합니다.</p>
 <div className="review-tabs" role="group" aria-label="복습 유형">{modes.map(m=><button key={m.id} aria-pressed={mode===m.id} onClick={()=>{setMode(m.id);setSelected([])}}>{m.label}<small>{m.id==='cards'||m.id==='hard'?cardRows(cards,ratings,m.id,category,year).length:questionRows(samples,study,exam,m.id,category,year).length}</small></button>)}</div>
 <div className="review-panel"><div className="review-filters"><label>시험연도<select value={year} onChange={e=>{setYear(Number(e.target.value));setSelected([])}}>{[...new Set([2026,...cards.map(c=>c.year)])].sort((a,b)=>b-a).map(y=><option key={y} value={y}>{y}년</option>)}</select></label><label>과목<select value={category} onChange={e=>{setCategory(e.target.value);setSelected([])}}>{subjects.map(s=><option key={s}>{s}</option>)}</select></label></div><div className="review-row"><h2>{modes.find(m=>m.id===mode)?.label} ({rows.length})</h2>{rows.length>0&&<label className="review-check"><input type="checkbox" checked={chosen.length===ids.length} onChange={e=>setSelected(e.target.checked?ids:[])}/> 전체 선택</label>}</div>
 {error&&<p role="alert">{error}</p>}{isCard&&catalog.loading&&<p>카드 조회 중...</p>}{isCard&&catalog.error&&<p role="alert">{catalog.error} <button onClick={catalog.retry}>재조회</button></p>}{!rows.length?<div className="review-empty"><strong>복습할 항목이 없습니다.</strong><p>문제를 저장하거나 학습 및 시험을 완료하면 기록이 표시됩니다.</p></div>:<><div className="review-items">{rows.map(r=><article key={r.id} className="review-item"><label className="review-check"><input type="checkbox" aria-label={`${r.title} 선택`} checked={selected.includes(r.id)} onChange={e=>setSelected(old=>e.target.checked?[...new Set([...old,r.id])]:old.filter(x=>x!==r.id))}/></label><div className="review-copy"><small>{r.category} · {r.desc}</small><strong>{r.title}</strong><div className="review-links"><button onClick={()=>launch([r.id])}>다시 학습</button>{isFavorite&&<button onClick={()=>remove([r.id])}>즐겨찾기 해제</button>}</div></div></article>)}</div><div className="review-actions"><button className="review-primary" onClick={()=>launch(chosen.length?chosen:ids)}>{chosen.length?`선택 ${chosen.length}개`:`전체 ${ids.length}개`} 복습 시작</button>{isFavorite&&<button disabled={busy||!chosen.length} onClick={()=>remove(chosen)}>선택 해제 ({chosen.length})</button>}</div></>}</div>
 <p className="review-muted">오답노트는 공부와 시험의 최신 오답을 통합합니다. 시험 미응답은 별도 표시합니다.</p></section>;
}
