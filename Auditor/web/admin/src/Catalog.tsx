import {useEffect, useState} from 'react';
import Extraction from './Extraction';
import {request} from './client';
import './catalog.css';

type Row = {
  job:string; index:number; revision:number; year:number; number:number;
  subject:string; question:string; answer:number[]; status:string;
  proof:[number,number]|null; restored:[number,number]|null; visual:boolean; provisional:boolean; errors:string[];
};
const initial = {year:'', subject:'', number:'', query:'', status:'', flag:''};
const statuses:Record<string,string> = {REVIEW_REQUIRED:'검토 대기', APPROVED:'승인 완료', FAILED:'실패', RUNNING:'처리 중', QUEUED:'대기 중'};
const flags:Record<string,(r:Row)=>boolean> = {
  '구조 오류': r=>!!r.errors.length,
  '답안 없음': r=>!r.answer.length,
  '보기 오류': r=>r.errors.some(e=>e.includes('CHOICES')),
  '학습용 시안': r=>!!r.proof,
  '문항 이미지': r=>!!r.restored,
  '보기 분리': r=>!!r.restored?.[1],
  '시각 자료 확인': r=>r.visual,
  '가답안': r=>r.provisional && !!r.answer.length,
  '구조 통과': r=>!r.errors.length,
};
const size=25;
const fmt=(n:number)=>n.toLocaleString('ko-KR');
export default function Catalog(){
  const [rows,setRows]=useState<Row[]>([]);
  const [f,set]=useState(initial);
  const [page,go]=useState(1);
  const [target,open]=useState<Row|null>(null);
  const [error,fail]=useState('');
  const [loading,busy]=useState(true);
  const [version,reload]=useState(0);
  useEffect(()=>{
    if(target)return;
    let active=true;
    busy(true);fail('');
    request<Row[]>('/auditor/api/v1/extractions/catalog')
      .then(data=>{if(active)setRows(data);})
      .catch(e=>{if(active)fail(String(e));})
      .finally(()=>{if(active)busy(false);});
    return ()=>{active=false;};
  },[version,target]);
  if(target)return <div className="catalog-review">
    <button onClick={()=>{if(window.confirm('저장하지 않은 변경사항은 사라집니다. 목록으로 돌아갈까요?'))open(null);}}>← 조회 목록</button>
    <Extraction mode="review" target={target}/>
  </div>;
  function change(key:keyof typeof initial,value:string){
    set({...f,[key]:value,...(key==='year'?{subject:''}:{})});go(1);
  }
  const years=[...new Set(rows.map(r=>r.year))].sort((a,b)=>b-a);
  const annual=rows.filter(r=>!f.year||r.year===Number(f.year));
  const subjects=[...new Set(annual.map(r=>r.subject))].sort((a,b)=>a.localeCompare(b,'ko'));
  const term=f.query.trim().toLowerCase();
  const pool=annual.filter(r=>(!f.subject||(r.subject||'미지정')===f.subject)
    &&(!f.number||r.number===Number(f.number))&&(!f.status||r.status===f.status)
    &&(!term||r.question.toLowerCase().includes(term)));
  const result=f.flag?pool.filter(flags[f.flag]):pool;
  const pages=Math.max(1,Math.ceil(result.length/size)), current=Math.min(page,pages);
  const offset=(current-1)*size;
  const pager=<div className="cat-pages">
    <button disabled={current===1} onClick={()=>go(current-1)}>이전</button>
    <select aria-label="결과 페이지" value={current} onChange={e=>go(+e.target.value)}>
      {Array.from({length:pages},(_,i)=><option key={i} value={i+1}>{i+1} / {pages}</option>)}
    </select>
    <button disabled={current===pages} onClick={()=>go(current+1)}>다음</button>
  </div>;
  return <section className="catalog">
    <div className="cat-heading"><h2>문항 통합 조회</h2>
      <button disabled={loading} onClick={()=>reload(version+1)}>새로고침</button></div>
    <p>추출 작업 기준 · {years.length}개 연도 · 전체 {fmt(rows.length)}문항</p>
    <div className="cat-controls">
      <label>시험 연도<select value={f.year} onChange={e=>change('year',e.target.value)}>
        <option value="">전체 연도</option>{years.map(y=><option key={y} value={y}>{y}년</option>)}</select></label>
      <label>과목<select value={f.subject} onChange={e=>change('subject',e.target.value)}>
        <option value="">전체 과목</option>{subjects.map(s=><option key={s}>{s||'미지정'}</option>)}</select></label>
      <label>문제 번호<input type="number" min="1" placeholder="예) 28" value={f.number} onChange={e=>change('number',e.target.value)}/></label>
      <label>작업 상태<select value={f.status} onChange={e=>change('status',e.target.value)}>
        <option value="">전체 상태</option>{[...new Set(rows.map(r=>r.status))].map(s=><option key={s} value={s}>{statuses[s]||s}</option>)}</select></label>
      <label className="cat-query">본문 검색<input type="search" placeholder="검색어 입력" value={f.query} onChange={e=>change('query',e.target.value)}/></label>
      <button onClick={()=>{set(initial);go(1);}}>초기화</button>
    </div>
    {error?<p role="alert">{error}</p>:loading?<p role="status">문항을 불러오는 중입니다.</p>:<>
      <div className="cat-tags">{['',...Object.keys(flags)].map(k=>
        <button key={k} aria-pressed={f.flag===k} onClick={()=>change('flag',k)}>
          {k||'전체'} <b>{fmt(k?pool.filter(flags[k]).length:pool.length)}</b>
        </button>)}</div>
      <div className="cat-heading"><strong aria-live="polite">검색 결과 {fmt(result.length)}문항</strong>{!!result.length&&pager}</div>
      {result.length?<><div className="cat-table"><table>
        <thead><tr>{['연도 · 번호','과목','문제 본문','답안','검토 상태'].map(h=><th key={h}>{h}</th>)}</tr></thead>
        <tbody>{result.slice(offset,offset+size).map(r=><tr key={r.job+':'+r.index}>
          <td>{r.year} · {r.number}번</td><td>{r.subject||'미지정'}</td>
          <td><button className="cat-link" title={r.question} onClick={()=>{open(r);window.scrollTo(0,0);}}>{r.question||'본문 없음'}</button></td>
          <td>{r.answer.join(', ')||'없음'}{r.provisional&&!!r.answer.length&&<small>가답안</small>}</td>
          <td>{statuses[r.status]||r.status}{!!r.errors.length&&<small className="cat-error">구조 오류</small>}{r.restored&&<small>PDF {r.restored[0]}쪽{r.restored[1]?' · 보기 '+r.restored[1]:''}</small>}{r.visual&&<small>시각 자료 확인</small>}</td>
        </tr>)}</tbody></table></div>{pager}</>:<p>조건에 맞는 문항이 없습니다.</p>}
    </>}
  </section>;
}
