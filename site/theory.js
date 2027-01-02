// 이론 탭: 책장에 꽂힌 책(과목)마다 개념서 · 문제집 · 모의고사가 있다. 단답·서술·코드 결과·객관식·실습 과제를 풀고 채점한다.
// 자료는 암호화되어 thl/ 에 있다 (scripts/theory_lock.py 가 만든다): 과목 묶음 thl/<과목>.json.bin, 개념서 한 쪽 thl/<과목>/l/<쪽>.html.bin.
// 열쇠는 이 브라우저(localStorage th:lock)에 두고, 없으면 DB(theory_access)에서 받거나 비밀번호로 만든다.
// 기록은 template.html 의 store(cp:v1)에 함께 둔다:
//   store.th      {'과목:문제': {h:[[시각, 점수]], s:복습 단계, p:직전 단계, d:'다음 복습일', l:'마지막 답', m:바꾼 시각}}   점수 0 틀림 · 1 부분 · 2 맞음
//   store.thExams [{id, at, sids, label, minutes, pass, items:[키], ans:{키:답}, res:{키:{g, by, …}}, startedAt, endedAt, m}]
//   store.thExDel {모의고사 id: 지운 시각}
//   store.thL     {'과목:쪽': 읽은 시각}   개념서에서 읽은 쪽 (쪽을 열어 내용이 뜨면 읽은 것으로 치고, 다시 열면 시각을 새로 적는다)
//   store.thLast  {과목: {l: 쪽 id, t: 쪽 제목, at: 본 시각, y: 쪽 안에서 내려간 정도 0~1}}   책마다 마지막으로 보던 쪽 (이어서 보기)
// 채점 키는 서버에만 둔다. 책마다 고른 정렬(th:view)은 이 브라우저에만 둔다.
// 구현 문제(type code)는 자작 문제(#solve/<id>: 파이썬 구현 · C/Java 코드 읽기 · SQL 실습)에서 풀고, store.problems 의 통과한 제출을 보고 store.th 에 맞힌 것으로 적는다.
// template.html 의 $, esc, state, store, saveStore, render, DATA, fmtClock, sb, sbUser 를 쓴다(부를 때 찾으므로 이 파일을 먼저 불러도 된다).
const Theory = (() => {
  const INTERVALS = [1, 3, 7, 14, 30, 60];
  const GRADE_URL = 'https://algorithm-theory-grade.woochan0408.workers.dev/grade';
  const TYPE_KO = {short: '단답', calc: '계산', output: '코드·결과', essay: '서술', interview: '면접', mcq: '객관식', task: '실습', code: '구현'};
  const G_KO = ['틀림', '부분 정답', '정답'], G_CLS = ['tried', 'helped', 'solved'];
  const AUTO = new Set(['short', 'calc', 'output', 'mcq']);
  const subjects = {}, loading = {}, bookCache = {}, lessonCache = {};
  const f = {unit: new Set(), type: new Set(), st: new Set(), fq: new Set()};
  let queue = [], from = null, cur = null, wired = false, clock = null, limit = 100, grading = null, runId = null, setAt = null, idxAsked = false;
  let seenTh = null, visit = null, reading = null, pend = null, posDirty = false, posT = null, posW = null, posSaved = 0;   // 개념서 읽기: 들어온 화면 · 이번에 연 쪽 · 떠 있는 쪽 · 이어서 볼 자리

  // ---------- 날짜·기록 ----------
  const ymd = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  const today = () => ymd(new Date());
  const after = n => { const d = new Date(); d.setDate(d.getDate() + n); return ymd(d); };
  const th = () => store.th || (store.th = {});
  const exams = () => store.thExams || (store.thExams = []);
  const lastG = key => { const r = th()[key]; return r && r.h && r.h.length ? r.h[r.h.length - 1][1] : null; };
  const isDue = key => { const r = th()[key]; return !!(r && r.d && r.d <= today()); };
  function applyG(r, g) {   // 간격 복습: 맞으면 다음 단계로, 부분이면 그대로 내일, 틀리면 처음부터
    const base = r.p == null ? -1 : r.p;
    if (g === 2) { r.s = Math.min(base + 1, INTERVALS.length - 1); r.d = after(INTERVALS[r.s]); }
    else if (g === 1) { r.s = base; r.d = after(1); }
    else { r.s = -1; r.d = after(1); }
    r.m = Date.now();
  }
  function record(key, g, answer) {
    const r = th()[key] || (th()[key] = {h: [], s: -1});
    r.p = r.s == null ? -1 : r.s; r.h.push([Date.now(), g]); if (r.h.length > 20) r.h = r.h.slice(-20);
    if (answer != null) r.l = String(answer).slice(0, 200);
    applyG(r, g); saveStore();
  }
  function regrade(key, g) { const r = th()[key]; if (!r || !r.h.length) return; r.h[r.h.length - 1][1] = g; applyG(r, g); saveStore(); }
  // 다른 기기의 기록과 합친다 (template.html 의 mergeStore 가 부른다)
  // 기록 초기화(store.cut.th): T 까지의 풀이 기록·읽은 쪽·보던 자리·모의고사를 S 에서 지운다. 지운 것이 있으면 참 (site/template.html 의 cutApply)
  function cut(S, T) {
    let hit = false; const H = S.th || {}, RL = S.thL || {}, RA = S.thLast || {}, X = S.thExams;
    for (const k in H) { const r = H[k], h = (r.h || []).filter(x => x[0] > T); if (h.length !== (r.h || []).length) hit = true; if (h.length) r.h = h; else { delete H[k]; hit = true; } }
    for (const k in RL) if (RL[k] <= T) { delete RL[k]; hit = true; }
    for (const k in RA) if (!RA[k] || (RA[k].at || 0) <= T) { delete RA[k]; hit = true; }
    if (X) { const keep = X.filter(x => (x.at || x.startedAt || 0) > T); if (keep.length !== X.length) { X.length = 0; X.push(...keep); hit = true; } }
    return hit;
  }
  function merge(R) {
    let changed = false, ahead = false;
    const L = th(), RT = R.th || {};
    for (const k in RT) { const r = RT[k], l = L[k];
      if (!l) { L[k] = r; changed = true; continue; }
      const seen = new Set(l.h.map(x => x[0])), add = (r.h || []).filter(x => !seen.has(x[0]));
      if ((r.h || []).length < l.h.length + add.length) ahead = true;
      if (add.length) { l.h = l.h.concat(add).sort((a, b) => a[0] - b[0]).slice(-20); changed = true; }
      if ((r.m || 0) > (l.m || 0)) { l.s = r.s; l.p = r.p; l.d = r.d; l.l = r.l; l.m = r.m; changed = true; }
      else if ((l.m || 0) > (r.m || 0)) ahead = true; }
    for (const k in L) if (!RT[k]) ahead = true;
    const RD = R.thExDel || {}, LD = store.thExDel || (store.thExDel = {});
    for (const id in RD) if (!LD[id]) { LD[id] = RD[id]; changed = true; }
    for (const id in LD) if (!RD[id]) ahead = true;
    const X = exams(), byId = {}; X.forEach(x => byId[x.id] = x); const rids = new Set();
    for (const x of R.thExams || []) { rids.add(x.id); if (LD[x.id]) continue; const l = byId[x.id];
      if (!l) { X.push(x); changed = true; }
      else if ((x.m || 0) > (l.m || 0)) { for (const k in l) delete l[k]; Object.assign(l, x); changed = true; }
      else if ((l.m || 0) > (x.m || 0)) ahead = true; }
    if (X.some(x => LD[x.id])) { const keep = X.filter(x => !LD[x.id]); X.length = 0; X.push(...keep); changed = true; }
    if (X.some(x => !rids.has(x.id))) ahead = true;
    X.sort((a, b) => (a.at || 0) - (b.at || 0));
    const RL = R.thL || {}, LL = read();
    for (const k in RL) if (!LL[k] || RL[k] > LL[k]) { LL[k] = RL[k]; changed = true; }
    for (const k in LL) if (!RL[k] || LL[k] > RL[k]) ahead = true;
    const RA = R.thLast || {}, LA = last();   // 마지막으로 보던 쪽: 책마다 더 최근에 본 쪽
    for (const k in RA) { if (!RA[k] || !RA[k].l) continue; if (!LA[k] || (RA[k].at || 0) > (LA[k].at || 0)) { LA[k] = RA[k]; changed = true; } }
    for (const k in LA) if (!RA[k] || (LA[k].at || 0) > (RA[k].at || 0)) ahead = true;
    return {changed, ahead};
  }
  const touch = x => { x.m = Date.now(); saveStore(); };
  const read = () => store.thL || (store.thL = {});
  const last = () => store.thLast || (store.thLast = {});
  // 언제 읽었는지: 오늘 · 어제 · 3일 전 · (이레부터) 12월 2일
  const DAY = 86400000, DONE_Y = 0.97;   // 쪽의 97% 넘게 내려갔으면 다 읽은 것으로 본다
  function ago(ts, now) {
    const a = new Date(ts), b = new Date(now || Date.now()), d = Math.round((new Date(b.getFullYear(), b.getMonth(), b.getDate()) - new Date(a.getFullYear(), a.getMonth(), a.getDate())) / DAY);
    if (d <= 0) return '오늘'; if (d === 1) return '어제'; if (d < 7) return d + '일 전';
    return (a.getFullYear() !== b.getFullYear() ? a.getFullYear() + '년 ' : '') + (a.getMonth() + 1) + '월 ' + a.getDate() + '일';
  }
  // 이어서 볼 곳: 보던 쪽을 끝까지 내려갔으면 읽는 순서(order)의 다음 쪽, 아니면 그 쪽의 그 자리. a = store.thLast 의 한 항목
  function resumePick(a, order, byId) {
    if (!a) return null; const L = byId[a.l]; if (!L || !L.has) return null;
    if ((a.y || 0) < DONE_Y) return {kind: 'same', l: L, y: a.y || 0, at: a.at};
    const next = order[order.indexOf(L) + 1];
    return next ? {kind: 'next', l: next, from: L, at: a.at} : {kind: 'end', from: L, at: a.at};
  }
  // 지금 쪽이 읽는 순서의 어디인지. 단계순이면 단계 안의 자리와, 단계의 마지막 쪽일 때 그 단계에 안 읽은 쪽이 몇 개 남았는지도 준다
  function seqOf(order, stages, L, imp, isRead) {
    const i = order.indexOf(L), o = {i, n: order.length, prev: order[i - 1] || null, next: order[i + 1] || null};
    if (imp) return o;
    const sn = stages.findIndex(x => x.id === L.stage), mine = order.filter(l => l.stage === L.stage);
    Object.assign(o, {stageNo: sn + 1, stageTitle: sn >= 0 ? stages[sn].title : '', stageI: mine.indexOf(L), stageN: mine.length});
    o.stageEnd = o.stageI === mine.length - 1;
    if (o.stageEnd) { o.stageLeft = mine.filter(l => l !== L && !isRead(l)).length; if (o.next) { const nn = stages.findIndex(x => x.id === o.next.stage); o.nextStageNo = nn + 1; o.nextStageTitle = nn >= 0 ? stages[nn].title : ''; } }
    return o;
  }
  // 쪽(iframe)은 내용만큼 길고 스크롤은 바깥 창이 한다. 창을 얼마나 내렸는지를 0~1 로: 0 = 맨 위, 1 = 쪽의 끝이 화면 아래에 닿음
  const endY = (top, height, vh) => top + height - vh;   // 쪽의 끝이 화면 아래에 닿는 스크롤 위치
  const ratioY = (scrollY, top, height, vh) => { const e = endY(top, height, vh); return e <= 0 ? 1 : Math.max(0, Math.min(1, scrollY / e)); };
  // 구현 문제: 자작 문제의 제출 기록에서 통과한 제출을 찾는다. 마지막 기록보다 나중에 통과했으면 맞힌 것으로 적는다(복습 때 다시 풀어 통과하면 또 적힌다)
  const passAt = r => ((r && r.submissions) || []).reduce((m, s) => s.passed === s.total && s.at > m ? s.at : m, 0);
  const pRec = pid => (store.problems || {})[pid];
  function syncCode(S) { for (const q of S.codeQs) { const at = passAt(pRec(q.practice)); if (!at) continue;
    const r = th()[q.key], last = r && r.h && r.h.length ? r.h[r.h.length - 1][0] : 0; if (at > last) record(q.key, 2, ''); } }

  // ---------- 보는 방식: 책마다 고른 정렬을 이 브라우저에만 기억한다 {책: {ls: 개념서 정렬, qs: 문제집 정렬}} ----------
  const VIEW_LS = 'th:view'; let viewC = null;
  const views = () => { if (!viewC) { try { viewC = JSON.parse(localStorage.getItem(VIEW_LS)) || {}; } catch (_) { viewC = {}; } } return viewC; };
  const viewOf = (sid, k) => (views()[sid] || {})[k] || '';
  function setView(sid, k, v) { const o = views()[sid] || (views()[sid] = {}); if (v) o[k] = v; else delete o[k]; try { localStorage.setItem(VIEW_LS, JSON.stringify(views())); } catch (_) {} }
  // 중요도순: 쪽은 별이 많은 것부터(같으면 출제 빈도 자료, 그다음 목차 순서), 문제는 importance 가 큰 것부터(같으면 원래 순서)
  const byStars = ls => ls.slice().sort((a, b) => (b.stars || 0) - (a.stars || 0) || (b.score || 0) - (a.score || 0) || (b.cnt || 0) - (a.cnt || 0) || a.i - b.i);
  const byImportance = qs => qs.map((q, i) => [q, i]).sort((a, b) => (b[0].importance || 2) - (a[0].importance || 2) || (b[0].hot || 2) - (a[0].hot || 2) || a[1] - b[1]).map(x => x[0]);
  // importance 는 쪽의 별에서 온 값(쪽끼리의 중요도), hot 은 한 쪽 안에서 그 문제가 얼마나 자주 나오는지(1~3, 없으면 2)다. 둘을 합친 1~3 이 그 문제의 빈출이다
  const impOf = q => Math.max(1, Math.min(3, (q.importance || 2) + (q.hot || 2) - 2));

  // ---------- 잠금 ----------
  const LOCK_LS = 'th:lock'; let lockKey = null, lockMeta = null, lockState = '', lockMsg = '';   // lockState: '' 아직 모름 · 'open' · 'need' 비밀번호가 필요함
  const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const opn = async bytes => new Uint8Array(await crypto.subtle.decrypt({name: 'AES-GCM', iv: bytes.slice(0, 12)}, lockKey, bytes.slice(12)));
  async function tryKey(k) { const prev = lockKey; try { lockKey = await crypto.subtle.importKey('raw', b64(k), 'AES-GCM', false, ['decrypt']); await opn(b64(lockMeta.check)); return true; } catch (_) { lockKey = prev; return false; } }
  const keep = k => { try { localStorage.setItem(LOCK_LS, k); } catch (_) {} };
  // 이 브라우저에 둔 열쇠 → DB 가 주는 열쇠 → 비밀번호 순으로 연다. 비밀번호로 열면 열쇠를 DB 에도 올려 다른 기기에서는 로그인만으로 열린다
  async function unlock(password) {
    if (!lockMeta) lockMeta = await (await fetch('thl/key.json')).json();
    const db = typeof sb !== 'undefined' && sb && sbUser ? sb : null;
    if (password != null) {
      const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(password.trim()), 'PBKDF2', false, ['deriveBits']);
      const pk = btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.deriveBits({name: 'PBKDF2', salt: b64(lockMeta.salt), iterations: lockMeta.iter, hash: 'SHA-256'}, base, 256))));
      if (!(await tryKey(pk))) return false;
      keep(pk); lockState = 'open'; if (db) db.rpc('theory_set_key', {k: pk}).then(() => {}, () => {});
      return true;
    }
    let saved = null; try { saved = localStorage.getItem(LOCK_LS); } catch (_) {}
    if (saved && await tryKey(saved)) { lockState = 'open';   // 이 기기에서 이미 연 열쇠가 DB 에 없거나 다르면 올려 둔다(주인만 된다). 다른 기기는 로그인만으로 열린다
      if (db && !/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)) db.rpc('theory_access').then(({data}) => { if (!data || data.key !== saved) db.rpc('theory_set_key', {k: saved}).then(() => {}, () => {}); }, () => {});   // 로컬 미리보기(시험용 잠금)의 열쇠는 올리지 않는다
      return true; }
    if (db) { try { const {data} = await db.rpc('theory_access'); if (data && data.key && await tryKey(data.key)) { keep(data.key); lockState = 'open'; return true; } } catch (_) {} }
    lockState = 'need'; return false;
  }
  async function fetchLocked(path, text) {
    const r = await fetch('thl/' + path + '.bin'); if (!r.ok) throw new Error(path);
    const t = await new Response(new Blob([await opn(new Uint8Array(await r.arrayBuffer()))]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    return text ? t : JSON.parse(t);
  }
  // ---------- 내 문제 묶음 ----------
  // 저장소에 올리지 않는 문제(scripts/theory_bank.py 가 만든 파일)는 DB 의 주인 전용 칸(theory_bank)에 두고 책을 열 때 함께 불러온다.
  // 책과 같은 열쇠로 잠겨 있다. 연결이 없을 때 쓰려고 잠긴 채로 이 브라우저에도 한 벌 둔다
  const BANK_LS = 'th:bank:';
  const sbOf = () => (typeof sb !== 'undefined' && sb && sbUser ? sb : null);
  const unseal = async bytes => JSON.parse(await new Response(new Blob([await opn(bytes)]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
  const b64of = bytes => { let t = ''; for (let i = 0; i < bytes.length; i += 0x8000) t += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000)); return btoa(t); };
  async function bankLoad(sid) {
    const db = sbOf(); let raw = null;
    if (db) { try { const r = await Promise.race([db.rpc('theory_bank_get', {s: sid}), new Promise(res => setTimeout(() => res(null), 6000))]);
      if (r && !r.error) { raw = r.data || ''; try { raw ? localStorage.setItem(BANK_LS + sid, raw) : localStorage.removeItem(BANK_LS + sid); } catch (_) {} } } catch (_) {} }
    if (raw == null) { try { raw = localStorage.getItem(BANK_LS + sid); } catch (_) {} }
    if (!raw) return null;
    try { const d = await unseal(b64(raw)); return d && d.sid === sid && Array.isArray(d.questions) ? d : null; } catch (_) { return null; }
  }
  function bankMerge(d, bank) {   // 책의 문제 뒤에 붙인다. id 가 겹치는 것은 책의 것을 둔다
    d.bankN = 0; if (!bank) return d;
    const units = d.subject.units || (d.subject.units = []), have = new Set((d.questions || []).map(q => q.id));
    (bank.units || []).forEach(u => { if (!units.some(x => x.id === u.id)) units.push(u); });
    const add = bank.questions.filter(q => !have.has(q.id)); add.forEach(q => { q.bank = true; });
    d.questions = (d.questions || []).concat(add); d.bankN = add.length; return d;
  }
  const bankSay = t => { const el = $('th-bankmsg'); if (el) el.textContent = t; };
  const bankDone = sid => { delete subjects[sid]; delete loading[sid]; go(); };
  async function bankPut(input) {
    const sid = input.dataset.sid, file = input.files && input.files[0], db = sbOf(); if (!file) return;
    if (!db) { bankSay('로그인해야 올릴 수 있습니다.'); return; }
    bankSay('확인하는 중…');
    let bytes, d; try { bytes = new Uint8Array(await file.arrayBuffer()); d = await unseal(bytes); } catch (_) { bankSay('이 잠금으로 만든 파일이 아닙니다.'); return; }
    if (!d || d.sid !== sid || !Array.isArray(d.questions)) { bankSay('이 책의 문제 파일이 아닙니다.'); return; }
    bankSay(`올리는 중… (${d.questions.length}문제)`);
    const r = await db.rpc('theory_bank_set', {s: sid, d: b64of(bytes)}).then(x => x, () => ({error: true}));
    if (r.error) { bankSay('올리지 못했습니다. DB에 theory_bank 가 있는지 확인하세요.'); return; }
    bankDone(sid);
  }
  async function bankDrop(btn) {   // 두 번 눌러야 지운다
    const sid = btn.dataset.sid, db = sbOf(); if (!db) { bankSay('로그인해야 지울 수 있습니다.'); return; }
    if (!btn.dataset.sure) { btn.dataset.sure = '1'; btn.textContent = '한 번 더 누르면 지웁니다'; return; }
    const r = await db.rpc('theory_bank_set', {s: sid, d: null}).then(x => x, () => ({error: true}));
    if (r.error) { bankSay('지우지 못했습니다.'); return; }
    try { localStorage.removeItem(BANK_LS + sid); } catch (_) {}
    bankDone(sid);
  }

  function lockView() {
    $('filters').innerHTML = '';
    shell(`<form class="lock" id="th-lockform"><b>이론</b><p>이 탭의 자료는 잠겨 있습니다. 잠금 비밀번호를 한 번 입력하면 이 브라우저에서 열리고, 다른 기기에서는 로그인만으로 열립니다.</p>
      <input type="password" id="th-lockpw" autocomplete="off" placeholder="잠금 비밀번호"><button class="btn" type="submit">열기</button><p id="th-lockmsg">${esc(lockMsg)}</p></form>`);
  }

  // ---------- 문제 불러오기 ----------
  const plain = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+/g, ' ').trim(); };
  function load(sid) {
    if (subjects[sid]) return Promise.resolve(subjects[sid]);
    if (!loading[sid]) loading[sid] = fetchLocked(sid + '.json').then(async d => {
      bankMerge(d, await bankLoad(sid));
      d.byId = {}; d.unitTitle = {}; (d.subject.units || []).forEach(u => d.unitTitle[u.id] = u.title);
      d.lessonById = {}; d.byLesson = {}; d.books = d.books || [];
      d.questions = d.questions || []; d.maxStars = 3;   // 별은 보통 1~3, 교안의 별을 그대로 쓰는 책은 0~4
      if (d.toc) { d.toc.stages = d.toc.stages || []; d.toc.recent = d.toc.recent || [];
        d.toc.lessons.forEach((l, i) => { l.i = i; l.stars = +l.stars || 0; if (l.stars > d.maxStars) d.maxStars = l.stars; d.lessonById[l.id] = l; d.byLesson[l.id] = []; }); }
      d.questions.concat(d.paperQuestions || []).forEach(q => { q.sid = sid; q.key = sid + ':' + q.id; d.byId[q.id] = q; if (q.lesson && d.byLesson[q.lesson]) d.byLesson[q.lesson].push(q); });
      d.codeQs = d.questions.filter(q => q.type === 'code');
      return subjects[sid] = d; }).catch(e => { delete loading[sid]; throw e; });
    return loading[sid];
  }
  const qOf = key => { const i = key.indexOf(':'), s = subjects[key.slice(0, i)]; return s && s.byId[key.slice(i + 1)]; };
  const textOf = q => q.text || (q.text = plain(q.promptH));

  // ---------- 채점 ----------
  const norm = s => String(s).normalize('NFKC').toLowerCase().replace(/[\s.,;:·'"`()\[\]{}\-_\/]+/g, '');
  const normOut = s => String(s).replace(/\r/g, '').split('\n').map(l => l.trim().replace(/\s+/g, ' ').replace(/\s*,\s*/g, ',')).filter(l => l !== '').join('\n');
  const num = s => { const t = String(s).replace(/\s+/g, ''); const m = t.match(/^([-+]?\d+(?:\.\d+)?)(%|[가-힣a-zA-Z/]{0,6})$/); return m ? parseFloat(m[1]) : null; };
  // 객관식: correct 가 배열이면 여러 개 고르기다. 답은 고른 번호를 쉼표로 이은 글('1,3')이고 전부 맞아야 정답이다
  const multi = q => q.type === 'mcq' && Array.isArray(q.correct);
  const picks = ans => [...new Set(String(ans == null ? '' : ans).split(',').map(x => x.trim()).filter(x => /^\d+$/.test(x)).map(Number))];
  // 영어 문제(문제 글과 보기에 한글이 없다)는 보기에 A·B·C 를 붙인다. 답과 해설이 글자로 보기를 가리키기 때문이다
  const letters = q => q.abc != null ? q.abc : (q.abc = !/[가-힣]/.test((q.promptH || '') + q.choices.join('')) && !q.choices.every(c => /^\(?[A-Fa-f][.)]\s/.test(c)));
  const choiceText = (q, i) => (letters(q) ? String.fromCharCode(65 + i) + '. ' : '') + q.choices[i];
  function autoGrade(q, ans) {
    if (q.type === 'mcq') { const p = picks(ans); return multi(q) ? p.length === q.correct.length && q.correct.every(c => p.includes(c)) : p.length === 1 && p[0] === q.correct; }
    const acc = (q.accepted || []).concat(q.answer ? [q.answer] : []);
    if (q.type === 'output') { const a = normOut(ans), flat = a.replace(/\n/g, ' '); return acc.some(x => { const e = normOut(x); return e === a || e.replace(/\n/g, ' ') === flat; }); }
    const a = norm(ans); if (!a) return false;
    if (acc.some(x => norm(x) === a)) return true;
    if (q.type === 'calc') { const n = num(ans); if (n !== null) return acc.some(x => { const e = num(x); return e !== null && Math.abs(e - n) < 1e-9; }); }
    return false;
  }
  async function grade(q, ans) {
    if (q.type === 'code') return {g: null, by: 'self'};
    if (!String(ans ?? '').trim()) return {g: 0, by: 'match', reason: '답을 쓰지 않았습니다.'};
    if (AUTO.has(q.type)) {
      if (autoGrade(q, ans)) return {g: 2, by: 'match'};
      if (q.type !== 'short') return {g: 0, by: 'match'};
    }
    // 단답의 표기 차이와 서술형 답안만 서버에서 판정한다. 실패는 오답으로 기록하지 않는다.
    const pending = err => ({g: null, by: 'gpt', err});
    try {
      const db = sbOf(), session = db && (await db.auth.getSession()).data.session;
      if (!session || session.user.id !== sbUser.id) return pending('다시 로그인해 주세요.');
      const body = {type: q.type, prompt: textOf(q), answer: q.answer || (q.accepted || [])[0],
        accepted: q.accepted || [], rubric: q.type === 'short' ? [] : q.rubric || [], learner: ans};
      const r = await fetch(GRADE_URL, {method: 'POST', redirect: 'error', signal: AbortSignal.timeout(125000),
        headers: {'Content-Type': 'application/json', Authorization: 'Bearer ' + session.access_token},
        body: JSON.stringify(body)});
      const res = await r.json();
      if (!r.ok || ![0, 1, 2].includes(res.g)) return pending(res.error || '판정을 확인하지 못했습니다.');
      return res;
    } catch (_) { return pending('채점 서버에 연결하지 못했습니다.'); }
  }

  // ---------- 화면 조각 ----------
  // 암기법·요령 글에 쓰는 굵게(**…**)와 코드(`…`)만 바꾼다
  const inl = t => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>');
  const chip = (cls, text) => `<span class="status ${cls}">${text}</span>`;
  // 구현 문제(type code)가 가리키는 자작 문제와 그 종류
  const prOf = id => (DATA.practice || []).concat(DATA.sqlPractice || []).find(x => x.id === id);
  const prKind = P => /^sql-/.test(P.id) ? 'SQL 실습' : P.kind ? (P.lang === 'java' ? 'Java' : 'C') + (P.kind === 'blank' ? ' 빈칸 채우기' : ' 출력 쓰기') : '파이썬 구현';
  const stChip = key => { const g = lastG(key); return g == null ? '' : chip(G_CLS[g], G_KO[g]) + (isDue(key) ? '<span class="tag re">복습</span>' : ''); };
  function inputHtml(q, val, name) {
    const v = esc(val || ''), n = name ? ` data-ans="${esc(name)}"` : ' id="th-ans"';
    if (q.type === 'mcq') { const m = multi(q), sel = picks(val), abc = letters(q);
      return `<div class="th-mcq"${n}${m ? ` data-need="${q.correct.length}"` : ''}>${m ? `<p class="th-need"><b>${q.correct.length}개 고르기</b><span>${sel.length ? `지금 ${sel.length}개` : ''}</span></p>` : ''}${q.choices.map((c, i) =>
        `<label><input type="${m ? 'checkbox' : 'radio'}" name="mcq-${esc(q.key)}" value="${i}" ${sel.includes(i) ? 'checked' : ''}>${abc ? `<b class="abc">${String.fromCharCode(65 + i)}</b>` : ''}<span>${inl(c)}</span></label>`).join('')}</div>`; }
    if (q.design) return `<textarea class="th-in th-design"${n} rows="${q.paper || q.difficulty === 3 ? 24 : 14}" aria-label="답안" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off">\n${v}</textarea>`;
    if (q.type === 'short' || q.type === 'calc') return `<input class="th-in" type="text"${n} value="${v}" placeholder="답" autocomplete="off" autocapitalize="off" spellcheck="false">`;
    if (q.type === 'task') return `<textarea class="th-in mono th-task"${n} rows="12" data-ind="${/^(ya?ml|json|html|xml)$/i.test(q.lang || '') ? 2 : 4}" placeholder="답을 직접 써 보세요 · Tab 들여쓰기" spellcheck="false" autocomplete="off" autocapitalize="off" autocorrect="off" wrap="off">${v}</textarea>`;
    return `<textarea class="th-in ${q.type === 'output' ? 'mono' : ''}"${n} rows="${q.type === 'output' ? 3 : q.paper ? 10 : 5}" placeholder="${q.type === 'output' ? '출력을 그대로 쓰세요' : q.type === 'interview' ? '면접에서 말하듯 쓰세요' : '답안'}" spellcheck="false">${v}</textarea>`;
  }
  const readAns = (root, q, name) => { const el = name ? root.querySelector(`[data-ans="${CSS.escape(name)}"]`) : root.querySelector('#th-ans'); if (!el) return ''; if (q.type === 'mcq') return [...el.querySelectorAll('input:checked')].map(c => c.value).join(','); return el.value == null ? '' : el.value; };
  // 별 = 쪽의 중요도. 0 이면 그리지 않는다. max 는 그 책에서 가장 많은 별 수(3 또는 4)
  const stars = (l, max) => (l.stars > 0 ? `<span class="th-st" title="중요도 ${l.stars} / ${max || 3}">${'★'.repeat(l.stars)}${'☆'.repeat(Math.max(0, (max || 3) - l.stars))}</span>` : '') + (l.must ? '<span class="tag must">꼭 암기</span>' : '');
  // 실습 과제의 글 상자(data-ind = 들여쓰기 칸 수. data-tab 은 template.html 이 탭 전환에 쓰므로 쓰지 않는다): Tab 은 들여쓰기(고른 줄 전체도), Shift+Tab 은 내어쓰기, Enter 는 윗줄의 들여쓰기를 잇는다
  function codeKey(el, ev) {
    const n = +el.dataset.ind || 4, v = el.value, s = el.selectionStart, e = el.selectionEnd, ls = v.lastIndexOf('\n', s - 1) + 1;
    if (ev.key === 'Enter') { const ind = v.slice(ls, s).match(/^[ \t]*/)[0]; if (!ind) return false; el.setRangeText('\n' + ind, s, e, 'end'); return true; }
    if (s === e && !ev.shiftKey) { el.setRangeText(' '.repeat(n - (s - ls) % n), s, e, 'end'); return true; }
    const block = v.slice(ls, e), out = block.split('\n').map(l => ev.shiftKey ? l.replace(new RegExp('^( {1,' + n + '}|\\t)'), '') : (l ? ' '.repeat(n) + l : l)).join('\n');
    el.setRangeText(out, ls, e, 'select');
    if (s === e) el.selectionStart = el.selectionEnd = Math.max(ls, s + out.length - block.length);
    return true;
  }
  // 실제 시험처럼 풀도록, 채점 전(open 이 거짓)에는 단원·개념·유형·빈출을 보여 주지 않는다
  function headHtml(q, S, n, open) {
    const L = S.lessonById[q.lesson];
    return `<div class="th-qh">${n ? `<span class="ex-n">${n}</span>` : ''}${open ? `<span class="tag">${esc(L ? L.title : S.unitTitle[q.unit] || q.unit)}</span><span class="tag">${esc(q.label || TYPE_KO[q.type])}</span>${L ? stars(L, S.maxStars) : ''}` : ''}</div>`;
  }
  // 채점 뒤 보여 주는 판정·모범 답안·풀이·암기법
  function designSummary(q, res) {
    if (!res.items?.length) return '';
    const counts = new Map();
    q.rubric.forEach((r, i) => {
      const name = r.match(/^\[([^\]]+)\]/)?.[1] || '공통';
      if (!counts.has(name)) counts.set(name, {ok: 0, n: 0});
      const stat = counts.get(name);
      stat.n++;
      if (res.items[i]?.ok) stat.ok++;
    });
    return `<div class="th-design-score">${[...counts].map(([name, v]) => `<span class="tag">${esc(name)} <b>${v.ok}/${v.n}</b></span>`).join('')}</div>`;
  }
  function resultHtml(q, res, ans, key) {
    const g = res.g, code = q.type === 'code', task = q.type === 'task', writ = !AUTO.has(q.type) && !code, S = subjects[q.sid], L = S.lessonById[q.lesson];
    const byCriterion = q.paper && S.subject.papers?.some(p => p.id === q.paper && p.byCriterion);
    const sim = L && !q.designTitle ? S.byLesson[L.id].filter(x => x !== q).sort((a, b) => (lastG(a.key) === 2) - (lastG(b.key) === 2)).slice(0, 2) : [];
    const verdict = g == null ? `<div class="th-v self">채점 대기 중 <button class="ib primary" type="button" data-go="retry-grade">다시 채점</button></div>`
      : `<div class="th-v ${G_CLS[g]}"><b>${G_KO[g]}</b>${res.by === 'gpt' ? '<span>Luna 판정</span>' : res.by === 'self' ? '<span>스스로 채점</span>' : res.by === 'run' ? '<span>풀이 화면에서 통과</span>' : ''}${res.note ? `<span>${esc(res.note)}</span>` : ''}${res.reason ? `<p>${esc(res.reason)}</p>` : ''}</div>`;
    const mcq = q.type === 'mcq', many = multi(q), right = mcq ? (many ? q.correct : [q.correct]) : [];
    // 여러 개 고르기는 내가 고른 보기마다 맞았는지(✓·✗)를 붙여 보여 준다
    const mine = mcq ? picks(ans).filter(i => i < q.choices.length).map(i => (many ? `<span class="${right.includes(i) ? 'th-ok' : 'th-bad'}">${right.includes(i) ? '✓' : '✗'}</span> ` : '') + esc(choiceText(q, i))).join('\n') : esc(ans || '');
    const model = mcq ? right.map(i => esc(choiceText(q, i))).join('\n') : esc(q.answer || (q.accepted || [])[0] || '');
    const none = '<i>(비어 있음)</i>', fold = (title, body) => `<details class="th-sec th-fold"><summary>${title}</summary>${body}</details>`;
    const cmp = code ? (q.answer ? `<div class="th-sec"><h4>핵심 아이디어</h4><p class="th-idea">${inl(q.answer)}</p></div>` : '')
      : task ? `<div class="th-cmp one"><div><h4>내 답</h4><pre class="mono">${mine || none}</pre></div><div><h4>모범 답</h4><div class="md th-ansmd">${q.answerH || `<pre>${model}</pre>`}</div></div></div>
          ${q.checkH ? `<div class="th-sec"><h4>확인 방법</h4><div class="md th-ansmd">${q.checkH}</div></div>` : ''}`
      : `<div class="th-cmp${q.design ? ' one' : ''}"><div><h4>내 답</h4><pre>${mine || none}</pre></div><div><h4>${writ ? '모범 답안' : '정답'}</h4><pre>${model}</pre></div></div>`;
    const iv = Array.isArray(q.interview) && q.interview.length ? fold(`이어질 면접 질문 ${q.interview.length}개`, `<ol class="th-iv">${q.interview.map(x => `<li>${inl(x)}</li>`).join('')}</ol>`) : '';
    const rub = writ && (q.rubric || []).length ? `<div class="th-sec"><h4>${q.practiceOnly ? '연습용 채점 기준' : '채점 기준'}</h4><ul class="th-rub">${q.rubric.map((r, i) => { const it = (res.items || [])[i];
      return `<li class="${it ? (it.ok ? 'ok' : 'no') : ''}"><span class="mk">${it ? (it.ok ? '✓' : '✗') : '·'}</span><div>${esc(r)}${it && it.why ? `<small>${esc(it.why)}</small>` : ''}</div></li>`; }).join('')}</ul>${res.feedback ? `<p class="th-fb">${esc(res.feedback)}</p>` : ''}</div>` : '';
    return `${verdict}${res.err ? `<p class="ex-msg">자동 채점 실패 · ${esc(res.err)}</p>` : ''}
      ${q.designTitle && q.explH ? `<div class="th-sec"><h4>풀이 과정</h4><div class="md">${q.explH}</div></div>` : ''}
      ${cmp}
      ${q.design ? designSummary(q, res) : ''}${rub}
      ${q.wrong_tip && g !== 2 ? `<div class="th-sec th-tip"><h4>틀렸다면 이렇게</h4><p>${inl(q.wrong_tip)}</p></div>` : ''}
      ${!q.designTitle && q.explH ? (code ? fold('풀이 해설', `<div class="md th-ansmd">${q.explH}</div>`) : `<div class="th-sec"><h4>풀이</h4><div class="md">${q.explH}</div></div>`) : ''}
      ${iv}
      ${q.mnemonic ? `<div class="th-mn"><b class="lb">암기법</b>${inl(q.mnemonic)}</div>` : ''}
      ${q.wrong_tip && g === 2 ? `<div class="th-sec th-tip"><h4>헷갈릴 때는</h4><p>${inl(q.wrong_tip)}</p></div>` : ''}
      ${sim.length ? `<div class="th-sec th-sim"><h4>같은 개념의 문제</h4>${sim.map(x => `<a href="#th/${x.sid}/q/${x.id}">${esc(textOf(x).replace(/^[^.?\n]{0,40}(쓰시오|구하시오|고르시오|답하시오)\.\s*/, '').slice(0, 70))}</a>`).join('')}</div>` : ''}
      <div class="th-act">${L && L.has ? `<a class="ib" href="#th/${q.sid}/l/${L.id}">개념서: ${esc(L.title)}</a>` : q.book ? `<a class="ib" href="#th/${q.sid}/book/${q.book}">개념서에서 보기</a>` : ''}
        <span class="th-re" data-key="${esc(key)}"><span>${byCriterion ? '직접 채점 · 충족한 기준 수' : '판정 바꾸기'}</span>${byCriterion
          ? Array.from({length: q.rubric.length + 1}, (_, i) => `<button type="button" class="ib" data-passed="${i}">${i}개</button>`).join('')
          : [2, 1, 0].map(v => `<button type="button" class="ib ${g === v ? 'on' : ''}" data-reg="${v}">${G_KO[v]}</button>`).join('')}</span></div>`;
  }
  const back = (href, label) => `<a class="ib" href="${href}">← ${label}</a>`;
  function shell(html) { const el = $('list'); el.innerHTML = `<div class="th">${html}</div>`; $('stats').innerHTML = ''; $('count').textContent = ''; $('active').innerHTML = ''; $('more').hidden = true; }
  const listHref = sid => '#th/' + sid + '/all';   // 책의 첫 화면(#th/<책>)은 개념서, 문제집은 /all
  // 책 안은 개념서 · 문제집 · 모의고사 세 칸이다. 없는 칸도 탭은 두고 빈 상태를 보여 준다
  function subnav(sid, on) { const S = subjects[sid]; return `<div class="th-nav">${back('#th', '책장')}<h2>${esc(S.subject.emoji || '')} ${esc(S.subject.title)}</h2><span class="grow"></span>
    <div class="th-tabs">${[['', '개념서'], ['all', '문제집'], ['exam', '모의고사']].map(([k, l]) => `<a class="ib ${on === k ? 'on' : ''}" href="#th/${k === 'exam' ? 'exam?' + sid : sid + (k ? '/' + k : '')}">${l}</a>`).join('')}</div>${gear()}</div>${setPanel(sid)}${S.subject.notice ? `<p class="ex-note">${esc(S.subject.notice)}</p>` : ''}`; }
  // 설정(자동 채점 안내와 내 문제 올리기)은 톱니 뒤에 둔다. 연 화면에서만 열려 있다
  const GEAR = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>';
  const setOpen = () => setAt != null && setAt === state.th;
  const gear = () => `<button class="ib th-gear ${setOpen() ? 'on' : ''}" type="button" data-go="set" title="설정 · 자동 채점" aria-label="설정" aria-expanded="${setOpen()}">${GEAR}</button>`;
  const bankHtml = sid => { const S = sid && subjects[sid]; if (!S) return ''; const n = S.bankN || 0;
    return `<h3 class="th-bankh">내 문제 올리기 ${n ? `<span class="status solved">${n}문제 올라가 있음</span>` : ''}</h3>
      <p>저장소에 올리지 않는 문제 묶음(<code>scripts/theory_bank.py</code>가 만든 파일)을 올리면 이 책의 문제집·모의고사에 함께 나옵니다. 내 계정에만 저장되고, 다른 기기에서는 로그인하면 보입니다.</p>
      <div class="th-bank"><label class="ib primary">파일 고르기<input type="file" id="th-bankfile" data-sid="${esc(sid)}" hidden></label>${n ? `<button class="ib" type="button" id="th-bankdel" data-sid="${esc(sid)}">올린 문제 지우기</button>` : ''}<span id="th-bankmsg"></span></div>`; };
  function setPanel(sid) { if (!setOpen()) return '';
    return `<section class="th-set"><h3>자동 채점<span class="grow"></span><button class="ib" type="button" data-go="set">닫기</button></h3>
      <p>서술형·면접·실습 과제와 인정 답 목록에 없는 단답은 제출하면 서버에서 Luna Fast로 채점합니다.</p>
      ${bankHtml(sid)}</section>`; }

  // ---------- 책장: 책 한 권 = 과목 하나 ----------
  // 표지 색은 subject.json 의 cover(파스텔 이름이나 색 값), 없으면 책 id 로 고른다(지금 있는 일곱 권이 서로 다른 색을 받는 해시)
  const COVERS = ['sky', 'mint', 'lav', 'butter', 'apricot', 'rose', 'sand'];
  const COVER_AS = {하늘: 'sky', 민트: 'mint', 라벤더: 'lav', lavender: 'lav', 버터: 'butter', 살구: 'apricot', 분홍: 'rose', 모래: 'sand'};
  function coverOf(s) {
    const c = String(s.cover || '').trim().toLowerCase(), name = COVER_AS[c] || c;
    if (COVERS.includes(name)) return {cls: 'c-' + name, style: ''};
    if (/^#[0-9a-f]{3,8}$/.test(c) || /^(rgb|hsl)a?\([\d\s.,%\/]+\)$/.test(c)) return {cls: 'c-x', style: '--bkc:' + c};
    let x = 0; for (const ch of String(s.id)) x = (x * 246 + ch.charCodeAt(0)) % 1000003;
    return {cls: 'c-' + COVERS[x % COVERS.length], style: ''};
  }
  // 쪽도 문제도 없는 책은 만드는 중이라 열리지 않는다. 쪽이 없는 책은 문제집부터 연다
  function bookCover(s, p) {
    const pages = s.lessons || 0, n = s.count || 0, soon = !pages && !n, c = coverOf(s), rd = Math.min(p.read, pages), pct = (a, b) => b ? Math.min(100, Math.round(a / b * 100)) : 0;
    const la = !soon && last()[s.id], cont = la && la.t ? `<small class="cont" title="${esc(ago(la.at))}에 보던 쪽">이어서 · ${esc(la.t)}</small>` : '';
    const body = `<span class="e">${esc(s.emoji || '')}</span><b>${esc(s.title)}</b><span class="d ${cont ? 'two' : ''}">${esc(s.desc || '')}</span><span class="grow"></span>` + (soon ? '<small class="vol">준비 중</small>'
      : `${cont}<small class="vol">${[pages ? pages + '쪽' : '', n ? n + '문제' : ''].filter(Boolean).join(' · ')}</small>
        ${pages ? `<span class="pg" title="읽은 쪽 ${rd} / ${pages}"><i style="width:${pct(rd, pages)}%"></i></span>` : ''}${n ? `<span class="pg q" title="맞힌 문제 ${p.ok} / ${n}"><i style="width:${pct(p.ok, n)}%"></i></span>` : ''}
        <small class="my">${[pages ? '읽음 ' + rd : '', n ? '맞힘 ' + p.ok : ''].filter(Boolean).join(' · ')}</small>${p.due ? `<em class="due">복습 ${p.due}</em>` : ''}`);
    return soon ? `<div class="th-bk soon ${c.cls}" style="${c.style}" aria-disabled="true" title="아직 만드는 중입니다">${body}</div>`
      : `<a class="th-bk ${c.cls}" style="${c.style}" href="#th/${esc(s.id)}${pages ? '' : '/all'}">${body}</a>`;
  }
  function home() {
    $('filters').innerHTML = '';
    const T = th(), t = today(), per = {}, P = sid => per[sid] || (per[sid] = {done: 0, ok: 0, due: 0, read: 0});
    for (const k in T) { const p = P(k.slice(0, k.indexOf(':'))), r = T[k]; if (!r.h || !r.h.length) continue; p.done++; if (r.h[r.h.length - 1][1] === 2) p.ok++; if (r.d && r.d <= t) p.due++; }
    for (const k in read()) P(k.slice(0, k.indexOf(':'))).read++;
    const B = DATA.theory, sum = k => B.reduce((a, s) => a + (per[s.id] ? per[s.id][k] : 0), 0), due = sum('due'), act = exams().find(x => x.startedAt && !x.endedAt && availableExam(x));
    const rb = B.filter(s => last()[s.id] && last()[s.id].t && (s.lessons || s.count)).sort((a, b) => (last()[b.id].at || 0) - (last()[a.id].at || 0))[0], ra = rb && last()[rb.id];   // 가장 최근에 보던 책
    shell(`<div class="th-nav"><h2>책장</h2><span class="grow"></span>${gear()}</div>${setPanel()}
      ${act ? `<a class="ex-banner" href="#th/exam/${act.id}">진행 중인 모의고사가 있습니다 →</a>` : ''}
      <p class="th-sum">${due ? `오늘 복습할 문제 <b class="due">${due}</b>` : '오늘 복습할 문제는 없습니다'}<span>맞힌 문제 <b>${sum('ok')}</b> / ${total()}</span><span>푼 문제 <b>${sum('done')}</b></span></p>
      ${rb ? `<a class="th-cont" href="#th/${esc(rb.id)}/resume"><span><small>이어서 보기 · ${esc(rb.emoji || '')} ${esc(rb.title)} · ${ago(ra.at)}${(ra.y || 0) >= DONE_Y ? ' <i>끝까지 읽은 쪽 · 다음 쪽으로 갑니다</i>' : ''}</small><b>${esc(ra.t)}</b></span><em>→</em></a>` : ''}
      <div class="th-shelf">${B.map(s => bookCover(s, P(s.id))).join('')}</div>`);
  }

  // ---------- 과목의 문제 목록 ----------
  function matches(q) { if (f.unit.size && !f.unit.has(q.unit)) return false; if (f.type.size && !f.type.has(q.type)) return false;
    if (f.st.size) { const g = lastG(q.key), s = g == null ? 'new' : g === 2 ? 'ok' : 'bad'; if (!(f.st.has(s) || (f.st.has('due') && isDue(q.key)))) return false; } return true; }
  // 실전 설계는 같은 문제집의 문제를 시나리오 순으로 이어서 푼다.
  const designSet = S => S.questions.filter(q => q.designTitle).sort((a, b) => a.stepOrder - b.stepOrder);
  function designView(sid) {
    const S = subjects[sid], qs = designSet(S);
    $('filters').innerHTML = '';
    queue = qs.map(q => q.key); from = null;
    const guides = S.toc.lessons.filter(l => l.type === 'design' && l.has);
    const rows = qs.map(q => `<a class="th-lab" href="#th/${sid}/q/${q.id}">
      <span class="tag">${String(q.stepOrder).padStart(2, '0')}</span>
      <b>${esc(q.designTitle)}</b><span class="th-cnt">Lv.${q.designLevel} · ${q.minutes}분</span>${stChip(q.key)}</a>`).join('');
    shell(`${subnav(sid, 'all')}
      <section class="th-labs"><h3>DB &amp; API 설계 실전 <small>작성법 ${guides.length}쪽</small></h3>
        <div class="th-go">${guides.map(l => `<a class="ib" href="#th/${sid}/l/${l.id}">${esc(l.title)}</a>`).join('')}</div>
      </section>
      <section class="th-labs"><h3>실전 ${qs.length}문제 <small>난이도순 · 권장 시간</small></h3>
        <p class="th-cnt">한 칸에 테이블, 관계, API, 인덱스를 모두 작성하세요. 제출한 뒤 풀이 과정과 답안 예시를 비교할 수 있습니다. 모든 과제와 평가 기준은 연습용입니다.</p>
        ${rows}</section>`);
  }
  function subjectView(sid) {
    const S = subjects[sid], qs = S.questions, imp = viewOf(sid, 'qs') === 'imp', shownQ = imp ? byImportance(qs.filter(matches)) : qs.filter(matches);
    if (!qs.length) { $('filters').innerHTML = ''; queue = []; shell(`${subnav(sid, 'all')}<div class="empty">이 책에는 아직 문제가 없습니다.</div>`); return; }
    const cnt = (fn) => { const c = {}; qs.forEach(q => { const k = fn(q); c[k] = (c[k] || 0) + 1; }); return c; };
    const uc = cnt(q => q.unit), tc = cnt(q => q.type), due = qs.filter(q => isDue(q.key));
    const sc = {new: 0, ok: 0, bad: 0, due: due.length}; qs.forEach(q => { const g = lastG(q.key); sc[g == null ? 'new' : g === 2 ? 'ok' : 'bad']++; });
    const group = (title, k, opts) => `<div class="fg"><h4>${title}${f[k].size ? `<button data-thclear="${k}">지우기</button>` : ''}</h4>${opts.map(([v, l, n]) => `<button class="opt ${f[k].has(v) ? 'on' : ''} ${n ? '' : 'zero'}" data-thf="${k}" data-v="${esc(v)}"><span>${esc(l)}</span><span class="n">${n || 0}</span></button>`).join('')}</div>`;
    $('filters').innerHTML = group('상태', 'st', [['due', '복습할 문제', sc.due], ['new', '안 푼 문제', sc.new], ['bad', '틀린 문제', sc.bad], ['ok', '맞힌 문제', sc.ok]])
      + group('유형', 'type', Object.keys(TYPE_KO).filter(t => tc[t]).map(t => [t, TYPE_KO[t], tc[t]]))
      + group('단원', 'unit', (S.subject.units || []).filter(u => uc[u.id]).map(u => [u.id, (/^\d/.test(u.id) ? u.id + ' ' : '') + u.title, uc[u.id]]));
    queue = shownQ.map(q => q.key); from = null;
    const fresh = shownQ.find(q => lastG(q.key) == null);
    shell(`${subnav(sid, 'all')}
      <div class="th-go">${due.length ? `<button class="ib primary" data-go="due">복습 ${due.length}문제</button>` : ''}${fresh ? `<a class="ib ${due.length ? '' : 'primary'}" href="#th/${sid}/q/${fresh.id}">안 푼 문제 이어서</a>` : ''}<button class="ib" data-go="rand">무작위</button><button class="ib th-mf" onclick="document.getElementById('aside').classList.toggle('show')">필터</button>
        <span class="grow"></span><span class="th-cnt">${shownQ.length}문제${shownQ.length !== qs.length ? ` / 전체 ${qs.length}` : ''}</span>${seg(sid, 'qs', [['', '기본순'], ['imp', '중요도순']])}</div>
      ${(S.subject.links || []).length ? `<div class="th-links"><span>함께 풀기</span>${S.subject.links.map(l => `<a class="ib" href="${esc(l.href)}">${esc(l.label)}</a>`).join('')}</div>` : ''}
      <div class="list">${shownQ.slice(0, limit).map(q => `<a class="row th-row" href="#th/${sid}/q/${q.id}"><div class="th-ty">${TYPE_KO[q.type]}</div><div><div class="t">${esc(textOf(q).slice(0, 110))}</div><div class="sub">${esc(S.unitTitle[q.unit] || q.unit)}</div></div><div class="r">${stChip(q.key)}</div></a>`).join('') || '<div class="empty">조건에 맞는 문제가 없습니다.</div>'}</div>
      ${shownQ.length > limit ? `<button class="btn more" data-go="more">더 보기</button>` : ''}`);
  }

  // ---------- 문제 하나 풀기 ----------
  // 화면을 옮겨도 제출한 문제와 답안으로 채점한다. 새로고침 뒤에는 미완료 답안만 복원한다.
  const gradingNow = new Map();
  const pendingKey = key => 'th:pending:' + sbUser.id + ':' + key;
  function attempt(key) {
    if (gradingNow.has(key)) return gradingNow.get(key);
    const a = {key, hints: 0, res: null, ans: '', busy: false};
    try {
      const saved = JSON.parse(sessionStorage.getItem(pendingKey(key)));
      if (saved?.draft) { a.ans = saved.ans; a.hints = saved.hints; }
      else if (saved) { a.ans = saved.ans; a.hints = saved.hints; a.res = {g: null, err: saved.err || '채점이 중단되었습니다.'}; }
    } catch (_) {}
    return a;
  }
  function keepPending(a) {
    try {
      if (a.busy || a.res?.g == null) sessionStorage.setItem(pendingKey(a.key), JSON.stringify({ans: a.ans, hints: a.hints, err: a.res?.err, draft: !a.busy && !a.res}));
      else sessionStorage.removeItem(pendingKey(a.key));
    } catch (_) {}
  }
  function questionView(sid, qid) {
    const S = subjects[sid], q = S.byId[qid]; $('filters').innerHTML = '';
    if (q?.archived && q.design && S.questions.some(x => x.designTitle)) {
      location.replace(`#th/${sid}/design`); return;
    }
    if (!q || q.paper) { shell(`${subnav(sid, 'all')}<div class="empty">문제를 찾지 못했습니다.</div>`); return; }
    if (!cur || cur.key !== q.key) cur = attempt(q.key);
    // 구현 문제: 통과한 제출이 있으면(syncCode 가 이미 맞힌 것으로 적었다) 결과 화면을 보여 준다
    const code = q.type === 'code', ci = code ? {P: prOf(q.practice), at: passAt(pRec(q.practice)), tried: ((pRec(q.practice) || {}).submissions || []).length > 0} : null;
    if (code && ci.at && lastG(q.key) != null) { cur.res = {g: lastG(q.key), by: cur.res && cur.res.by === 'self' && cur.at === ci.at ? 'self' : 'run'}; cur.at = ci.at; }
    if (!queue.includes(q.key)) { queue = (q.designTitle ? designSet(S) : S.questions).map(x => x.key); from = null; }
    const L0 = from && from.sid === sid ? S.lessonById[from.lid] : null, home = q.designTitle && !L0 ? back(`#th/${sid}/design`, '설계 실전') : L0 ? back(`#th/${sid}/l/${L0.id}`, '개념서') : back(listHref(sid), '문제집');
    const hist = r => r && r.h.length ? `<span class="th-hist">지난 기록 ${r.h.slice(-5).map(x => `<i class="${G_CLS[x[1]]}"></i>`).join('')}${r.d ? ` · 다음 복습 ${r.d}` : ''}</span>` : '';
    const goSolve = code ? `<div class="th-code"><div><b>${esc(ci.P ? ci.P.title : q.practice)}</b><span>${/^sql-/.test(q.practice) ? 'SQL 문장을 직접 쓰고 실행해 채점합니다.' : ci.P && ci.P.kind ? (ci.P.kind === 'blank' ? '코드의 빈칸을 채워 채점합니다.' : '코드를 읽고 출력을 직접 써서 채점합니다.') : '파이썬으로 구현하고 실제로 돌려 채점합니다.'} 통과하면 이 문제를 맞힌 것으로 적습니다.</span></div>${ci.at ? chip('solved', '통과') : ci.tried ? chip('tried', '통과 전') : '<span class="tag">아직 안 풂</span>'}
        ${ci.P ? `<a class="ib ${ci.at && !isDue(q.key) ? '' : 'primary'}" href="#solve/${esc(q.practice)}" data-go="solve" data-pid="${esc(q.practice)}">${ci.at ? '다시 풀러 가기' : ci.tried ? '이어서 풀기' : '풀러 가기'} →</a>` : '<span class="th-cnt">자작 문제를 아직 만들지 않았습니다</span>'}</div>
        ${ci.at && isDue(q.key) ? '<p class="th-cnt th-again">복습할 때가 됐습니다. 풀이 화면에서 코드를 초기화하고 다시 풀어 통과하면 복습한 것으로 적습니다.</p>' : ''}` : '';
    const nextL = L0 ? lessonOrder(sid, S)[lessonOrder(sid, S).indexOf(L0) + 1] : null, more = L0 ? (S.byLesson[L0.id] || []).filter(x => lastG(x.key) !== 2).length : 0;
    const i = queue.indexOf(q.key), next = qOf(queue[i + 1] || ''), prev = qOf(queue[i - 1] || ''), hs = q.hints || [];
    const r = th()[q.key];
    shell(`<div class="th-nav">${home}<span class="th-pos">${L0 && (!S.subject.allSteps || cur.res) ? esc(L0.title) + ' · ' : ''}${i + 1} / ${queue.length}</span><span class="grow"></span>
        ${prev ? `<a class="ib" href="#th/${prev.sid}/q/${prev.id}">이전</a>` : ''}${next ? `<a class="ib" href="#th/${next.sid}/q/${next.id}" id="th-next">다음 →</a>` : ''}</div>
      <article class="th-q">${headHtml(q, S, 0, !!cur.res)}<div class="md th-p">${q.promptH}</div>${goSolve}
        ${cur.res ? resultHtml(q, cur.res, cur.ans, q.key) + `<div class="th-foot">${next ? `<a class="ib primary" href="#th/${next.sid}/q/${next.id}">다음 문제 →</a>` : L0 ? (more ? `<button class="ib primary" type="button" data-go="lq" data-l="${L0.id}">이 개념 더 풀기 · 남은 ${more}개</button>` : '') + (nextL ? `<a class="ib ${more ? '' : 'primary'}" href="#th/${sid}/l/${nextL.id}">다음 개념: ${esc(nextL.title)} →</a>` : S.subject.papers?.some(p => p.byCriterion) ? `<a class="ib primary" href="#th/exam?${sid}">실전 모의고사 →</a>` : '') + back(`#th/${sid}`, '개념서 목록') : q.designTitle ? back(`#th/${sid}/design`, '설계 실전') : back(listHref(sid), '문제집으로')}${code ? '' : '<button class="ib" type="button" data-go="again">다시 풀기</button>'}</div>`
        : code ? `${cur.hints ? `<ol class="th-hints">${hs.slice(0, cur.hints).map(h => `<li>${inl(h)}</li>`).join('')}</ol>` : ''}
            <div class="th-foot">${hs.length > cur.hints ? `<button class="ib" type="button" data-go="hint">힌트 ${cur.hints + 1}/${hs.length}</button>` : ''}<button class="ib" type="button" data-go="reveal">풀이 먼저 보기</button>${hist(r)}</div>`
        : `<form id="th-form">${inputHtml(q, cur.ans)}
            ${cur.hints ? `<ol class="th-hints">${hs.slice(0, cur.hints).map(h => `<li>${inl(h)}</li>`).join('')}</ol>` : ''}
            <div class="th-foot"><button class="ib primary" type="submit" ${cur.busy ? 'disabled' : ''}>${cur.busy ? '채점 중…' : '제출'}</button>
              ${hs.length > cur.hints ? `<button class="ib" type="button" data-go="hint">힌트 ${cur.hints + 1}/${hs.length}</button>` : ''}
              <button class="ib" type="button" data-go="reveal">정답 보기</button>${cur.msg ? `<span class="ex-msg">${esc(cur.msg)}</span>` : ''}
              ${hist(r)}</div></form>`}
      </article>`);
    if (cur.busy) $('th-form').querySelectorAll('input,textarea,button').forEach(el => el.disabled = true);
    else if (!cur.res) { const el = $('th-ans'); if (el && el.focus && !('ontouchstart' in window)) el.focus(); }
  }
  async function submitCur(retry = false) {
    const q = qOf(cur.key); if (!q || cur.busy || q.type === 'code') return;
    if (!retry) cur.ans = readAns($('list'), q);
    cur.msg = '';
    if (q.design && !cur.ans.trim()) { cur.msg = '답안을 입력해 주세요.'; go(); return; }
    if (multi(q)) { const n = picks(cur.ans).length; if (n !== q.correct.length) { cur.msg = `${q.correct.length}개를 골라야 합니다 (지금 ${n}개)`; go(); return; } }   // 고른 개수가 다르면 제출하지 않는다
    const a = cur, uid = sbUser.id;
    a.busy = true; a.res = null; gradingNow.set(q.key, a); keepPending(a); go();
    const res = await grade(q, a.ans);
    gradingNow.delete(q.key); a.busy = false;
    if (sbUser?.id !== uid) return;
    if (res.g === 2 && a.hints) { res.g = 1; res.note = '힌트를 보고 맞혔습니다 (복습 간격은 늘리지 않습니다)'; }
    a.res = res;
    if (res.g != null) record(q.key, res.g, a.ans);
    keepPending(a);
    if (state.tab === 'th' && (cur === a || state.th === q.sid + '/all' || state.th === q.sid)) go();
  }

  // ---------- 개념서 ----------
  function bookIndex(sid) {
    const S = subjects[sid]; $('filters').innerHTML = '';
    shell(`${subnav(sid, '')}${resumeHtml(sid, S)}<div class="th-books">${S.books.map(b => `<section><h3><a href="#th/${sid}/book/${b.id}">${esc(b.title)}</a></h3>${b.subtitle ? `<p>${esc(b.subtitle)}</p>` : ''}
      <div class="th-les">${(b.lessons || []).map(l => `<a class="tag" href="#th/${sid}/book/${b.id}/${l.id}">${esc(l.title)}</a>`).join('')}</div></section>`).join('') || '<div class="empty">개념서가 아직 없습니다.</div>'}</div>`);
  }
  async function bookView(sid, bid, lid) {
    const S = subjects[sid]; $('filters').innerHTML = '';
    shell(`${subnav(sid, '')}<div class="th-nav sub">${back('#th/' + sid, '개념서 목록')}</div><div id="th-book"><div class="empty">여는 중…</div></div>`);
    const k = sid + '/' + bid;
    try { if (!bookCache[k]) bookCache[k] = await fetchLocked(sid + '/books/' + bid + '.json'); } catch (_) { $('th-book').innerHTML = '<div class="empty">개념서를 열지 못했습니다.</div>'; return; }
    const el = $('th-book'); if (!el || state.th !== [sid, 'book', bid].concat(lid ? [lid] : []).join('/')) return;
    if (!window.TheoryBooks) { el.innerHTML = '<div class="empty">개념서 화면을 불러오지 못했습니다.</div>'; return; }
    noteBook(sid, bid, lid);
    TheoryBooks.mount(el, {book: bookCache[k], lessonId: lid || null, assetBase: 'thl/' + sid + '/assets/',
      onLesson: id => { state.th = seenTh = `${sid}/book/${bid}/${id}`; history.replaceState(null, '', '#th/' + state.th); noteBook(sid, bid, id); },
      questionHref: id => S.byId[id] ? `#th/${sid}/q/${id}` : null});
  }

  // ---------- 개념서: 단계순 | 중요도순 · 한 쪽 ----------
  const seg = (sid, k, opts) => `<span class="th-seg" role="group">${opts.map(([v, l]) => `<button type="button" class="ib ${viewOf(sid, k) === v ? 'on' : ''}" data-view="${k}" data-v="${v}" aria-pressed="${viewOf(sid, k) === v}">${l}</button>`).join('')}</span>`;
  const lessonOrder = (sid, S) => (viewOf(sid, 'ls') === 'imp' ? byStars(S.toc.lessons) : S.toc.lessons).filter(l => l.has);   // 이전·다음 쪽은 고른 정렬을 따른다
  const srcLabel = src => '교안 ' + String(src).trim().replace(/\s*[-–~]\s*/g, '~') + (/\d$/.test(String(src).trim()) ? '쪽' : '');
  const TYPE_L = {list: '목록 암기', pair: '헷갈리는 쌍', flow: '절차·흐름', calc: '계산', code: '코드 추적', sql: 'SQL 결과', terms: '용어', layers: '계층·분류', system: '시스템 흐름'};
  const lStat = (S, l) => { const qs = S.byLesson[l.id] || []; let ok = 0, bad = 0; qs.forEach(q => { const g = lastG(q.key); if (g === 2) ok++; else if (g != null) bad++; }); const at = read()[S.subject.id + ':' + l.id] || 0; return {n: qs.length, ok, bad, read: !!at, at}; };
  const lDone = st => st.read && st.ok === st.n;
  // 읽은 쪽은 앞의 동그라미가 채워지고 언제 읽었는지 붙는다. turn = 단계순에서 지금 읽을 차례인 쪽(안 읽은 첫 쪽)
  function lRow(S, l, turn, mid) {
    const sid = S.subject.id, st = lStat(S, l);
    return `<div class="th-lrow ${lDone(st) ? 'done' : ''} ${st.read ? 'read' : ''} ${turn ? 'turn' : ''}"${turn ? ' id="th-turn"' : ''}><span class="th-rm ${l.has ? '' : 'off'}" aria-hidden="true"></span>
      <${l.has ? `a href="#th/${sid}/l/${l.id}"` : 'span'} class="th-lt"><b>${esc(l.title)}</b><span>${turn ? '<i class="tn">읽을 차례</i>' : ''}${stars(l, S.maxStars)}<i>${esc(TYPE_L[l.type] || '')}</i>${l.has ? (st.read ? `<i class="rd">읽음 · ${ago(st.at)}</i>` : '') : '<i>개념서 준비 중</i>'}</span></${l.has ? 'a' : 'span'}>${mid || ''}
      ${st.n ? `<button type="button" class="ib th-lq" data-go="lq" data-l="${l.id}" title="이 개념의 문제 풀기">${l.type === 'design' ? '실전' : '문제'} <b>${st.ok}</b>/${st.n}${st.bad ? `<em>틀림 ${st.bad}</em>` : ''}</button>` : '<span class="th-lq none">문제 없음</span>'}</div>`;
  }
  // 개념서 탭: 새 개념서(목차) → 예전 개념서(books) → 없으면 빈 상태
  function conceptView(sid, fresh) {
    const S = subjects[sid];
    if (S.toc) { viewOf(sid, 'ls') === 'imp' ? starView(sid) : pathView(sid, fresh); return; }
    if (S.books.length) { bookIndex(sid); return; }
    $('filters').innerHTML = '';
    shell(`${subnav(sid, '')}<div class="empty">개념서를 아직 쓰지 않았습니다.${S.questions.length ? ` <a href="${listHref(sid)}">문제집</a>에서 문제부터 풀 수 있습니다.` : ''}</div>`);
  }
  // 이어서 보기: 보던 쪽(끝까지 봤으면 다음 쪽)으로 가는 단추. 책장의 한 줄과 #th/<책>/resume 주소도 같은 규칙을 쓴다
  function resumeOf(sid, S) {
    const a = last()[sid];
    if (S.toc) { const r = resumePick(a, lessonOrder(sid, S), S.lessonById); if (r && r.l) r.href = sid + '/l/' + r.l.id; return r; }
    const m = a && /^book\/([^/]+)\/(.+)$/.exec(a.l || ''), b = m && (S.books || []).find(x => x.id === m[1]), l = b && (b.lessons || []).find(x => x.id === m[2]);   // 예전 개념서: 보던 주제까지만
    return l ? {kind: 'same', l, y: 0, at: a.at, href: sid + '/' + a.l} : null;
  }
  function noteBook(sid, bid, lid) {
    const b = (subjects[sid].books || []).find(x => x.id === bid), l = b && ((b.lessons || []).find(x => x.id === lid) || (b.lessons || [])[0]); if (!l) return;
    const key = 'book/' + bid + '/' + l.id, a = last()[sid]; if (a && a.l === key && Date.now() - a.at < 60000) return;
    last()[sid] = {l: key, t: l.title, at: Date.now(), y: 0}; saveStore();
  }
  function resumeHtml(sid, S) {
    const r = resumeOf(sid, S); if (!r) return '';
    if (r.kind === 'end') return `<div class="th-cont end"><span><small>${ago(r.at)} · 마지막 쪽까지 읽었습니다</small><b>${esc(r.from.title)}</b></span>${S.questions.length ? `<a class="ib" href="${listHref(sid)}">문제집으로 →</a>` : ''}</div>`;
    return `<a class="th-cont" href="#th/${r.kind === 'same' && r.y > 0.02 ? sid + '/resume' : r.href}"><span><small>${r.kind === 'same' ? `이어서 보기 · ${ago(r.at)}${r.y > 0.02 ? ` · ${Math.round(r.y * 100)}%까지 봄` : ''}` : `이어서 보기 · 다음 쪽 <i>「${esc(r.from.title)}」은 ${ago(r.at)} 다 읽었습니다</i>`}</small><b>${esc(r.l.title)}</b></span><em>→</em></a>`;
  }
  const lsHead = (sid, S, note) => { const due = S.questions.filter(q => isDue(q.key));
    return `${resumeHtml(sid, S)}<div class="th-go">${due.length ? `<button class="ib primary" data-go="due">복습 ${due.length}문제</button>` : ''}<span class="th-cnt grow">${note}</span>${seg(sid, 'ls', [['', '단계순'], ['imp', '중요도순']])}</div>`; };
  function pathView(sid, fresh) {
    const S = subjects[sid], T = S.toc; $('filters').innerHTML = '';
    const turn = T.lessons.find(l => l.has && !read()[sid + ':' + l.id]) || null;   // 읽을 차례 = 안 읽은 첫 쪽
    let nowSet = false;
    const stages = T.stages.map((sg, i) => { const ls = T.lessons.filter(l => l.stage === sg.id), sts = ls.map(l => lStat(S, l));
      const done = sts.filter(lDone).length, qn = sts.reduce((a, x) => a + x.n, 0), qok = sts.reduce((a, x) => a + x.ok, 0);
      const now = !nowSet && done < ls.length; if (now) nowSet = true;
      return `<details class="th-stage ${now ? 'now' : ''} ${ls.length && done === ls.length ? 'done' : ''}" ${now || (turn && turn.stage === sg.id) ? 'open' : ''}><summary><span class="no">${i + 1}</span><div><b>${esc(sg.title)}${now ? '<i>지금</i>' : ''}</b><span>${esc(sg.why || '')}</span>
        <div class="th-pg"><div class="bar2"><i style="width:${ls.length ? Math.round(done / ls.length * 100) : 0}%"></i></div><small>읽음 ${sts.filter(x => x.read).length}/${ls.filter(l => l.has).length} · 개념 ${done}/${ls.length} · 문제 ${qok}/${qn}</small></div></div></summary>
        <div class="th-ls">${ls.map(l => lRow(S, l, l === turn)).join('')}</div>
        ${ls.some(l => l.type === 'design') ? `<div class="th-go"><a class="ib primary" href="#th/${sid}/design">설계 실전 ${qn}문제 · 난이도순 →</a></div>` : ''}</details>`; }).join('');
    shell(`${subnav(sid, '')}
      ${lsHead(sid, S, '위에서부터 따라가면 됩니다. 쪽을 읽고 그 개념의 문제를 모두 맞히면 끝난 것으로 칩니다.')}
      <div class="th-path">${stages || '<div class="empty">목차를 아직 쓰지 않았습니다.</div>'}</div>`);
    // 목록에 처음 들어왔을 때 읽을 차례인 쪽이 화면 밖이면 그 자리로 내린다
    if (fresh) { const at = state.th; setTimeout(() => { const el = $('th-turn'), r = state.tab === 'th' && state.th === at && el && el.getBoundingClientRect ? el.getBoundingClientRect() : null;
      if (r && (r.top < 0 || r.top > window.innerHeight * 0.7)) window.scrollTo(0, Math.max(0, window.scrollY + r.top - window.innerHeight * 0.3)); }, 0); }
  }
  // 중요도순: 별이 많은 쪽부터. 출제 빈도 자료가 있는 책(정보처리기사)은 같은 별 안에서 그 순서를 따르고 최근 회차의 출제 표시도 보여 준다
  function starView(sid) {
    const S = subjects[sid], T = S.toc; $('filters').innerHTML = '';
    const all = byStars(T.lessons), dots = T.recent.length > 0;
    const opts = [['must', '꼭 암기', l => l.must], ['code', '코드', l => ['code', 'sql'].includes(l.type)], ['calc', '계산', l => l.type === 'calc'], ['bad', '틀린 것', l => lStat(S, l).bad > 0]].filter(o => o[0] === 'bad' || all.some(o[2]));
    for (const k of [...f.fq]) if (!opts.some(o => o[0] === k)) f.fq.delete(k);
    const shown = all.filter(l => opts.every(o => !f.fq.has(o[0]) || o[2](l)));
    shell(`${subnav(sid, '')}
      ${lsHead(sid, S, `별이 많은 쪽부터 · ${shown.length}쪽`)}
      <div class="th-go"><button class="ib ${f.fq.size ? '' : 'on'}" data-thclear="fq">전체</button>${opts.map(([k, t]) => `<button class="ib ${f.fq.has(k) ? 'on' : ''}" data-thf="fq" data-v="${k}">${t}</button>`).join('')}</div>
      ${dots ? `<p class="th-cnt th-fqn">점 ${T.recent.length}개 = 최근 ${T.recent.length}회(${esc(T.recent[0] || '')} → ${esc(T.recent[T.recent.length - 1] || '')}), 칠한 점이 나온 회차. 별이 같으면 최근 회차일수록 크게 센 출제 횟수가 많은 쪽이 먼저입니다.</p>` : ''}
      <div class="th-ls fq">${shown.map(l => lRow(S, l, false, dots && l.dots ? `<span class="th-dots" title="최근 ${T.recent.length}회 중 ${l.dots.split('1').length - 1}회">${[...l.dots].map(c => `<i class="${c === '1' ? 'on' : ''}"></i>`).join('')}<small>${l.dots.split('1').length - 1}/${l.dots.length} · 전체 ${l.cnt}/${l.all}회</small></span>` : '')).join('') || '<div class="empty">조건에 맞는 쪽이 없습니다.</div>'}</div>`);
  }
  // 개념서 한 쪽은 혼자 열리는 HTML(틀은 kit/)이다. 화면의 CSS 와 섞이지 않게 iframe 에 넣고 높이를 내용에 맞춘다
  let themeObs = null, fabObs = null;
  // 떠 있는 쪽에서 창을 얼마나 내렸는지 적는다. 이 브라우저에는 바로 적고(writeStore), 다른 기기로는 쪽을 떠날 때·끝까지 읽었을 때·30초마다 보낸다(saveStore)
  const frBox = fr => { const r = fr.getBoundingClientRect(); return [r.top + window.scrollY, r.height, window.innerHeight]; };
  function notePos() {
    const R = reading; if (!R || !R.fr.isConnected || state.tab !== 'th' || state.th !== R.k || R.wait) return;
    const y = Math.round(ratioY(window.scrollY, ...frBox(R.fr)) * 1000) / 1000, a = last()[R.sid], was = a && a.l === R.lid ? a.y || 0 : -1;
    if (Math.abs(was - y) < 0.01 && !(y >= DONE_Y && was < DONE_Y)) return;
    last()[R.sid] = {l: R.lid, t: R.title, at: Date.now(), y}; posDirty = true;
    if ((y >= DONE_Y && was < DONE_Y) || Date.now() - posSaved > 30000) { flushPos(); return; }
    clearTimeout(posW); posW = setTimeout(() => { if (posDirty && typeof writeStore === 'function') writeStore(); }, 800);
  }
  function flushPos() { clearTimeout(posW); if (!posDirty) return; posDirty = false; posSaved = Date.now(); saveStore(); }
  const onScroll = () => { if (!reading || posT) return; posT = setTimeout(() => { posT = null; notePos(); }, 250); };
  // 쪽이 다 뜨면: 이어서 보기로 왔으면 보던 자리로 내리고, 아니면 한 화면에 다 들어오는 짧은 쪽인지 본다
  function startReading(fr, sid, lid, d) {
    const R = reading = {fr, sid, lid, k: sid + '/l/' + lid, title: subjects[sid].lessonById[lid].title, wait: false};
    if (pend && pend.k === R.k && pend.y > 0.02) { const y = pend.y; R.wait = true; let at = -1;   // 쪽이 두 번 뜨는 브라우저가 있다(처음에는 높이가 없다): 실제로 내려간 뒤에야 자리를 쓴 것으로 친다
      const jump = () => { if (reading !== R || !fr.isConnected) return; const e = endY(...frBox(fr)); if (e > 0) { window.scrollTo(0, Math.round(y * e)); at = window.scrollY; pend = null; } };
      jump(); const done = () => { if (reading === R && Math.abs(window.scrollY - at) < 8) jump(); R.wait = false; };   // 글꼴이 들어와 길이가 바뀌면 한 번 더 맞춘다(그사이 직접 움직였으면 두지 않는다)
      d.fonts && d.fonts.ready ? d.fonts.ready.then(() => setTimeout(done, 60)) : setTimeout(done, 300); }
    else { pend = null; if (endY(...frBox(fr)) <= 0) notePos(); }
  }
  // ← → 로 이전·다음 쪽 (입력 칸에 초점이 없을 때만). 쪽 안(iframe)에 초점이 있을 때도 듣는다
  function arrowKey(ev) {
    if ((ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight') || ev.metaKey || ev.ctrlKey || ev.altKey || ev.shiftKey || ev.defaultPrevented) return;
    if (state.tab !== 'th' || state.solving || document.body.classList.contains('open')) return;
    const p = (state.th || '').split('/'), S = subjects[p[0]], t = ev.target;
    if (p[1] !== 'l' || !S || !S.toc || (t && t.closest && t.closest('input,textarea,select,[contenteditable=""],[contenteditable=true]'))) return;
    const order = lessonOrder(p[0], S), to = order[order.indexOf(S.lessonById[p[2]]) + (ev.key === 'ArrowRight' ? 1 : -1)];
    if (to) { ev.preventDefault(); location.hash = `#th/${p[0]}/l/${to.id}`; }
  }
  function mountLesson(el, html, sid, lid) {
    const scheme = () => document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
    html = html.replace(/<html\b/i, `<html data-kit-bar="off" data-embed="1" data-scheme-fixed="${scheme()}"`)
      .replace(/<\/head>/i, '<style>.sheet{min-height:0!important}html,body{overflow:hidden}body{display:flow-root;background:transparent!important}</style></head>');
    const fr = document.createElement('iframe'); fr.className = 'th-lf'; fr.title = '개념서'; fr.setAttribute('scrolling', 'no');
    fr.addEventListener('load', () => { const d = fr.contentDocument; if (!d || !d.body) return;
      const fit = () => { fr.style.height = Math.ceil(d.body.getBoundingClientRect().height) + 'px'; };
      fit(); if (window.ResizeObserver) new ResizeObserver(fit).observe(d.body); if (d.fonts && d.fonts.ready) d.fonts.ready.then(fit);
      startReading(fr, sid, lid, d); d.addEventListener('keydown', arrowKey);
      d.addEventListener('click', ev => { const a = ev.target.closest('a'); if (!a) return; const h = a.getAttribute('href') || '';
        if (h.startsWith('#')) { ev.preventDefault(); const t = d.getElementById(decodeURIComponent(h.slice(1))); if (t) window.scrollTo({top: fr.getBoundingClientRect().top + window.scrollY + t.getBoundingClientRect().top - 70, behavior: 'smooth'}); }
        else if (/^[\w-]+\.html$/.test(h)) { ev.preventDefault(); const id = h.replace(/^\d+-/, '').replace(/\.html$/, ''); if (subjects[sid].lessonById[id]) location.hash = `#th/${sid}/l/${id}`; }
        else if (/^https?:/.test(h)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; } }); });
    if (themeObs) themeObs.disconnect();
    themeObs = new MutationObserver(() => { const d = fr.isConnected && fr.contentDocument; if (d) d.documentElement.dataset.scheme = d.documentElement.dataset.schemeFixed = scheme(); else themeObs.disconnect(); });
    themeObs.observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
    el.innerHTML = ''; el.appendChild(fr); fr.srcdoc = html;
  }
  async function lessonView(sid, lid, fresh) {
    const S = subjects[sid], alias = S.subject.lessonAliases?.[lid];
    if (typeof alias === 'string' && S.lessonById[alias]) {
      location.replace(`#th/${sid}/l/${alias}`); return;
    }
    const L = S.lessonById[lid]; $('filters').innerHTML = '';
    if (!L || !L.has) { reading = null; shell(`${subnav(sid, '')}<div class="empty">${L ? `「${esc(L.title)}」 쪽은 아직 준비 중입니다.` : '쪽을 찾지 못했습니다.'}</div>`); return; }
    // 동기화 같은 바깥 일로 다시 그릴 때는 읽고 있는 쪽을 건드리지 않는다(쪽이 다시 뜨면 읽던 자리를 잃는다)
    if (!fresh && reading && reading.k === state.th && reading.fr.isConnected) return;
    const k = sid + ':' + lid, at = state.th, imp = viewOf(sid, 'ls') === 'imp';
    if (fresh || !visit || visit.k !== k) visit = {k, prev: read()[k] || 0};   // 이번에 열기 전에 읽은 때
    else if (visit.up && !pend) { const a = last()[sid]; if (a && a.l === lid) pend = {k: at, y: a.y || 0}; }   // 띄워 두고 다른 탭에 다녀왔으면 보던 자리로
    const isRead = l => l === L || !!read()[sid + ':' + l.id], order = lessonOrder(sid, S), q = seqOf(order, S.toc.stages, L, imp, isRead), prev = q.prev, next = q.next, st = lStat(S, L);
    const nRead = order.filter(isRead).length, href = l => `#th/${sid}/l/${l.id}`;
    const nq = lqN(S, L), qbtn = L.type === 'design' ? `<a class="ib primary" href="#th/${sid}/design">실전 문제 목록</a>` : st.n ? `<button class="ib primary" data-go="lq" data-l="${L.id}" title="${S.byLesson[L.id]?.[0]?.stepOrder ? '단계 순서대로 풉니다' : '틀린 문제·안 푼 문제·빈출을 섞어 뽑습니다'}">확인 문제 ${nq}개${st.ok ? ` · 맞힘 ${st.ok}/${st.n}` : ''}</button>${st.n > nq ? `<button class="ib th-lqall" data-go="lqall" data-l="${L.id}" title="이 개념의 문제를 모두 풉니다">전체 ${st.n}</button>` : ''}` : '';
    // 이 쪽의 실습 문제(풀이 화면에서 푸는 것)는 확인 문제로 뽑히기를 기다리지 않고 쪽에서 바로 연다
    const labs = (S.byLesson[L.id] || []).filter(x => x.type === 'code').map(x => ({P: prOf(x.practice), r: pRec(x.practice)})).filter(x => x.P);
    const readingLinks = (S.subject.reading?.[lid] || []).map(([label, href]) => {
      const internal = /^#th\/[\w-]+\/l\/[\w-]+$/.test(href);
      if (!internal && !/^https:\/\//.test(href)) return '';
      return `<a class="ib" href="${esc(href)}"${internal ? '' : ' target="_blank" rel="noopener noreferrer"'}>${esc(label)} ${internal ? '→' : '↗'}</a>`;
    }).join('');
    const labBtn = labs.length ? `<button class="ib" type="button" data-go="labs" title="이 쪽의 실습 문제로 내려갑니다">실습 ${labs.length}</button>` : '';
    const labBox = labs.length ? `<section class="th-labs" id="th-labs"><h3>실습<small>배운 것을 바로 풀어 봅니다 · 통과하면 이 쪽의 문제를 맞힌 것으로 적습니다</small></h3>${labs.map(x => { const at = passAt(x.r), tried = ((x.r || {}).submissions || []).length > 0;
      return `<a class="th-lab" href="#solve/${esc(x.P.id)}" data-go="solve" data-pid="${esc(x.P.id)}"><span class="tag">${prKind(x.P)}</span><b>${esc(x.P.title)}</b>${at ? chip('solved', '통과') : tried ? chip('tried', '통과 전') : ''}<em>${at ? '다시 풀기' : tried ? '이어서 풀기' : '풀기'} →</em></a>`; }).join('')}</section>` : '';
    const where = `<b>${q.i + 1} / ${q.n}</b>${imp ? ' · 중요도순' : q.stageNo ? ` · ${q.stageNo}단계 ${q.stageI + 1}/${q.stageN}` : ''}`;
    const note = imp || !q.stageEnd || !q.stageNo ? '' : `<span class="th-lnote ${q.stageLeft ? '' : 'ok'}">${q.stageLeft ? `${q.stageNo}단계의 마지막 쪽입니다 · 이 단계에 안 읽은 쪽 ${q.stageLeft}개` : `${q.stageNo}단계를 다 읽었습니다`}</span>`;
    const nextBtn = next ? `<a class="th-lnext" href="${href(next)}"><small>다음 쪽${!imp && q.stageEnd && q.nextStageNo ? ` · ${q.nextStageNo}단계 ${esc(q.nextStageTitle)}` : ''}</small><b>${esc(next.title)}</b><em>→</em></a>`
      : S.subject.papers?.some(p => p.byCriterion) ? `<a class="th-lnext" href="#th/exam?${sid}"><small>책의 마지막 쪽입니다</small><b>실전 모의고사</b><em>→</em></a>`
      : S.questions.length ? `<a class="th-lnext" href="${listHref(sid)}"><small>책의 마지막 쪽입니다</small><b>문제집으로</b><em>→</em></a>` : `<span class="th-lnext off"><small>책의 마지막 쪽입니다</small><b>끝까지 읽었습니다</b></span>`;
    shell(`<div class="th-nav">${back('#th/' + sid, '목차')}<span class="th-pos">${q.stageNo ? q.stageNo + '단계 · ' : ''}${esc(q.stageTitle || (S.toc.stages.find(x => x.id === L.stage) || {}).title || '')}</span>${stars(L, S.maxStars)}${L.src ? `<span class="th-src">${esc(srcLabel(L.src))}</span>` : ''}<span class="grow"></span>
        ${prev ? `<a class="ib" href="${href(prev)}" title="이전 쪽 (←)">이전</a>` : ''}${next ? `<a class="ib" href="${href(next)}" title="다음 쪽 (→)">다음 →</a>` : ''}${labBtn}${qbtn}</div>
      <div class="th-lprog" title="이 책에서 읽은 쪽"><div class="bar2"><i style="width:${q.n ? Math.round(nRead / q.n * 100) : 0}%"></i></div><small>읽은 쪽 ${nRead} / ${q.n}</small>${visit.prev ? `<small class="ago">지난번에 읽은 때 · ${ago(visit.prev)}</small>` : ''}</div>
      <div class="th-stick"><a class="th-fab" href="#th/${sid}" aria-label="목차로 돌아가기" tabindex="-1"><i><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M9.5 3.5 5 8l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg></i>목차</a></div>
      <div id="th-lesson"><div class="empty">여는 중…</div></div>${readingLinks ? `<div class="th-go"><b>함께 보기</b>${readingLinks}</div>` : ''}${labBox}
      <nav class="th-lnav" aria-label="쪽 이동"><p class="th-lwhere">${where}${note}</p>
        <div class="th-lbtn">${prev ? `<a class="th-lprev" href="${href(prev)}"><small>← 이전 쪽</small><span>${esc(prev.title)}</span></a>` : ''}${qbtn}${nextBtn}</div></nav>`);
    // 위쪽 막대가 화면 밖으로 올라가면 '목차' 버튼만 떼어 위에 띄운다
    if (fabObs) fabObs.disconnect();
    const navEl = document.querySelector('.th > .th-nav'), stick = document.querySelector('.th-stick');
    if (navEl && stick && 'IntersectionObserver' in window) { fabObs = new IntersectionObserver(es => { const e = es[es.length - 1], on = !e.isIntersecting && e.boundingClientRect.bottom <= 0;
      stick.classList.toggle('on', on); stick.firstElementChild.tabIndex = on ? 0 : -1; }); fabObs.observe(navEl); }
    const ck = sid + '/' + lid;
    try { if (!lessonCache[ck]) lessonCache[ck] = await fetchLocked(sid + '/l/' + lid + '.html', true); } catch (_) { const el = $('th-lesson'); if (el) el.innerHTML = '<div class="empty">쪽을 열지 못했습니다.</div>'; return; }
    const el = $('th-lesson'); if (!el || state.th !== at) return;
    reading = null; mountLesson(el, lessonCache[ck], sid, lid); if (visit && visit.k === k) visit.up = true;
    // 쪽이 뜨면 읽은 것으로 친다. 다시 열면 읽은 때를 새로 적고, 이 책에서 마지막으로 보던 쪽으로 기억한다(같은 쪽이면 보던 자리는 그대로)
    const a = last()[sid]; read()[k] = Date.now();
    last()[sid] = {l: lid, t: L.title, at: Date.now(), y: a && a.l === lid ? a.y || 0 : 0};
    posDirty = false; posSaved = Date.now(); saveStore();
  }

  // ---------- 모의고사 ----------
  const exGet = id => exams().find(x => x.id === id);
  const exLeft = x => x.minutes * 60 - (Date.now() - x.startedAt) / 1000;
  // 항목별 채점을 지정한 고정 시험만 충족한 기준의 비율을 쓴다. 예전 시험 기록은 기존 판정을 유지한다.
  function exFraction(x, r) {
    if (x.byCriterion && r.by === 'self' && r.total) return r.passed / r.total;
    if (x.byCriterion && r.items?.length) return r.items.filter(it => it.ok).length / r.items.length;
    return r.g / 2;
  }
  function exScore(x) { let got = 0, pend = 0; x.items.forEach(k => { const r = (x.res || {})[k]; if (!r || r.g == null) pend++; else got += exFraction(x, r); }); return {score: Math.round(got / x.items.length * 100), pend}; }
  // ---------- 모의고사 문제 뽑기 ----------
  // 문제의 상태: new 안 푼 문제 · bad 지난번에 틀렸거나(부분 정답 포함) 복습할 때가 된 문제 · firm 틀렸다가 맞힌 지 얼마 안 된 문제(복습 단계가 낮다) · ok 맞혔고 복습일이 먼 문제
  const exState = q => { const r = th()[q.key], h = (r && r.h) || []; if (!h.length) return 'new'; if (h[h.length - 1][1] !== 2 || isDue(q.key)) return 'bad';
    return h.some(x => x[1] !== 2) && (r.s == null || r.s <= 1) ? 'firm' : 'ok'; };
  const IMP_W = [0, 1, 2, 4];   // 중요도(빈출) 1·2·3 의 무게. 빈출이 먼저 나오지만 나머지도 섞인다
  function exWeight(q) {        // 같은 상태 안에서 뽑힐 무게: 빈출일수록, 틀린 문제는 급할수록 크다
    const w = IMP_W[impOf(q)] || 2; if (exState(q) !== 'bad') return w;
    const g = lastG(q.key), due = isDue(q.key); return w * (g === 0 ? (due ? 3 : 2.4) : g === 1 ? (due ? 2.2 : 1.8) : 2);
  }
  // ---------- 개념서의 확인 문제 ----------
  // 한 번에 푸는 개수는 쪽의 별과 문제 수로 정한다: 별 3개 이상 8개(문제가 16개 넘으면 10개), 2개 6개(14개 넘으면 7개), 그 밖은 5개
  const lqN = (S, l) => { const n = (S.byLesson[l.id] || []).length, st = l.stars || 0; return S.subject.allSteps ? n : Math.min(n, st >= 3 ? (n >= 16 ? 10 : 8) : st === 2 ? (n >= 14 ? 7 : 6) : 5); };
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  // 빈출(hot)이 높은 것부터 줄 세운다. 같은 빈출 안에서는 섞되 유형이 번갈아 나오게 한다
  const lqRank = a => [3, 2, 1].flatMap(h => { const by = {}; shuf(a.filter(q => (q.hot || 2) === h)).forEach(q => (by[q.type] || (by[q.type] = [])).push(q));
    const ts = shuf(Object.values(by)), o = []; for (let i = 0; ts.some(t => i < t.length); i++) ts.forEach(t => { if (i < t.length) o.push(t[i]); }); return o; });
  // 틀렸거나 복습할 문제 → 안 푼 문제(빈출부터) 순으로 채우고, 맞힌 문제는 한두 개만 섞는다. 나오는 순서는 매번 섞는다. all 이면 그 쪽의 문제 전부
  function lqPick(S, lid, all) {
    const qs = S.byLesson[lid] || [], L = S.lessonById[lid], n = all || !L ? qs.length : lqN(S, L);
    if (qs.length && qs.every(q => q.stepOrder)) return qs.slice().sort((a,b) => a.stepOrder - b.stepOrder).slice(0,n);
    if (n >= qs.length) return shuf(qs);
    const st = {new: [], bad: [], firm: [], ok: []}; qs.forEach(q => st[exState(q)].push(q));
    const todo = [...lqRank(st.bad), ...lqRank(st.new)], done = [...lqRank(st.firm), ...lqRank(st.ok)];
    const keep = todo.length >= n ? Math.min(done.length, n >= 8 ? 2 : 1) : 0, out = todo.slice(0, n - keep);
    return shuf(out.concat(done.slice(0, n - out.length)));
  }
  const EX_PICK = {rec: '추천', new: '안 푼 문제만', bad: '틀린 문제·복습할 문제만'};
  const EX_SHARE = {bad: 0.35, firm: 0.1, ok: 0.05};   // 추천의 구성: 틀린·복습 35%, 굳히기 10%, 맞힌 문제 5%, 나머지(절반쯤)는 안 푼 문제
  const exIn = {rec: () => true, new: q => exState(q) === 'new', bad: q => exState(q) === 'bad'};
  function wPick(list, wf) { let t = 0; const w = list.map(x => { const v = wf(x); t += v; return v; }); t *= Math.random(); for (let i = 0; i < list.length; i++) { t -= w[i]; if (t <= 0) return i; } return list.length - 1; }
  // 한 단원에 몰리지 않게 단원마다 몫을 준다: 그 단원 문제들의 무게 합에 비례하고, 이번 시험에 이미 뽑힌 단원은 덜 준다.
  // 몫의 소수 부분은 그 크기에 비례한 추첨으로 올리고, 단원 안에서는 무게로 뽑는다
  function takeBalanced(pool, n, used, out) {
    const by = {}, got = {}; out.forEach(q => { const k = q.sid + ':' + q.unit; got[k] = (got[k] || 0) + 1; });
    pool.forEach(q => { if (!used.has(q.key)) (by[q.sid + ':' + q.unit] || (by[q.sid + ':' + q.unit] = [])).push(q); });
    const ks = Object.keys(by), gs = ks.map(k => by[k]), total = gs.reduce((a, g) => a + g.length, 0); n = Math.min(n, total); if (n <= 0) return;
    const gw = gs.map((g, i) => g.reduce((a, q) => a + exWeight(q), 0) / (1 + (got[ks[i]] || 0))), quota = gs.map(() => 0), frac = gs.map(() => 0);
    let open = gs.map((g, i) => i), rest = n;
    while (open.length && rest > 0) {   // 몫이 문제 수를 넘는 단원은 전부 뽑고 나머지를 다시 나눈다
      const W = open.reduce((a, i) => a + gw[i], 0), over = open.filter(i => rest * gw[i] / W >= gs[i].length);
      if (!over.length) { open.forEach(i => { const v = rest * gw[i] / W; quota[i] = Math.floor(v); frac[i] = v - quota[i]; }); break; }
      over.forEach(i => { quota[i] = gs[i].length; rest -= gs[i].length; }); open = open.filter(i => !over.includes(i));
    }
    for (let left = n - quota.reduce((a, b) => a + b, 0); left > 0; left--) {
      const can = gs.map((g, i) => i).filter(i => quota[i] < gs[i].length); if (!can.length) break;
      const i = can[wPick(can, k => frac[k] + 1e-6)]; quota[i]++; frac[i] = 0; }
    gs.forEach((g, i) => { for (let k = 0; k < quota[i] && g.length; k++) { const q = g.splice(wPick(g, exWeight), 1)[0]; used.add(q.key); out.push(q); } });
  }
  // 추천: 상태마다 정해 둔 비율로 섞는다. 어느 상태의 문제가 모자라면 안 푼 문제 → 틀린·복습 → 굳히기 → 맞힌 문제 순으로 채운다
  function takeRec(pool, n, used, out) {
    const b = {new: [], bad: [], firm: [], ok: []}; pool.forEach(q => { if (!used.has(q.key)) b[exState(q)].push(q); });
    const round = v => Math.floor(v) + (Math.random() < v - Math.floor(v) ? 1 : 0), want = {};
    for (const k in EX_SHARE) want[k] = Math.min(b[k].length, round(n * EX_SHARE[k]));
    want.new = Math.min(b.new.length, Math.max(0, n - want.bad - want.firm - want.ok));
    let left = n - want.new - want.bad - want.firm - want.ok;
    for (const k of ['new', 'bad', 'firm', 'ok']) { const add = Math.min(left, b[k].length - want[k]); want[k] += add; left -= add; }
    for (const k of ['bad', 'new', 'firm', 'ok']) takeBalanced(b[k], want[k], used, out);
  }
  function exPick(sids, count, mix, mode) {
    const pool = sids.flatMap(s => subjects[s].questions).filter(q => q.type !== 'code' && (exIn[mode] || exIn.rec)(q)), used = new Set(), out = [];   // 구현 문제는 풀이 화면에서 푸는 것이라 뽑지 않는다
    const take = mode === 'new' || mode === 'bad' ? takeBalanced : takeRec;
    if (mix) for (const t in mix) take(pool.filter(q => q.type === t), Math.min(mix[t], count - out.length), used, out);
    take(pool, count - out.length, used, out);
    const picked = out.slice(0, count);   // 실제 시험처럼 단원 순으로 늘어놓지 않고 섞는다
    for (let i = picked.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [picked[i], picked[j]] = [picked[j], picked[i]]; }
    return picked;
  }
  function pickCounts() {   // 고른 책에서 방식마다 뽑을 수 있는 문제 수
    const sids = [...document.querySelectorAll('#th-exnew input[name=sid]:checked')].map(i => i.value), ok = sids.length && sids.every(s => subjects[s]);
    const qs = ok ? sids.flatMap(s => subjects[s].questions).filter(q => q.type !== 'code') : [];
    document.querySelectorAll('#th-exnew [data-pickn]').forEach(el => { el.textContent = ok ? qs.filter(exIn[el.dataset.pickn]).length : ''; });
    if (sids.length && !ok) Promise.all(sids.map(load)).then(pickCounts, () => {});
  }
  // 고정 세트는 파일 순서대로만 풀고, 정답 기록도 해당 모의시험 안에만 남긴다.
  function openPaper(sid, id) {
    const S = subjects[sid], paper = S?.subject.papers?.find(p => p.id === id);
    if (!paper) return;
    const items = S.paperQuestions.filter(q => q.paper === id).map(q => q.key);
    if (!items.length) return;
    const x = {id: 't' + Date.now().toString(36), at: Date.now(), sids: [sid], label: paper.label,
      paper: id, ...(paper.byCriterion ? {byCriterion: true} : {}), minutes: paper.minutes, items, ans: {}, res: {}, startedAt: 0, endedAt: 0};
    exams().push(x); touch(x); location.hash = '#th/exam/' + x.id;
  }
  const availableExam = x => x.sids.every(sid => DATA.theory.some(s => s.id === sid));
  function examHome(pre) {
    $('filters').innerHTML = '';
    const sel = pre && DATA.theory.some(s => s.id === pre) ? pre : null, act = exams().find(x => x.startedAt && !x.endedAt && availableExam(x)), inBook = sel && subjects[sel];
    const papers = inBook?.subject.papers || [];
    const rows = exams().filter(x => availableExam(x) && (!sel || x.sids.includes(sel))).reverse().map(x => { const done = !!x.endedAt, sc = done ? exScore(x) : null;
      return `<a class="row ex-row" href="#th/exam/${x.id}"><div><div class="t">${new Date(x.at).toLocaleDateString('ko-KR')} <span class="num">${esc(x.label)} · ${x.items.length}문제 · ${x.minutes}분</span></div></div>
        <div class="r">${done ? (sc.pend ? `<span class="tag">채점할 문제 ${sc.pend}</span>` : '') + chip(x.paper ? 'helped' : sc.score >= (x.pass || 60) ? 'solved' : sc.score >= 40 ? 'helped' : 'tried', sc.score + '점') : x.startedAt ? chip('helped', '진행 중') : '<span class="tag">시작 전</span>'}</div></a>`; }).join('');
    if (inBook && !inBook.questions.some(q => q.type !== 'code')) { shell(`${subnav(sel, 'exam')}<div class="empty">이 책에는 모의고사로 뽑을 문제가 아직 없습니다.</div>`); return; }
    shell(`${inBook ? subnav(sel, 'exam') : `<div class="th-nav">${back('#th', '책장')}<h2>이론 모의고사</h2></div>`}
      ${act ? `<a class="ex-banner" href="#th/exam/${act.id}">진행 중인 모의고사가 있습니다 →</a>` : ''}
      ${papers.length ? `<section class="ex-new"><h3>실전 연습</h3>
        <p>문항 수와 채점 기준은 연습용입니다. 외부 검색과 AI 없이 작성하고, 제출 후 해설을 확인하세요.</p>
        <div class="ex-chips">${papers.map(p => `<button type="button" class="ib primary" data-go="paper" data-sid="${esc(sel)}" data-paper="${esc(p.id)}">${esc(p.label)} · ${p.minutes}분</button>`).join('')}</div>
        </section><h3 class="ex-h">문제집에서 추가 연습</h3>` : ''}
      <form class="ex-new" id="th-exnew">
        <div class="ex-f"><label>책</label><div class="ex-chips">${DATA.theory.filter(s => s.count).map(s => `<label class="ex-co"><input type="checkbox" name="sid" value="${s.id}" ${!sel || sel === s.id ? (sel ? 'checked' : '') : ''}>${esc(s.emoji)} ${esc(s.title)}</label>`).join('')}</div></div>
        <div class="ex-f"><label>형식</label><div class="ex-chips" id="th-presets"></div></div>
        <div class="ex-f"><label>고르기</label><div class="ex-chips">${Object.keys(EX_PICK).map(k => `<label class="ex-co"><input type="radio" name="pick" value="${k}" ${(viewOf('_ex', 'pick') || 'rec') === k ? 'checked' : ''}>${EX_PICK[k]}${k === 'rec' ? '' : ` <span class="th-cnt" data-pickn="${k}"></span>`}</label>`).join('')}</div></div>
        <div class="ex-f"><label>문항 수</label><div class="ex-chips"><input type="number" id="th-excount" min="1" max="100" value="20"><span>문제</span></div></div>
        <div class="ex-f"><label>시간</label><div class="ex-chips"><input type="number" id="th-exmin" min="5" max="300" step="5" value="60"><span>분</span></div></div>
        <div class="ex-f"><button class="ib primary" type="submit">문제 뽑기</button><span class="ex-msg" id="th-exmsg"></span></div>
      </form>
      <p class="ex-note"><b>추천</b>은 안 푼 문제를 절반쯤, 틀렸거나 복습할 때가 된 문제를 3분의 1쯤 넣고, 틀렸다가 맞힌 지 얼마 안 된 문제와 이미 맞힌 문제를 조금 섞습니다. 어느 방식이든 학습 중요도가 높은 문제가 먼저 나오되 나머지도 섞이고, 한 단원에 몰리지 않게 단원마다 몫을 나눠 뽑습니다. 푸는 동안에는 힌트·정답·해설이 보이지 않고, 제출하면 한꺼번에 채점합니다.</p>
      ${rows ? `<h3 class="ex-h">지난 모의고사</h3><div class="list">${rows}</div>` : ''}`);
    presets();
  }
  function presets() {   // 과목을 하나만 골랐고 그 과목에 정해 둔 형식이 있으면 버튼으로 보여 준다
    const el = $('th-presets'); if (!el) return; const sids = [...document.querySelectorAll('#th-exnew input[name=sid]:checked')].map(i => i.value);
    const one = sids.length === 1 && subjects[sids[0]], ex = one && one.subject.exam;
    if (sids.length === 1 && !one) { load(sids[0]).then(presets).catch(() => {}); }
    el.innerHTML = ex ? `<button type="button" class="ib" data-preset="1">${esc(ex.label)} · ${ex.count}문제 · ${ex.minutes}분</button><span class="th-cnt">누르면 문항 수와 시간이 맞춰집니다</span>` : '<span class="th-cnt">직접 정하기</span>';
    el.dataset.on = ''; pickCounts();
  }
  async function exCreate() {
    const form = $('th-exnew'), sids = [...form.querySelectorAll('input[name=sid]:checked')].map(i => i.value), msg = $('th-exmsg');
    if (!sids.length) { msg.textContent = '책을 하나 이상 고르세요.'; return; }
    const count = +$('th-excount').value || 20, minutes = +$('th-exmin').value || 60; msg.textContent = '문제를 뽑는 중…';
    try { await Promise.all(sids.map(load)); } catch (_) { msg.textContent = '문제를 불러오지 못했습니다.'; return; }
    const ex = sids.length === 1 && subjects[sids[0]].subject.exam, preset = $('th-presets').dataset.on === '1' && ex;
    const mode = (form.querySelector('input[name=pick]:checked') || {}).value || 'rec';
    const qs = exPick(sids, count, preset ? ex.mix : null, mode);
    if (!qs.length) { msg.textContent = mode === 'new' ? '안 푼 문제가 없습니다.' : mode === 'bad' ? '틀렸거나 복습할 문제가 없습니다.' : '뽑을 문제가 없습니다.'; return; }
    const x = {id: 't' + Date.now().toString(36), at: Date.now(), sids, label: preset ? subjects[sids[0]].subject.title + ' ' + ex.label : sids.map(s => subjects[s].subject.title).join(' + '),
      pick: mode, minutes, pass: preset && ex.pass || 60, items: qs.map(q => q.key), ans: {}, res: {}, startedAt: 0, endedAt: 0};
    exams().push(x); touch(x); location.hash = '#th/exam/' + x.id;
  }
  const exHome = x => '#th/exam' + (x && x.sids.length === 1 ? '?' + x.sids[0] : '');   // 책 하나로 본 모의고사는 그 책의 모의고사 칸으로 돌아간다
  async function examView(id) {
    $('filters').innerHTML = ''; const x = exGet(id);
    if (!x || !availableExam(x)) { shell(`<div class="th-nav">${back('#th/exam', '모의고사')}</div><div class="empty">모의고사를 찾지 못했습니다.</div>`); return; }
    if (x.sids.some(s => !subjects[s])) { shell('<div class="empty">여는 중…</div>'); try { await Promise.all(x.sids.map(load)); } catch (_) { shell('<div class="empty">문제를 불러오지 못했습니다.</div>'); return; } if (state.th !== 'exam/' + id) return; }
    const qs = x.items.map(qOf).filter(Boolean);
    if (!x.startedAt) { const tc = {}; qs.forEach(q => tc[q.type] = (tc[q.type] || 0) + 1);
      shell(`<div class="th-nav">${back(exHome(x), '모의고사')}<h2>${esc(x.label)}</h2></div>
        <div class="ex-new"><div>${qs.length}문제 · ${x.minutes}분 · ${x.byCriterion ? `총 100점 · 문항당 ${100 / qs.length}점 · 연습용 평가</div><div>권장 시간은 순서대로 ${qs.map(q => q.minutes + '분').join(' · ')}입니다. 외부 검색과 AI 없이 작성하세요. 답안은 자동 저장되며 시간이 끝나면 제출됩니다.` : x.paper ? '연습용 평가 · 공식 합격 기준 미공개' : `합격선 ${x.pass}점`}</div><div class="th-les">${Object.keys(tc).map(t => `<span class="tag">${TYPE_KO[t]} ${tc[t]}</span>`).join('')}</div>
          <div class="ex-f"><button class="ib primary" data-go="exstart">시작</button><button class="ib" data-go="exdel">지우기</button></div></div>`); return; }
    if (!x.endedAt) { examRun(x, qs); return; }
    examResult(x, qs);
  }
  function examRun(x, qs) {
    runId = x.id;
    shell(`<div class="th-exbar"><b id="th-clock"></b>${x.byCriterion ? `<span class="th-cnt">/ ${x.minutes}분</span>` : ''}<div class="th-pad">${qs.map((q, i) => `<a href="#" data-jump="${i}" class="${String(x.ans[q.key] || '').trim() ? 'on' : ''}">${i + 1}</a>`).join('')}</div><button class="ib primary" id="th-exsubmit" type="button">제출</button></div>
      <div class="th-paper">${qs.map((q, i) => `<article class="th-q" id="th-q${i}">${headHtml(q, subjects[q.sid], i + 1, false)}${x.byCriterion ? `<p class="th-cnt">${100 / qs.length}점 · 권장 ${q.minutes}분</p>` : ''}<div class="md th-p">${q.promptH}</div>${inputHtml(q, x.ans[q.key], q.key)}</article>`).join('')}</div>`);
    const tick = () => { const el = $('th-clock'); if (!el) { clearInterval(clock); clock = null; return; } const left = exLeft(x); el.textContent = fmtClock(left); el.classList.toggle('low', left < 300);
      if (left <= 0) { clearInterval(clock); clock = null; exSubmit(x); } };
    clearInterval(clock); clock = setInterval(tick, 1000); tick();
  }
  function exSave(x) { const root = $('list'); x.items.forEach(k => { const q = qOf(k); if (q) x.ans[k] = readAns(root, q, k); }); touch(x); }
  async function gradeExamItem(x, key) {
    const q = qOf(key), uid = sbUser?.id;
    if (!q || !uid) return;
    const ans = x.ans[key] || '', res = await grade(q, ans);
    if (sbUser?.id !== uid || exGet(x.id) !== x) return;
    if (x.byCriterion && res.items?.length) {
      const passed = res.items.filter(it => it.ok).length;
      res.g = passed === res.items.length ? 2 : passed ? 1 : 0;
    }
    x.res[key] = res;
    x.m = Date.now();
    if (res.g != null && !x.paper) record(key, res.g, ans);
    else saveStore();
  }
  async function exSubmit(x) {
    if (x.endedAt) return; if (document.querySelector('.th-paper')) exSave(x);
    x.endedAt = Date.now(); x.res = {}; touch(x); grading = {id: x.id, done: 0, all: x.items.length}; go();
    const todo = x.items.slice(), work = async () => { while (todo.length) { await gradeExamItem(x, todo.shift()); grading.done++;
      const el = $('th-gr'); if (el) el.textContent = `채점 중… ${grading.done} / ${grading.all}`; } };
    await Promise.all([work(), work(), work()]);
    grading = null; touch(x); if (state.tab === 'th' && state.th === 'exam/' + x.id) go();
  }
  function examResult(x, qs) {
    if (grading && grading.id === x.id) { shell(`<div class="th-nav"><h2>${esc(x.label)}</h2></div><div class="empty" id="th-gr">채점 중… ${grading.done} / ${grading.all}</div>`); return; }
    const sc = exScore(x), byT = {}; qs.forEach(q => { const r = x.res[q.key], t = byT[q.type] || (byT[q.type] = {n: 0, got: 0}); t.n++; if (r && r.g != null) t.got += exFraction(x, r); });
    const used = Math.min(x.minutes * 60, (x.endedAt - x.startedAt) / 1000);
    shell(`<div class="th-nav">${back(exHome(x), '모의고사')}<h2>${esc(x.label)}</h2><span class="grow"></span><button class="ib" data-go="exdel">지우기</button></div>
      <div class="stats"><div class="stat"><b class="${sc.pend || x.paper ? '' : sc.score >= x.pass ? 'th-ok' : 'th-bad'}">${sc.score}점</b><span>${sc.pend ? `채점 대기 ${sc.pend}문제` : x.paper ? '연습 점수 · 합격선 없음' : sc.score >= x.pass ? `합격선 ${x.pass}점 통과` : `합격선 ${x.pass}점 미달`}</span></div>
        <div class="stat"><b>${fmtClock(used)}</b><span>푼 시간 / ${x.minutes}분</span></div>
        ${x.byCriterion ? '' : Object.keys(byT).map(t => `<div class="stat"><b>${Math.round(byT[t].got * 10) / 10} / ${byT[t].n}</b><span>${TYPE_KO[t]}</span></div>`).join('')}</div>
      <div class="th-paper">${qs.map((q, i) => { const r = x.res[q.key] || {g: null, by: 'self'};
        return `<details class="th-q th-res" ${r.g === 2 ? '' : 'open'}><summary>${headHtml(q, subjects[q.sid], i + 1, true)}${r.g == null ? chip('helped', '채점 필요') : chip(G_CLS[r.g], x.byCriterion ? Math.round(exFraction(x, r) * 100 / qs.length) + ' / ' + 100 / qs.length + '점' : G_KO[r.g])}</summary>
          <div class="md th-p">${q.promptH}</div><div data-exkey="${esc(q.key)}">${resultHtml(q, r, x.ans[q.key] || '', q.key)}</div></details>`; }).join('')}</div>`);
  }

  // ---------- 주소 → 화면 ----------
  function go() {
    wire(); clearInterval(clock); clock = null;
    if (reading && reading.k !== state.th) { reading = null; flushPos(); }   // 쪽을 떠났다: 보던 자리를 다른 기기로도 보낸다
    if (pend && pend.k !== state.th) pend = null;   // 이어서 볼 자리는 그 쪽이 뜰 때 한 번만 쓴다
    const fresh = seenTh !== state.th;   // 이 화면에 새로 들어왔는가(다시 그리는 것이 아니라)
    if (lockState !== 'open') {   // 잠금을 먼저 푼다
      if (lockState === 'need') { lockView(); return; }
      shell('<div class="empty">여는 중…</div>'); $('filters').innerHTML = '';
      unlock().catch(() => { lockState = 'need'; lockMsg = '잠금 정보를 불러오지 못했습니다.'; }).then(() => { if (state.tab === 'th') go(); });
      return;
    }
    try { sessionStorage.removeItem(FROM_SS); } catch (_) {}   // 이론 탭으로 돌아왔으면 풀이 화면의 돌아갈 곳을 지운다
    // 책장의 책 정보는 잠근 자료 옆의 index.json 이 가장 새것이다(페이지를 다시 만들지 않고 자료만 올렸을 때)
    if (!idxAsked) { idxAsked = true; fetch('thl/index.json').then(r => r.ok ? r.json() : null).then(a => {
      if (Array.isArray(a) && a.length && JSON.stringify(a) !== JSON.stringify(DATA.theory)) { DATA.theory = a; if (state.tab === 'th') render(); } }).catch(() => {}); }
    // 동기화 같은 바깥 일로 다시 그릴 때 쓰던 답을 잃지 않게 먼저 읽어 둔다
    if (cur && !cur.busy && !cur.res && $('th-ans')) { const q = qOf(cur.key); if (q) cur.ans = readAns($('list'), q); }
    if (runId && document.querySelector('.th-paper')) { const x = exGet(runId); if (x && !x.endedAt) x.items.forEach(k => { const q = qOf(k); if (q) x.ans[k] = readAns($('list'), q, k); }); }
    runId = null;
    const p = (state.th || '').split('/'), sid = p[0];
    if (!sid) { cur = null; seenTh = state.th; home(); return; }
    if (sid === 'exam' || sid.startsWith('exam?')) { cur = null; seenTh = state.th; if (p[1]) { examView(p[1]); return; }
      const pre = sid.split('?')[1], at = state.th;   // 책 안의 모의고사 칸은 그 책을 먼저 불러온다(탭과 형식을 보여 주려고)
      if (pre && DATA.theory.some(s => s.id === pre) && !subjects[pre]) { shell('<div class="empty">여는 중…</div>'); $('filters').innerHTML = '';
        load(pre).catch(() => {}).then(() => { if (state.tab === 'th' && state.th === at) subjects[pre] ? go() : examHome(null); }); return; }
      examHome(pre); return; }
    if (!DATA.theory.some(s => s.id === sid)) { home(); return; }
    if (!subjects[sid]) { shell('<div class="empty">여는 중…</div>'); $('filters').innerHTML = ''; const at = state.th;
      load(sid).then(() => { if (state.tab === 'th' && state.th === at) go(); }).catch(() => shell('<div class="empty">문제를 불러오지 못했습니다.</div>')); return; }
    const S = subjects[sid];
    syncCode(S);   // 풀이 화면에서 통과한 구현 문제를 맞힌 것으로 적는다
    if (p[1] === 'resume') {   // 이어서 보기 주소: 보던 쪽(끝까지 봤으면 다음 쪽)으로, 볼 쪽이 없으면 개념서로
      const r = resumeOf(sid, S), to = r && r.href ? r.href : sid; if (r && r.kind === 'same') pend = {k: to, y: r.y};
      state.th = to; history.replaceState(null, '', '#th/' + to); go(); return; }
    seenTh = state.th;
    if (p[1] === 'q') { questionView(sid, p[2]); return; }
    cur = null;
    if (p[1] === 'book') { if (p[2]) bookView(sid, p[2], p[3]); else bookIndex(sid); return; }
    if (S.toc && p[1] === 'l') { lessonView(sid, p[2], fresh); return; }
    if (p[1] === 'design' && S.questions.some(q => q.designTitle)) { designView(sid); return; }
    if (p[1] === 'all') { subjectView(sid); return; }
    if (p[1] === 'freq') { setView(sid, 'ls', 'imp'); state.th = sid; seenTh = sid; history.replaceState(null, '', '#th/' + sid); }   // 예전 빈출순 주소 → 개념서의 중요도순
    conceptView(sid, fresh);
  }
  function wire() {
    if (wired) return; wired = true;
    const list = $('list');
    document.addEventListener('click', ev => {
      if (state.tab !== 'th') return;
      const t = ev.target.closest('[data-thf],[data-thclear]'); if (!t) return;
      if (t.dataset.thf) { const s = f[t.dataset.thf], v = t.dataset.v; s.has(v) ? s.delete(v) : s.add(v); } else f[t.dataset.thclear].clear();
      limit = 100; go();
    });
    list.addEventListener('submit', ev => {
      if (state.tab !== 'th') return; ev.preventDefault();
      if (ev.target.id === 'th-form') submitCur();
      else if (ev.target.id === 'th-exnew') exCreate();
      else if (ev.target.id === 'th-lockform') { const m = $('th-lockmsg'); m.textContent = '여는 중…'; unlock($('th-lockpw').value).then(ok => { if (ok) go(); else m.textContent = '비밀번호가 맞지 않습니다.'; }, () => { m.textContent = '열지 못했습니다.'; }); }
    });
    list.addEventListener('keydown', ev => { if (state.tab !== 'th') return;
      if (ev.key === 'Enter' && (ev.metaKey || ev.ctrlKey) && ev.target.id === 'th-ans') { ev.preventDefault(); submitCur(); return; }
      if ((ev.key === 'Tab' || ev.key === 'Enter') && ev.target.dataset && ev.target.dataset.ind && !ev.isComposing && !ev.metaKey && !ev.ctrlKey && !ev.altKey && codeKey(ev.target, ev)) {
        ev.preventDefault(); ev.target.dispatchEvent(new Event('input', {bubbles: true})); } });
    list.addEventListener('change', ev => { if (state.tab !== 'th') return;
      if (ev.target.id === 'th-bankfile') { bankPut(ev.target); return; }
      if (ev.target.name === 'pick') { setView('_ex', 'pick', ev.target.value === 'rec' ? '' : ev.target.value); return; }
      if (ev.target.name === 'sid') presets();
      const mq = ev.target.closest('.th-mcq[data-need]'); if (mq) { const n = mq.querySelectorAll('input:checked').length, el = mq.querySelector('.th-need span'); if (el) { el.textContent = n ? `지금 ${n}개` : ''; el.classList.toggle('over', n > +mq.dataset.need); } }
      const x = (state.th || '').startsWith('exam/') && exGet(state.th.slice(5)); if (x && x.startedAt && !x.endedAt && ev.target.closest('.th-paper')) { exSave(x); padMark(x); } });
    // 긴 서술 답안은 일반 문제에서는 이 탭에만, 시험에서는 기존 시험 기록에 저장한다.
    list.addEventListener('input', ev => {
      if (state.tab !== 'th' || !ev.target.matches('textarea.th-design')) return;
      if (ev.target.closest('.th-paper')) {
        const exam = exGet(runId);
        if (exam && !exam.endedAt) {
          exam.ans[ev.target.dataset.ans] = ev.target.value;
          touch(exam); padMark(exam);
        }
      } else if (cur && !cur.busy && !cur.res) {
        cur.ans = ev.target.value;
        keepPending(cur);
      }
    });
    let saveT = null;
    list.addEventListener('input', ev => { if (state.tab !== 'th' || !ev.target.closest('.th-paper') || ev.target.matches('textarea.th-design')) return;
      const x = exGet((state.th || '').slice(5)); if (!x || x.endedAt) return; clearTimeout(saveT); saveT = setTimeout(() => { if (document.querySelector('.th-paper') && !x.endedAt) { exSave(x); padMark(x); } }, 1500); });
    // 개념서 읽기: 내려간 자리 적기, ← → 로 쪽 넘기기, 창을 가리거나 닫을 때 보던 자리 보내기
    window.addEventListener('scroll', onScroll, {passive: true});
    document.addEventListener('keydown', arrowKey);
    const leave = () => { if (reading) notePos(); if (!posDirty) return; flushPos(); if (typeof syncNow === 'function') syncNow(false); };
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') leave(); });
    window.addEventListener('pagehide', leave);
    let armT = null;
    list.addEventListener('click', async ev => {
      if (state.tab !== 'th') return;
      const t = ev.target.closest('[data-go],[data-reg],[data-passed],[data-jump],[data-preset],[data-view],#th-exsubmit,#th-bankdel'); if (!t) return;
      if (t.id === 'th-bankdel') { bankDrop(t); return; }
      const p = (state.th || '').split('/'), x = p[0] === 'exam' && p[1] ? exGet(p[1]) : null;
      if (t.dataset.view) { setView(p[0], t.dataset.view, t.dataset.v); limit = 100; go(); return; }
      if (t.dataset.go === 'set') { setAt = setOpen() ? null : state.th; go(); return; }
      if (t.dataset.go === 'labs') { const el = $('th-labs'); if (el) el.scrollIntoView({block: 'center'}); return; }   // 쪽이 아직 늘어나는 중일 수 있어 부드럽게 굴리지 않는다
      if (t.dataset.go === 'solve') { try { sessionStorage.setItem(FROM_SS, JSON.stringify({id: t.dataset.pid, hash: '#th/' + state.th})); } catch (_) {} return; }   // 풀이 화면이 돌아올 곳을 알게
      if (t.dataset.jump != null) { ev.preventDefault(); const el = $('th-q' + t.dataset.jump); if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'}); return; }
      if (t.dataset.go === 'paper') { openPaper(t.dataset.sid, t.dataset.paper); return; }
      if (t.dataset.preset) { const sid = document.querySelector('#th-exnew input[name=sid]:checked').value, ex = subjects[sid].subject.exam; $('th-excount').value = ex.count; $('th-exmin').value = ex.minutes; $('th-presets').dataset.on = '1'; t.classList.add('on'); return; }
      if (t.id === 'th-exsubmit') { if (t.dataset.armed) { exSubmit(x); return; } t.dataset.armed = '1'; const left = x.items.filter(k => !String(readAns(list, qOf(k), k) || '').trim()).length;
        t.textContent = left ? `안 쓴 문제 ${left}개 · 한 번 더 누르면 제출` : '한 번 더 누르면 제출'; clearTimeout(armT); armT = setTimeout(() => { delete t.dataset.armed; t.textContent = '제출'; }, 4000); return; }
      if (t.dataset.go === 'retry-grade') {
        const key = t.closest('[data-exkey]')?.dataset.exkey;
        if (x && key && x.res[key]?.g == null && !grading) {
          grading = {id: x.id, done: 0, all: 1}; go();
          await gradeExamItem(x, key);
          grading = null;
          if (state.tab === 'th' && state.th === 'exam/' + x.id) go();
        } else if (!x && cur?.res && cur.res.g == null) submitCur(true);
        return;
      }
      if (t.dataset.passed != null && x?.byCriterion && x.endedAt) {
        const key = t.closest('[data-exkey]').dataset.exkey, total = qOf(key).rubric.length, passed = +t.dataset.passed;
        x.res[key] = {g: passed === total ? 2 : passed ? 1 : 0, by: 'self', passed, total, note: `기준 ${passed}/${total}개 충족`};
        touch(x); go(); return;
      }
      if (t.dataset.reg != null) { const g = +t.dataset.reg, key = t.closest('.th-re').dataset.key, box = t.closest('[data-exkey]');
        if (box && x) { const r = x.res[key] || (x.res[key] = {}); const first = r.g == null; r.g = g; r.by = 'self'; delete r.err; if (!x.paper) { if (first) record(key, g, x.ans[key] || ''); else regrade(key, g); } touch(x); go(); }
        else if (cur && cur.key === key && cur.res) { const first = cur.res.g == null; cur.res.g = g; cur.res.by = 'self'; delete cur.res.note; delete cur.res.err; keepPending(cur); first ? record(key, g, cur.ans) : regrade(key, g); go(); }
        return; }
      const a = t.dataset.go, sid = p[0];
      if (a === 'lq' || a === 'lqall') { const S = subjects[sid], qs = lqPick(S, t.dataset.l, a === 'lqall'); if (qs.length) { queue = qs.map(q => q.key); from = {sid, lid: t.dataset.l}; cur = null; const h = `#th/${sid}/q/${qs[0].id}`; if (location.hash === h) go(); else location.hash = h; } }
      else if (a === 'hint') { cur.ans = readAns(list, qOf(cur.key)); cur.hints++; if (qOf(cur.key).design) keepPending(cur); go(); }
      else if (a === 'reveal') { const q = qOf(cur.key); cur.ans = readAns(list, q); cur.res = {g: 0, by: 'match', note: q.type === 'code' ? '풀이를 먼저 봤습니다' : '정답을 확인했습니다'}; record(q.key, 0, cur.ans); if (q.design) keepPending(cur); go(); }
      else if (a === 'again') { try { sessionStorage.removeItem(pendingKey(cur.key)); } catch (_) {} cur = null; go(); }
      else if (a === 'more') { limit += 200; go(); }
      else if (a === 'due') { const S = subjects[sid], d = S.questions.filter(q => isDue(q.key)).sort((a, b) => th()[a.key].d.localeCompare(th()[b.key].d)); if (d.length) { queue = d.map(q => q.key); from = null; location.hash = `#th/${sid}/q/${d[0].id}`; } }
      else if (a === 'rand') { if (queue.length) { const q = qOf(queue[Math.floor(Math.random() * queue.length)]); location.hash = `#th/${q.sid}/q/${q.id}`; } }
      else if (a === 'exstart' && x) { x.startedAt = Date.now(); touch(x); go(); window.scrollTo(0, 0); }
      else if (a === 'exdel' && x) { if (t.dataset.armed) { const X = exams(); X.splice(X.indexOf(x), 1); (store.thExDel || (store.thExDel = {}))[x.id] = Date.now(); saveStore(); location.hash = exHome(x); } else { t.dataset.armed = '1'; t.textContent = '한 번 더 누르면 지웁니다'; setTimeout(() => { delete t.dataset.armed; t.textContent = '지우기'; }, 4000); } }
    });
  }
  function padMark(x) { document.querySelectorAll('.th-pad a').forEach((a, i) => a.classList.toggle('on', !!String(x.ans[x.items[i]] || '').trim())); }
  const total = () => (DATA.theory || []).reduce((a, s) => a + (s.count || 0), 0);
  // 풀이 화면(template.html 의 openSolve)이 묻는다: 이 자작 문제를 이론 문제에서 열었으면 돌아갈 주소
  const FROM_SS = 'th:from';
  function backFrom(pid) { try { const o = JSON.parse(sessionStorage.getItem(FROM_SS) || 'null'); return o && o.id === pid && /^#th\//.test(o.hash) ? o.hash : null; } catch (_) { return null; } }
  return {render: go, merge, cut, total, backFrom, _test: {autoGrade, grade, picks, multi, letters, choiceText, byStars, byImportance, passAt, coverOf, srcLabel, stars, exPick, subjects, setView, viewOf, inputHtml, resultHtml, codeKey, ago, resumePick, seqOf, ratioY, endY, startReading, notePos, arrowKey}};
})();
