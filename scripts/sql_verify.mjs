// 자작 SQL 문제 검증: 페이지와 같은 방식으로 문제 글(practice/sql/<이름>.md)에서 표 만들기 코드와 예시 결과 표를 꺼내고,
// 같은 엔진(sql.js + practice/sqlcompat.js)으로 practice/sql/answers/<이름>.sql(정답)과 <이름>.wrong.sql(흔한 오답)을 돌린다.
//   - 정답은 예시 결과와 같아야 한다(행 순서 포함, 숫자는 값으로 비교 — 페이지의 sqlDiff·sqlNorm 과 같은 규칙, altSwap 도 받는다).
//   - 오답은 하나하나 에러 없이 실행되고, 예시 결과와 **달라야** 한다.
//   node scripts/sql_verify.mjs [id…]     (인자가 없으면 answers/ 에 정답이 있는 문제 전부)
// 실습 문제(문제 글에 '확인 쿼리'가 있는 문제)는 제출한 문장 뒤에 확인 쿼리를 이어 돌린 결과로 견준다. 이때 오답은 실행 에러가 나도 된다.
// 오답 파일 형식: 줄 맨 앞의 "-- 이름: 설명" 주석이 오답 하나의 시작이다.
// sql.js 는 private/lc/sqltool 에 설치한다:  (cd private/lc/sqltool && npm install sql.js@1.10.3)
import { createRequire } from "node:module";
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const dir = join(root, "practice/sql");
const initSqlJs = createRequire(join(root, "private/lc/sqltool/"))("sql.js");
const compat = createRequire(import.meta.url)(join(root, "practice/sqlcompat.js"));
const SQL = await initSqlJs();

// scripts/build.py 의 자작 SQL 처리와 같은 방식으로 문제 글을 읽는다
function parse(text, src) {
  const cut = /^##\s*💻?\s*(실습 코드|SQL 작성용)/m.exec(text);
  const res = /^##\s*✅?\s*(예시 결과|기대 출력|실행 후 결과)/m.exec(text);
  const code = cut ? /```sql\n([\s\S]*?)```/.exec(text.slice(cut.index)) : null;
  if (!(cut && res && code)) throw new Error(`${src}: '예시 결과' 표와 '실습 코드' sql 블록이 필요합니다`);
  const row = l => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());
  const rows = [];
  for (const l of text.slice(res.index, cut.index).split("\n").slice(1)) {
    if (l.trim().startsWith("|")) rows.push(row(l));
    else if (rows.length) break;
  }
  const chk = /^##\s*🔎?\s*확인 쿼리[\s\S]*?```sql\n([\s\S]*?)```/m.exec(text.slice(cut.index));   // 실습 문제: 제출한 문장 뒤에 돌리는 쿼리
  return { after: chk ? chk[1].trim() : "", setup: code[1], expected: { columns: rows[0], rows: rows.slice(2).map(r => r.map(v => (v === "NULL" ? null : v))) } };
}

// site/template.html 의 sqlNorm·sqlDiff 와 같은 규칙
const norm = v => { if (v === null || v === undefined) return "NULL"; const t = String(v).trim(); return t !== "" && !isNaN(t) ? String(Math.round(Number(t) * 1e6) / 1e6) : t; };
function diff(exp, got) {
  if (got.columns.length !== exp.columns.length) return `컬럼 수가 다릅니다. 기대 ${exp.columns.length}개, 결과 ${got.columns.length}개`;
  if (got.rows.length !== exp.rows.length) return `행 수가 다릅니다. 기대 ${exp.rows.length}행, 결과 ${got.rows.length}행`;
  for (let i = 0; i < exp.rows.length; i++) for (let j = 0; j < exp.columns.length; j++)
    if (norm(exp.rows[i][j]) !== norm(got.rows[i][j])) return `${i + 1}번째 행의 ${exp.columns[j]} 값이 다릅니다. 기대 ${norm(exp.rows[i][j])}, 결과 ${norm(got.rows[i][j])}`;
  return "";
}
function judge(p, query) {
  let out;
  try { out = compat.run(SQL, p.setup, p.after ? query.trim().replace(/;\s*$/, "") + ";\n" + p.after : query); } catch (e) { return { error: String((e && e.message) || e) }; }
  const why = diff(p.expected, out);
  return { out, why: !why || p.alts.some(a => !diff(a, out)) ? "" : why };
}
function wrongs(text) {
  const list = []; let cur = null;
  for (const l of text.split("\n")) {
    const m = /^--\s*([^:\n]+?)\s*:\s*(.*)$/.exec(l);
    if (m) { cur = { name: m[1], desc: m[2], sql: "" }; list.push(cur); }
    else if (cur) cur.sql += l + "\n";
  }
  return list.filter(w => w.sql.trim());
}
const show = out => [out.columns.join(" | "), ...out.rows.map(r => r.map(norm).join(" | "))].map(s => "      " + s).join("\n");

const index = JSON.parse(readFileSync(join(dir, "index.json"), "utf8"));
const base = x => x.src.replace(/\.md$/, "");
const args = process.argv.slice(2);
const targets = args.length ? args.map(a => index.find(x => x.id === a || x.id === "sql-" + a || base(x) === a) || a)
  : index.filter(x => existsSync(join(dir, "answers", base(x) + ".sql")));
let fail = 0;
for (const x of targets) {
  if (typeof x === "string") { console.log(`✗ ${x}: index.json 에 없는 문제`); fail++; continue; }
  const errs = [];
  try {
    const p = parse(readFileSync(join(dir, x.src), "utf8"), x.src);
    p.alts = (x.altSwap || []).map(([a, b]) => { const r = p.expected.rows.map(v => [...v]); [r[a], r[b]] = [r[b], r[a]]; return { columns: p.expected.columns, rows: r }; });
    const ansPath = join(dir, "answers", base(x) + ".sql"), wPath = join(dir, "answers", base(x) + ".wrong.sql");
    if (!existsSync(ansPath)) errs.push("정답 파일이 없습니다");
    else {
      const r = judge(p, readFileSync(ansPath, "utf8"));
      if (r.error) errs.push(`정답 실행 에러: ${r.error}`);
      else if (r.why) errs.push(`정답이 예시 결과와 다릅니다: ${r.why}\n${show(r.out)}`);
    }
    const ws = existsSync(wPath) ? wrongs(readFileSync(wPath, "utf8")) : [];
    if (ws.length < 2) errs.push(`오답이 ${ws.length}개뿐입니다 (2개 이상)`);
    for (const w of ws) {
      const r = judge(p, w.sql);
      if (r.error) { if (!p.after) errs.push(`오답 '${w.name}' 실행 에러: ${r.error}`); }   // 실습 문제(확인 쿼리가 있는 문제)의 오답은 실행 에러도 걸러진 것이다
      else if (!r.why) errs.push(`오답 '${w.name}'(${w.desc})이 예시 결과와 같아 걸러지지 않습니다`);
    }
    console.log(errs.length ? `✗ ${x.id}` : `✓ ${x.id} · 오답 ${ws.length}개 걸러짐`);
  } catch (e) { errs.push(String((e && e.message) || e)); console.log(`✗ ${x.id}`); }
  for (const e of errs) console.log("    " + e);
  if (errs.length) fail++;
}
console.log(fail ? `\n${fail}개 문제 실패 / ${targets.length}` : `\n${targets.length}개 문제 모두 통과`);
process.exit(fail ? 1 : 0);
