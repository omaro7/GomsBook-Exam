import {samples} from '../study/sample';
import type {Card} from './engine';
export const cards:Card[]=samples.flatMap(q=>q.terms.map((t,i)=>({id:`${q.questionId}-TERM-${i+1}`,year:q.year,category:q.category,questionNo:q.questionNo,term:t.name,definition:t.definition})));
