export type ExamQuestion = {questionId:string;category:string;answer:number;options:readonly string[]};
export type Answers = Record<string,number>;
export function secondsLeft(deadline:number,now:number){return Math.max(0,Math.ceil((deadline-now)/1000));}
export function summarize(questions:readonly ExamQuestion[],answers:Answers){
 const bySubject:Record<string,{total:number;correct:number;wrong:number;unanswered:number}>={};
 let correct=0,wrong=0,unanswered=0;
 for(const q of questions){const s=bySubject[q.category]??={total:0,correct:0,wrong:0,unanswered:0};s.total++;const a=answers[q.questionId]; if(!Number.isInteger(a)||a<1||a>q.options.length){unanswered++;s.unanswered++;}else if(a===q.answer){correct++;s.correct++;}else{wrong++;s.wrong++;}}
 return {total:questions.length,correct,wrong,unanswered,score:questions.length?Math.round(correct/questions.length*1000)/10:0,bySubject};
}
export function recordAnswer(answers:Answers,q:ExamQuestion,choice:number,deadline:number,now:number,submitted:boolean):Answers{
 if(submitted||now>=deadline||!Number.isInteger(choice)||choice<1||choice>q.options.length)return answers;
 return {...answers,[q.questionId]:choice};
}
export function clockText(seconds:number){return `${String(Math.floor(seconds/60)).padStart(2,'0')}:${String(seconds%60).padStart(2,'0')}`;}

export const remainingAt=(deadline:string,serverNow:string,receivedAt:number,now:number)=>Math.max(0,Math.ceil((Date.parse(deadline)-Date.parse(serverNow)-Math.max(0,now-receivedAt))/1000));
