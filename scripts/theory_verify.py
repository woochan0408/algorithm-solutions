#!/usr/bin/env python3
"""코드 출력 문제 검증.

사용법: python3 scripts/theory_verify.py practice/theory/ipe/extra-code.json [ID ...]

각 문제의 prompt에서 ```c / ```java 코드 블록을 꺼내 임시 폴더에서 컴파일·실행하고,
표준 출력이 accepted[0]과 같은지(끝의 공백·줄바꿈만 무시) 검사한다.
C는 clang -std=c11 -Wall, Java는 javac/java(public class Main, Main.java).
경고가 나오면 함께 찍는다. 하나라도 실패하면 1로 끝난다.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOCK = re.compile(r"```(c|java)\n(.*?)```", re.S)


def norm(s):
    return "\n".join(line.rstrip() for line in s.rstrip().split("\n"))


def run(lang, code, work):
    work.mkdir(parents=True, exist_ok=True)
    if lang == "c":
        src = work / "main.c"
        src.write_text(code)
        exe = work / "a.out"
        cp = subprocess.run(["clang", "-std=c11", "-Wall", "-o", str(exe), str(src)],
                            capture_output=True, text=True)
        if cp.returncode:
            return None, "컴파일 실패:\n" + cp.stderr
        warn = cp.stderr.strip()
        rp = subprocess.run([str(exe)], capture_output=True, text=True, timeout=10)
    else:
        src = work / "Main.java"
        src.write_text(code)
        cp = subprocess.run(["javac", "-Xlint:all", "-d", str(work), str(src)],
                            capture_output=True, text=True)
        if cp.returncode:
            return None, "컴파일 실패:\n" + cp.stderr
        warn = cp.stderr.strip()
        rp = subprocess.run(["java", "-cp", str(work), "Main"],
                            capture_output=True, text=True, timeout=20)
    return rp.stdout, warn


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    items = json.loads(Path(sys.argv[1]).read_text())
    only = set(sys.argv[2:])
    ok = fail = 0
    with tempfile.TemporaryDirectory() as tmp:
        for q in items:
            if only and q["id"] not in only:
                continue
            m = BLOCK.search(q["prompt"])
            if not m:
                print(f"실패 {q['id']}: 코드 블록 없음")
                fail += 1
                continue
            out, warn = run(m.group(1), m.group(2), Path(tmp) / q["id"])
            if out is None:
                print(f"실패 {q['id']}: {warn}")
                fail += 1
                continue
            want = q["accepted"][0]
            if norm(out) == norm(want) and norm(q["answer"]) == norm(want):
                ok += 1
                print(f"통과 {q['id']}" + (f"  (경고: {warn.splitlines()[0]})" if warn else ""))
            else:
                fail += 1
                print(f"실패 {q['id']}: 기대 {want!r} / 실제 {out!r}")
    print(f"\n{ok}개 통과, {fail}개 실패")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
