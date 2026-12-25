import {useEffect,useState} from 'react';
import {request} from './client';
import QuestionBank from './QuestionBank';

const url='/auditor/api/v1/admin/practice-issues';
type Item={id:string;question:string;category:string;status:string;reply:string;version:number;revision:number;message:string;actor:string;created:number};
const states=['접수','검토 중','수정 완료','보류'];

function Ticket({item,refresh}:{item:Item;refresh:()=>Promise<void>}){
 const [status,setStatus]=useState(item.status),[reply,setReply]=useState(item.reply),[error,setError]=useState(''),[busy,setBusy]=useState(false),[edit,setEdit]=useState(false);
 async function save(){
  setBusy(true);setError('');
  try{
   await request(url+'/'+item.id,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({status,reply,version:item.version})});
   await refresh();
  }catch(e){setError(String(e))}finally{setBusy(false)}
 }
 return <article style={{border:'1px solid #aabbd2',borderRadius:14,padding:16,marginBottom:16,overflowWrap:'anywhere'}}>
  <strong>{item.question} · {item.category} · {item.status}</strong>
  <p>신고 시 문항 버전 {item.revision} · {new Date(item.created*1000).toLocaleString('ko-KR')} {item.actor&&' · 담당 '+item.actor}</p>
  <p style={{whiteSpace:'pre-wrap'}}>{item.message}</p>
  <button onClick={()=>setEdit(!edit)}>{edit?'편집 닫기':'신고 문항 확인·수정'}</button>
  {edit&&<QuestionBank initialId={item.question}/>}
  <p>문항 수정은 편집 화면에서 먼저 저장하세요. 처리 결과는 신고자에게 표시됩니다.</p>
  <select aria-label="처리 상태" value={status} onChange={e=>setStatus(e.target.value)}>{states.map(s=><option key={s}>{s}</option>)}</select>
  <textarea aria-label="처리 답변" placeholder="수정 내용 또는 보류 사유" value={reply} maxLength={800} onChange={e=>setReply(e.target.value)} style={{width:'100%',margin:'10px 0'}}/>
  <button disabled={busy||edit} onClick={save}>처리 결과 저장</button>{error&&<p role="alert">{error}</p>}
 </article>
}
export default function Issues(){
 const [rows,setRows]=useState<Item[]>([]),[filter,setFilter]=useState('전체'),[msg,setMsg]=useState('조회 중');
 async function refresh(){
  try{setRows(await request<Item[]>(url));setMsg('')}catch(e){setMsg(String(e))}
 }
 useEffect(()=>{void refresh()},[]);
 const list=rows.filter(r=>filter==='전체'||filter===r.status);
 return <section><h2>문항 오류 신고 관리</h2>
 <select aria-label="상태 필터" value={filter} onChange={e=>setFilter(e.target.value)}>{['전체',...states].map(s=><option key={s}>{s}</option>)}</select>
 <button onClick={refresh}>새로고침</button><p role="status">{msg||list.length+'건'}</p>
 {list.map(r=><Ticket key={r.id+'-'+r.version} item={r} refresh={refresh}/>)}</section>
}
