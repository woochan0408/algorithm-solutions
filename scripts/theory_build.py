#!/usr/bin/env python3
"""이론 탭(정보처리기사·반도체·리눅스 …)의 문제를 읽고 형식을 검사한다. scripts/theory_lock.py 와 build.py 가 쓴다.

과목 하나 = private/theory/<과목 id>/  (없으면 practice/theory/<과목 id>/)
  subject.json      과목 이름·단원·모의고사 구성
  questions.json    문제 배열 (questions-<묶음>.json · extra*.json 도 같은 형식으로 함께 읽는다)
  overrides/*.json  {문제 id: {explanation, wrong_tip, mnemonic, hints, rubric, accepted}} — 해설을 고쳐 쓴 것
  books/            개념서 (index.json, <책>.json, assets/)

문제 유형: short(단답) · calc(계산) · output(코드·SQL 결과) · essay(서술) · interview(면접) · mcq(객관식)
          task(실습 과제·손코딩: answer·rubric 필수, check·lang 선택) · code(자작 문제를 풀이 화면에서 풀어 채점 — 파이썬 구현 · C/Java 코드 읽기 · SQL 실습(sql-…): practice 필수, interview 선택)
  mcq 의 correct 가 배열이면 여러 개 고르기다(보기 4~6개, 전부 맞아야 정답).
책(과목)의 약속은 private/theory/BOOKS.md. 문제가 아직 없는 책(쪽만 먼저 쓴 책)도 그대로 지나간다.
혼자 돌리면 검사만 한다:  python3 scripts/theory_build.py
시험용 책은 THEORY_EXTRA_ROOT=<폴더> 로 더 읽힌다(<폴더>/<책 id>/subject.json. 저장소 안의 책이 먼저다).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOTS = [ROOT / "private/theory", ROOT / "practice/theory"]   # 앞의 것이 먼저
if os.environ.get("THEORY_EXTRA_ROOT"):
    ROOTS.append(Path(os.environ["THEORY_EXTRA_ROOT"]))
TYPES = {"short", "calc", "output", "essay", "interview", "mcq", "task", "code"}
try:
    SQL_IDS = {x["id"] for x in json.loads((ROOT / "practice/sql/index.json").read_text(encoding="utf-8"))}
except (OSError, ValueError):
    SQL_IDS = set()
AUTO = {"short", "calc", "output"}          # 허용 답과 견주어 바로 채점
WRITTEN = {"essay", "interview"}            # 채점 기준으로 판정


def check_mcq(q: dict) -> str | None:
    """객관식의 choices·correct 를 본다. 문제가 있으면 그 까닭을 돌려준다."""
    ch, c = q.get("choices"), q.get("correct")
    if not (isinstance(ch, list) and ch and all(isinstance(x, str) and x.strip() for x in ch)):
        return "객관식은 choices(보기 글 목록)가 필요합니다"
    if isinstance(c, bool):
        return "correct 는 보기 번호(0부터)나 번호 배열이어야 합니다"
    if isinstance(c, int):
        return None if 0 <= c < len(ch) else f"correct {c} 가 보기 범위(0~{len(ch) - 1})를 벗어났습니다"
    if isinstance(c, list):
        if not c:
            return "여러 개 고르기의 correct 배열이 비었습니다"
        if not all(isinstance(x, int) and not isinstance(x, bool) and 0 <= x < len(ch) for x in c):
            return f"correct 배열에 보기 범위(0~{len(ch) - 1})를 벗어난 값이 있습니다"
        if len(set(c)) != len(c):
            return "correct 배열에 같은 번호가 두 번 있습니다"
        if not 4 <= len(ch) <= 6:
            return f"여러 개 고르기의 보기는 4~6개여야 합니다(지금 {len(ch)}개)"
        if len(c) >= len(ch):
            return "보기를 전부 고르는 문제는 만들 수 없습니다"
        return None
    return "객관식은 choices 와 correct(번호 또는 번호 배열)가 필요합니다"


def load_subject(d: Path, errors: list, warns: list | None = None):
    warns = warns if warns is not None else []
    subject = json.loads((d / "subject.json").read_text(encoding="utf-8"))
    sid = subject.setdefault("id", d.name)
    qs = []
    first = d / "questions.json"                            # questions.json → questions-<묶음>.json → extra*.json 순으로 읽는다
    for f in [first, *sorted(x for x in d.glob("questions*.json") if x != first), *sorted(d.glob("extra*.json"))]:
        if f.exists():
            qs += json.loads(f.read_text(encoding="utf-8"))
    over = {}
    for f in sorted((d / "overrides").glob("*.json")) if (d / "overrides").exists() else []:
        over.update(json.loads(f.read_text(encoding="utf-8")))
    units = {u["id"] for u in subject.get("units", [])}
    seen = set()
    for q in qs:
        where = f"{sid}/{q.get('id')}"
        if not q.get("id"):
            errors.append(f"{sid}: id 가 없는 문제가 있습니다 ({str(q.get('prompt'))[:30]!r})")
            continue
        if q.get("id") in seen:
            errors.append(f"{where}: 문제 id 가 겹칩니다")
        seen.add(q.get("id"))
        o = over.get(q["id"])
        if o:
            for k in ("explanation", "wrong_tip", "mnemonic", "hints", "rubric"):
                if o.get(k):
                    q[k] = o[k]
            for a in o.get("accepted") or []:
                if a not in q.setdefault("accepted", []):
                    q["accepted"].append(a)
        t = q.get("type")
        if t not in TYPES:
            errors.append(f"{where}: 모르는 유형 {t!r}")
            continue
        if q.get("unit") not in units:
            errors.append(f"{where}: subject.json 에 없는 단원 {q.get('unit')!r}")
        if not (q.get("prompt") or "").strip():
            errors.append(f"{where}: 문제 글이 비었습니다")
        if t in AUTO and not [a for a in q.get("accepted") or [] if str(a).strip()]:
            errors.append(f"{where}: 허용 답(accepted)이 없습니다")
        if t in WRITTEN and not q.get("rubric"):
            q["rubric"] = [q.get("answer", "")]
        if t in WRITTEN and not (q.get("answer") or "").strip():
            errors.append(f"{where}: 모범 답안이 없습니다")
        if t == "mcq":
            bad = check_mcq(q)
            if bad:
                errors.append(f"{where}: {bad}")
        if t == "task":
            if not (q.get("answer") or "").strip():
                errors.append(f"{where}: 실습 과제(task)에는 모범 답(answer)이 필요합니다")
            rub = q.get("rubric")
            if not (isinstance(rub, list) and rub and all(isinstance(r, str) and r.strip() for r in rub)):
                errors.append(f"{where}: 실습 과제(task)에는 채점 기준(rubric) 문장이 필요합니다")
            for k in ("check", "lang"):
                if q.get(k) is not None and not isinstance(q[k], str):
                    errors.append(f"{where}: {k} 는 글이어야 합니다")
        if t == "code":
            pid = q.get("practice")
            if not (isinstance(pid, str) and pid.strip()):
                errors.append(f"{where}: 구현 문제(code)에는 practice(자작 문제 id)가 필요합니다")
            elif pid.startswith("sql-"):                                   # SQL 실습 문제는 practice/sql/index.json 에 있다
                if pid not in SQL_IDS:
                    warns.append(f"{where}: 자작 SQL 문제 {pid} 가 practice/sql/index.json 에 없습니다")
            elif not (ROOT / "practice/problems" / f"{pid}.json").exists():
                warns.append(f"{where}: 자작 문제 practice/problems/{pid}.json 이 아직 없습니다")
        if q.get("interview") is not None and not (isinstance(q["interview"], list)
                                                   and all(isinstance(x, str) and x.strip() for x in q["interview"])):
            errors.append(f"{where}: interview 는 이어질 질문 문장의 목록이어야 합니다")
    for k in over:
        if k not in seen:
            errors.append(f"{sid}: overrides 에 없는 문제 id {k}")
    if (d / "hot.json").exists():                           # 문제별 빈출 표시(1~3): 한 쪽 안에서 어느 문제가 더 자주 나오는가 (scripts/theory_hot.py)
        hot = json.loads((d / "hot.json").read_text(encoding="utf-8"))
        for k in sorted(set(hot) - seen):
            warns.append(f"{sid}: hot.json 에 없는 문제 id {k}")
        for q in qs:
            if q.get("id") in hot:
                q["hot"] = hot[q["id"]]
    for q in qs:
        if q.get("hot") is not None and q["hot"] not in (1, 2, 3):
            errors.append(f"{sid}/{q.get('id')}: hot 은 1·2·3 이어야 합니다 ({q['hot']!r})")
    retired = set()                                         # 줄인 문제: 파일에는 남기고 페이지에만 싣지 않는다
    if (d / "retired.json").exists():
        retired = set(json.loads((d / "retired.json").read_text(encoding="utf-8")).get("ids") or [])
        for k in sorted(retired - seen):
            errors.append(f"{sid}: retired.json 에 없는 문제 id {k}")
    return subject, [q for q in qs if q.get("id") and q.get("id") not in retired]


def subject_dirs() -> dict:
    """과목 id → 원본 폴더. private/theory 가 먼저다(잠근 뒤의 원본 자리)."""
    found = {}
    for root in ROOTS:
        if not root.exists():
            continue
        for d in sorted(p for p in root.iterdir() if (p / "subject.json").exists()):
            found.setdefault(d.name, d)
    return found


def fence_lang(text: str, lang: str) -> str:
    """언어를 적지 않은 코드 블록에 lang 을 붙인다. 코드 블록이 하나도 없으면 글 전체를 코드로 본다."""
    if not lang:
        return text
    out, inside, any_fence = [], False, False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            any_fence = True
            if not inside and s in ("```", "~~~"):
                line = line.rstrip() + lang
            inside = not inside
        out.append(line)
    if not any_fence:
        return f"```{lang}\n{text.strip(chr(10))}\n```"
    return "\n".join(out)


def pack_question(q: dict, md) -> dict:
    x = {k: v for k, v in q.items() if k not in ("sources", "origin", "label", "topic", "setup", "check_sql", "replaces") and v not in (None, "", [])}
    x["promptH"] = md.render(q["prompt"])
    if (q.get("explanation") or "").strip():
        x["explH"] = md.render(q["explanation"])
    if q.get("type") == "task":                             # 모범 답은 코드 블록이라 그린 것을 함께 싣는다(answer 는 GPT 채점에 쓴다)
        x["answerH"] = md.render(fence_lang(q.get("answer") or "", (q.get("lang") or "").strip()))
        if (q.get("check") or "").strip():
            x["checkH"] = md.render(q["check"])
        x.pop("check", None)
    x.pop("prompt", None)
    x.pop("explanation", None)
    if q.get("label"):
        x["label"] = q["label"]
    return x


def build(out=None, md=None):
    """문제 형식을 검사한다. 페이지에 싣는 파일은 scripts/theory_lock.py 가 암호화해 만든다."""
    errors, warns, summary = [], [], []
    for sid, d in subject_dirs().items():
        subject, qs = load_subject(d, errors, warns)
        for f in sorted(d.rglob("*.json")):                 # 내 컴퓨터의 경로가 섞이지 않게 (plan.json 은 페이지에 실리지 않는 기획 메모)
            if f.name == "plan.json" or ".plain" in f.parts:
                continue
            if "/Users/" in f.read_text(encoding="utf-8"):
                errors.append(f"{sid}/{f.relative_to(d)}: 컴퓨터의 파일 경로(/Users/…)가 들어 있습니다")
        summary.append({"id": sid, "title": subject["title"], "count": len(qs), "order": subject.get("order", 50)})
    for w in warns:
        print(f"⚠ {w}")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        raise SystemExit(f"이론 문제 검사 실패: 오류 {len(errors)}건")
    summary.sort(key=lambda s: (s["order"], s["id"]))
    if summary:
        print("이론: " + " · ".join(f"{s['title']} {s['count']}" for s in summary))
    return summary


if __name__ == "__main__":
    build(None)
    sys.exit(0)
