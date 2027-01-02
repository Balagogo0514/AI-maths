// 通行金鑰的實驗（Key-Management.md §7）：用真的 Chromium 跑 WebAuthn，驗證器是瀏覽器內建的虛擬驗證器（不是實體晶片）。
// 兩個網站都在本機：bank.localhost 是真網站，bank-login.localhost 是釣魚網站。需要 playwright，約 1 秒。
//
// 用法：NODE_PATH=$(npm root -g) node tools/basics/passkey.js      # 結果不符以非 0 結束
const { chromium } = require('playwright');
const http = require('http'), crypto = require('crypto');

const bad = [];
const check = (name, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  console.log(`  ${name}：${got}` + (ok ? '' : `　← 預期 ${want}`));
  if (!ok) bad.push(name);
};
const sha = b => crypto.createHash('sha256').update(b).digest();

// 網站端的驗證：逐項檢查，回傳「通過」或第一個不符的原因
function verify(site, a, challenge) {
  const client = JSON.parse(Buffer.from(a.client, 'base64'));
  const auth = Buffer.from(a.auth, 'base64');
  if (client.type !== 'webauthn.get') return '類型不符';
  if (client.challenge !== challenge) return '隨機數不符';
  if (client.origin !== site.origin) return '網域不符';
  if (!auth.subarray(0, 32).equals(sha(site.rpId))) return '網域雜湊不符';
  if (!(auth[32] & 1) || !(auth[32] & 4)) return '使用者沒有解鎖';
  const signed = Buffer.concat([auth, sha(Buffer.from(a.client, 'base64'))]);
  return crypto.verify('sha256', signed, site.key, Buffer.from(a.sig, 'base64')) ? '通過' : '簽章不符';
}
const fresh = () => crypto.randomBytes(32).toString('base64url');

// 在網頁裡執行的兩個函式
const register = async ({ rpId, challenge }) => {
  const un = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
  const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b)));
  const c = await navigator.credentials.create({ publicKey: {
    rp: { id: rpId, name: 'demo' }, user: { id: new Uint8Array([1]), name: 'alice', displayName: 'Alice' }, challenge: un(challenge),
    pubKeyCredParams: [{ type: 'public-key', alg: -7 }], authenticatorSelection: { residentKey: 'required', userVerification: 'required' } } });
  return { spki: b64(c.response.getPublicKey()), alg: c.response.getPublicKeyAlgorithm(), id: c.id };
};
const login = async ({ rpId, challenge }) => {
  const un = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
  const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b)));
  try {
    const c = await navigator.credentials.get({ publicKey: { rpId, challenge: un(challenge), userVerification: 'required', timeout: 1500 } });
    return { client: b64(c.response.clientDataJSON), auth: b64(c.response.authenticatorData), sig: b64(c.response.signature) };
  } catch (e) { return { error: e.name }; }
};

(async () => {
  const server = http.createServer((_, r) => { r.setHeader('content-type', 'text/html'); r.end('<h1>demo</h1>'); });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const bank = { rpId: 'bank.localhost', origin: `http://bank.localhost:${port}` };
  const fakeSite = { rpId: 'bank-login.localhost', origin: `http://bank-login.localhost:${port}` };
  const browser = await chromium.launch({ args: ['--host-resolver-rules=MAP *.localhost 127.0.0.1'] });
  try {
    const page = await (await browser.newContext()).newPage();
    const cdp = await page.context().newCDPSession(page);
    await cdp.send('WebAuthn.enable');
    const { authenticatorId } = await cdp.send('WebAuthn.addVirtualAuthenticator', { options: {
      protocol: 'ctap2', transport: 'internal', hasResidentKey: true, hasUserVerification: true, isUserVerified: true, automaticPresenceSimulation: true } });

    console.log('1. 註冊與登入真網站');
    await page.goto(bank.origin);
    const reg = await page.evaluate(register, { rpId: bank.rpId, challenge: fresh() });
    bank.key = crypto.createPublicKey({ key: Buffer.from(reg.spki, 'base64'), format: 'der', type: 'spki' });
    check('網站拿到的公鑰曲線（prime256v1 就是 P-256）', bank.key.asymmetricKeyDetails.namedCurve, 'prime256v1');
    let ok = 0, last, used;
    for (let i = 0; i < 20; i++) { used = fresh(); last = await page.evaluate(login, { rpId: bank.rpId, challenge: used }); ok += verify(bank, last, used) === '通過'; }
    check('登入 20 次，通過', ok, 20);

    console.log('2. 駭客拿到一次真的登入資料');
    check('原封不動重送（網站已換新的隨機數）', verify(bank, last, fresh()), '隨機數不符');
    const want = fresh(), c = JSON.parse(Buffer.from(last.client, 'base64'));
    const edited = { ...last, client: Buffer.from(JSON.stringify({ ...c, challenge: want })).toString('base64') };
    check('自己把隨機數改成新的', verify(bank, edited, want), '簽章不符');

    console.log('3. 使用者解鎖時失敗（指紋不對）');
    await cdp.send('WebAuthn.setUserVerified', { authenticatorId, isUserVerified: false });
    check('登入結果', (await page.evaluate(login, { rpId: bank.rpId, challenge: fresh() })).error, 'NotAllowedError');
    await cdp.send('WebAuthn.setUserVerified', { authenticatorId, isUserVerified: true });

    console.log('4. 釣魚網站即時轉送：拿真網站的隨機數，要使用者在假網站簽名，各 20 次');
    await page.goto(fakeSite.origin);
    const relay = async rpId => { const n = {}; for (let i = 0; i < 20; i++) { const x = await page.evaluate(login, { rpId, challenge: fresh() }); const k = x.error || '簽了'; n[k] = (n[k] || 0) + 1; } return n; };
    check('假網站冒用真網域', JSON.stringify(await relay(bank.rpId)), '{"SecurityError":20}');
    const own = await page.evaluate(login, { rpId: fakeSite.rpId, challenge: fresh() });
    check('假網站用自己的網域（沒有對應的金鑰）', own.error, 'NotAllowedError');
    const regFake = await page.evaluate(register, { rpId: fakeSite.rpId, challenge: fresh() });
    check('就算騙使用者在假網站也註冊一把，兩把公鑰相同', regFake.spki === reg.spki, false);
    const ch = fresh();
    check('再把假網站的簽名轉送給真網站', verify(bank, await page.evaluate(login, { rpId: fakeSite.rpId, challenge: ch }), ch), '網域不符');

    console.log('5. 對照：密碼加 6 位數驗證碼，使用者在假網站輸入，駭客 5 秒內轉送（模擬 20 次）');
    const seed = crypto.randomBytes(20), pw = crypto.randomBytes(8).toString('hex');
    const totp = t => { const m = Buffer.alloc(8); m.writeBigUInt64BE(BigInt(Math.floor(t / 30))); const h = crypto.createHmac('sha1', seed).update(m).digest(); const o = h[19] & 15; return ((h.readUInt32BE(o) & 0x7fffffff) % 1e6).toString().padStart(6, '0'); };
    const site = (p, code, t) => p === pw && [0, -30].some(d => totp(t + d) === code);   // 容許前一個 30 秒
    let relayed = 0;
    for (let i = 0; i < 20; i++) { const t = 1.8e9 + i * 977; relayed += site(pw, totp(t), t + 5); }
    check('駭客登入成功', relayed, 20);
  } finally { await browser.close(); server.close(); }
  console.log(bad.length ? `不符：${bad}` : '全部符合');
  process.exit(bad.length ? 1 : 0);
})();
