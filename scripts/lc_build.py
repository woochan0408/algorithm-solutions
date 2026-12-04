#!/usr/bin/env python3
"""리트코드 연습 문제 만들기.

    python3 scripts/lc_build.py            전체
    python3 scripts/lc_build.py 1 15 146   고른 문제만 검증 (목록과 암호화는 항상 전체)
    python3 scripts/lc_build.py --built-only 15   고른 문제와 이미 검증한 문제만. 만드는 중인 파일이 섞여 있을 때 쓴다.
    python3 scripts/lc_build.py --check 1 15   고른 문제를 검증만 한다. 목록·암호화 파일을 건드리지 않아 여러 개를 동시에 돌려도 된다.

원본은 private/lc/ (공개 저장소에 올리지 않는다).
    lists.json           기업별 목록 (문제 번호·난이도·정답률·기업별 빈도). 빈도·기업 태그는 scripts/lc_meta.py 가 채운다
    problems/p0001.py    문제 하나: 번역문, 정답 풀이, 무식한 풀이, 테스트 생성기
    password.txt         페이지에서 입력하는 비밀번호
결과는 practice/lc/ 에 암호화된 파일로 쓴다. 이것만 저장소에 올라간다.

문제 파일이 정의하는 것
    ID, TITLE, TOPICS, PARAMS, TEMPLATE, DESCRIPTION, EDITORIAL, SOLUTION
    EXAMPLES = [(args, expected), ...]   리트코드 문제에 적힌 예시와 답 그대로
    hidden(rng) -> [args, ...]           숨은 테스트 입력
    JUDGE (선택)                         채점 방식. practice/harness.py 머리말 참고
    BRUTE (선택) + small(rng)            느리지만 뻔한 풀이. 작은 입력에서 정답 풀이와 대조한다.
    WRONG (선택) = [(이름, 코드), ...]   흔한 오답 풀이. 테스트가 하나 이상 걸러내는지 확인한다.

검증 순서
    1. 정답 풀이가 리트코드 예시를 모두 맞히는지
    2. 정답 풀이로 숨은 테스트의 기대값을 계산
    3. 무식한 풀이가 예시와 작은 입력에서 같은 판정을 받는지
    4. 정답 풀이를 채점기에 그대로 제출했을 때 전부 통과하는지, 시간은 얼마나 걸리는지
"""
import gzip
import importlib.util
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "private/lc"
PLAIN = SRC / "out"
OUT = ROOT / "practice/lc"

# 파이썬 문제가 아닌 것. SQL 은 문제 파일(KIND = "sql")을 만들면 페이지에서 풀 수 있고, 나머지는 리트코드에서 바로 푼다
OTHER = {
    "SQL": {175, 176, 177, 178, 180, 181, 182, 183, 184, 185, 196, 197, 262, 511, 550, 570, 577, 584, 585, 586,
            595, 601, 602, 610, 619, 620, 1045, 1068, 1141, 1148, 1158, 1164, 1174, 1193, 1204, 1211, 1251,
            1280, 1321, 1341, 1378, 1517, 1527, 1581, 1633, 1661, 1683, 1741, 1757, 1789, 1795, 1907, 1934,
            1978, 2356, 3657},
    "JS": {2618, 2619, 2620, 2626, 2667},
    "Shell": {193, 195},
    "Pandas": {2877, 2880, 2881, 2891},
}
SLOW_SEC = 4.0          # 정답 풀이가 이보다 오래 걸리면 경고 (브라우저의 파이썬은 서너 배 느리다)
BIG_BYTES = 400_000     # 압축한 문제 파일이 이보다 크면 경고


def load_harness():
    spec = importlib.util.spec_from_file_location("lc_harness", ROOT / "practice/harness.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "__run")


RUN = load_harness()


def run(code, cases, judge, compute=False):
    out = json.loads(RUN(code, json.dumps(cases), json.dumps(judge), compute))
    if "error" in out:
        raise SystemExit("풀이 코드 실행 에러:\n" + out["error"])
    return out["results"]


def fail(pid, msg):
    raise SystemExit(f"::error::p{pid:04d}: {msg}")


def _has_unsafe_int(x):
    """JS 가 정확히 다루지 못하는 정수(절댓값 2^53 이상)가 들어 있는지."""
    if isinstance(x, bool):
        return False
    if isinstance(x, int):
        return abs(x) >= 2 ** 53
    if isinstance(x, dict):
        return any(_has_unsafe_int(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_unsafe_int(v) for v in x)
    return False


def sql_run(jobs):
    r = subprocess.run(["node", str(ROOT / "scripts/lc_sqlrun.mjs")], input=json.dumps(jobs), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("SQL 실행기 오류 (private/lc/sqltool 에 sql.js 가 설치되어 있는지 확인):\n" + r.stderr[-800:])
    return json.loads(r.stdout)


def _sql_norm(v):
    """페이지의 sqlNorm 과 같은 규칙: NULL, 앞뒤 공백 제거, 숫자는 값으로 비교."""
    if v is None:
        return "NULL"
    t = str(v).strip()
    try:
        x = float(t)
        if x != x or x in (float("inf"), float("-inf")):
            return t
        x = round(x, 6)
        return str(int(x)) if x == int(x) else repr(x)
    except ValueError:
        return t


def _sql_same(exp, got, ordered):
    if "error" in got:
        return False
    a = [[_sql_norm(v) for v in r] for r in exp["rows"]]
    b = [[_sql_norm(v) for v in r] for r in got["rows"]]
    if got.get("empty"):
        return not a
    if len(exp["columns"]) != len(got["columns"]):
        return False
    return a == b if ordered else sorted(a) == sorted(b)


def build_sql(m, path: Path, meta: dict, write: bool) -> dict:
    """SQL 문제 (KIND = "sql"). 문제 파일이 정의하는 것:
        SETUP      리트코드 예시의 표를 만드는 코드 (CREATE · INSERT)
        EXPECTED   (컬럼 이름들, 행들) 리트코드 예시의 답 그대로
        ORDERED    True 면 행 순서까지 비교 (문제가 정렬을 요구할 때). 기본 False
        TESTS      [표 만드는 코드, …] 숨은 데이터. 기대 결과는 정답 쿼리로 계산한다
        SOLUTION   정답 쿼리 (MySQL 문법)
        WRONG      [(이름, 쿼리), …] 흔한 오답. 데이터가 하나 이상 걸러내야 한다
        AFTER      (선택) 제출한 문장 뒤에 이어 실행할 SELECT. DELETE·UPDATE 문제에서 결과를 확인할 때 쓴다
    """
    pid = m.ID
    ordered = bool(getattr(m, "ORDERED", False))
    after = getattr(m, "AFTER", "")
    full = lambda q: (q.strip().rstrip(";") + ";\n" + after) if after else q
    setups = [m.SETUP.strip()] + [t.strip() for t in getattr(m, "TESTS", [])]
    t0 = time.perf_counter()
    res = sql_run([{"setup": s, "query": full(m.SOLUTION)} for s in setups])
    took = time.perf_counter() - t0
    for i, r in enumerate(res):
        if "error" in r:
            fail(pid, f"정답 쿼리가 데이터 {i + 1}에서 에러: {r['error']}")
    example = {"columns": list(m.EXPECTED[0]), "rows": json.loads(json.dumps([list(r) for r in m.EXPECTED[1]]))}
    if not _sql_same(example, res[0], ordered):
        fail(pid, f"정답 쿼리가 예시를 틀림: 기대 {example['rows']!r}, 결과 {res[0].get('rows')!r}")
    if not res[0].get("empty") and [c.lower() for c in res[0]["columns"]] != [c.lower() for c in example["columns"]]:
        fail(pid, f"정답 쿼리의 컬럼 이름이 예시와 다름: {res[0]['columns']} / {example['columns']}")
    tests = [{"setup": setups[0], "expected": example}]
    for s, r in zip(setups[1:], res[1:]):
        tests.append({"setup": s, "expected": {"columns": example["columns"], "rows": [] if r.get("empty") else r["rows"]}})
    if len(tests) < 4:
        fail(pid, "숨은 데이터(TESTS)가 3개 이상 필요함")
    wrong_n = 0
    for name, q in getattr(m, "WRONG", []):
        wrong_n += 1
        got = sql_run([{"setup": t["setup"], "query": full(q)} for t in tests])
        if all(_sql_same(t["expected"], g, ordered) for t, g in zip(tests, got)):
            fail(pid, f"오답 쿼리 '{name}'가 모든 데이터를 통과함. 이 오답을 잡는 데이터를 넣어야 함")
    if wrong_n < 2:
        fail(pid, "오답 쿼리(WRONG)가 2개 이상 필요함")
    data = {
        "id": f"lc-{pid}", "num": pid, "kind": "sql", "title": m.TITLE, "en": meta["title"], "slug": meta["slug"],
        "diff": meta["diff"], "topics": m.TOPICS, "template": getattr(m, "TEMPLATE", "-- 코드를 입력하세요\nSELECT \n"),
        "description": m.DESCRIPTION.strip(), "editorial": m.EDITORIAL.strip(), "solution": m.SOLUTION.strip() + "\n",
        "ordered": ordered, "after": after, "tests": tests,
    }
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    print(f"p{pid:04d} {m.TITLE}: SQL · 데이터 {len(tests)} · 오답 {wrong_n} · {took:.2f}초 · {len(raw) // 1000}KB")
    dest = (PLAIN if write else SRC / "check") / "p"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"{pid}.json").write_bytes(raw)
    return {"title": m.TITLE, "topics": m.TOPICS}


def build_problem(path: Path, meta: dict, write: bool = True) -> dict:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    pid = m.ID
    if getattr(m, "KIND", "") == "sql":
        return build_sql(m, path, meta, write)
    judge = getattr(m, "JUDGE", {})
    rng = random.Random(pid)

    examples = [{"args": json.loads(json.dumps(a)), "expected": json.loads(json.dumps(e))} for a, e in m.EXAMPLES]
    res = run(m.SOLUTION, examples, judge)
    for i, r in enumerate(res):
        if not r.get("ok"):
            fail(pid, f"정답 풀이가 예시 {i + 1}을 틀림: 기대 {examples[i]['expected']!r}, 결과 {r.get('got', r.get('error'))!r}")

    small = [json.loads(json.dumps(a)) for a in (m.small(rng) if hasattr(m, "small") else [])]
    big = [json.loads(json.dumps(a)) for a in m.hidden(rng)]
    seen, args_list = set(), []
    for a in small + big:
        k = json.dumps(a)
        if k not in seen:
            seen.add(k)
            args_list.append(a)
    computed = run(m.SOLUTION, [{"args": a} for a in args_list], judge, compute=True)
    for a, r in zip(args_list, computed):
        if "error" in r:
            fail(pid, f"정답 풀이가 숨은 테스트에서 에러: {r['error']}\n입력 {json.dumps(a)[:300]}")
    hidden = [{"args": a, "expected": r["got"]} for a, r in zip(args_list, computed)]
    if _has_unsafe_int(examples) or _has_unsafe_int(hidden):
        fail(pid, "입력이나 답에 2^53 을 넘는 정수가 있음. 브라우저(JS)에서 값이 깨지므로 테스트를 줄여야 함")

    brute_n = 0
    if hasattr(m, "BRUTE"):
        small_keys = {json.dumps(a) for a in small}
        cases = examples + [h for h in hidden if json.dumps(h["args"]) in small_keys]
        brute_n = len(cases)
        for c, r in zip(cases, run(m.BRUTE, cases, judge)):
            if not r.get("ok"):
                fail(pid, f"무식한 풀이와 정답 풀이가 다름: 입력 {json.dumps(c['args'])[:300]}, "
                          f"정답 풀이 {json.dumps(c['expected'])[:200]}, 무식한 풀이 {json.dumps(r.get('got', r.get('error')))[:200]}")

    t0 = time.perf_counter()
    self_check = run(m.SOLUTION, examples + hidden, judge)
    took = time.perf_counter() - t0
    for c, r in zip(examples + hidden, self_check):
        if not r.get("ok"):
            fail(pid, f"정답 풀이를 채점기에 넣었더니 오답 처리됨: 입력 {json.dumps(c['args'])[:300]}")

    wrong_n = 0
    for name, code in getattr(m, "WRONG", []):
        wrong_n += 1
        if all(r.get("ok") for r in run(code, examples + hidden, judge)):
            fail(pid, f"오답 풀이 '{name}'가 모든 테스트를 통과함. 이 오답을 잡는 입력을 넣어야 함")

    data = {
        "id": f"lc-{pid}", "num": pid, "title": m.TITLE, "en": meta["title"], "slug": meta["slug"],
        "diff": meta["diff"], "topics": m.TOPICS, "params": m.PARAMS, "template": m.TEMPLATE,
        "description": m.DESCRIPTION.strip(), "editorial": m.EDITORIAL.strip(), "solution": m.SOLUTION.strip() + "\n",
        "judge": judge, "examples": examples, "hidden": hidden,
    }
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    size = len(gzip.compress(raw, mtime=0))
    warn = []
    if took > SLOW_SEC:
        warn.append(f"정답 풀이 {took:.1f}초 (느림)")
    if size > BIG_BYTES:
        warn.append(f"파일 {size // 1000}KB (큼)")
    if not hasattr(m, "BRUTE"):
        warn.append("무식한 풀이 없음")
    print(f"p{pid:04d} {m.TITLE}: 예시 {len(examples)} · 숨은 테스트 {len(hidden)} · 대조 {brute_n} · 오답 {wrong_n} · "
          f"{took:.2f}초 · {size // 1000}KB" + (" · ⚠ " + ", ".join(warn) if warn else ""))
    dest = (PLAIN if write else SRC / "check") / "p"      # --check 는 따로 둔다 (lc_mutate.py --check 가 읽는다)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"{pid}.json").write_bytes(raw)
    return {"title": m.TITLE, "topics": m.TOPICS}


def main():
    check = "--check" in sys.argv
    built_only = "--built-only" in sys.argv     # 아직 검증한 적 없는 문제 파일은 건너뛴다 (다른 작업자가 쓰는 중일 수 있다)
    only = {int(x) for x in sys.argv[1:] if not x.startswith("--")}
    lists = json.loads((SRC / "lists.json").read_text(encoding="utf-8"))
    metas = {p["id"]: p for p in lists["problems"]}
    if check:
        for pid in sorted(only):
            build_problem(SRC / "problems" / f"p{pid:04d}.py", metas[pid], write=False)
        return
    built_path = SRC / "built.json"     # 이미 검증한 문제의 요약 (고른 문제만 다시 만들 때 쓴다)
    built = json.loads(built_path.read_text(encoding="utf-8")) if built_path.exists() else {}
    files = sorted((SRC / "problems").glob("p*.py"))
    for f in files:
        pid = int(f.stem[1:])
        if pid not in metas:
            fail(pid, "lists.json 에 없는 문제 번호")
        if only and pid not in only and str(pid) in built and (PLAIN / "p" / f"{pid}.json").exists():
            continue
        if built_only and pid not in only and str(pid) not in built:
            continue
        built[str(pid)] = build_problem(f, metas[pid])
    have = {int(f.stem[1:]) for f in files}
    built = {k: v for k, v in built.items() if int(k) in have}
    built_path.write_text(json.dumps(built, ensure_ascii=False, indent=1), encoding="utf-8")
    for stale in (PLAIN / "p").glob("*.json"):
        if int(stale.stem) not in have:
            stale.unlink()

    other = {i: k for k, ids in OTHER.items() for i in ids}
    index = []
    for p in lists["problems"]:
        b = built.get(str(p["id"]))
        en = p["title"] or p["slug"].replace("-", " ").title()      # 제목을 아직 못 읽은 문제는 주소 이름으로 대신한다
        e = {"n": p["id"], "slug": p["slug"], "en": en, "d": p["diff"], "ac": p["ac"], "rank": p["rank"]}
        for k in ("rank6", "rank1"):        # 6개월·30일 목록의 순위
            if p.get(k):
                e[k] = p[k]
        if b:
            e["ko"], e["topics"], e["ready"] = b["title"], b["topics"], True
        if p["id"] in other:
            e["other"] = other[p["id"]]
        if p.get("freq"):       # 기간별·기업별 [빈도, 순위 변화, 급상승, 새로 들어옴] (scripts/lc_meta.py)
            e["fq"] = p["freq"]
        if p.get("paid"):
            e["paid"] = 1
        if p.get("tags"):       # 문제를 낸 기업 수 [최근 3개월, 3~6개월, 그 이전]
            e["co"] = p["tags"]
        if p.get("sim"):        # 비슷한 문제 번호
            e["sim"] = p["sim"]
        for k in ("tc", "gf", "plans", "lvl"):     # 출제 횟수 합, 전체 기업 기준 빈도, 학습 묶음, 리트코드가 붙인 수준
            if p.get(k):
                e[k] = p[k]
        index.append(e)
    (PLAIN / "index.json").write_text(json.dumps({
        "fetched": lists["fetched"], "window": lists["window"], "companies": lists["companies"], "problems": index,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    subprocess.run(["node", str(ROOT / "scripts/lc_encrypt.mjs"), str(PLAIN), str(OUT), str(SRC / "password.txt")], check=True)
    print(f"목록 {len(index)}문제 · 풀 수 있는 문제 {len(built)}개 → {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
