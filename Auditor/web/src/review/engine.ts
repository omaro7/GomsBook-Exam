export type Question = {questionId:string;year:number;category:string;questionNo:number;question:string;answer:number;options:readonly string[]};
export type StudyRecord = {choice:number;correct:boolean};
export type StudySaved = {favorites:string[];records:Record<string,StudyRecord>};
export type ExamRecord = {choice:number|null;correct:boolean;submittedAt:number};
export type ExamSaved = Record<string,ExamRecord>;
export type CardRecord = {favorite?:boolean;rating?:'hard'|'normal'|'easy'};
export type Card = {id:string;year:number;category:string;term:string;questionNo:number;definition:string};
export type ReviewMode = 'questions'|'cards'|'wrong'|'unanswered'|'hard';
export const STUDY_KEY='gomsbook-auditor-study-preview-v1';
export const CARD_KEY='gomsbook-auditor-flashcards-v1';
export const EXAM_KEY='gomsbook-auditor-exam-review-v1';
function object(v:unknown):v is Record<string,unknown>{return !!v&&typeof v==='object'&&!Array.isArray(v);}
function decode(raw:string|null):unknown{try{return JSON.parse(raw??'null')}catch{return null}}
export function parseStudy(raw:string|null):StudySaved{
 const x=decode(raw);const out:StudySaved={favorites:[],records:{}};if(!object(x))return out;
 if(Array.isArray(x.favorites))out.favorites=[...new Set(x.favorites.filter((v):v is string=>typeof v==='string'&&v.startsWith('AUDITOR-')))];
 if(object(x.records))for(const [id,v] of Object.entries(x.records))if(id.startsWith('AUDITOR-')&&object(v)&&typeof v.choice==='number'&&Number.isInteger(v.choice)&&v.choice>=1&&v.choice<=5&&typeof v.correct==='boolean')out.records[id]={choice:v.choice,correct:v.correct};return out;
}
export function parseExam(raw:string|null):ExamSaved{const x=decode(raw),out:ExamSaved={};if(object(x))for(const [id,v] of Object.entries(x))if(id.startsWith('AUDITOR-')&&object(v)&&(v.choice===null||(typeof v.choice==='number'&&Number.isInteger(v.choice)&&v.choice>=1&&v.choice<=5))&&typeof v.correct==='boolean'&&(v.choice!==null||!v.correct)&&typeof v.submittedAt==='number'&&Number.isFinite(v.submittedAt))out[id]={choice:v.choice,correct:v.correct,submittedAt:v.submittedAt};return out;}
export function saveExam(previous:ExamSaved,qs:readonly Question[],answers:Record<string,number>,now:number):ExamSaved{const out={...previous};for(const q of qs){const a=answers[q.questionId];const choice=Number.isInteger(a)&&a>=1&&a<=q.options.length?a:null;out[q.questionId]={choice,correct:choice===q.answer,submittedAt:now};}return out;}
export function questionRows(qs:readonly Omit<Question,"answer">[],study:StudySaved,exam:ExamSaved,mode:ReviewMode,category:string,year:number){return qs.filter(q=>q.year===year&&(category==='전체 과목'||q.category===category)&&(mode==='questions'?study.favorites.includes(q.questionId):mode==='wrong'?(study.records[q.questionId]?.correct===false||(exam[q.questionId]?.choice!=null&&exam[q.questionId]?.correct===false)):mode==='unanswered'?exam[q.questionId]?.choice===null:false));}
export function cardRows(cards:readonly Card[],records:Record<string,CardRecord>,mode:ReviewMode,category:string,year:number){return cards.filter(c=>c.year===year&&(category==='전체 과목'||c.category===category)&&(mode==='cards'?records[c.id]?.favorite===true:mode==='hard'?records[c.id]?.rating==='hard':false));}
export function removeQuestionFavorites(s:StudySaved,ids:readonly string[]):StudySaved{const selected=new Set(ids);return {...s,favorites:s.favorites.filter(id=>!selected.has(id))};}
export function removeCardFavorites<T extends CardRecord>(records:Record<string,T>,ids:readonly string[]):Record<string,T>{const out={...records};for(const id of ids)if(out[id])out[id]={...out[id],favorite:false};return out;}
