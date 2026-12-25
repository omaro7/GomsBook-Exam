export const HISTORY_KEY='gomsbook-auditor-activity-v1';
export const GOAL_KEY='gomsbook-auditor-goal-v1';
export const MAX_EVENTS=5000;
export type Activity = {kind:'study';at:number;id:string;correct:boolean}|{kind:'card';at:number;id:string;rating:'hard'|'normal'|'easy'}|{kind:'exam';at:number;scope:string;total:number;correct:number;wrong:number;unanswered:number};
export type History={events:Activity[];truncated:boolean};
export type Question={questionId:string;category:string};
export type Card={id:string;category:string};
export type Study=Record<string,{correct:boolean}>;
export type Exam=Record<string,{correct:boolean;choice:number|null;submittedAt:number}>;
export type Ratings=Record<string,{rating?:'hard'|'normal'|'easy'}>;
const obj=(x:unknown):x is Record<string,unknown>=>!!x&&typeof x==='object'&&!Array.isArray(x);
const count=(x:unknown):x is number=>typeof x==='number'&&Number.isSafeInteger(x)&&x>=0;
function valid(x:unknown):x is Activity{
 if(!obj(x)||typeof x.at!=='number'||!Number.isFinite(x.at)||x.at<0||x.at>8640000000000000)return false;
 if(x.kind==='exam')return typeof x.scope==='string'&&x.scope.length>0&&x.scope.length<=80&&count(x.total)&&x.total>0&&count(x.correct)&&count(x.wrong)&&count(x.unanswered)&&x.correct+x.wrong+x.unanswered===x.total;
 if(typeof x.id!=='string'||!x.id.startsWith('AUDITOR-')||x.id.length>160)return false;
 return x.kind==='study'?typeof x.correct==='boolean':x.kind==='card'&&['hard','normal','easy'].includes(String(x.rating));
}
export function parseHistory(raw:string|null):History{
 try{const x=JSON.parse(raw??'null');if(!obj(x)||!Array.isArray(x.events))return {events:[],truncated:false};const events=x.events.filter(valid).sort((a,b)=>a.at-b.at);return {events:events.slice(-MAX_EVENTS),truncated:x.truncated===true||events.length>MAX_EVENTS};}catch{return {events:[],truncated:false};}
}
export function appendHistory(history:History,event:Activity):History{
 if(!valid(event))return history;const events=[...history.events,event].sort((a,b)=>a.at-b.at);return {events:events.slice(-MAX_EVENTS),truncated:history.truncated||events.length>MAX_EVENTS};
}
export function recordActivity(event:Activity):boolean{try{localStorage.setItem(HISTORY_KEY,JSON.stringify(appendHistory(parseHistory(localStorage.getItem(HISTORY_KEY)),event)));return true;}catch{return false;}}
export function percent(n:number,d:number):number|null{return d?Math.round(n/d*1000)/10:null;}
export function overview(qs:readonly Question[],cards:readonly Card[],study:Study,exam:Exam,ratings:Ratings){
 const subjects=[...new Set(qs.map(q=>q.category))].map(category=>{
  const pool=qs.filter(q=>q.category===category), attempted=pool.filter(q=>study[q.questionId]);
  const wrong=pool.filter(q=>study[q.questionId]?.correct===false||(exam[q.questionId]?.choice!=null&&exam[q.questionId]?.correct===false)).length;
  return {category,total:pool.length,studied:attempted.length,correct:attempted.filter(q=>study[q.questionId].correct).length,wrong};
 });
 const studied=subjects.reduce((n,s)=>n+s.studied,0),correct=subjects.reduce((n,s)=>n+s.correct,0);
 const rating={hard:0,normal:0,easy:0,new:0};for(const c of cards)rating[ratings[c.id]?.rating??'new']++;
 return {total:qs.length,studied,correct,progress:percent(studied,qs.length),accuracy:percent(correct,studied),subjects,wrong:subjects.reduce((n,s)=>n+s.wrong,0),rating,cardTotal:cards.length,cardReviewed:cards.length-rating.new};
}
// Calendar days use local browser timezone; calendar arithmetic, not fixed 24h offsets.
export function dayKey(d:Date){return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;}
export function offsetDay(d:Date,n:number){return new Date(d.getFullYear(),d.getMonth(),d.getDate()+n,12);}
export function daily(events:readonly Activity[],now:Date,days:number){
 const result=Array.from({length:days},(_,i)=>({day:dayKey(offsetDay(now,i-days+1)),study:0,card:0,exam:0}));const lookup=new Map(result.map(r=>[r.day,r]));
 for(const e of events){if(e.at>now.getTime())continue;const row=lookup.get(dayKey(new Date(e.at)));if(row)row[e.kind]++;}return result;
}
export function streak(events:readonly Activity[],now:Date){const dates=new Set(events.filter(e=>e.at<=now.getTime()).map(e=>dayKey(new Date(e.at))));let offset=dates.has(dayKey(now))?0:-1,n=0;while(dates.has(dayKey(offsetDay(now,offset)))){n++;offset--;}return n;}
export function monthDays(events:readonly Activity[],month:Date,now:Date){const first=new Date(month.getFullYear(),month.getMonth(),1,12),length=new Date(month.getFullYear(),month.getMonth()+1,0).getDate();const counts=new Map<string,number>();for(const e of events){if(e.at<=now.getTime()){const key=dayKey(new Date(e.at));counts.set(key,(counts.get(key)??0)+1);}}return {padding:(first.getDay()+6)%7,days:Array.from({length},(_,i)=>{const key=dayKey(offsetDay(first,i));return {key,day:i+1,count:counts.get(key)??0};})};}
export function examHistory(events:readonly Activity[],scope:string){return events.filter((e):e is Extract<Activity,{kind:'exam'}>=>e.kind==='exam'&&e.scope===scope).sort((a,b)=>a.at-b.at);}
export function parseGoal(raw:string|null){const n=Number(raw);return raw!==null&&Number.isInteger(n)&&n>=10&&n<=100?n:80;}
