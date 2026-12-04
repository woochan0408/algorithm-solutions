// MySQL 로 쓴 쿼리를 브라우저의 SQLite(sql.js)에서 돌리기 위한 보정.
// - 나눗셈: MySQL 의 / 는 항상 소수 나눗셈, SQLite 는 정수끼리면 몫만 남긴다 → a/b 를 a*1.0/b 로 바꾼다 (DIV 는 정수 나눗셈으로)
// - SQLite 에 없는 MySQL 함수(DATE_FORMAT, YEAR, DATEDIFF, IF, LEFT …)를 등록한다
// 지원하지 않는 것: "날짜 + INTERVAL 1 DAY" 같은 연산자 꼴, FIELD(), 사용자 변수(@x), 저장 프로시저.
(function (root) {
  // 문자열·주석은 건드리지 않도록 쿼리를 조각낸다
  function split(sql) {
    const out = []; let i = 0, buf = "";
    const push = (t, lit) => { if (t) out.push({ t, lit }); };
    while (i < sql.length) {
      const c = sql[i], n = sql[i + 1];
      if (c === "'" || c === '"' || c === "`") {
        push(buf, false); buf = "";
        let j = i + 1;
        while (j < sql.length) { if (sql[j] === "\\" && c !== "`") { j += 2; continue; } if (sql[j] === c) { if (sql[j + 1] === c) { j += 2; continue; } break; } j++; }
        push(sql.slice(i, j + 1), true); i = j + 1;
      } else if ((c === "-" && n === "-") || c === "#") {
        push(buf, false); buf = "";
        let j = sql.indexOf("\n", i); if (j < 0) j = sql.length;
        buf = " "; i = j;
      } else if (c === "/" && n === "*") {
        push(buf, false); let j = sql.indexOf("*/", i + 2); if (j < 0) j = sql.length - 2;
        buf = " "; i = j + 2;
      } else { buf += c; i++; }
    }
    push(buf, false);
    return out;
  }
  function prepare(sql) {
    return parenUnion(split(sql).map(p => {
      if (p.lit) return p.t[0] === "'" || p.t[0] === '"' ? p.t.replace(/\\'/g, "''") : p.t;
      return p.t
        .replace(/\//g, "*1.0/")
        .replace(/\bDIV\b/gi, "/")
        .replace(/\bINTERVAL\s+(-?[\w.]+)\s+(DAY|WEEK|MONTH|YEAR|HOUR|MINUTE|SECOND)\b/gi, "$1,'$2'")
        .replace(/\bTIMESTAMPDIFF\s*\(\s*(\w+)\s*,/gi, "TIMESTAMPDIFF('$1',")
        .replace(/\bLEFT\s*\(/gi, "MY_LEFT(")
        .replace(/\bRIGHT\s*\(/gi, "MY_RIGHT(")
        .replace(/\bIF\s*\(/gi, "IIF(")
        .replace(/\bGREATEST\s*\(/gi, "MAX(")     // SQLite 의 MAX(a, b, …)·MIN(a, b, …) 이 같은 일을 한다 (NULL 이 있으면 NULL)
        .replace(/\bLEAST\s*\(/gi, "MIN(")
        .replace(/\bCURDATE\s*\(\s*\)|\bCURRENT_DATE\s*\(\s*\)/gi, "DATE('now','localtime')")
        .replace(/\bNOW\s*\(\s*\)/gi, "DATETIME('now','localtime')");
    }).join("").replace(/;\s*$/, "").replace(/^(\s*)DELETE\s+(\w+)\s+FROM\s+([^;]+)/i, multiDelete));
  }
  // MySQL 의 "(SELECT … LIMIT 1) UNION ALL (SELECT … LIMIT 1)" → SQLite 는 괄호로 시작하는 SELECT 를 받지 않으므로 서브쿼리로 감싼다
  function parenUnion(q) {
    if (!/^\s*\(\s*SELECT\b/i.test(q)) return q;
    let out = "", i = 0, n = 0;
    while (i < q.length) {
      const m = /^\s*/.exec(q.slice(i)); out += m[0]; i += m[0].length;
      if (q[i] !== "(") break;
      let d = 0, j = i, quote = "";
      for (; j < q.length; j++) {
        const c = q[j];
        if (quote) { if (c === quote) quote = ""; continue; }
        if (c === "'" || c === '"' || c === "`") quote = c;
        else if (c === "(") d++;
        else if (c === ")" && --d === 0) break;
      }
      if (j >= q.length) return q;
      out += `SELECT * FROM ${q.slice(i, j + 1)} AS _u${n++}`; i = j + 1;
      const u = /^\s*UNION(\s+ALL|\s+DISTINCT)?\b/i.exec(q.slice(i));
      if (!u) break;
      out += u[0].replace(/\s+DISTINCT/i, ""); i += u[0].length;
    }
    return out + q.slice(i);
  }
  // MySQL 의 "DELETE p1 FROM Person p1 JOIN Person p2 ON …" (또는 "FROM Person p1, Person p2 WHERE …") 를 SQLite 문법으로 바꾼다
  function multiDelete(all, lead, alias, rest) {
    const m = new RegExp("(?:\\bFROM\\s+|\\bJOIN\\s+|,\\s*|^\\s*)(\\w+)\\s+(?:AS\\s+)?" + alias + "\\b", "i").exec(rest);
    const table = m ? m[1] : alias;
    return `${lead}DELETE FROM ${table} WHERE rowid IN (SELECT ${alias}.rowid FROM ${rest})`;
  }
  // 맨 바깥 ORDER BY 를 떼어 "SELECT * FROM (본문) ORDER BY …" 로 감싼다
  function wrapOrder(q) {
    let depth = 0, pos = 0, at = -1;
    for (const p of split(q)) {
      if (!p.lit) { const re = /[()]|\bORDER\s+BY\b/gi; let m; while ((m = re.exec(p.t))) { if (m[0] === "(") depth++; else if (m[0] === ")") depth--; else if (depth === 0) at = pos + m.index; } }
      pos += p.t.length;
    }
    return at < 0 ? null : `SELECT * FROM (${q.slice(0, at)}) ${q.slice(at)}`;
  }
  // 'YYYY-MM-DD[ HH:MM:SS]' → 날짜 (시간대 영향 없이)
  function parse(v) {
    if (v === null || v === undefined) return null;
    const m = String(v).match(/^(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?/);
    if (!m) return null;
    return { y: +m[1], mo: +m[2], d: +m[3], h: +(m[4] || 0), mi: +(m[5] || 0), s: +(m[6] || 0), time: m[4] !== undefined };
  }
  const utc = p => Date.UTC(p.y, p.mo - 1, p.d, p.h, p.mi, p.s);
  const z = (n, w = 2) => String(n).padStart(w, "0");
  function fmt(ms, withTime) { const d = new Date(ms); const a = `${d.getUTCFullYear()}-${z(d.getUTCMonth() + 1)}-${z(d.getUTCDate())}`; return withTime ? `${a} ${z(d.getUTCHours())}:${z(d.getUTCMinutes())}:${z(d.getUTCSeconds())}` : a; }
  function shift(v, n, unit, sign) {
    const p = parse(v); if (!p || n === null) return null; n = Number(n) * sign; unit = String(unit).toUpperCase();
    const d = new Date(utc(p)); let time = p.time;
    if (unit === "DAY") d.setUTCDate(d.getUTCDate() + n); else if (unit === "WEEK") d.setUTCDate(d.getUTCDate() + 7 * n);
    else if (unit === "MONTH" || unit === "YEAR") { const day = d.getUTCDate(); d.setUTCDate(1); d.setUTCMonth(d.getUTCMonth() + (unit === "YEAR" ? 12 * n : n)); const last = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0)).getUTCDate(); d.setUTCDate(Math.min(day, last)); }
    else { time = true; d.setTime(d.getTime() + n * { HOUR: 36e5, MINUTE: 6e4, SECOND: 1e3 }[unit]); }
    return fmt(d.getTime(), time);
  }
  const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const part = k => v => { const p = parse(v); return p ? p[k] : null; };
  const FUNCS = {
    YEAR: part("y"), MONTH: part("mo"), DAY: part("d"), DAYOFMONTH: part("d"), HOUR: part("h"), MINUTE: part("mi"), SECOND: part("s"),
    QUARTER: v => { const p = parse(v); return p ? Math.ceil(p.mo / 3) : null; },
    DAYOFWEEK: v => { const p = parse(v); return p ? new Date(utc(p)).getUTCDay() + 1 : null; },
    WEEKDAY: v => { const p = parse(v); return p ? (new Date(utc(p)).getUTCDay() + 6) % 7 : null; },
    DAYNAME: v => { const p = parse(v); return p ? DAYS[new Date(utc(p)).getUTCDay()] : null; },
    MONTHNAME: v => { const p = parse(v); return p ? MONTHS[p.mo - 1] : null; },
    LAST_DAY: v => { const p = parse(v); return p ? fmt(Date.UTC(p.y, p.mo, 0), false) : null; },
    DATE_FORMAT: (v, f) => { const p = parse(v); if (!p || f === null) return null; const h12 = p.h % 12 || 12;
      const map = { Y: p.y, y: z(p.y % 100), m: z(p.mo), c: p.mo, d: z(p.d), e: p.d, H: z(p.h), k: p.h, h: z(h12), I: z(h12), l: h12, i: z(p.mi), s: z(p.s), S: z(p.s), p: p.h < 12 ? "AM" : "PM",
        M: MONTHS[p.mo - 1], b: MONTHS[p.mo - 1].slice(0, 3), W: DAYS[new Date(utc(p)).getUTCDay()], a: DAYS[new Date(utc(p)).getUTCDay()].slice(0, 3), T: `${z(p.h)}:${z(p.mi)}:${z(p.s)}`, "%": "%" };
      return String(f).replace(/%(.)/g, (_, k) => (k in map ? map[k] : k)); },
    DATEDIFF: (a, b) => { const x = parse(a), y = parse(b); return x && y ? Math.round((Date.UTC(x.y, x.mo - 1, x.d) - Date.UTC(y.y, y.mo - 1, y.d)) / 864e5) : null; },
    TIMESTAMPDIFF: (unit, a, b) => { const x = parse(a), y = parse(b); if (!x || !y) return null; const ms = utc(y) - utc(x); unit = String(unit).toUpperCase();
      if (unit === "MONTH" || unit === "YEAR") { let m = (y.y - x.y) * 12 + (y.mo - x.mo); const rest = [y.d, y.h, y.mi, y.s].join() < [x.d, x.h, x.mi, x.s].join(); if (m > 0 && utc({ ...y, y: x.y, mo: x.mo }) < utc(x)) m--; else if (m < 0 && utc({ ...y, y: x.y, mo: x.mo }) > utc(x)) m++; return unit === "YEAR" ? Math.trunc(m / 12) : m; }
      return Math.trunc(ms / { SECOND: 1e3, MINUTE: 6e4, HOUR: 36e5, DAY: 864e5, WEEK: 6048e5 }[unit]); },
    DATE_ADD: (v, n, u) => shift(v, n, u, 1), ADDDATE: (v, n, u) => shift(v, n, u, 1), DATE_SUB: (v, n, u) => shift(v, n, u, -1), SUBDATE: (v, n, u) => shift(v, n, u, -1),
    MY_LEFT: (s, n) => (s === null || n === null ? null : String(s).slice(0, Math.max(0, n))),
    MY_RIGHT: (s, n) => (s === null || n === null ? null : n <= 0 ? "" : String(s).slice(-n)),
    LPAD: (s, n, p) => (s === null || n === null || p === null ? null : String(s).length >= n ? String(s).slice(0, n) : String(s).padStart(n, String(p))),
    RPAD: (s, n, p) => (s === null || n === null || p === null ? null : String(s).length >= n ? String(s).slice(0, n) : String(s).padEnd(n, String(p))),
    CHAR_LENGTH: s => (s === null ? null : [...String(s)].length),
    LOCATE: (sub, s) => (sub === null || s === null ? null : String(s).indexOf(String(sub)) + 1),
    REVERSE: s => (s === null ? null : [...String(s)].reverse().join("")),
    SUBSTRING_INDEX: (s, d, n) => { if (s === null || d === null || n === null) return null; const a = String(s).split(String(d)); return (n >= 0 ? a.slice(0, n) : a.slice(n)).join(String(d)); },
    TRUNCATE: (x, d) => (x === null || d === null ? null : Math.trunc(Number(x) * 10 ** d) / 10 ** d),
    MOD: (a, b) => (a === null || b === null || Number(b) === 0 ? null : Number(a) % Number(b)),
    POW: (a, b) => (a === null || b === null ? null : Math.pow(a, b)), POWER: (a, b) => (a === null || b === null ? null : Math.pow(a, b)),
    SQRT: a => (a === null ? null : Math.sqrt(a)), FLOOR: a => (a === null ? null : Math.floor(a)), CEIL: a => (a === null ? null : Math.ceil(a)), CEILING: a => (a === null ? null : Math.ceil(a)),
    // MySQL 문자열의 '\\\\.' 은 정규식 \\. 이다. 이 엔진은 문자열의 역슬래시를 풀지 않으므로 여기서 푼다.
    REGEXP: (pat, s) => (pat === null || s === null ? null : new RegExp(String(pat).replace(/\\\\/g, "\\"), "i").test(String(s)) ? 1 : 0),
    REGEXP_LIKE: (s, pat, flags) => (pat === null || s === null ? null : new RegExp(String(pat).replace(/\\\\/g, "\\"), /c/.test(String(flags || "")) ? "" : "i").test(String(s)) ? 1 : 0),
    BIN: n => (n === null ? null : Number(n).toString(2)), CONV: (n, f, t) => (n === null ? null : parseInt(String(n), f).toString(t).toUpperCase()),
  };
  function register(db) { for (const [name, fn] of Object.entries(FUNCS)) db.create_function(name, fn); }
  // 한 번 실행: 표 만들기(setup) → 쿼리 실행 → 마지막 SELECT 결과
  function run(SQL, setup, query) {
    const db = new SQL.Database();
    try {
      // MySQL 의 AUTO_INCREMENT 는 SQLite 문법으로 바꾼다
      register(db); db.exec(setup.replace(/\bINT(?:EGER)?\s+PRIMARY\s+KEY\s+AUTO_INCREMENT\b/gi, "INTEGER PRIMARY KEY AUTOINCREMENT").replace(/\bAUTO_INCREMENT\b/gi, ""));
      const q = prepare(query);
      let res;
      try { res = db.exec(q); }
      catch (e) {
        // MySQL 은 ORDER BY 의 이름을 출력 컬럼에서 먼저 찾는다. SQLite 가 "모호하다"고 하면 그 방식으로 한 번 더 해 본다.
        const w = /ambiguous column name/.test(String(e.message)) && wrapOrder(q);
        if (!w) throw e;
        try { res = db.exec(w); } catch (_) { throw e; }
      }
      if (!res.length) return { columns: [], rows: [], empty: true };
      const last = res[res.length - 1];
      return { columns: last.columns, rows: last.values };
    } finally { db.close(); }
  }
  const api = { prepare, register, run };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.sqlCompat = api;
})(typeof self !== "undefined" ? self : this);
