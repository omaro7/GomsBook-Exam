import {useState} from 'react';
import {request} from './client';
const base='/auditor/api/v1/admin/publishing';
const subjects=['전체 과목','감리 및 사업관리','소프트웨어 공학','데이터베이스','시스템 구조','보안'];
type Summary={count:number;excluded:number;approved_explanations:number|null;unverified_answer_status:number;numbers:number[]};
export default function Publishing(){
 const [year,setYear]=useState('2026'),[subject,setSubject]=useState(subjects[0]),[kind,setKind]=useState('QUESTIONS'),[strict,setStrict]=useState(true),[summary,setSummary]=useState<Summary|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const params=()=>new URLSearchParams({year,subject,kind,require_complete:String(strict)}).toString();
 const clear=()=>{setSummary(null);setError('')};
 async function run(download:boolean){setBusy(true);setError('');try{
  if(!download){setSummary(await request<Summary>(`${base}/preview?${params()}`));return;}
  const r=await fetch(`${base}/pdf?${params()}`,{method:'POST',credentials:'same-origin',cache:'no-store',headers:{'X-Admin-Request':'1'}});
  if(r.status===401)window.dispatchEvent(new Event('admin-session-expired'));
  if(!r.ok){const e=await r.json().catch(()=>({detail:`HTTP ${r.status}`}));throw Error(typeof e.detail==='string'?e.detail:JSON.stringify(e.detail))}
  if(!r.headers.get('Content-Type')?.includes('application/pdf'))throw Error('PDF 응답 형식 오류');
  const url=URL.createObjectURL(await r.blob()),a=document.createElement('a');a.href=url;a.download=`Auditor-${year}-A-${kind.toLowerCase()}.pdf`;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
 }catch(e){setError(String(e));}finally{setBusy(false)}}
 const allowed=!!summary?.count&&(!strict||(!summary.excluded&&!summary.unverified_answer_status&&(kind!=='SOLUTIONS'||summary.approved_explanations===summary.count)));
 return <section><h2>PDF 발행</h2><p>공개 문항과 검토된 학습 이미지로 문제집 또는 정답 및 해설집을 생성합니다.</p><div className="manual-form admin-form"><div className="bank-filter"><label>시험연도<input type="number" min="1900" max="2100" value={year} disabled={busy} onChange={e=>{setYear(e.target.value);clear()}}/></label><label>과목<select value={subject} disabled={busy} onChange={e=>{setSubject(e.target.value);clear()}}>{subjects.map(s=><option key={s}>{s}</option>)}</select></label><label>발행 유형<select value={kind} disabled={busy} onChange={e=>{setKind(e.target.value);clear()}}><option value="QUESTIONS">문제집 (정답 미포함)</option><option value="SOLUTIONS">정답 및 해설집</option></select></label></div><label style={{display:'flex',alignItems:'center',gap:8}}><input style={{width:'auto'}} type="checkbox" checked={strict} disabled={busy} onChange={e=>setStrict(e.target.checked)}/> 등록된 범위 내 미공개·확정 미표시 문항 및 미승인 해설 차단</label><p>등록 자체가 누락된 문제는 자동 판별하지 않습니다. 수식은 LaTeX 원문으로 출력됩니다.</p><button disabled={busy||!Number.isInteger(Number(year))||Number(year)<1900||Number(year)>2100} onClick={()=>void run(false)}>발행 대상 확인</button>{summary&&<><div className="cards"><article><strong>수록</strong><span>{summary.count}문항</span></article><article><strong>제외</strong><span>{summary.excluded}문항</span></article><article><strong>확정 미표시</strong><span>{summary.unverified_answer_status}문항</span></article>{summary.approved_explanations!==null&&<article><strong>승인 해설</strong><span>{summary.approved_explanations}문항</span></article>}</div><p>수록 번호: {summary.numbers.join(', ')||'없음'}</p><button className="primary" disabled={busy||!allowed} onClick={()=>void run(true)}>{busy?'처리 중...':'PDF 생성 및 다운로드'}</button></>}{error&&<p role="alert" className="extract-error">{error}</p>}</div></section>;
}
