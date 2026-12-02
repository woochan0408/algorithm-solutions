// 브라우저 안에서 SQL 을 실행하는 워커 (sql.js = SQLite). 시간 초과면 메인 쪽에서 워커를 종료한다.
const BASE = "https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/";
importScripts(BASE + "sql-wasm.js", "sqlcompat.js");
const ready = initSqlJs({ locateFile: f => BASE + f }).then(S => { postMessage({ type: "ready" }); return S; });
onmessage = async e => {
  const { id, setup, query } = e.data;
  try {
    const SQL = await ready;
    postMessage({ type: "result", id, data: sqlCompat.run(SQL, setup, query) });
  } catch (err) {
    postMessage({ type: "result", id, data: { error: String(err && err.message || err) } });
  }
};
