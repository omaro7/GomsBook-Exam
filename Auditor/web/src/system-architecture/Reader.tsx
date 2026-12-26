import {Fragment,useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {units,diagrams,formulas,comparisons} from './content'

const tabs=[['intro','교재 안내'],['theory','이론 학습'],['quiz','예상문제'],['formula','공식·암기표'],['favorite','즐겨찾기'],['wrong','오답노트']] as const
type Mode=typeof tabs[number][0]
type Progress={
  unit:number,q:number,mode:Mode,done:number[],fav:string[],
  answers:Record<string,number>,revealed:Record<string,boolean>,lastWrong:Record<string,boolean>
}
const initial:Progress={unit:0,q:0,mode:'theory',done:[],fav:[],answers:{},revealed:{},lastWrong:{}}
const storage='gomsbook-auditor-system-v1'
const parts=[...new Set(units.map(u=>u.part))]
const items=units.flatMap((u,i)=>u.questions.map((q,j)=>({i,j,q,id:i+'-'+j})))
const digits='①②③④'
function load():Progress{
  try{
    const s={...initial,...JSON.parse(localStorage.getItem(storage)||'{}')}
    if(units[s.unit]?.questions[s.q] && tabs.some(([m])=>m===s.mode)
      && Array.isArray(s.done)&&Array.isArray(s.fav)&&s.answers&&s.revealed&&s.lastWrong)return s
  }catch{}
  return initial
}
function toggle<T>(a:T[],x:T){return a.includes(x)?a.filter(v=>v!==x):[...a,x]}
function Diagram({id}:{id:number}){
  const d=diagrams[id]
  if(!d)return null
  return <div className="diagram"><svg viewBox={'0 0 640 '+(62*d.length+12)} role="img" aria-label={d.join(' → ')}>
    {d.map((t,i)=><g key={i} transform={'translate(0 '+i*62+')'}>
      <rect x="95" y="5" width="450" height="42" rx="7" fill="#e9f4f8" stroke="#8db3c1"/>
      <text x="320" y="31" textAnchor="middle" fontSize="17" fill="#16475b">{t}</text>
      {i<d.length-1&&<path d="M320 47 v17 m-5 -5 l5 5 5 -5" stroke="#498497" fill="none" strokeWidth="2"/>}
    </g>)}</svg><div className="caption">개념 흐름 · 단순화한 학습 도식</div></div>
}
function Reader(){
  const [s,set]=useState(load)
  const [open,expand]=useState(false)
  const [search,find]=useState('')
  const [error,warn]=useState(false)
  const {unit:i,q:j,mode}=s
  const u=units[i],q=u.questions[j],id=i+'-'+j,n=i*3+j
  const done=s.done.includes(i),sel=s.answers[id],rev=s.revealed[id]
  const graded=items.filter(x=>s.revealed[x.id])
  const right=graded.filter(x=>s.answers[x.id]===x.q.answer).length
  const wrong=items.filter(x=>s.lastWrong[x.id])
  const fav=mode==='favorite'
  const review=fav?items.filter(x=>s.fav.includes(x.id)):wrong
  const matches=units.filter(x=>JSON.stringify(x).toLowerCase().includes(search.trim().toLowerCase()))
  useEffect(()=>{
    document.body.dataset.mode=mode
    try{localStorage.setItem(storage,JSON.stringify(s));warn(false)}catch{warn(true)}
  },[s,mode])
  function go(mode:Mode,unit=i,q=j){
    set({...s,mode,unit,q})
    expand(false)
    window.scrollTo(0,0)
  }
  function grade(){
    const answers={...s.answers}
    if(rev)delete answers[id]
    set({...s,answers,revealed:{...s.revealed,[id]:!rev},
      lastWrong:rev?s.lastWrong:{...s.lastWrong,[id]:sel!==q.answer}})
  }
  function reset(){
    if(confirm('완료·정답·즐겨찾기 기록을 모두 삭제하시겠습니까?')){
      set(initial);find('');expand(false);window.scrollTo(0,0)
    }
  }
  return <>
    <header><div className="wrap"><a className="eyebrow" href="/auditor/">GOMSBOOK EXAM / AUDITOR</a>
      <h1>정보시스템감리사 · 시스템구조</h1><p>2027년 시험 대비 학습교재 · v1.0.0 · 이론 + 예상문제 + 선택지별 해설</p></div></header>
    <div className="wrap">
      {error&&<div className="notice">브라우저에서 저장소 사용이 제한되어 있습니다. 종료 후 기록이 유지되지 않을 수 있습니다.</div>}
      <div className="stats">
        <div className="stat"><span>학습 완료</span><b>{s.done.length} / 24</b><div className="progress"><i style={{width:s.done.length/24*100+'%'}}/></div></div>
        <div className="stat"><span>채점 완료</span><b>{graded.length} / 72</b></div>
        <div className="stat"><span>정답률 (채점 기준)</span><b>{graded.length?Math.round(right/graded.length*100)+'%':'—'}</b></div>
        <div className="stat"><span>즐겨찾기 / 오답</span><b>{s.fav.length} / {wrong.length}</b></div>
      </div>
      <nav aria-label="학습 메뉴"><button className="mobile" aria-expanded={open} onClick={()=>expand(!open)}>☰ 목차</button>
        {tabs.map(([m,label])=><button key={m} className={mode===m?'active':''} onClick={()=>go(m)}>{label}</button>)}</nav>
      <div className="layout"><aside className={open?'open':''} aria-label="목차">
        <input type="search" placeholder="단원·용어 검색" aria-label="단원·용어 검색" value={search} onChange={e=>find(e.target.value)}/>
        {matches.map((x,k)=><Fragment key={x.id}>
          {x.part!==matches[k-1]?.part&&<h3>{x.part}</h3>}
          <button className={'toc '+(x.id===i+1?'current':'')} onClick={()=>go('theory',x.id-1,0)}>
            {String(x.id).padStart(2,'0')}. {x.title} {s.done.includes(x.id-1)&&<small>✓</small>}</button>
        </Fragment>)}
        {!matches.length&&<p className="sub">검색 결과 없음</p>}
      </aside>
      <main>
        {mode==='intro'&&<article className="panel source"><div className="meta">ABOUT THIS BOOK</div><h2>교재 사용 안내</h2><p>정보시스템감리사 시스템구조 과목의 수험 대비 독립 학습용 교재입니다. 6개 영역, 24개 단원, 72개 창작 예상문제와 288개 선택지별 해설로 구성했습니다.</p><div className="callout">이론 학습 → 단원 예상문제 → 정답 및 해설 → 오답 복습 → 학습완료 표시. 완료 표시는 다시 누르면 취소됩니다. 문제 화면에서 현재 단원의 이론으로 바로 돌아갈 수 있습니다.</div><h3>학습 영역</h3><table><thead><tr><th>영역</th><th>단원 수</th><th>문항 수</th></tr></thead><tbody>{parts.map(p=>{const n=units.filter(u=>u.part===p).length;return <tr key={p}><td>{p}</td><td>{n}</td><td>{n*3}</td></tr>})}</tbody></table><h3 style={{marginTop:20}}>범위 확인 참고자료</h3><p>공개된 2026년 교육과정과 시험 범위 소개 자료를 참고하여 학습 목차를 독자적으로 구성했습니다. 2027년 공식 세부출제범위 및 2026년 기출 원문을 직접 대조한 교재는 아닙니다. 예상문제와 해설은 자체 작성입니다.</p><p><a href="https://www.nia.or.kr/site/nia_kor/ex/bbs/List.do?cbIdx=99977" target="_blank" rel="noopener">NIA 자격검정 시행공고 목록</a><br/><a href="https://m.infoever.co.kr/module_mobile/course/movie_list.php?classType=2&amp;sale_idx=359" target="_blank" rel="noopener">2026 시스템구조 기본과정 공개 목차</a><br/><a href="https://management.itwiki.kr/w/정보시스템_감리사" target="_blank" rel="noopener">IT 위키 과목별 범위 소개</a></p><h3>학습 기록 관리</h3><p>브라우저 LocalStorage에 저장됩니다. 파일 이동이나 브라우저 변경 시 기록이 이어지지 않을 수 있습니다. </p><button onClick={reset}>학습 기록 전체 초기화</button></article>}
        {mode==='theory'&&<article className="panel">
          <div className="meta">{u.part} · UNIT {String(u.id).padStart(2,'0')} / 24</div>
          <h2>{u.title}</h2><div className="sub">{u.keywords}</div>
          <div className="actions"><button className={done?'done':''} aria-pressed={done} onClick={()=>set({...s,done:toggle(s.done,i)})}>{done?'✓ 학습완료 취소':'학습완료 표시'}</button>
            <button className="primary" onClick={()=>go('quiz',i,0)}>이 단원 예상문제 풀기</button></div>
          <Diagram id={u.id}/>
          {u.sections.map((x,k)=><section className="section" key={k}><h3>{x.title}</h3><p>{x.body}</p></section>)}
          <div className="callout"><b>자가 점검</b><br/>핵심 용어의 정의를 말할 수 있는가? 비교 항목의 차이와 계산 조건을 설명할 수 있는가? 감리 시 어떤 증적을 확인해야 하는가?</div>
        </article>}
        {mode==='quiz'&&<article className="panel">
          <div className="meta">{u.part} · {u.title}</div><div className="sub">전체 {n+1} / 72 · 단원 {j+1} / 3</div>
          <div className="qnav">{u.questions.map((_,k)=><button key={k} className={j===k?'active':s.revealed[i+'-'+k]?'done':''} onClick={()=>go('quiz',i,k)}>문제 {k+1}</button>)}</div>
          <h2>{q.text}</h2><div role="group" aria-label="선택지">{q.options.map((o,k)=>
            <button key={k} className={'option '+(rev?(k===q.answer?'correct':k===sel?'incorrect':''):k===sel?'chosen':'')}
              aria-pressed={sel===k} disabled={rev} onClick={()=>set({...s,answers:{...s.answers,[id]:k}})}>
              <b>{digits[k]}</b><span>{o.text}</span></button>)}</div>
          <div className="actions"><button className="primary" disabled={sel===undefined} onClick={grade}>{rev?'다시 풀기':'정답 및 해설 확인'}</button>
            <button onClick={()=>set({...s,fav:toggle(s.fav,id)})}>{s.fav.includes(id)?'★ 즐겨찾기 해제':'☆ 즐겨찾기'}</button>
            <button onClick={()=>go('theory')}>현재 단원 이론으로</button></div>
          {rev&&<><div className="callout" role="status"><b className={sel===q.answer?'right':'wrong'}>{sel===q.answer?'정답입니다.':'오답입니다.'} 정답: {digits[q.answer]}</b><br/>{q.options[q.answer].why}</div>
            <h3>선택지별 상세 해설</h3>{q.options.map((o,k)=><div className="explain" key={k}><b className={k===q.answer?'right':''}>{digits[k]} {o.text} {k===q.answer?'(정답)':'(오답)'}</b><p>{o.why}</p></div>)}</>}
        </article>}
        {mode==='formula'&&<article className="panel"><div className="meta">QUICK REVIEW</div><h2>공식 및 암기 비교표</h2>
          <p className="sub">공식은 조건과 단위를 함께 기억하세요. 단원 번호를 눌러 계산 예제로 이동합니다.</p>
          <table><thead><tr><th>항목</th><th>공식 / 조건</th><th>단원</th></tr></thead><tbody>
          {formulas.map(([a,b,c])=><tr key={a}><td>{a}</td><td className="formula">{b}</td><td><button onClick={()=>go('theory',Number(c)-1,0)}>{c}</button></td></tr>)}</tbody></table>
          <h3 style={{marginTop:22}}>혼동하기 쉬운 비교</h3><table><tbody>{comparisons.map(([a,b])=><tr key={a}><th>{a}</th><td>{b}</td></tr>)}</tbody></table></article>}
        {(fav||mode==='wrong')&&<article className="panel"><div className="meta">REVIEW</div><h2>{fav?'즐겨찾기':'오답노트'} · {review.length}문항</h2>
          <p className="sub">{fav?'즐겨찾기에 등록한 문항을 다시 학습합니다.':'현재 채점 결과가 오답인 문항을 모았습니다. 다시 풀어 정답 처리하면 목록에서 제외됩니다.'}</p>
          {review.map(x=><div key={x.id} className="listrow"><button onClick={()=>go('quiz',x.i,x.j)}>{x.i*3+x.j+1}. {x.q.text}</button><span className="pill">{units[x.i].title}</span></div>)}
          {!review.length&&<div className="callout">아직 등록된 문항이 없습니다.</div>}</article>}
      </main></div></div>
    <div className="dock"><div className="wrap" id="dockInner">
      {mode==='theory'?<><button disabled={!i} onClick={()=>go('theory',i-1,0)}>← 이전 단원</button>
        <button className="primary" onClick={()=>go('quiz',i,0)}>예상문제 풀기</button>
        <button disabled={i===units.length-1} onClick={()=>go('theory',i+1,0)}>다음 단원 →</button></>:
      mode==='quiz'?<><button disabled={!n} onClick={()=>go('quiz',items[n-1].i,items[n-1].j)}>← 이전 문제</button>
        <button onClick={()=>go('theory')}>현재 단원 이론</button>
        <button className="primary" disabled={n===items.length-1} onClick={()=>go('quiz',items[n+1].i,items[n+1].j)}>다음 문제 →</button></>:
      <button className="primary" onClick={()=>go('theory')}>이론 학습으로</button>}
    </div></div>
  </>
}
createRoot(document.getElementById('root')!).render(<Reader/>)
