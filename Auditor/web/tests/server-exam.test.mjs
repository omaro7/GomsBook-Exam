import test from 'node:test';import assert from 'node:assert/strict';import {remainingAt} from '../src/exam/engine.ts';
const deadline='2026-12-21T07:10:00+00:00',server='2026-12-21T07:00:00+00:00';
test('server clock independent of local wall clock offset',()=>assert.equal(remainingAt(deadline,server,1000,1000),600));
test('elapsed seconds and expiry clamp',()=>{assert.equal(remainingAt(deadline,server,1000,62000),539);assert.equal(remainingAt(deadline,server,1000,700000),0)});
test('client clock backward does not increase initial remaining',()=>assert.equal(remainingAt(deadline,server,1000,500),600));
