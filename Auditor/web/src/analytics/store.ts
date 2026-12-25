import type {Card} from '../flashcards/engine';
import type {Question,Saved} from '../learner/client';
import {GOAL_KEY,parseGoal,overview} from './engine';
export function snapshot(cards:Card[],questions:Question[],saved:Saved,username:string){let error=false;let goal=80;try{goal=parseGoal(localStorage.getItem(GOAL_KEY+':'+username))}catch{error=true}return {summary:overview(questions,cards,saved.study.records,saved.exam??{},saved.cards),history:saved.history,goal,error};}
