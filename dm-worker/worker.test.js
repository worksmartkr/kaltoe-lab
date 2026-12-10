import test from 'node:test';
import assert from 'node:assert/strict';
import { createHmac } from 'node:crypto';
import worker, { slugFor, verifySignature, handleComment, handleMessage, dispatchDaily } from './worker.js';

const env = { IG_USER_ID: 'business', IG_TOKEN: 'test-token', APP_SECRET: 'test-secret', VERIFY_TOKEN: 'verify', GH_DISPATCH_TOKEN: 'test-gh' };
function cache() {
  const data = new Map();
  globalThis.caches = { default: {
    async match(req) { const r = data.get(req.url); return r?.clone(); },
    async put(req, res) { data.set(req.url, res.clone()); },
  }};
  return data;
}
function mockGraph({ follower = true, failDm = false } = {}) {
  const calls = [];
  globalThis.fetch = async (url, options = {}) => {
    const u = new URL(url);
    if (u.hostname === 'worksmartkr.github.io') return new Response('<title>정리본 | 칼퇴연구소</title>');
    if (options.method === 'POST') {
      const payload = JSON.parse(options.body);
      calls.push({ path: u.pathname, payload });
      return Response.json(failDm && u.pathname.endsWith('/messages') ? {error:{code:1}} : {id:'sent'}, {status:failDm && u.pathname.endsWith('/messages') ? 500 : 200});
    }
    if (u.searchParams.get('fields') === 'caption') return Response.json({caption:'한글 제목\n본문'});
    if (follower === null) return Response.json({error:{code:230}}, {status:400});
    return Response.json({is_user_follow_business:follower});
  };
  return calls;
}

test('signature accepts valid HMAC and rejects modified body', async () => {
  const body='{"entry":[]}';
  const sig=createHmac('sha256',env.APP_SECRET).update(body).digest('hex');
  const req=new Request('https://example.test',{headers:{'x-hub-signature-256':'sha256='+sig}});
  assert.equal(await verifySignature(req,body,env.APP_SECRET),true);
  assert.equal(await verifySignature(req,body+'x',env.APP_SECRET),false);
});
test('unsigned webhooks have no side effects', async () => {
  globalThis.fetch=()=>{throw Error('unexpected network');};
  const res=await worker.fetch(new Request('https://example.test',{method:'POST',body:'{}'}),env,{waitUntil(){throw Error('unexpected job');}});
  assert.equal(res.status,401);
});
test('slug uses NFC and first nonempty line', async () => {
  assert.equal(await slugFor('\n 한글 제목 \n본문'), await slugFor('한글 제목'.normalize('NFD')));
});
test('follower receives link once and then public acknowledgement', async () => {
  cache(); const calls=mockGraph();
  const comment={id:'c',from:{id:'user'},media:{id:'media'}};
  await handleComment(env,comment); await handleComment(env,comment);
  assert.equal(calls.filter(c=>c.path.endsWith('/messages')).length,1);
  assert.match(calls[0].payload.message.text,/https:\/\/worksmartkr.github.io\/kaltoe-lab\/p\//);
  assert.equal(calls[1].path.endsWith('/replies'),true);
});
test('failed DM does not suppress a later retry', async () => {
  cache(); mockGraph({failDm:true});
  const comment={id:'c',from:{id:'user'},media:{id:'media'}};
  await handleComment(env,comment);
  const calls=mockGraph(); await handleComment(env,comment);
  assert.equal(calls.filter(c=>c.path.endsWith('/messages')).length,1);
});
test('unknown follower gets confirmation button with original media ID', async () => {
  cache(); const calls=mockGraph({follower:null});
  await handleComment(env,{id:'c',from:{id:'user'},media:{id:'media'}});
  assert.equal(calls[0].payload.message.quick_replies[0].payload,'FOLLOW_CHECK|media');
});
test('non-follower button does not release link', async () => {
  cache(); const calls=mockGraph({follower:false});
  await handleMessage(env,{sender:{id:'user'},message:{quick_reply:{payload:'FOLLOW_CHECK|media'}}});
  assert.doesNotMatch(calls[0].payload.message.text,/https:/);
});
test('own comments and replies are ignored', async () => {
  cache(); const calls=mockGraph();
  await handleComment(env,{id:'c',from:{id:'business'},media:{id:'media'}});
  await handleComment(env,{id:'c',from:{id:'user'},parent_id:'other',media:{id:'media'}});
  assert.equal(calls.length,0);
});
test('cron fails visibly if dispatch is rejected', async () => {
  globalThis.fetch=async()=>new Response('',{status:403});
  await assert.rejects(dispatchDaily(env),/HTTP 403/);
});
