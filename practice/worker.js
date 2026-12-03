// 브라우저 안에서 파이썬을 실행하는 워커.
// 메인 화면이 멈추지 않도록 별도 스레드에서 돌리고, 시간 초과면 메인 쪽에서 워커를 통째로 종료한다.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js");

// 채점 하니스는 harness.py 한 파일에 있다 (scripts/lc_build.py 도 같은 파일로 정답을 검증한다).

let pyodide = null;
const ready = (async () => {
  const [py, src] = await Promise.all([loadPyodide(), fetch("harness.py").then((r) => r.text())]);
  pyodide = py;
  pyodide.runPython(src);
  postMessage({ type: "ready" });
})();

onmessage = async (e) => {
  await ready;
  const { id, code, cases, judge } = e.data;
  try {
    const run = pyodide.globals.get("__run");
    const out = run(code, JSON.stringify(cases), JSON.stringify(judge || {}));
    run.destroy();
    postMessage({ type: "result", id, data: JSON.parse(out) });
  } catch (err) {
    postMessage({ type: "result", id, data: { error: String(err) } });
  }
};
