export function navigation(index:number,total:number){
 const valid=Number.isInteger(index)&&index>=0&&index<total;
 return {hasPrevious:valid&&index>0,hasNext:valid&&index<total-1};
}
export function restoreChoice(id:string|undefined,drafts:Record<string,number>,attempts:Record<string,{choice:number;correct:boolean}>){
 const attempt=id===undefined?undefined:attempts[id];
 return {choice:attempt?.choice??(id===undefined?null:drafts[id]??null),revealed:!!attempt};
}

export function explanationAvailable(graded:boolean,opened:boolean){return graded&&opened;}
