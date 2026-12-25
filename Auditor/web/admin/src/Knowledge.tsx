import {useEffect,useState} from 'react';
import {request} from './client';
const base='/auditor/api/v1/admin/knowledge';
type Term={name:string;english:string;definition:string;related:string[]};
type Content={explanation:string;choices:{number:number;explanation:string}[];terms:Term[]};
type Row={id:string;year:number;number:number;subject:string;question:string;revision:number;knowledge_status:string;error:string|null};
type Detail={question:Row&{choices:{number:number;text:string}[];answer:number[];source:Record<string,unknown>};knowledge:{revision:number;status:string;payload:Content|null;model?:string;error?:string}};
type Dictionary=Term&{question_id:string;year:number;number:number};
const labels:Record<string,string>={MISSING:'미작성',QUEUED:'대기',RUNNING:'생성 중',REVIEW_REQUIRED:'검토 필요',APPROVED:'승인',FAILED:'실패',STALE:'원문 변경'};
const post=(url:string,body:unknown,method='POST')=>request(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
export default function Knowledge({mode}:{mode:string}){
 const [rows,setRows]=useState<Row[]>([]),[total,setTotal]=useState(0),[offset,setOffset]=useState(0),[year,setYear]=useState('2026'),[subject,setSubject]=useState(''),[selected,setSelected]=useState<string[]>([]),[detail,setDetail]=useState<Detail|null>(null),[content,setContent]=useState<Content|null>(null),[verified,setVerified]=useState(false),[dirty,setDirty]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[message,setMessage]=useState(''),[keyword,setKeyword]=useState(''),[dictionary,setDictionary]=useState<Dictionary[]>([]);
 async function load(at=0,keep=false){const p=new URLSearchParams({offset:String(at),limit:'120'});if(year)p.set('year',year);if(subject)p.set('subject',subject);const r=await request<{items:Row[];total:number}>(`${base}?${p}`);setRows(r.items);setTotal(r.total);setOffset(at);setSelected(old=>keep?old.filter(id=>r.items.some(row=>row.id===id)):[]);}
 async function search(){setDictionary(await request<Dictionary[]>(`${base}/terms?keyword=${encodeURIComponent(keyword)}`));}
 async function run(fn:()=>Promise<void>){setBusy(true);setError('');setMessage('');try{await fn();}catch(e){setError(String(e));}finally{setBusy(false);}}
 useEffect(()=>{void run(mode==='terms'?search:()=>load());},[mode]);
 async function open(id:string){const d=await request<Detail>(`${base}/${id}`);setDetail(d);const p=d.knowledge.payload;setContent({explanation:typeof p?.explanation==='string'?p.explanation:'',choices:d.question.choices.map(c=>({number:c.number,explanation:p?.choices?.find(x=>x.number===c.number)?.explanation??''})),terms:Array.isArray(p?.terms)?p.terms.map(t=>({name:t.name??'',english:t.english??'',definition:t.definition??'',related:Array.isArray(t.related)?t.related:[]})):[]});setDirty(false);setVerified(false);}
 function change(c:Content){setContent(c);setDirty(true);setVerified(false);}
 async function generate(ids:string[]){if(!ids.length)return;const r=await post(base+'/generate',{ids}) as {queued:string[];skipped:{id:string;reason:string}[]};setMessage(`대기 ${r.queued.length}건 / 제외 ${r.skipped.length}건 ${r.skipped.map(s=>s.id+': '+s.reason).join('; ')}`);await load(offset);if(detail)await open(detail.question.id);}
 async function save(){if(!detail||!content)return;await post(`${base}/${detail.question.id}`,{revision:detail.knowledge.revision,question_revision:detail.question.revision,content},'PUT');await open(detail.question.id);await load(offset);setMessage('검토 초안 저장 완료');}
 async function approve(){if(!detail||!verified||dirty)return;await post(`${base}/${detail.question.id}/approve`,{revision:detail.knowledge.revision,question_revision:detail.question.revision,verified:true});await open(detail.question.id);await load(offset);setMessage('승인 완료');}
 const running=detail&&['QUEUED','RUNNING'].includes(detail.knowledge.status);
 return <section><h2>{mode==='terms'?'전문용어 사전':mode==='reviewKnowledge'?'해설 검토 및 승인':'AI 해설 생성'}</h2>{error&&<p role="alert" className="extract-error">{error}</p>}{message&&<p role="status">{message}</p>}{mode==='terms'?<><form className="bank-filter" onSubmit={e=>{e.preventDefault();void run(search);}}><label>한글·영문 용어<input value={keyword} onChange={e=>setKeyword(e.target.value)}/></label><button disabled={busy}>검색</button></form>{dictionary.map(t=><article className="bank-editor" key={t.question_id+t.name}><h3>{t.name} {t.english}</h3><p>{t.definition}</p><p>관련: {t.related.join(', ')}</p><small>{t.year}년 {t.number}번 · 승인된 해설</small></article>)}</>:<>
<p className="hint">AI는 정답을 유지하고 해설 초안을 만듭니다. 그림이나 표가 있는 문항은 직접 작성하세요.</p>
<form className="bank-filter query" onSubmit={e=>{e.preventDefault();void run(()=>load());}}>
 <label>시험 연도<input type="number" placeholder="전체 연도" value={year} onChange={e=>setYear(e.target.value)}/></label>
 <label>과목<input placeholder="전체 과목 · 정확한 과목명 입력" value={subject} onChange={e=>setSubject(e.target.value)}/></label>
 <button disabled={busy||dirty}>조회</button>
</form>
{detail&&content&&<article className="bank-editor" id="knowledge-editor"><button style={{float:"right"}} disabled={busy} onClick={()=>{if(!dirty||window.confirm("수정 내용을 버리고 닫을까요?")){setDirty(false);setDetail(null);document.getElementById("q-"+detail.question.id)?.focus();}}}>닫기 ×</button><h3>{detail.question.id} · {labels[detail.knowledge.status]??detail.knowledge.status}</h3><p>{detail.question.question}</p><p>원본 정답: {detail.question.answer.join(', ')} / {String(detail.question.source.answer_status??'미지정')}</p><p>모델: {detail.knowledge.model??'직접 작성 또는 미생성'}</p>{detail.knowledge.error&&<p>{detail.knowledge.error}</p>}<button disabled={busy||!!running||dirty} onClick={()=>void run(()=>generate([detail.question.id]))}>이 문항 AI 생성</button><fieldset disabled={busy||!!running} className="admin-form"><label>문제 상세 해설<textarea rows={6} value={content.explanation} onChange={e=>change({...content,explanation:e.target.value})}/></label>{content.choices.map((c,i)=><label key={c.number}>{c.number}번 {detail.question.choices[i]?.text}<textarea rows={3} value={c.explanation} onChange={e=>change({...content,choices:content.choices.map((x,j)=>i===j?{...x,explanation:e.target.value}:x)})}/></label>)}<h4>핵심 용어</h4>{content.terms.map((t,i)=><fieldset key={i} className="admin-form"><label>한글명<input value={t.name} onChange={e=>change({...content,terms:content.terms.map((x,j)=>i===j?{...x,name:e.target.value}:x)})}/></label><label>영문명<input value={t.english} onChange={e=>change({...content,terms:content.terms.map((x,j)=>i===j?{...x,english:e.target.value}:x)})}/></label><label>정의<textarea value={t.definition} onChange={e=>change({...content,terms:content.terms.map((x,j)=>i===j?{...x,definition:e.target.value}:x)})}/></label><label>관련 용어 (쉼표 구분)<input value={t.related.join(',')} onChange={e=>change({...content,terms:content.terms.map((x,j)=>i===j?{...x,related:e.target.value.split(',')}:x)})}/></label><button type="button" onClick={()=>change({...content,terms:content.terms.filter((_,j)=>i!==j)})}>용어 삭제</button></fieldset>)}<button type="button" disabled={content.terms.length>=20} onClick={()=>change({...content,terms:[...content.terms,{name:'',english:'',definition:'',related:[]}]})}>용어 추가</button><button type="button" className="primary" onClick={()=>void run(save)}>검토 초안 저장</button><label><input type="checkbox" checked={verified} onChange={e=>setVerified(e.target.checked)}/> 원문, 정답 상태, 선택지 해설 및 근거를 확인했습니다.</label><button type="button" disabled={dirty||!verified||detail.knowledge.status!=='REVIEW_REQUIRED'} onClick={()=>void run(approve)}>최종 승인</button></fieldset></article>}
<div className="results" aria-busy={busy}>
 <div className="tools">
 <label><input type="checkbox" disabled={busy||!rows.length} ref={el=>{if(el)el.indeterminate=selected.length>0&&selected.length<rows.length}} checked={!!rows.length&&selected.length===rows.length} onChange={e=>setSelected(e.target.checked?rows.map(r=>r.id):[])}/> 현재 페이지 전체 선택</label>
 <span>총 {total}문항 {total>0&&<small>({offset+1}–{offset+rows.length})</small>}</span>
 <button disabled={busy||dirty} onClick={()=>void run(async()=>{await load(offset,true);if(detail)await open(detail.question.id);})}>↻ 상태 새로고침</button>
 <button className="generate" disabled={busy||!selected.length||dirty} onClick={()=>void run(()=>generate(selected))}>✦ 선택 {selected.length}건 AI 생성</button>
 </div>
 {!rows.length&&<p role="status">{busy?'조회 중…':error?'조회에 실패했습니다.':'검색 결과가 없습니다. 연도와 과목을 확인하세요.'}</p>}
 {rows.map(r=><div className="qrow" key={r.id}>
 <label><input type="checkbox" disabled={busy} aria-label={r.year+'년 '+r.number+'번 선택'} checked={selected.includes(r.id)} onChange={e=>setSelected(s=>e.target.checked?[...s,r.id]:s.filter(x=>x!==r.id))}/></label>
 <button id={'q-'+r.id} disabled={busy} aria-expanded={detail?.question.id===r.id} onClick={()=>{if(!dirty||window.confirm('미저장 내용을 버리시겠습니까?'))void run(async()=>{await open(r.id);requestAnimationFrame(()=>document.getElementById('knowledge-editor')?.scrollIntoView({block:'start'}));});}}>
 <strong>{r.year}년 · {r.number}번</strong><span>{r.subject}</span>
 <small data-state={r.knowledge_status}>{labels[r.knowledge_status]??r.knowledge_status}</small>
 <span className="preview">{r.question.slice(0,130)}{r.question.length>130?'…':''}{r.error&&<em> {r.error}</em>}</span>
 </button></div>)}
</div>
<div className="bank-actions"><button disabled={busy||dirty||offset===0} onClick={()=>void run(()=>load(Math.max(0,offset-120)))}>이전</button><button disabled={busy||dirty||offset+120>=total} onClick={()=>void run(()=>load(offset+120))}>다음</button></div></>}</section>;
}
