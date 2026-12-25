export type ScheduleItem={id:string;revision:number;term:string;category:string;year:number;state:'new'|'due'|'scheduled';due_date:string|null;interval_days:number;repetitions:number;lapses:number;ease_x100:number};
export type Plan={today:string;items:ScheduleItem[];wrong_ids:string[]};
export const emptyPlan:Plan={today:'',items:[],wrong_ids:[]};
export function calendar(plan:Plan,days=30){if(!plan.today)return [];const counts=new Map<string,number>();for(const item of plan.items){if(item.state!=='scheduled'||!item.due_date)continue;counts.set(item.due_date,(counts.get(item.due_date)??0)+1)}return Array.from({length:days},(_,i)=>{const d=new Date(plan.today+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+i);const day=d.toISOString().slice(0,10);return {day,count:counts.get(day)??0}})}
export function queues(plan:Plan){return {due:plan.items.filter(x=>x.state==='due').map(x=>x.id),fresh:plan.items.filter(x=>x.state==='new').map(x=>x.id),wrong:plan.wrong_ids};}
