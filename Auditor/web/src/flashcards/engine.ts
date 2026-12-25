export type Card = {id:string; revision?:number; year:number; category:string; questionNo:number; term:string; definition:string; english?:string; related?:string[]; questionNos?:number[]};
export type Rating = 'hard'|'normal'|'easy';
export type RecordEntry = {rating?:Rating; favorite?:boolean};
export type Records = Record<string,RecordEntry>;
export type Filter = 'all'|'new'|'hard'|'favorite';
export function selectCards(cards:Card[], records:Records, category:string, filter:Filter, year:number=2026):Card[]{
 return cards.filter(c=>c.year===year&&(category==='전체 과목'||c.category===category)&& (filter==='all'||(filter==='new'&&!records[c.id]?.rating)||(filter==='hard'&&records[c.id]?.rating==='hard')||(filter==='favorite'&&records[c.id]?.favorite)));
}
export function updateRecord(records:Records,id:string,patch:RecordEntry):Records{return {...records,[id]:{...records[id],...patch}};}
export function parseRecords(raw:string|null):Records{
 try{const obj=JSON.parse(raw??'{}');if(!obj||typeof obj!=='object'||Array.isArray(obj))return {};return Object.fromEntries(Object.entries(obj).filter(([k,v])=>k.startsWith('AUDITOR-')&&v&&typeof v==='object'&&!Array.isArray(v)).map(([k,v])=>{const r=v as RecordEntry;return [k,{...(r.rating==='hard'||r.rating==='normal'||r.rating==='easy'?{rating:r.rating}:{}),favorite:r.favorite===true}];}));}catch{return {};}
}
export function tally(cards:Card[], records:Records){const out={total:cards.length,hard:0,normal:0,easy:0,new:0,favorite:0};for(const c of cards){const r=records[c.id];out[r?.rating??'new']++;if(r?.favorite)out.favorite++;}return out;}
export function move(index:number, delta:number, total:number){return Math.max(0,Math.min(total-1,index+delta));}
