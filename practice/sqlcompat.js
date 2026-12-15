// MySQL 로 쓴 쿼리를 브라우저의 SQLite(sql.js)에서 돌리기 위한 보정.
// - 나눗셈: MySQL 의 / 는 항상 소수 나눗셈, SQLite 는 정수끼리면 몫만 남긴다 → a/b 를 a*1.0/b 로 바꾼다 (DIV 는 정수 나눗셈으로)
// - SQLite 에 없는 MySQL 함수(DATE_FORMAT, YEAR, DATEDIFF, IF, LEFT …)를 등록한다
// 지원하지 않는 것: "날짜 + INTERVAL 1 DAY" 같은 연산자 꼴, FIELD(), 사용자 변수(@x), 저장 프로시저.
// - 실습 문제용: SQLite 에 없는 권한 문장(GRANT · REVOKE · CREATE USER/ROLE · SHOW GRANTS · CONNECT)은 _grants 표에 적어 흉내 낸다.
//   COMMIT · ROLLBACK · SAVEPOINT 가 나오면 트랜잭션을 따로 열지 않아도 되돌릴 수 있게 한다(BEGIN 을 대신 넣는다).
//   DROP TABLE … CASCADE/RESTRICT, CREATE OR REPLACE VIEW, START TRANSACTION 도 받는다. 아래 "실습용 문장" 참고.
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
        .replace(/\bINT(?:EGER)?\s+PRIMARY\s+KEY\s+AUTO_INCREMENT\b/gi, "INTEGER PRIMARY KEY AUTOINCREMENT").replace(/\bAUTO_INCREMENT\b/gi, "")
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
  // ---------- 실습용 문장: 권한(DCL) · 트랜잭션(TCL) · DROP … CASCADE ----------
  // 이런 문장이 하나라도 있을 때만 문장을 하나씩 나눠 실행한다. 없으면 예전처럼 통째로 실행한다(트리거처럼 안에 ; 가 있는 문장을 지키려고).
  const NEEDS = /\b(GRANT|REVOKE|CONNECT|CONN|SHOW\s+GRANTS|START\s+TRANSACTION|COMMIT|ROLLBACK|SAVEPOINT|(CREATE|DROP)\s+(USER|ROLE)|CREATE\s+OR\s+REPLACE\s+VIEW|TRUNCATE\s+TABLE|WITH\s+(CASCADED\s+|LOCAL\s+)?CHECK\s+OPTION)\b|\bALTER\s+TABLE\s+\S+\s+ADD\s*\(|\bDROP\s+(TABLE|VIEW)\b[^;]*\b(CASCADE|RESTRICT)\b/i;
  const plainOf = sql => split(sql).filter(p => !p.lit).map(p => p.t).join(" ");
  function statements(sql) {
    const out = []; let cur = "";
    for (const p of split(sql)) {
      if (p.lit) { cur += p.t; continue; }
      const parts = p.t.split(";"); cur += parts[0];
      for (let i = 1; i < parts.length; i++) { out.push(cur); cur = parts[i]; }
    }
    out.push(cur);
    return out.map(x => x.trim()).filter(Boolean);
  }
  const rowsOf = (db, sql, params) => { const r = db.exec(sql, params || []); return r.length ? r[0].values : []; };
  const ident = x => String(x).trim().replace(/^[`"'\[]|[`"'\]]$/g, "").replace(/^'?([^'@]+)'?@.*$/, "$1").toUpperCase();
  const DBA = new Set(["ADMIN", "DBA", "ROOT", "SYSTEM", "SYS"]);            // 무엇이든 줄 수 있는 관리자 계정
  const OBJ_PRIV = new Set(["SELECT", "INSERT", "UPDATE", "DELETE", "REFERENCES", "ALTER", "INDEX"]);
  const ALL_PRIV = ["SELECT", "INSERT", "UPDATE", "DELETE"];                // 이 연습장에서 ALL 이 뜻하는 네 가지
  const SYS_PRIV = /^(CREATE|ALTER|DROP|SELECT ANY|INSERT ANY|UPDATE ANY|DELETE ANY|EXECUTE|UNLIMITED)\b|^(CONNECT|RESOURCE|DBA)$/;
  const eun = w => { const c = String(w).charCodeAt(String(w).length - 1); return c >= 0xac00 && c <= 0xd7a3 ? ((c - 0xac00) % 28 ? "은" : "는") : "은(는)"; };
  function simInit(db) {
    db.exec("CREATE TABLE IF NOT EXISTS _grants(grantor TEXT, grantee TEXT, priv TEXT, obj TEXT, col TEXT, opt INTEGER);"
      + "CREATE TABLE IF NOT EXISTS _roles(name TEXT PRIMARY KEY); CREATE TABLE IF NOT EXISTS _users(name TEXT PRIMARY KEY);");
  }
  function commaList(text) {   // 괄호 밖의 쉼표로 나눈다
    const out = []; let d = 0, cur = "";
    for (const c of text) { if (c === "(") d++; if (c === ")") d--; if (c === "," && d === 0) { out.push(cur); cur = ""; } else cur += c; }
    out.push(cur);
    return out.map(x => x.trim()).filter(Boolean);
  }
  function privList(db, text, obj) {   // → [{priv, cols:[…]|[""]}]
    const out = [];
    for (const item of commaList(text)) {
      const m = /^([A-Za-z_가-힣][\w가-힣]*(?:\s+[A-Za-z_]\w*)*)\s*(?:\(([^)]*)\))?$/.exec(item);
      if (!m) throw new Error(`권한을 읽을 수 없습니다: ${item}`);
      const name = m[1].toUpperCase().replace(/\s+/g, " ").replace(/^ALL PRIVILEGES$/, "ALL"), cols = m[2] ? m[2].split(",").map(ident) : [""];
      if (obj !== null) {
        if (name === "ALL") { ALL_PRIV.forEach(p => out.push({ priv: p, cols: [""], all: true })); continue; }
        if (!OBJ_PRIV.has(name)) throw new Error(`${name}${eun(name)} 테이블에 줄 수 있는 권한이 아닙니다. (SELECT · INSERT · UPDATE · DELETE · REFERENCES · ALTER · INDEX · ALL)`);
        out.push({ priv: name, cols });
      } else if (rowsOf(db, "SELECT 1 FROM _roles WHERE name = ?", [name]).length) out.push({ priv: "ROLE", role: name, cols: [""] });
      else if (SYS_PRIV.test(name)) out.push({ priv: name, cols: [""] });
      else if (OBJ_PRIV.has(name) || name === "ALL") throw new Error(`${name} 권한은 어느 테이블에 대한 것인지 ON 테이블이름 으로 적어야 합니다.`);
      else throw new Error(`${name}${eun(name)} 없는 역할(ROLE)입니다. CREATE ROLE 로 먼저 만듭니다.`);
    }
    return out;
  }
  function objName(db, raw) {
    if (raw == null) return null;
    const name = ident(raw), hit = rowsOf(db, "SELECT name FROM sqlite_master WHERE type IN ('table','view') AND upper(name) = ? AND name NOT LIKE '\\_%' ESCAPE '\\'", [name]);
    if (!hit.length) throw new Error(`${name} 테이블(뷰)이 없습니다.`);
    return hit[0][0];
  }
  const hasOpt = (db, user, priv, obj) => rowsOf(db, "SELECT 1 FROM _grants WHERE grantee = ? AND priv = ? AND obj = ? AND opt = 1", [user, priv, obj]).length > 0;
  function grant(db, s, st) {
    const m = /^GRANT\s+([\s\S]+?)\s+(?:ON\s+(?:TABLE\s+)?(\S+)\s+)?TO\s+([\s\S]+?)(\s+WITH\s+(?:GRANT|ADMIN)\s+OPTION)?$/i.exec(s);
    if (!m) throw new Error("GRANT 문의 형식이 맞지 않습니다. GRANT 권한 ON 테이블 TO 사용자 [WITH GRANT OPTION]");
    simInit(db);
    const obj = objName(db, m[2] === undefined ? null : m[2]), privs = privList(db, m[1], obj), opt = m[4] ? 1 : 0, me = st.user;
    for (const to of commaList(m[3]).map(ident)) for (const p of privs) {
      const o = p.priv === "ROLE" ? p.role : (obj || "");
      if (!DBA.has(me) && !hasOpt(db, me, p.priv, o)) throw new Error(`${me}${eun(me)} ${o ? o + "의 " : ""}${p.priv === "ROLE" ? "역할" : p.priv + " 권한"}을 다른 사용자에게 줄 수 없습니다. (WITH GRANT OPTION 으로 받은 권한이 아닙니다)`);
      if (to === me) throw new Error("자기 자신에게는 권한을 줄 수 없습니다.");
      for (const c of p.cols) {
        const old = rowsOf(db, "SELECT rowid, opt FROM _grants WHERE grantor = ? AND grantee = ? AND priv = ? AND obj = ? AND col = ?", [me, to, p.priv, o, c]);
        if (old.length) db.exec("UPDATE _grants SET opt = ? WHERE rowid = ?", [Math.max(old[0][1], opt), old[0][0]]);
        else db.exec("INSERT INTO _grants VALUES (?, ?, ?, ?, ?, ?)", [me, to, p.priv, o, c, opt]);
      }
    }
  }
  // 회수는 PostgreSQL 방식: 그 사용자가 다른 사람에게 다시 준 권한이 있으면 CASCADE 없이는 회수하지 못한다
  function revoke(db, s, st) {
    const m = /^REVOKE\s+(GRANT\s+OPTION\s+FOR\s+)?([\s\S]+?)\s+(?:ON\s+(?:TABLE\s+)?(\S+)\s+)?FROM\s+([\s\S]+?)(?:\s+(CASCADE(?:\s+CONSTRAINTS)?|RESTRICT))?$/i.exec(s);
    if (!m) throw new Error("REVOKE 문의 형식이 맞지 않습니다. REVOKE [GRANT OPTION FOR] 권한 ON 테이블 FROM 사용자 [CASCADE]");
    simInit(db);
    const optOnly = !!m[1], obj = objName(db, m[3] === undefined ? null : m[3]), privs = privList(db, m[2], obj), cascade = /^CASCADE/i.test(m[5] || ""), me = st.user, plan = [];
    for (const from of commaList(m[4]).map(ident)) for (const p of privs) {
      const o = p.priv === "ROLE" ? p.role : (obj || "");
      let rows = rowsOf(db, "SELECT rowid, grantor, col, opt FROM _grants WHERE grantee = ? AND priv = ? AND obj = ?", [from, p.priv, o]);
      if (p.cols[0] !== "") rows = rows.filter(r => p.cols.includes(r[2]));
      if (!DBA.has(me)) rows = rows.filter(r => r[1] === me);
      if (optOnly) rows = rows.filter(r => r[3] === 1);
      if (!rows.length) { if (p.all) continue; throw new Error(`${from}에게 ${optOnly ? "재부여 권한(GRANT OPTION)과 함께 " : ""}준 ${o ? o + "의 " : ""}${p.priv === "ROLE" ? "역할" : p.priv + " 권한"}이 없습니다.`); }
      const ids = new Set(rows.map(r => r[0]));
      const keeps = rowsOf(db, "SELECT rowid FROM _grants WHERE grantee = ? AND priv = ? AND obj = ? AND opt = 1", [from, p.priv, o]).some(r => !ids.has(r[0]));
      const deps = keeps ? [] : rowsOf(db, "SELECT DISTINCT grantee FROM _grants WHERE grantor = ? AND priv = ? AND obj = ?", [from, p.priv, o]).map(r => r[0]);
      if (deps.length && !cascade) throw new Error(`${from}${eun(from)} 이 권한을 ${deps.join(", ")}에게 다시 주었습니다. 그 권한까지 함께 회수하려면 CASCADE 를 붙입니다.`);
      plan.push({ from, priv: p.priv, o, ids: [...ids], chain: deps.length > 0 });
    }
    const chain = (user, priv, o, seen) => {   // user 가 더는 재부여할 수 없으면 user 가 준 권한을 따라가며 지운다
      if (seen.has(user) || hasOpt(db, user, priv, o)) return; seen.add(user);
      const next = rowsOf(db, "SELECT DISTINCT grantee FROM _grants WHERE grantor = ? AND priv = ? AND obj = ?", [user, priv, o]).map(r => r[0]);
      db.exec("DELETE FROM _grants WHERE grantor = ? AND priv = ? AND obj = ?", [user, priv, o]);
      next.forEach(n => chain(n, priv, o, seen));
    };
    for (const x of plan) {
      for (const id of x.ids) db.exec(optOnly ? "UPDATE _grants SET opt = 0 WHERE rowid = ?" : "DELETE FROM _grants WHERE rowid = ?", [id]);
      if (x.chain) chain(x.from, x.priv, x.o, new Set());
    }
  }
  function dropTable(db, name, mode) {
    const hit = rowsOf(db, "SELECT name, type FROM sqlite_master WHERE type IN ('table','view') AND upper(name) = ?", [ident(name)]);
    if (!hit.length) throw new Error(`${ident(name)} 테이블이 없습니다.`);
    const t = hit[0][0], word = new RegExp("(^|[^\\w가-힣])" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "($|[^\\w가-힣])", "i");
    const refs = rowsOf(db, "SELECT m.name FROM sqlite_master m, pragma_foreign_key_list(m.name) f WHERE m.type = 'table' AND upper(f.\"table\") = upper(?) AND m.name <> ?", [t, t]).map(r => r[0]);
    const views = rowsOf(db, "SELECT name, sql FROM sqlite_master WHERE type = 'view' AND name <> ?", [t]).filter(r => word.test(String(r[1]).replace(/^[\s\S]*?\bAS\b/i, ""))).map(r => r[0]);
    if (mode === "RESTRICT" && (refs.length || views.length)) throw new Error(`${[...new Set(refs.concat(views))].join(", ")}이(가) ${t}을(를) 참조하고 있어 삭제할 수 없습니다. (RESTRICT)`);
    if (mode === "CASCADE") {   // 참조하는 뷰는 함께 지우고, 다른 테이블의 외래 키는 검사를 풀어 둔다
      views.forEach(v => db.exec(`DROP VIEW "${v}"`));
      const fk = rowsOf(db, "PRAGMA foreign_keys")[0][0];
      db.exec("PRAGMA foreign_keys = OFF"); db.exec(`DROP ${hit[0][1].toUpperCase()} "${t}"`); if (fk) db.exec("PRAGMA foreign_keys = ON");
    } else db.exec(`DROP ${hit[0][1].toUpperCase()} "${t}"`);
  }
  function one(db, s, st) {
    let m;
    const begin = () => { if (st.tcl && !st.inTx) { db.exec("BEGIN"); st.inTx = true; } };
    if ((m = /^CONN(?:ECT)?\s+(\S+)$/i.exec(s))) { st.user = ident(m[1].split("/")[0]); return []; }
    if (/^(START\s+TRANSACTION|BEGIN(\s+(TRANSACTION|WORK))?)$/i.test(s)) { if (!st.inTx) { db.exec("BEGIN"); st.inTx = true; } return []; }
    if (/^COMMIT(\s+WORK)?$/i.test(s)) { if (st.inTx) { db.exec("COMMIT"); st.inTx = false; } return []; }
    if (/^ROLLBACK(\s+WORK)?$/i.test(s)) { if (st.inTx) { db.exec("ROLLBACK"); st.inTx = false; } return []; }
    if (/^(SAVEPOINT|ROLLBACK\s+TO|RELEASE)\b/i.test(s)) { begin(); return db.exec(s); }
    begin();
    if (/^GRANT\b/i.test(s)) { grant(db, s, st); return []; }
    if (/^REVOKE\b/i.test(s)) { revoke(db, s, st); return []; }
    if ((m = /^SHOW\s+GRANTS(?:\s+FOR\s+(\S+))?$/i.exec(s))) { simInit(db);
      return db.exec("SELECT grantee AS 사용자, priv AS 권한, obj AS 대상, col AS 열, CASE opt WHEN 1 THEN 'YES' ELSE 'NO' END AS 재부여, grantor AS 부여자 FROM _grants"
        + (m[1] ? " WHERE grantee = ?" : "") + " ORDER BY grantee, obj, priv, col, grantor", m[1] ? [ident(m[1])] : []); }
    if ((m = /^CREATE\s+(USER|ROLE)\s+(?:IF\s+NOT\s+EXISTS\s+)?(\S+)/i.exec(s))) { simInit(db); db.exec(`INSERT OR IGNORE INTO ${/USER/i.test(m[1]) ? "_users" : "_roles"} VALUES (?)`, [ident(m[2])]); return []; }
    if ((m = /^DROP\s+(USER|ROLE)\s+(?:IF\s+EXISTS\s+)?(\S+)/i.exec(s))) { simInit(db); const n = ident(m[2]);
      db.exec(`DELETE FROM ${/USER/i.test(m[1]) ? "_users" : "_roles"} WHERE name = ?`, [n]); db.exec("DELETE FROM _grants WHERE grantee = ? OR grantor = ? OR (priv = 'ROLE' AND obj = ?)", [n, n, n]); return []; }
    // SQLite 가 받지 않는 꼴을 받는 꼴로: 뷰의 WITH CHECK OPTION(검사는 하지 않는다), TRUNCATE, ALTER TABLE 표 ADD (열 정의)
    if (/^CREATE\b[^(]*\bVIEW\b/i.test(s)) s = s.replace(/\s+WITH\s+(?:CASCADED\s+|LOCAL\s+)?CHECK\s+OPTION\s*$/i, "");
    if ((m = /^TRUNCATE\s+TABLE\s+(\S+)$/i.exec(s))) return db.exec(`DELETE FROM ${m[1]}`);
    if ((m = /^ALTER\s+TABLE\s+(\S+)\s+ADD\s*\(([\s\S]*)\)$/i.exec(s))) return db.exec(`ALTER TABLE ${m[1]} ADD COLUMN ${m[2]}`);
    if ((m = /^CREATE\s+OR\s+REPLACE\s+VIEW\s+([^\s(]+)/i.exec(s))) { db.exec(`DROP VIEW IF EXISTS ${m[1]}`); return db.exec(s.replace(/\bOR\s+REPLACE\s+/i, "")); }
    if ((m = /^DROP\s+(?:TABLE|VIEW)\s+(?:IF\s+EXISTS\s+)?(\S+)\s+(CASCADE|RESTRICT)(?:\s+CONSTRAINTS)?$/i.exec(s))) { dropTable(db, m[1], m[2].toUpperCase()); return []; }
    return db.exec(s);
  }
  function execAll(db, sql, st) {
    const plain = plainOf(sql);
    if (!NEEDS.test(plain)) return db.exec(sql);
    st.tcl = st.tcl || /\b(COMMIT|ROLLBACK|SAVEPOINT)\b/i.test(plain);
    let res = [];
    for (const s of statements(sql)) res = res.concat(one(db, s, st) || []);
    return res;
  }
  // 한 번 실행: 표 만들기(setup) → 쿼리 실행 → 마지막 SELECT 결과
  function run(SQL, setup, query) {
    const db = new SQL.Database(), st = { user: "ADMIN", inTx: false, tcl: false };
    try {
      // MySQL 의 AUTO_INCREMENT 는 SQLite 문법으로 바꾼다
      register(db); execAll(db, setup.replace(/\bINT(?:EGER)?\s+PRIMARY\s+KEY\s+AUTO_INCREMENT\b/gi, "INTEGER PRIMARY KEY AUTOINCREMENT").replace(/\bAUTO_INCREMENT\b/gi, ""), st);
      if (st.inTx) { db.exec("COMMIT"); st.inTx = false; }
      st.tcl = false;
      const q = prepare(query);
      let res;
      try { res = execAll(db, q, st); }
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
