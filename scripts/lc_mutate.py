#!/usr/bin/env python3
"""리트코드 연습 문제의 테스트가 얼마나 촘촘한지 재는 변형 검사.

    python3 scripts/lc_mutate.py            전체
    python3 scripts/lc_mutate.py 15 146     고른 문제만
    python3 scripts/lc_mutate.py --check 15 lc_build.py --check 로 검증한 문제를 검사 (제작 중에 쓴다)

정답 풀이를 한 군데씩 일부러 망가뜨린 풀이(변형)를 만들어 테스트에 넣어 본다.
    <  ↔ <=,  >  ↔ >=,  == ↔ !=,  and ↔ or,  + ↔ -,  정수 상수 ±1,  not 제거
테스트가 변형을 걸러내면(오답·에러·시간 초과) 그 경계는 검증된 것이다.
모든 테스트를 통과한 변형은 "살아남은 변형"으로 출력한다. 둘 중 하나다.
    - 고쳐도 결과가 같은 변형 (예: 어차피 걸리지 않는 조건) → 무시
    - 그 경계를 찌르는 입력이 없음 → hidden()에 입력을 추가
먼저 scripts/lc_build.py 를 돌려 private/lc/out/p/<번호>.json 이 있어야 한다.
"""
import ast
import copy
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "private/lc/out/p"

RUNNER = r"""
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("h", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
job = json.load(sys.stdin)
out = json.loads(getattr(m, "__run")(job["code"], json.dumps(job["cases"]), json.dumps(job["judge"])))
ok = "error" not in out and all(r.get("ok") for r in out["results"])
print("survived" if ok else "killed")
"""

CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add}


def mutants(code):
    """(설명, 바뀐 코드) 를 차례로 만든다. 한 번에 한 군데만 바꾼다."""
    tree = ast.parse(code)
    nodes = list(ast.walk(tree))
    lines = code.splitlines()
    seen = set()

    def emit(i, change, what):
        t = copy.deepcopy(tree)
        n = list(ast.walk(t))[i]
        change(n)
        try:
            src = ast.unparse(ast.fix_missing_locations(t))
        except Exception:
            return None
        if src in seen:
            return None
        seen.add(src)
        ln = getattr(nodes[i], "lineno", 0)
        return (f"{ln}행 {what}: {lines[ln - 1].strip() if ln else ''}", src)

    for i, n in enumerate(nodes):
        made = []
        if isinstance(n, ast.Compare):
            for k, op in enumerate(n.ops):
                if type(op) in CMP:
                    new = CMP[type(op)]
                    made.append(emit(i, lambda x, k=k, new=new: x.ops.__setitem__(k, new()),
                                     f"{type(op).__name__}→{new.__name__}"))
        elif isinstance(n, ast.BoolOp):
            new = ast.Or if isinstance(n.op, ast.And) else ast.And
            made.append(emit(i, lambda x, new=new: setattr(x, "op", new()), f"{type(n.op).__name__}→{new.__name__}"))
        elif isinstance(n, (ast.BinOp, ast.AugAssign)) and type(n.op) in BIN:
            new = BIN[type(n.op)]
            made.append(emit(i, lambda x, new=new: setattr(x, "op", new()), f"{type(n.op).__name__}→{new.__name__}"))
        elif isinstance(n, ast.Constant) and type(n.value) is int and -2 <= n.value <= 2:
            for d in (1, -1):
                made.append(emit(i, lambda x, d=d: setattr(x, "value", x.value + d), f"{n.value}→{n.value + d}"))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            made.append(emit(i, lambda x: x.__dict__.update(copy.deepcopy(x.operand).__dict__) or setattr(x, "__class__", type(n.operand)), "not 제거"))
        for m in made:
            if m:
                yield m


def run_one(job, timeout):
    try:
        r = subprocess.run([sys.executable, "-c", RUNNER, str(ROOT / "practice/harness.py")], input=json.dumps(job),
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() == "survived"
    except subprocess.TimeoutExpired:
        return False


def main():
    check = "--check" in sys.argv      # lc_build.py --check 가 만든 파일로 검사한다 (결과 파일은 쓰지 않는다)
    only = {int(x) for x in sys.argv[1:] if x != "--check"}
    files = sorted(((ROOT / "private/lc/check/p") if check else OUT).glob("*.json"), key=lambda f: int(f.stem))
    total = alive = 0
    report = []
    for f in files:
        pid = int(f.stem)
        if only and pid not in only:
            continue
        p = json.loads(f.read_text(encoding="utf-8"))
        cases, judge = p["examples"] + p["hidden"], p["judge"]
        base = {"cases": cases, "judge": judge}
        try:
            ms = list(mutants(p["solution"]))
        except SyntaxError:
            continue
        # 큰 입력 때문에 변형 하나에 오래 걸리지 않게, 먼저 작은 테스트로 걸러 보고 남은 것만 전체로 돌린다
        small = sorted(cases, key=lambda c: len(json.dumps(c["args"])))[: max(20, len(cases) * 2 // 3)]
        with ThreadPoolExecutor(8) as ex:
            first = list(ex.map(lambda m: run_one({"code": m[1], "cases": small, "judge": judge}, 10), ms))
            rest = [m for m, s in zip(ms, first) if s]
            second = list(ex.map(lambda m: run_one({"code": m[1], **base}, 30), rest))
        survivors = [m[0] for m, s in zip(rest, second) if s]
        total += len(ms)
        alive += len(survivors)
        print(f"p{pid:04d} {p['title']}: 변형 {len(ms)} · 살아남음 {len(survivors)}", flush=True)
        for s in survivors:
            print(f"      {s}")
        report.append({"id": pid, "mutants": len(ms), "survivors": survivors})
    if not check:
        (ROOT / "private/lc/mutation.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"합계: 변형 {total} · 걸러냄 {total - alive} · 살아남음 {alive}" + (f" ({100 * (total - alive) / total:.1f}% 걸러냄)" if total else ""))


if __name__ == "__main__":
    main()
