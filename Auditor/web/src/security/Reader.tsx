import {Fragment,useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {PARTS,units} from './content'

const key='gomsbook-auditor-security-v1'
const questions=units.flatMap(u=>u.questions.map(q=>({...q,unit:u.id})))
const digits='①②③④'
type Flags=Record<string,boolean>
type Progress={done:Flags,favorites:Flags,answers:Record<string,{selected:number,correct:boolean}>,wrong:Flags,last:number}
type Mode='theory'|'favorites'|'wrong'|'sources'
function load():Progress{
  const empty={done:{},favorites:{},answers:{},wrong:{},last:1}
  try{
    const s={...empty,...JSON.parse(localStorage.getItem(key)||'{}')}
    if(units[s.last-1]&&s.done&&s.favorites&&s.answers&&s.wrong)return s
  }catch{}
  return empty
}
function backup(st:Progress){
  const url=URL.createObjectURL(new Blob([JSON.stringify(st,null,2)],{type:'application/json'}))
  const a=document.createElement('a')
  a.href=url
  a.download='GomsBook-Security-Progress.json'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
const sources=<><h3>기출·감리 참고자료</h3><p>제27회(2026년) 정보시스템감리사 필기시험 A형 문제 및 가답안, 보안 101~120번(인쇄 페이지 21~25). 출제 주제 참고용이며 문제 원문이나 공식 확정답안은 수록하지 않았다.</p><p>정보시스템감리점검해설서 V3.0, 시스템개발 / 요구분석 / 시스템아키텍처 SD21-1-C1(보안요건). 보안정책 및 위협·취약성 분석 점검 관점 참고.</p><h3>표준 및 공식 참고 링크</h3><p><a href="https://top10.owasp.org/2025/ko/0x00_2025-Introduction/" target="_blank" rel="noopener">OWASP Top 10:2025</a> · 웹 애플리케이션 보안 위험 분류</p><p><a href="https://owasp.org/API-Security/" target="_blank" rel="noopener">OWASP API Security Project</a> · API 위험 및 대책</p><p><a href="https://www.rfc-editor.org/info/rfc9846/" target="_blank" rel="noopener">RFC 9846 (TLS 1.3)</a> · TLS 보안 채널 (기존 RFC 8446 대체)</p><p><a href="https://datatracker.ietf.org/doc/rfc4033/" target="_blank" rel="noopener">RFC 4033 (DNSSEC)</a> · DNS 보안 개요</p><p><a href="https://www.nist.gov/cyberframework" target="_blank" rel="noopener">NIST CSF</a> · 사이버보안 위험관리</p><p><a href="https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&amp;chrClsCd=010202&amp;efYd=20260911&amp;lsiSeq=283839" target="_blank" rel="noopener">개인정보 보호법 (2026-09-11 시행본)</a> · 제26조, 제33조, 제34조 등</p><p className="muted">기준: 2026-12-26. 법령·표준의 전체 최신 개정 및 공식 시험 출제범위는 별도로 확인해야 한다. 이 교재는 기출 주제 기반 자체 학습 자료이다.</p></>
function Theory({u}:{u:typeof units[number]}){
  return <><div className="eyebrow">{PARTS[u.part]} · UNIT {String(u.id).padStart(2,'0')}</div>
    <h2>{u.title}</h2>
    <span className="tag">{u.exam}</span>
    <h3>1. 핵심 이론</h3>
    <p>{u.intro}</p>
    <h3>2. 핵심 용어 및 비교</h3>
    <div className="tablewrap">
    <table>
    <thead>
    <tr>
    <th>개념</th>
    <th>정의 · 구별 기준</th>
    </tr>
    </thead>
    <tbody>{u.terms.map((t,i)=><tr key={i}><td>{t.name}</td><td>{t.desc}</td></tr>)}</tbody></table></div>
    <h3>3. 감리 관점 및 점검 증적</h3><div className="note">{u.audit}</div>
    <h3>4. 시험 함정 및 암기 포인트</h3><div className="note warn">{u.trap}</div></>
}
function PrintBook(){
  return <div id="printAll"><h1>GomsBook-Exam · 정보시스템 감리사 보안</h1><p>v1.0.0 | 24단원 · 72문항</p>
    {units.map(u=><article key={u.id}><Theory u={u}/><h3>5. 예상문제</h3>
      {u.questions.map(q=><Fragment key={q.id}><p><b>{q.id}. {q.prompt}</b></p>
        {q.options.map((v,i)=><div key={i}>{digits[i]} {v}</div>)}
        <p><b>정답 {digits[q.answer]}</b></p>
        {q.options.map((v,i)=><p key={i}>{digits[i]} {v}: {q.explanations[i]}</p>)}
      </Fragment>)}</article>)}
    <article><h2>참고자료</h2>{sources}</article></div>
}
function Reader(){
  const [s,set]=useState(load)
  const [error,warn]=useState(false)
  const [mode,switchTo]=useState<Mode>('theory')
  const [open,expand]=useState(false)
  const [term,search]=useState('')
  const [pool,start]=useState<typeof questions>([])
  const [pos,jump]=useState(0)
  const [pick,choose]=useState<number|null>(null)
  const [shown,reveal]=useState(false)
  const q=pool[pos],u=units[(q?.unit??s.last)-1]
  const fav=mode==='favorites',review=fav||mode==='wrong'
  const completed=units.filter(x=>s.done[x.id]).length
  const answers=Object.values(s.answers)
  const wrong=questions.filter(x=>s.wrong[x.id])
  const qs=fav?questions.filter(x=>s.favorites[x.id]):wrong
  const us=fav?units.filter(x=>s.favorites['u'+x.id]):[]
  const matches=units.filter(x=>JSON.stringify(x).toLowerCase().includes(term.trim().toLowerCase()))
  useEffect(()=>{
    try{localStorage.setItem(key,JSON.stringify(s));warn(false)}catch{warn(true)}
  },[s])
  useEffect(()=>{document.body.classList.toggle('quizmode',!!q)},[q])
  function move(i:number){jump(i);choose(null);reveal(false);window.scrollTo(0,0)}
  function go(m:Mode,id=s.last){
    switchTo(m);expand(false);start([]);move(0)
    if(m==='theory')set({...s,last:id})
  }
  function quiz(list:typeof questions,index=0){start(list);expand(false);move(index)}
  function toggle(id:string){set({...s,favorites:{...s.favorites,[id]:!s.favorites[id]}})}
  function favorite(id:string){
    return <button className={s.favorites[id]?'active':''} aria-pressed={!!s.favorites[id]} onClick={()=>toggle(id)}>{s.favorites[id]?'★ 즐겨찾기 해제':'☆ 즐겨찾기'}</button>
  }
  function grade(){
    if(pick===null||shown)return
    const correct=pick===q.answer,wrong={...s.wrong}
    if(correct)delete wrong[q.id]
    else wrong[q.id]=true
    set({...s,wrong,answers:{...s.answers,[q.id]:{selected:pick,correct}}})
    reveal(true)
    requestAnimationFrame(()=>document.getElementById('explanation')?.scrollIntoView({block:'nearest'}))
  }
  return <>
    <header><div><small><a href="/auditor/">GOMSBOOK EXAM · AUDITOR</a></small><h1>정보시스템 감리사 | 보안</h1><small>학습교재 v1.0.0 · 2027 대비</small></div>
      <div id="summary"><div>학습 완료<b>{completed} / 24</b></div><div>풀이 문항<b>{answers.length} / 72</b></div>
        <div>최근 답안 정답률<b>{answers.length?Math.round(answers.filter(a=>a.correct).length/answers.length*100)+'%':'—'}</b></div>
        <div>오답<b>{wrong.length}</b></div></div>
      <button id="mobilemenu" aria-expanded={open} onClick={()=>expand(!open)}>목차</button>
    </header>
    <div className="shell"><aside className={open?'open':''}>
      <input className="search" placeholder="단원·용어 검색" aria-label="단원 및 용어 검색" value={term} onChange={e=>search(e.target.value)}/>
      <div id="sideProgress"><p className="muted">학습 진도 {Math.round(completed/24*100)}%</p>
        <div className="meter"><span style={{width:completed/24*100+'%'}}/></div>
        {error&&<p className="badtext">브라우저 저장 기능을 사용할 수 없습니다.</p>}</div>
      <nav>{matches.map((x,i)=><Fragment key={x.id}>
        {matches[i-1]?.part!==x.part&&<div className="part">{PARTS[x.part]}</div>}
        <button className={'navitem '+(mode==='theory'&&x.id===s.last?'current ':'')+(s.done[x.id]?'done':'')} onClick={()=>go('theory',x.id)}>
          <span>{s.done[x.id]?'✓':String(x.id).padStart(2,'0')}</span>{x.title}</button>
      </Fragment>)}{!matches.length&&<p className="muted">검색 결과가 없습니다.</p>}</nav>
    </aside>
    <main><div className="toolbar" id="studytoolbar">
      <button className={mode==='theory'?'active':''} onClick={()=>go('theory')}>이론</button>
      <button onClick={()=>quiz(questions)}>전체 예상문제</button>
      <button className={fav?'active':''} onClick={()=>go('favorites')}>즐겨찾기</button>
      <button className={mode==='wrong'?'active':''} onClick={()=>go('wrong')}>오답노트</button>
      <button className={mode==='sources'?'active':''} onClick={()=>go('sources')}>참고자료</button>
      <span className="spacer"/><button onClick={()=>window.print()}>인쇄 / PDF</button></div>
    <div id="content" aria-live="polite">
      {q?<section className="quiz"><div className="toolbar">
        <button onClick={()=>go('theory',q.unit)}>← 이론으로 돌아가기</button>
        {review&&<button onClick={()=>go(mode)}>목록으로</button>}<span className="spacer"/>{favorite(q.id)}</div>
        <article className="card"><div className="eyebrow">UNIT {String(u.id).padStart(2,'0')} · {u.title}</div>
          <div className="controls"><b>문제 {pos+1} / {pool.length}</b><span className="muted">문항 {q.id}</span></div>
          <div className="meter"><span style={{width:(pos+1)/pool.length*100+'%'}}/></div>
          <div className="question">{q.prompt}</div>
          <div role="group" aria-label="선택지">{q.options.map((v,i)=><button key={i}
            className={'option '+(shown?(i===q.answer?'correct':i===pick?'wrong':''):pick===i?'selected':'')}
            aria-pressed={pick===i} disabled={shown} onClick={()=>choose(i)}>{digits[i]} {v}</button>)}</div>
          {shown&&<div className="answerblock" id="explanation">
            <h3 className={pick===q.answer?'goodtext':'badtext'}>{pick===q.answer?'정답입니다':'오답입니다'} · 정답 {digits[q.answer]}</h3>
            <p>{q.explanations[q.answer]}</p><h3>선택지별 상세 해설</h3>
            {q.options.map((v,i)=><div className="explain" key={i}><b className={i===q.answer?'goodtext':''}>{digits[i]} {v} · {i===q.answer?'정답':'오답'}</b>
              <br/>{q.explanations[i]}{i!==q.answer&&' 이 문항의 판단 기준은 '+q.options[q.answer]+'이다.'}</div>)}
            <div className="note warn">{u.trap}</div></div>}</article>
        <div className="qnav"><button disabled={!pos} onClick={()=>move(pos-1)}>← 이전문제</button>
          <button className="primary" disabled={pick===null||shown} onClick={grade}>정답 및 해설 확인</button>
          <button disabled={pos===pool.length-1} onClick={()=>move(pos+1)}>다음문제 →</button></div>
        {shown&&pos===pool.length-1&&<div className="controls"><button onClick={()=>go('theory',q.unit)}>이론 복귀</button><button onClick={()=>go('wrong')}>오답노트 열기</button></div>}
      </section>:mode==='theory'?<>
        <article className="card"><Theory u={u}/><div className="controls">
          <button className={s.done[u.id]?'active':''} aria-pressed={!!s.done[u.id]} onClick={()=>set({...s,done:{...s.done,[u.id]:!s.done[u.id]}})}>{s.done[u.id]?'✓ 학습완료 (취소)':'학습완료'}</button>
          {favorite('u'+u.id)}<button className="primary" onClick={()=>quiz(questions.filter(x=>x.unit===u.id))}>예상문제 풀기 · 3문항</button></div></article>
        <div className="controls"><button disabled={u.id===1} onClick={()=>go('theory',u.id-1)}>← 이전 단원</button>
          <span className="muted">{u.id} / 24 단원</span><button disabled={u.id===24} onClick={()=>go('theory',u.id+1)}>다음 단원 →</button></div>
      </>:review?<article className="card"><div className="eyebrow">REVIEW</div><h2>{fav?'즐겨찾기':'오답노트'}</h2>
        <p className="muted">{fav?'저장한 이론 단원과 문제를 다시 학습합니다.':'최근 오답 문항입니다. 다시 풀어 정답을 확인하면 자동으로 제거됩니다.'}</p>
        {!!qs.length&&<button className="primary" onClick={()=>quiz(qs)}>{qs.length}문항 풀기</button>}
        {us.map(x=><div className="listitem" key={x.id}><div><span className="tag">이론</span> <b>{x.title}</b></div>
          <div><button onClick={()=>go('theory',x.id)}>열기</button> <button onClick={()=>toggle('u'+x.id)}>해제</button></div></div>)}
        {qs.map((x,i)=><div className="listitem" key={x.id}><div><span className="tag">{x.id}</span> <b>{x.prompt}</b> <span className="muted">{units[x.unit-1].title}</span></div>
          <div><button onClick={()=>quiz(qs,i)}>풀기</button>{fav&&<button onClick={()=>toggle(x.id)}>해제</button>}</div></div>)}
        {!us.length&&!qs.length&&<p>등록된 항목이 없습니다.</p>}</article>:
        <article className="card"><h2>교재 참고자료</h2>{sources}<h3>학습 데이터</h3>
          <p>브라우저 LocalStorage에 학습완료, 즐겨찾기, 최근 응답, 오답을 저장합니다. 파일 이동·브라우저 변경 시 저장 데이터가 공유되지 않을 수 있습니다.</p>
          <button onClick={()=>backup(s)}>진도 JSON 백업</button></article>}
    </div>
    {!q&&<footer id="footer">GomsBook-Exam · 개인 학습용 · 예상문제는 신규 작성 문항이며 공식 기출문제 원문이 아닙니다.</footer>}
    </main></div><PrintBook/>
  </>
}
createRoot(document.getElementById('root')!).render(<Reader/>)
