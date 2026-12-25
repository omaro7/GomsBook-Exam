import {useLearner} from '../learner/Account';
import {cardRecord} from '../learner/client';
import {useRef,useState} from 'react';
import {useCatalog} from './catalog';
import {move,selectCards,tally,updateRecord} from './engine';
import type {Card,Filter,Rating,Records} from './engine';
import './flashcards.css';
import '../repetition/repetition.css';
const filters:{id:Filter;label:string}[]=[{id:'all',label:'전체'},{id:'new',label:'미평가'},{id:'hard',label:'어려움'},{id:'favorite',label:'즐겨찾기'}];
const ratings:{id:Rating;label:string;desc:string}[]=[{id:'hard',label:'어려움',desc:'다시 학습'},{id:'normal',label:'보통',desc:'조금 익숙함'},{id:'easy',label:'쉬움',desc:'잘 기억함'}];
type Props={onHome:()=>void;initialIds?:string[]};
export default function Flashcards(props:Props){const catalog=useCatalog();if(catalog.loading)return <section className="fc-panel">암기카드 조회 중...</section>;if(catalog.error)return <section className="fc-panel"><p role="alert">{catalog.error}</p><button onClick={catalog.retry}>다시 조회</button><button onClick={props.onHome}>돌아가기</button></section>;return <CardSession {...props} cards={catalog.cards}/>;}
function CardSession({onHome,initialIds,cards}:Props&{cards:Card[]}){
 const years=[...new Set(cards.map(c=>c.year))].sort((a,b)=>b-a);const [year,setYear]=useState(cards.find(c=>initialIds?.includes(c.id))?.year??years[0]??2026);const categories=['전체 과목',...new Set(cards.filter(c=>c.year===year).map(c=>c.category))];
 const learner=useLearner(),records=learner.saved.cards;
 const [error,setError]=useState(''),[busy,setBusy]=useState(false);
 const [category,setCategory]=useState('전체 과목');const [filter,setFilter]=useState<Filter>('all');
 const [deck,setDeck]=useState<Card[]>(()=>initialIds?initialIds.flatMap(id=>cards.filter(c=>c.id===id)):[]);const [idx,setIdx]=useState(0);const [flipped,setFlipped]=useState(false);
 const [phase,setPhase]=useState<'setup'|'learn'|'done'>(initialIds?.some(id=>cards.some(c=>c.id===id))?'learn':'setup');
 const [sessionRatings,setSessionRatings]=useState<Records>({});
 const details=useRef<HTMLDialogElement>(null);
 const filtered=selectCards(initialIds?cards.filter(c=>initialIds.includes(c.id)):cards,records,category,filter,year);const current=deck[idx];
 const begin=(next:Card[])=>{if(!next.length)return;setDeck(next);setIdx(0);setFlipped(false);setSessionRatings({});setPhase('learn');window.scrollTo(0,0);};
 const navigate=(delta:number)=>{if(busy)return;setIdx(i=>move(i,delta,deck.length));setFlipped(false);details.current?.close();};
 const rate=async(rating:Rating)=>{if(!current||!flipped||busy)return;setBusy(true);setError('');try{await cardRecord(current.id,{rating,revision:current.revision});setSessionRatings(r=>updateRecord(r,current.id,{rating}));await learner.refresh()}catch(e){setError(String(e))}finally{setBusy(false)}};
 const toggle=async()=>{if(!current||busy)return;setBusy(true);setError('');try{await cardRecord(current.id,{favorite:!records[current.id]?.favorite});await learner.refresh()}catch(e){setError(String(e))}finally{setBusy(false)}};
 const setup=()=>{details.current?.close();setPhase('setup');setFlipped(false);};
 const planned=learner.plan.items.find(x=>x.id===current?.id);
 const counts=tally(deck,sessionRatings);const overall=tally(cards,records);
 return <section className="fc-shell" aria-label="암기카드">
  <header className="fc-head"><button className="fc-link" onClick={initialIds||phase==='setup'?onHome:setup}>‹ {initialIds?'복습 목록':phase==='setup'?'홈':'카드 선택'}</button><strong>암기카드</strong><small>DB 공개 카드</small></header>
  {error&&<p role="alert">{error}</p>}
  {phase==='setup'?<>
   <div className="fc-panel"><span className="fc-kicker">{year}년 · 핵심 전문용어</span><h1>한 장씩, 확실하게 기억하기</h1><p className="fc-muted">관리자가 공개한 암기카드입니다. 평가와 즐겨찾기는 계정별 서버에 저장합니다.</p><div className="fc-metrics"><div><strong>{overall.total}</strong><small>전체 카드</small></div><div><strong>{overall.total-overall.new}</strong><small>평가 완료</small></div><div><strong>{overall.hard}</strong><small>어려움</small></div></div></div>
   <div className="fc-panel"><h2>학습 조건 선택</h2>{!cards.length&&<p>공개된 카드가 없습니다. 관리자에서 카드를 생성하고 공개하세요.</p>}{initialIds?.length&&!deck.length&&<p>선택한 카드가 현재 공개되어 있지 않습니다.</p>}<label htmlFor="fc-year">시험연도</label><select id="fc-year" value={year} onChange={e=>{setYear(Number(e.target.value));setCategory("전체 과목")}}>{(years.length?years:[2026]).map(y=><option key={y} value={y}>{y}년</option>)}</select><h3>과목</h3><div className="fc-subjects">{categories.map(c=><button key={c} aria-pressed={category===c} onClick={()=>setCategory(c)}>{c}<small>{selectCards(initialIds?cards.filter(x=>initialIds.includes(x.id)):cards,records,c,'all',year).length}장</small></button>)}</div><h3>학습 대상</h3><div className="fc-filters">{filters.map(f=><button key={f.id} aria-pressed={filter===f.id} onClick={()=>setFilter(f.id)}>{f.label}<small>{selectCards(initialIds?cards.filter(x=>initialIds.includes(x.id)):cards,records,category,f.id,year).length}장</small></button>)}</div><button className="fc-primary" disabled={!filtered.length} onClick={()=>begin(filtered)}>{filtered.length?`${filtered.length}장 학습 시작`:'학습할 카드가 없습니다'}</button></div>
  </>:phase==='learn'&&current?<>
   <div className="fc-progress"><span>{current.category}</span><strong>{idx+1} / {deck.length}</strong><progress max={deck.length} value={idx+1}/><small>이번 학습 평가 {deck.length-counts.new}장 · 원본 {(current.questionNos??[current.questionNo]).join(", ")}번 관련</small></div>
   <div className="fc-panel fc-learning"><div className="fc-row"><span className="fc-kicker">{current.year}년 · 용어 카드</span><button className="fc-star" aria-label="즐겨찾기" aria-pressed={!!records[current.id]?.favorite} disabled={busy} onClick={toggle}>{records[current.id]?.favorite?'★ 저장됨':'☆ 즐겨찾기'}</button></div>
    <button className={`fc-card ${flipped?'is-flipped':''}`} aria-pressed={flipped} aria-label={flipped?`${current.term}: ${current.definition}. 카드 앞면 보기`:`${current.term}. 카드 설명 보기`} onClick={()=>setFlipped(v=>!v)}><span className="fc-card-inner"><span className="fc-face fc-front" aria-hidden={flipped}><small>TERM · 앞면</small><strong>{current.term}</strong><span>어떤 개념인지 떠올려 보세요.</span><small>↻ 눌러서 설명 보기</small></span><span className="fc-face fc-back" aria-hidden={!flipped}><small>DEFINITION · 뒷면</small><strong>{current.term}</strong>{current.english&&<small>{current.english}</small>}<span>{current.definition}</span><small>↻ 눌러서 앞면 보기</small></span></span></button>
    <div className="fc-row"><small className="fc-muted">기존 평가: {ratings.find(r=>r.id===records[current.id]?.rating)?.label??'미평가'}</small><button className="fc-link" disabled={!flipped} onClick={()=>details.current?.showModal()}>상세 설명</button></div>
    <div className="sr-next">{planned?.due_date?`다음 복습: ${planned.due_date} · ${planned.interval_days}일 간격 · 연속 성공 ${planned.repetitions}회`:"아직 복습 일정이 없습니다. 난이도를 평가하면 일정이 생성됩니다."}</div>
    <div className="fc-rating"><h2>얼마나 잘 기억했나요?</h2><small className="fc-muted">{flipped?'난이도를 선택한 후 다음 카드로 이동하세요.':'카드를 뒤집으면 평가할 수 있습니다.'}</small><div className="fc-ratings">{ratings.map(r=><button className={`fc-rate-${r.id}`} key={r.id} disabled={!flipped||busy} aria-pressed={sessionRatings[current.id]?.rating===r.id} onClick={()=>rate(r.id)}><strong>{r.label}</strong><small>{r.desc}</small></button>)}</div></div>
   </div>
   <div className="fc-actions">{idx>0&&<button onClick={()=>navigate(-1)}>이전카드</button>}<button className="fc-primary" onClick={()=>setFlipped(v=>!v)}>{flipped?'앞면 보기':'뒤집기'}</button>{idx<deck.length-1&&<button onClick={()=>navigate(1)}>다음카드</button>}</div>
   <button className="fc-link fc-end" onClick={()=>setPhase('done')}>학습 종료 및 결과 보기</button>
   <dialog className="fc-dialog" ref={details} onClick={e=>{if(e.target===e.currentTarget)details.current?.close();}} aria-label="용어 상세 설명"><div><div className="fc-row"><h2>{current.term}</h2><button className="fc-link" onClick={()=>details.current?.close()}>닫기</button></div><p>{current.english}</p><p>{current.definition}</p>{!!current.related?.length&&<p>관련 개념: {current.related.join(" · ")}</p>}<small>{current.year}년 · {current.category} · 관련 문제 {current.questionNo}번</small><button className="fc-primary" onClick={()=>details.current?.close()}>카드로 돌아가기</button></div></dialog>
  </>:phase==='done'?<div className="fc-panel"><span className="fc-kicker">학습 결과</span><h1>이번 암기카드 학습</h1><p>평가 완료 {counts.total-counts.new} / {counts.total}장</p><div className="fc-metrics fc-summary">{ratings.map(r=><div key={r.id}><strong>{counts[r.id]}</strong><small>{r.label}</small></div>)}<div><strong>{counts.new}</strong><small>미평가</small></div></div><button className="fc-primary" disabled={!counts.hard} onClick={()=>begin(deck.filter(c=>sessionRatings[c.id]?.rating==='hard'))}>어려운 카드 다시 학습 ({counts.hard}장)</button><button className="fc-secondary" onClick={setup}>학습 조건 다시 선택</button><button className="fc-link" onClick={onHome}>{initialIds?'복습 목록으로 이동':'홈으로 이동'}</button></div>:null}
 </section>;
}
