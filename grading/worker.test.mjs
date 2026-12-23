import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.mjs';

const env = {SUPABASE_URL: 'https://auth.test', SUPABASE_PUBLISHABLE_KEY: 'public', OPENAI_API_KEY: 'test-secret'};
const origin = 'https://woochan0408.github.io';
const example = {type: 'essay', prompt: '순서를 설명하세요.', answer: '후입선출', accepted: [], rubric: ['순서', '설명'], learner: 'LIFO'};
function submit(body = example, authorization = 'Bearer test-session', method = 'POST') {
  return worker.fetch(new Request('https://worker.test/grade', {
    method, headers: {origin, authorization}, body: method === 'POST' ? JSON.stringify(body) : undefined,
  }), env);
}

test('권한이 없으면 채점 요청을 보내지 않는다', async t => {
  const remote = t.mock.method(globalThis, 'fetch', async () => Response.json({key: null}));
  assert.equal((await submit(example, '', 'OPTIONS')).status, 204);
  assert.equal((await submit(example, '')).status, 401);
  assert.equal((await submit()).status, 403);
  assert.equal(remote.mock.callCount(), 1);
  const [url, options] = remote.mock.calls[0].arguments;
  assert.equal(url, 'https://auth.test/rest/v1/rpc/theory_access');
  assert.equal(options.headers.authorization, 'Bearer test-session');
  assert.equal(options.body, '{}');
});

test('Luna Fast 응답을 정답·부분 정답·오답으로 구분하고 불완전한 응답은 보류한다', async t => {
  let result;
  const remote = t.mock.method(globalThis, 'fetch', async url => {
    if (url.startsWith(env.SUPABASE_URL)) return Response.json({key: 'test-theory-key'});
    return Response.json({status: 'completed', output: [{content: [{type: 'output_text', text: JSON.stringify(result)}]}]});
  });
  for (const [flags, grade] of [[[true,true],2], [[false,true],1], [[false,false],0]]) {
    result = {correct: grade === 2, feedback: '확인', needs_review: false, items: flags.map(ok => ({ok, why: '근거'}))};
    const res = await submit();
    assert.equal(res.status, 200);
    assert.equal(res.headers.get('access-control-allow-origin'), origin);
    assert.deepEqual(await res.json(), {g: grade, by: 'gpt', items: result.items, feedback: result.feedback});
  }
  const [url, options] = remote.mock.calls[1].arguments;
  assert.equal(url, 'https://api.openai.com/v1/responses');
  assert.equal(options.headers.Authorization, 'Bearer test-secret');
  const body = JSON.parse(options.body);
  assert.equal(body.model, 'gpt-6-luna');
  assert.equal(body.service_tier, 'fast');
  assert.equal(body.store, false);
  assert.deepEqual(JSON.parse(body.input), example);
  result.items = [];
  assert.equal((await submit()).status, 422);
  const short = {...example, type: 'short', rubric: []};
  assert.equal((await (await submit(short)).json()).g, 0);
  result.correct = true;
  assert.equal((await (await submit(short)).json()).g, 2);
  result.needs_review = true;
  assert.equal((await submit(short)).status, 422);
});

test('사용 한도 오류는 오답으로 처리하지 않는다', async t => {
  t.mock.method(globalThis, 'fetch', async url => url.startsWith(env.SUPABASE_URL)
    ? Response.json({key: 'test-key'}) : new Response(null, {status: 429}));
  const r = await submit();
  assert.equal(r.status, 429);
  assert.equal((await r.json()).g, undefined);
});
