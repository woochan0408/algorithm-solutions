// SQL 문제 검증용: 브라우저와 같은 엔진(sql.js + practice/sqlcompat.js)으로 쿼리를 돌린다.
//   입력(stdin): [{setup, query}, …]   출력: [{columns, rows} | {error}, …]
// sql.js 는 private/lc/sqltool 에 설치한다:  (cd private/lc/sqltool && npm install sql.js@1.10.3)
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(root, "private/lc/sqltool/"));
const initSqlJs = require("sql.js");
const compat = createRequire(import.meta.url)(join(root, "practice/sqlcompat.js"));
const SQL = await initSqlJs();
const jobs = JSON.parse(readFileSync(0, "utf8"));
const out = jobs.map(j => { try { return compat.run(SQL, j.setup, j.query); } catch (e) { return { error: String(e && e.message || e) }; } });
process.stdout.write(JSON.stringify(out));
