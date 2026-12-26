import {useEffect,useRef,useState,Fragment} from 'react'
import {createRoot} from 'react-dom/client'
import {units} from './chapters'

const key='gomsbook-auditor-db-v100'
const labels={unit:'단원 예상문제',all:'전체 예상문제',fav:'즐겨찾기',wrong:'오답노트'}
type Filter=keyof typeof labels
type Flags=Record<string,boolean>
interface State {
  unit:number
  mode:'theory'|'quiz'
  filter:Filter
  q:number
  done:Flags
  fav:Flags
  shown:Flags
  answers:Record<string,number>
  keepWrong?:string
}
const initial:State={unit:0,mode:'theory',filter:'unit',q:0,done:{},fav:{},shown:{},answers:{}}
function load():State{
  try{
    const s={...initial,...JSON.parse(localStorage.getItem(key)||'{}')}
    if(units[s.unit] && Object.hasOwn(labels,s.filter) && s.done && s.fav && s.shown && s.answers) return s
  }catch{}
  return initial
}
const all=units.flatMap((u,unit)=>u.questions.map((item,j)=>({
  ...item,unit,id:unit+'-'+j,answer:item.options.findIndex(o=>o.correct)
})))
const digits='①②③④'
const pad=(n:number)=>String(n).padStart(2,'0')
function Lesson({index,action}:{index:number,action?:React.ReactNode}){
  const u=units[index]
  return <>
    <section className="card"><div className="row between"><span className="tag">{u.part} · {index+1}/{units.length}</span>{action}</div>
      <h2>{u.name}</h2><p className="small">{u.refs==='보완'?'심화 보완 단원':'2026 A형 연계: '+u.refs+'번'}</p>
      <h3>핵심 이론</h3><p>{u.theory}</p></section>
    <section className="card"><h3>핵심 비교표</h3><table><thead><tr><th>개념</th><th>정의 및 구분</th></tr></thead>
      <tbody>{u.table.map(([term,desc],i)=><tr key={i}><td>{term}</td><td>{desc}</td></tr>)}</tbody></table></section>
    <section className="card example"><h3>예제 및 계산 풀이</h3><p>{u.example}</p></section>
    <section className="card audit"><h3>감리 점검사항</h3><p>{u.audit}</p></section>
  </>
}
function PrintBook(){
  return <div className="printbook"><h1>데이터베이스 학습교재 v1.0.0</h1>
    {units.map((u,i)=><article key={i}><Lesson index={i}/>
      <h3>예상문제</h3>{u.questions.map((q,j)=><div key={j}><b>{j+1}. {q.q}</b>
        {q.options.map((o,k)=><div key={k}>{digits[k]} {o.text}</div>)}</div>)}
      <h3>정답 및 해설</h3>{u.questions.map((q,j)=><div key={j}><b>{j+1}. 정답 {digits[q.options.findIndex(o=>o.correct)]}</b>
        {q.options.map((o,k)=><div key={k}>{digits[k]} {o.why}</div>)}</div>)}
    </article>)}</div>
}
function App(){
  const [s,set]=useState(load)
  const [stored,store]=useState(true)
  const [search,find]=useState('')
  const [map,setMap]=useState(false)
  const dialog=useRef<HTMLDialogElement>(null)
  const quiz=s.mode==='quiz'
  useEffect(()=>{
    document.body.classList.toggle('quiz',quiz)
    try{localStorage.setItem(key,JSON.stringify(s));store(true)}catch{store(false)}
  },[s,quiz])
  const graded=all.filter(q=>s.shown[q.id])
  const wrong=graded.filter(q=>s.answers[q.id]!==q.answer)
  const fav=all.filter(q=>s.fav[q.id])
  const pool={all,fav,wrong:all.filter(q=>wrong.includes(q)||s.keepWrong===q.id),unit:all.filter(q=>q.unit===s.unit)}[s.filter]
  const pos=Math.max(0,Math.min(s.q,pool.length-1))
  const q=pool[pos]
  const selected=q && s.answers[q.id]
  const shown=q && s.shown[q.id]
  const done=units.filter((_,i)=>s.done[i]).length
  function go(change:Partial<State>){
    set({...s,keepWrong:undefined,...change})
    dialog.current?.close()
    window.scrollTo(0,0)
  }
  function theory(unit=quiz && q?q.unit:s.unit){go({unit,mode:'theory',q:0})}
  function start(filter:Filter){go({filter,mode:'quiz',q:0})}
  function jump(i:number){
    if(i===pos){dialog.current?.close();return}
    const removed=s.filter==='wrong' && q.id===s.keepWrong && !wrong.includes(q)
    go({q:removed && i>pos?i-1:i})
  }
  function answer(value?:number,show=false){
    const answers={...s.answers}
    if(value===undefined)delete answers[q.id]
    else answers[q.id]=value
    set({...s,answers,shown:{...s.shown,[q.id]:show},keepWrong:s.filter==='wrong'?q.id:undefined})
  }
  function open(numbers=false){setMap(numbers);dialog.current?.showModal()}
  const completion=<button className={s.done[s.unit]?'done':''} aria-pressed={!!s.done[s.unit]} onClick={()=>set({...s,done:{...s.done,[s.unit]:!s.done[s.unit]}})}>{s.done[s.unit]?'완료 취소':'학습완료'}</button>
  const menu=<><div className="stats">
    <div className="stat"><b>{done}/{units.length}</b><span className="small">학습완료</span></div>
    <div className="stat"><b>{graded.length}/{all.length}</b><span className="small">채점 완료</span></div>
    <div className="stat"><b>{graded.length?Math.round(100*(1-wrong.length/graded.length))+'%':'—'}</b><span className="small">정답률</span></div>
    </div><div className="track"><i style={{width:100*done/units.length+'%'}}/></div>
    <div className="row"><button onClick={()=>start('all')}>전체 예상문제</button>
      <button onClick={()=>start('fav')}>즐겨찾기 ({fav.length})</button>
      <button onClick={()=>start('wrong')}>오답노트 ({wrong.length})</button></div>
    <input className="search" aria-label="단원 검색" placeholder="단원·용어 검색" value={search} onChange={e=>find(e.target.value)}/>
    {units.map((u,i)=>JSON.stringify(u).toLowerCase().includes(search.trim().toLowerCase()) &&
      <Fragment key={i}>{!search && units[i-1]?.part!==u.part && <div className="navgroup">{u.part}</div>}
        <button className={'unit '+(i===s.unit?'on':'')} onClick={()=>theory(i)}>{pad(i+1)}. {u.name} {s.done[i]?'✓':''}</button>
      </Fragment>)}
    <button onClick={()=>{dialog.current?.close();window.print()}}>전체 교재 인쇄 / PDF 저장</button>
    <p className="small">v1.0.0 · {units.length}개 단원 · {all.length}문항<br/>{stored?'학습 기록은 이 브라우저에 저장됩니다.':'저장 불가 · 새로고침 시 기록이 사라질 수 있습니다.'}</p></>
  return <>
    <header><div className="head"><div><a className="brand" href="/auditor/">GOMSBOOK EXAM / AUDITOR</a>
      <h1>데이터베이스 학습교재</h1></div><div className="row"><button onClick={()=>open()}>☰ 학습 메뉴</button>
      <button onClick={()=>theory()}>이론</button></div></div></header>
    <div className="shell"><aside><h2>학습 목차</h2>{menu}</aside>
    <main aria-live="polite">{!quiz ? <>
      <div className="modebar row"><button className="active">이론 학습</button>
        <button onClick={()=>start('unit')}>단원 예상문제</button><button onClick={()=>start('all')}>전체 문제</button>
        <button onClick={()=>start('wrong')}>오답노트</button></div>
      <Lesson index={s.unit} action={completion}/>
      <section className="card"><h3>시험 대비</h3><p>핵심 비교표를 확인한 뒤 단원별 3문제를 풀고, 해설에서 오답 선택지까지 확인하세요.</p>
        <button className="primary" onClick={()=>start('unit')}>예상문제 풀기 (3문항)</button>
        <p className="small">기출번호는 주제 연계 표시이며 예상문제는 신규 창작 문항입니다. <a href="https://auditor.nia.or.kr/front/guide/bbsView.do?bbsSn=5&amp;nttSn=2201" target="_blank" rel="noopener">NIA 2026년 문제 및 답안 게시글</a></p></section>
    </> : !q ? <section className="card empty"><h2>표시할 문제가 없습니다</h2><button onClick={()=>theory()}>이론으로 돌아가기</button></section> :
      <section className="card"><div className="quiz-head"><span className="tag">{labels[s.filter]} · {pos+1}/{pool.length}</span>
        <div className="row"><button className={s.fav[q.id]?'fav':''} aria-pressed={!!s.fav[q.id]}
          onClick={()=>set({...s,q:pos,fav:{...s.fav,[q.id]:!s.fav[q.id]}})}>{s.fav[q.id]?'★':'☆'} 즐겨찾기</button>
          <button onClick={()=>open(true)}>문제 이동</button></div></div>
        <p className="small">{units[q.unit].name} · DB-{pad(all.indexOf(q)+1)}</p><h2>{q.q}</h2>
        <div className="options">{q.options.map((o,i)=><button key={i} className={'option '+(shown && o.correct?'right':selected===i?shown?'wrong':'selected':'')}
          aria-pressed={selected===i} onClick={()=>answer(i)}>{digits[i]} {o.text}</button>)}</div>
        {shown && <div id="explanation"><h3 className={selected===q.answer?'ok':'no'}>{selected===q.answer?'정답입니다':'오답입니다'} · 정답 {digits[q.answer]}</h3>
          {q.options.map((o,i)=><div className="exp" key={i}><b className={o.correct?'ok':'no'}>{digits[i]} {o.correct?'정답':'오답'}</b> {o.text}<br/>{o.why}</div>)}
          <button onClick={()=>answer()}>다시 풀기</button></div>}
      </section>}</main></div>
    <footer className="dock"><div className="dock-inner">{!quiz ? <>
      <button disabled={!s.unit} onClick={()=>theory(s.unit-1)}>이전 단원</button>
      {completion}
      <button className="primary" onClick={()=>start('unit')}>예상문제 풀기</button>
      <button disabled={s.unit===units.length-1} onClick={()=>theory(s.unit+1)}>다음 단원</button>
    </> : <><button onClick={()=>theory()}>현재 단원 이론</button>{q ? <>
      <button disabled={!pos} onClick={()=>jump(pos-1)}>이전 문제</button>
      <button className="primary" disabled={selected===undefined} onClick={()=>{answer(selected,true);requestAnimationFrame(()=>document.getElementById('explanation')?.scrollIntoView({block:'center'}))}}>정답 및 해설 확인</button>
      <button disabled={pos===pool.length-1} onClick={()=>jump(pos+1)}>다음 문제</button>
    </> : <button onClick={()=>start('all')}>전체 예상문제</button>}</>}</div></footer>
    <dialog ref={dialog}><div className="row between"><h3>{map?'문제 번호 이동':'학습 메뉴'}</h3><button onClick={()=>dialog.current?.close()}>닫기 ✕</button></div>
      {map?<div className="qmap">{pool.map((item,i)=><button key={item.id} onClick={()=>jump(i)}
        className={(i===pos?'current ':'')+(s.shown[item.id]?wrong.includes(item)?'bad':'good':'')}>{i+1}</button>)}</div>:menu}</dialog>
    <PrintBook/>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
