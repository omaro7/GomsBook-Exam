import type {Plan} from '../repetition/engine';
import type {Rich} from '../components/RichQuestion';
import type {ExamSaved,StudySaved} from '../review/engine';
import type {Records,RecordEntry} from '../flashcards/engine';
import type {History} from '../analytics/engine';
export type Question={id:string;questionId:string;revision:number;year:number;examType:string;category:string;questionNo:number;question:string;options:string[];optionNos:number[];sourcePage:number|null;answerStatus:string;terms:{name:string;definition:string;english?:string;related?:string[]}[];rich:Rich;slots:string[]};
export type Grade={choice:number;correct:boolean;answer:number;revision:number};
export type Explanation={explanation:string;choices:{number:number;explanation:string}[];available:boolean};
export type Saved={exam?:ExamSaved;activeExam?:string|null;study:StudySaved;cards:Records;history:History};
let account='';
export function setAccount(name:string){account=name;}
export const base='/auditor/api/v1/learner';
export async function request<T>(path:string,method='GET',body?:unknown):Promise<T>{const r=await fetch(base+path,{method,credentials:'same-origin',cache:'no-store',headers:{'X-Learner-Request':'1',...(account?{'X-Learner-Account':account}:{}),...(body!==undefined?{'Content-Type':'application/json'}:{})},...(body!==undefined?{body:JSON.stringify(body)}:{})});if(!r.ok){let d:unknown;try{d=(await r.json()).detail}catch{}throw Error(typeof d==='string'?d:`요청 실패 (${r.status})`);}return r.json() as Promise<T>;}
export const loadQuestions=()=>request<{items:Question[];total:number}>('/questions?year=2026');
export const loadRepetition=()=>request<Plan>('/repetition');
export const loadRecords=()=>request<Saved>('/records');
const qpath=(q:Question)=>`/questions/${encodeURIComponent(q.id)}`;
export const grade=(q:Question,choice:number)=>request<Grade>(qpath(q)+'/grade','POST',{choice,revision:q.revision});
export const explain=(q:Question)=>request<Explanation>(qpath(q)+`/explanation?revision=${q.revision}`);
export const favorite=(q:Question,value:boolean)=>request(qpath(q)+'/favorite','PUT',{favorite:value});
export const cardRecord=(id:string,patch:RecordEntry & {revision?:number})=>request(`/cards/${encodeURIComponent(id)}/record`,'PUT',patch);
export const asset=(q:Question,slot:string)=>base+qpath(q)+`/media/${encodeURIComponent(slot)}?revision=${q.revision}`;
