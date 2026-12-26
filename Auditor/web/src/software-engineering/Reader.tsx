import { Fragment, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { chapters } from './chapters'

const key = 'gomsbook-exam-se-v1'
const refs = <footer><strong>참고자료</strong> · 제27회(2026년) 정보시스템감리사 자격검정 A형 26~50번의 검색 가능 텍스트(가답안 포함 시험지, 정답표 전체 대조 아님). 예상문제는 자체 작성.<br/><a href="https://www.computer.org/education/bodies-of-knowledge/software-engineering/topics" target="_blank" rel="noopener">IEEE SWEBOK V4.0</a> · <a href="https://scrumguides.org/scrum-guide.html" target="_blank" rel="noopener">Scrum Guide 2020</a> · <a href="https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/" target="_blank" rel="noopener">ISTQB CTFL V4.0</a><br/>비공식 수험 학습자료 · 판본과 문제의 전제조건을 우선 적용합니다.</footer>
const numbers = '①②③④⑤'
type Progress = {chapter:number, done:Record<number,boolean>, attempts:Record<string,boolean>}

function loadProgress() {
  const empty:Progress = {chapter:0, done:{}, attempts:{}}
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '{}')
    const progress:Progress = {
      chapter: Number.isInteger(saved.chapter) && chapters[saved.chapter] ? saved.chapter : 0,
      done: saved.done || {}, attempts: saved.attempts || {}
    }
    return {progress, stored:true}
  } catch {
    return {progress:empty, stored:false}
  }
}

function Theory({index}:{index:number}) {
  const c = chapters[index]
  return <>
    <div className="eyebrow">CHAPTER {String(index+1).padStart(2,'0')} · {c.refs}</div>
    <h2>{c.title}</h2><p>{c.intro}</p>
    {c.sections.map(([title,body],j)=><Fragment key={j}>
      <h3>{index+1}.{j+1} {title}</h3>
      {typeof body==='string' ? <p>{body}</p> :
        <div className="tablewrap"><table>
          <thead><tr>{body[0].map((v,k)=><th key={k}>{v}</th>)}</tr></thead>
          <tbody>{body.slice(1).map((row,k)=><tr key={k}>{row.map((v,m)=><td key={m}>{v}</td>)}</tr>)}</tbody>
        </table></div>}
    </Fragment>)}
    <div className="note"><h3>이해를 돕는 사례 / 계산</h3>
      {/* Static textbook markup includes tables and diagrams. */}
      <div dangerouslySetInnerHTML={{__html:c.example}}/>
    </div>
    <div className="note audit"><h3>감리 관점 점검사항</h3><p>{c.audit}</p></div>
    <div className="note trap"><h3>시험 핵심 · 오답 주의</h3><p>{c.trap}</p></div>
  </>
}

function PrintBook() {
  return <div className="print-only"><h1>GomsBook-Exam · 소프트웨어공학</h1>
    <p>16개 단원 · 자체 예상문제 48개 · 2026 기출 주제 연계</p>
    {chapters.map((c,i)=><section key={i}><Theory index={i}/><h3>예상문제</h3>
      {c.questions.map((q,j)=><div key={j}><p><strong>{j+1}. {q.stem}</strong></p>
        {q.options.map((o,k)=><div key={k}>{numbers[k]} {o.text}</div>)}</div>)}
      <h3>정답 및 선택지 해설</h3>
      {c.questions.map((q,j)=><div key={j}><strong>문제 {j+1} · 정답 {numbers[q.options.findIndex(o=>o.correct)]}</strong>
        {q.options.map((o,k)=><div key={k}>{numbers[k]} {o.why}</div>)}</div>)}
    </section>)}{refs}</div>
}

function Reader(){
  const [{progress,stored},setState] = useState(loadProgress)
  const {chapter,done,attempts} = progress
  const [quiz,setQuiz] = useState<number|null>(null)
  const [pick,setPick] = useState<number|null>(null)
  const [show,setShow] = useState(false)
  const c = chapters[chapter]
  const q = c.questions[quiz ?? 0]
  const completed = chapters.filter((_,i)=>done[i]).length
  const answers = Object.values(attempts)

  function save(next:Progress){
    try {
      localStorage.setItem(key,JSON.stringify(next))
      setState({progress:next,stored:true})
    } catch { setState({progress:next,stored:false}) }
  }
  function open(index:number|null){
    setQuiz(index)
    setPick(null)
    setShow(false)
    window.scrollTo(0,0)
  }
  function select(index:number){
    save({...progress,chapter:index})
    open(null)
  }
  function grade(){
    if(pick===null || show) return
    save({...progress,attempts:{...attempts,[chapter+':'+quiz]:q.options[pick].correct}})
    setShow(true)
  }
  return <>
    <header><div><a className="brand" href="/auditor/">← GOMSBOOK-EXAM · AUDITOR</a>
      <h1>정보시스템 감리사 · 소프트웨어공학</h1></div>
      <button onClick={()=>window.print()}>전체 교재 인쇄 / PDF 저장</button>
    </header>
    {quiz===null ? <div className="layout">
      <aside className="sidebar"><h2>학습 목차</h2>
        <small>이론 {completed}/16 완료 · 문제 {answers.length}/48 채점</small>
        <div className="progress"><span style={{width:completed/chapters.length*100+'%'}}/></div>
        {chapters.map((item,i)=><button key={i} className={'chapterlink '+(i===chapter?'active':'')} onClick={()=>select(i)}>
          <span className="n">{String(i+1).padStart(2,'0')}</span><span>{item.title}</span><span className="check">{done[i]?'✓':''}</span>
        </button>)}
      </aside>
      <main><select className="mobilepicker" aria-label="학습 단원" value={chapter} onChange={e=>select(Number(e.target.value))}>
        {chapters.map((item,i)=><option key={i} value={i}>{i+1}. {item.title}{done[i]?' ✓':''}</option>)}
      </select>
      <article className="panel"><Theory index={chapter}/>
        <div className="theory-actions actions">
          <button disabled={!chapter} onClick={()=>select(chapter-1)}>이전 단원</button>
          <button disabled={chapter===chapters.length-1} onClick={()=>select(chapter+1)}>다음 단원</button>
          <span className="spacer"/>
          <button aria-pressed={!!done[chapter]} className={done[chapter]?'complete':''}
            onClick={()=>save({...progress,done:{...done,[chapter]:!done[chapter]}})}>{done[chapter]?'✓ 학습완료 · 취소':'학습완료'}</button>
          <button className="primary" onClick={()=>open(0)}>예상문제 풀기 ({c.questions.length})</button>
        </div></article>
        <footer>학습완료 {completed}/16 · 최근 채점 기준 정답 {answers.filter(Boolean).length}/{answers.length} · {stored?'브라우저 로컬 저장':'저장 불가'}</footer>{refs}
      </main></div> :
      <main className="quiz-layout"><article className="panel">
        <div className="qtop"><div><div className="eyebrow">CHAPTER {chapter+1} · 예상문제</div>
          <small>{c.title} · {quiz+1}/{c.questions.length}</small></div>
          <button onClick={()=>open(null)}>← 해당 이론으로 돌아가기</button></div>
        <div className="progress"><span style={{width:(quiz+1)/c.questions.length*100+'%'}}/></div>
        <div className="qstem">{q.stem}</div>
        <div role="group" aria-label="선택지">{q.options.map((o,i)=>
          <button key={i} className={'choice '+(pick===i?'picked ':'')+(show?(o.correct?'right':pick===i?'wrong':''):'')}
            disabled={show} aria-pressed={pick===i} onClick={()=>setPick(i)}>
            <span className="num">{i+1}</span><span>{o.text}</span></button>)}</div>
        {show && pick!==null ? <div className="answerbox" role="status">
          <strong className={q.options[pick].correct?'righttext':'wrongtext'}>{q.options[pick].correct?'정답입니다.':'오답입니다.'} · 정답 {numbers[q.options.findIndex(o=>o.correct)]}</strong>
          {q.options.map((o,i)=><div className="reason" key={i}><strong className={o.correct?'righttext':''}>{numbers[i]} {o.text} · {o.correct?'정답':'오답'}</strong>{o.why}</div>)}
        </div>:<p className="quizstatus">선택지를 고른 후 정답 및 해설을 확인하세요.</p>}
        <div className="quiznav actions">
          <button disabled={!quiz} onClick={()=>open(quiz-1)}>이전 문제</button>
          <button disabled={show||pick===null} className="primary" onClick={grade}>정답 및 해설 확인</button>
          <button onClick={()=>open(quiz+1<c.questions.length?quiz+1:null)}>{quiz+1===c.questions.length?'이론으로 복귀':'다음 문제'}</button>
        </div></article></main>}
    <PrintBook/>
  </>
}

createRoot(document.getElementById('root')!).render(<Reader/>)
