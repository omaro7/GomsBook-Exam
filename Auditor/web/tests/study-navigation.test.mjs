import test from 'node:test';
import assert from 'node:assert/strict';
import {navigation,restoreChoice,explanationAvailable} from '../src/study/navigation.ts';
test('first hides previous',()=>assert.deepEqual(navigation(0,6),{hasPrevious:false,hasNext:true}));
test('middle shows both',()=>assert.deepEqual(navigation(2,6),{hasPrevious:true,hasNext:true}));
test('last hides next',()=>assert.deepEqual(navigation(5,6),{hasPrevious:true,hasNext:false}));
test('single and empty show neither',()=>{for(const n of [0,1])assert.deepEqual(navigation(0,n),{hasPrevious:false,hasNext:false});});
test('drafts stay ungraded across moves',()=>{assert.deepEqual(restoreChoice('q1',{q1:2},{}),{choice:2,revealed:false});assert.deepEqual(restoreChoice('q2',{q1:2},{}),{choice:null,revealed:false});});
test('graded answer restored ahead of draft',()=>assert.deepEqual(restoreChoice('q1',{q1:1},{q1:{choice:2,correct:true}}),{choice:2,revealed:true}));

test("grading does not automatically open explanation",()=>assert.equal(explanationAvailable(true,false),false));
test("explanation requires grading",()=>assert.equal(explanationAvailable(false,true),false));
test("graded open explanation is restored",()=>assert.equal(explanationAvailable(true,true),true));
