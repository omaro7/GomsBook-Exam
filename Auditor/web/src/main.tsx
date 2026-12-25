import Dashboard from './Dashboard';
import TodayReview from './repetition/TodayReview';
import Account,{useLearner} from './learner/Account';
import Analytics,{HomeAnalytics} from './analytics/Analytics';
import { useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';
import StudyMode from './study/StudyMode';
import MockExam from './exam/MockExam';
import Flashcards from './flashcards/Flashcards';
import ReviewHub from './review/ReviewHub';
import type {ReviewMode} from './review/engine';

type IconName = 'home'|'book'|'exam'|'cards'|'star'|'chart'|'repeat'|'arrow'|'menu'|'close'|'library';
const paths: Record<IconName, string> = {
  home: 'M3 10.5 12 3l9 7.5V21h-6v-7H9v7H3z', book: 'M12 6C9 3 5 3 2 4v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-3-1-7-1-10 2zm0 0v15', exam:'M8 4H5v18h14V4h-3M8 2h8v5H8zM8 11h8M8 15h8M8 19h5', cards:'M5 3h15v15H5zM2 7v15h15', star:'m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2L3 9.6l6.2-.9z', chart:'M3 3v18h18M7 17v-5m5 5V8m5 9V4', repeat:'M3 9h15l-4-4m7 10H6l4 4M18 9l-4 4M6 15l4-4', arrow:'M5 12h14m-6-6 6 6-6 6', menu:'M4 6h16M4 12h16M4 18h16', close:'m6 6 12 12M18 6 6 18',library:'M4 3h4v18H4zm6 0h4v18h-4zm6 1 4-1 3 17-4 1z'
};
function Icon({name, size=22}:{name:IconName;size?:number}) {return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]}/></svg>}
const modules = [
  {id:'study',title:'공부 모드',desc:'기출문제와 핵심 용어 학습',icon:'book',stage:'05'},
  {id:'exam',title:'모의고사',desc:'실전처럼 문제 풀기',icon:'exam',stage:'07'},
  {id:'cards',title:'암기카드',desc:'핵심 개념 반복 암기',icon:'cards',stage:'04'},
  {id:'favorites',title:'즐겨찾기',desc:'저장한 문제와 카드 다시 보기',icon:'star',stage:'05'},
  {id:'repeat',title:'복습하기',desc:'오답·미응답·어려운 카드 복습',icon:'repeat',stage:'06'},
  {id:'stats',title:'학습 통계',desc:'진도 및 학습 결과 확인',icon:'chart',stage:'08'},
] as const;
const subjects = [{name:'감리 및 사업관리',count:25,range:'1–25'},{name:'소프트웨어 공학',count:25,range:'26–50'},{name:'데이터베이스',count:25,range:'51–75'},{name:'시스템 구조',count:25,range:'76–100'},{name:'보안',count:20,range:'101–120'}];
type Module = typeof modules[number];
type Sheet = {title:string;desc:string;stage?:string};
function App(){
 const learner=useLearner();
 const [study,setStudy]=useState<{category:string;filter:'전체'|'즐겨찾기';ids?:string[]}|null>(null);
 const [exam,setExam]=useState(!!learner.saved.activeExam);
 const [stats,setStats]=useState(false);
 const [reviewCategory,setReviewCategory]=useState("전체 과목");
 const [flash,setFlash]=useState(false);
 const [flashIds,setFlashIds]=useState<string[]|undefined>();
 const [review,setReview]=useState<ReviewMode|null>(null);
 const [returnReview,setReturnReview]=useState<ReviewMode|null>(null);
 const examRunning=useRef(false);
 const setExamRunning=useRef((active:boolean)=>{examRunning.current=active;}).current;
 const mayLeave=()=>{if(examRunning.current){window.alert('진행 중인 시험을 먼저 제출하세요. 저장된 답안은 재접속 시 복원됩니다.');return false}return true};
 const openExam=()=>{if(exam)return;if(!mayLeave())return;setStats(false);setStudy(null);setFlash(false);setReview(null);setReturnReview(null);setExam(true);window.scrollTo(0,0);};
 const openStudy=(category='전체 과목',filter:'전체'|'즐겨찾기'='전체')=>{if(!mayLeave())return;setStats(false);setExam(false);setFlash(false);setReview(null);setReturnReview(null);setStudy({category,filter});window.scrollTo(0,0);};
 const openFlash=()=>{if(flash&&!flashIds)return;if(!mayLeave())return;setStats(false);setExam(false);setStudy(null);setReview(null);setReturnReview(null);setFlashIds(undefined);setFlash(true);window.scrollTo(0,0);};
 const [sheet,setSheet]=useState<Sheet>({title:'',desc:''});
 const dialog=useRef<HTMLDialogElement>(null);
 const open=(next:Sheet)=>{setSheet(next);dialog.current?.showModal();};
 const openReview=(mode:ReviewMode,category="전체 과목")=>{if(!mayLeave())return;setStats(false);setExam(false);setStudy(null);setFlash(false);setReturnReview(null);setReviewCategory(category);setReview(mode);window.scrollTo(0,0);};
 const launchQuestions=(ids:string[],mode:ReviewMode)=>{setReturnReview(mode);setReview(null);setStudy({category:'전체 과목',filter:'전체',ids});window.scrollTo(0,0);};
 const launchCards=(ids:string[],mode:ReviewMode)=>{setReturnReview(mode);setReview(null);setFlashIds(ids);setFlash(true);window.scrollTo(0,0);};
 const openStats=()=>{if(!mayLeave())return;setExam(false);setStudy(null);setFlash(false);setReview(null);setReturnReview(null);setStats(true);window.scrollTo(0,0);};
 const openModule=(m:Module)=>m.id==='study'?openStudy():m.id==='exam'?openExam():m.id==='cards'?openFlash():m.id==='favorites'?openReview('questions'):m.id==='repeat'?openReview('wrong'):openStats();
 const home=()=>{if(!mayLeave())return;setStats(false);setExam(false);setStudy(null);setFlash(false);setReview(null);setReturnReview(null);window.scrollTo({top:0,behavior:'smooth'});};
 const learningHome=()=>{if(returnReview)openReview(returnReview,reviewCategory);else home();};
 const more=()=>open({title:'서비스 안내',desc:'현재 학습 홈 화면을 제공하고 있습니다. 문제 등록 및 AI 지식 관리는 기존 관리자 사이트에서 이용할 수 있습니다.'});
 const practice=(mode:string)=>{if(mayLeave())location.href='/practice/?mode='+mode};
 const nav=[{label:'홈',icon:'home',run:home},{label:'공부',icon:'book',run:()=>{if(mayLeave())location.href='/practice/'}},{label:'모의고사',icon:'exam',run:()=>{if(mayLeave())location.href='/practice/?mode=setup'}},{label:'암기노트',icon:'cards',run:()=>{if(mayLeave())location.href='/practice/?mode=notes'}},{label:'더보기',icon:'menu',run:more}] as const;
 return <>
  <a className="skip" href="#main">본문 바로가기</a>
  <aside className="sidebar" aria-label="PC 메뉴"><a className="logo" href="/auditor/"><span className="mark">G</span><span>GomsBook<small>EXAM · AUDITOR</small></span></a><p className="side-label">학습 메뉴</p><nav>{nav.slice(0,4).map((n,i)=><button key={n.label} className={(exam?i===2:study?i===1:flash?i===3:review||stats?false:i===0)?'active':''} aria-current={(exam?i===2:study?i===1:flash?i===3:review||stats?false:i===0)?'page':undefined} onClick={n.run}><Icon name={n.icon}/>{n.label}</button>)}{modules.slice(3).map(m=><button key={m.id} className={stats&&m.id==='stats'?'active':undefined} onClick={()=>practice(m.id==='favorites'?'stars':m.id)}><Icon name={m.icon}/>{m.title}</button>)}</nav><div className="side-foot">정보시스템 감리사<br/><small>2004–2026</small></div></aside>
  <div className="layout"><header className="topbar"><a className="mobile-logo" href="/auditor/"><span className="mark">G</span><span>GomsBook <small>EXAM</small></span></a><span className="desktop-heading">{exam?'모의고사':study?'공부 모드':flash?'암기카드':review?'즐겨찾기 및 복습':stats?'학습 통계':'학습 홈'}</span><button data-user={learner.username} type="button" className="displayBtn" data-display="" aria-label="화면 설정">가<span>가</span></button><button className="icon-button" onClick={more} aria-label="서비스 안내"><Icon name="menu"/></button></header>
  <main id="main">{exam?<MockExam onHome={home} onRunning={setExamRunning}/>:flash?<Flashcards key={flashIds?.join(',')??'all'} initialIds={flashIds} onHome={learningHome}/>:study?<StudyMode key={study.category+study.filter+(study.ids?.join(',')??'')} initialIds={study.ids} initialCategory={study.category} initialFilter={study.filter} onHome={learningHome}/>:review?<ReviewHub key={review+reviewCategory} initialCategory={reviewCategory} initialMode={review} onHome={home} onQuestions={launchQuestions} onCards={launchCards}/>:stats?<Analytics onHome={home} onReview={c=>openReview("wrong",c)} onStudy={c=>openStudy(c)}/>:<><Dashboard/>{learner.questions.length>0&&<details><summary>별도 승인 문항 전용 도구 및 기록</summary><section className="hero" aria-labelledby="hero-title"><div className="hero-copy"><span className="hero-tag">2026년 A형 · 제27회</span><h2 id="hero-title">기출문제로 시작하는<br/>감리사 학습</h2><p>5개 과목 · 공개 {learner.questions.length}문항</p><button className="primary" onClick={()=>openModule(modules[0])}>공부 모드 <Icon name="arrow" size={18}/></button></div><div className="hero-art" aria-hidden="true"><div className="paper back"/><div className="paper front"><Icon name="book" size={46}/><i/><i/><i/></div><span className="spark">✦</span></div></section>
  <TodayReview onCards={ids=>{if(!mayLeave())return;setReturnReview(null);setFlashIds(ids);setFlash(true);window.scrollTo(0,0)}} onQuestions={ids=>{if(!mayLeave())return;setReturnReview(null);setStudy({category:"전체 과목",filter:"전체",ids});window.scrollTo(0,0)}}/>
  <section className="section" aria-labelledby="quick-title"><div className="section-head"><h2 id="quick-title">학습 메뉴</h2><span>나에게 맞는 학습 방식</span></div><div className="module-grid">{modules.map((m,i)=><button className="module" key={m.id} onClick={()=>openModule(m)}><span className={'tile-icon tone-'+i}><Icon name={m.icon}/></span><span className="module-copy"><strong>{m.title}</strong><span>{m.desc}</span></span><span className="pending">DB 연동</span></button>)}</div></section>
  <section className="section" aria-labelledby="subject-title"><div className="section-head"><h2 id="subject-title">과목별 학습</h2><span>2026년 A형</span></div><div className="subject-list">{subjects.map((s,i)=><button className="subject" key={s.name} onClick={()=>openStudy(s.name)}><span className="subject-no">0{i+1}</span><span className="subject-name">{s.name}</span><span className="count">{learner.questions.filter(q=>q.category===s.name).length}문항</span><Icon name="arrow" size={16}/></button>)}</div><p className="note">현재 공개 및 검토된 학습 문항 수입니다.</p></section>
  <section className="section progress" aria-labelledby="progress-title"><div className="section-head"><h2 id="progress-title">나의 학습 현황</h2><span>계정 기준</span></div><HomeAnalytics onOpen={openStats}/></section>
  </details>}</>}</main><footer>© GomsBook · 정보시스템 감리사 <span>2004–2026</span></footer></div>
  <nav className="bottom-nav" aria-label="모바일 메뉴">{nav.map((n,i)=><button key={n.label} className={(exam?i===2:study?i===1:flash?i===3:review||stats?false:i===0)?'active':''} aria-current={(exam?i===2:study?i===1:flash?i===3:review||stats?false:i===0)?'page':undefined} onClick={n.run}><Icon name={n.icon} size={22}/><span>{n.label}</span></button>)}</nav>
  <dialog ref={dialog} aria-labelledby="sheet-title" className="sheet" onClick={e=>{if(e.target===e.currentTarget)dialog.current?.close()}}><div className="sheet-inner"><div className="sheet-head"><h2 id="sheet-title">{sheet.title}</h2><button className="icon-button" aria-label="닫기" onClick={()=>dialog.current?.close()}><Icon name="close"/></button></div><p>{sheet.desc}</p><button className="sheet-close" onClick={()=>{dialog.current?.close();practice('stats')}}>학습 통계</button><button className="an-link" onClick={()=>{dialog.current?.close();practice('stars')}}>즐겨찾기</button><button className="an-link" onClick={()=>practice('repeat')}>오답 반복학습</button>{sheet.stage?<p className="sheet-status">Stage {sheet.stage} 개발 예정 · 현재는 학습 화면 준비 단계입니다.</p>:<a className="admin-link" href="/auditor/admin/">관리자 사이트로 이동 <Icon name="arrow" size={17}/></a>}<p>학습자: {learner.username}</p><button className="sheet-close" onClick={()=>{if(mayLeave())void learner.logout().catch(()=>{})}}>로그아웃</button><button className="sheet-close" onClick={()=>dialog.current?.close()}>확인</button></div></dialog>
 </>;
}
createRoot(document.getElementById('root')!).render(<Account><App/></Account>);
