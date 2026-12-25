import type {Card} from './engine';
export async function loadCatalog(signal?:AbortSignal):Promise<Card[]>{
 const result:Card[]=[];let offset=0;let total=0;
 do{const response=await fetch(`/auditor/api/v1/flashcards?offset=${offset}&limit=200`,{signal,cache:'no-store'});if(!response.ok)throw Error(`암기카드 조회 실패 (${response.status})`);
 const page=await response.json() as {total:number;items:Card[]};if(!Number.isSafeInteger(page.total)||page.total<0||!Array.isArray(page.items))throw Error('카드 응답 형식 오류');
 if(page.items.some(c=>!c||typeof c.id!=='string'||!c.id.startsWith('AUDITOR-FC-')||!Number.isInteger(c.year)||typeof c.category!=='string'||!Number.isInteger(c.questionNo)||typeof c.term!=='string'||typeof c.definition!=='string'))throw Error('카드 데이터 형식 오류');
 total=page.total;result.push(...page.items);offset+=200;
 }while(offset<total);
 return [...new Map(result.map(c=>[c.id,c])).values()];
}
