#!/usr/bin/env python3
"""이론 탭(정보처리기사·반도체·리눅스 …)의 문제와 개념서를 페이지용으로 묶는다. scripts/build.py 가 부른다.

과목 하나 = practice/theory/<과목 id>/
  subject.json      과목 이름·단원·모의고사 구성
  questions.json    문제 배열 (extra*.json 도 같은 형식으로 함께 읽는다)
  overrides/*.json  {문제 id: {explanation, wrong_tip, mnemonic, hints, rubric, accepted}} — 해설을 고쳐 쓴 것
  books/            개념서 (index.json, <책>.json, assets/)

문제 유형: short(단답) · calc(계산) · output(코드·SQL 결과) · essay(서술) · interview(면접) · mcq(객관식)
혼자 돌리면 검사만 한다:  python3 scripts/theory_build.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "practice/theory"
TYPES = {"short", "calc", "output", "essay", "interview", "mcq"}
AUTO = {"short", "calc", "output"}          # 허용 답과 견주어 바로 채점
WRITTEN = {"essay", "interview"}            # 채점 기준으로 판정


def load_subject(d: Path, errors: list):
    subject = json.loads((d / "subject.json").read_text(encoding="utf-8"))
    sid = subject["id"]
    qs = []
    for f in [d / "questions.json", *sorted(d.glob("extra*.json"))]:
        if f.exists():
            qs += json.loads(f.read_text(encoding="utf-8"))
    over = {}
    for f in sorted((d / "overrides").glob("*.json")) if (d / "overrides").exists() else []:
        over.update(json.loads(f.read_text(encoding="utf-8")))
    units = {u["id"] for u in subject.get("units", [])}
    seen = set()
    for q in qs:
        where = f"{sid}/{q.get('id')}"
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
        if t == "mcq" and not (isinstance(q.get("choices"), list) and isinstance(q.get("correct"), int)
                               and 0 <= q["correct"] < len(q["choices"])):
            errors.append(f"{where}: 객관식은 choices 와 correct(번호)가 필요합니다")
    for k in over:
        if k not in seen:
            errors.append(f"{sid}: overrides 에 없는 문제 id {k}")
    return subject, qs


def build(out: Path | None, md=None):
    """out 이 None 이면 검사만 한다. 반환: 페이지 머리에 넣을 과목 요약."""
    errors, summary = [], []
    if not SRC.exists():
        return summary
    if out is not None:
        (out / "theory").mkdir(parents=True, exist_ok=True)
    for d in sorted(p for p in SRC.iterdir() if (p / "subject.json").exists()):
        subject, qs = load_subject(d, errors)
        sid = subject["id"]
        for f in sorted(d.rglob("*.json")):                 # 공개 저장소: 내 컴퓨터의 경로가 섞이지 않게
            if "/Users/" in f.read_text(encoding="utf-8"):
                errors.append(f"{f.relative_to(SRC)}: 컴퓨터의 파일 경로(/Users/…)가 들어 있습니다")
        books = []
        if (d / "books/index.json").exists():
            books = json.loads((d / "books/index.json").read_text(encoding="utf-8"))
        lessons = {f"{b['id']}/{l['id']}" for b in books for l in b.get("lessons", [])}
        for q in qs:
            if q.get("book") and "/" not in q["book"]:      # 주제 id 만 적은 경우 책을 찾아 붙인다
                hit = [x for x in lessons if x.endswith("/" + q["book"])]
                q["book"] = hit[0] if hit else None
            if q.get("book") and q["book"] not in lessons:
                q["book"] = None                            # 개념서가 아직 없으면 링크하지 않는다
        info = {"id": sid, "title": subject["title"], "emoji": subject.get("emoji", ""), "desc": subject.get("desc", ""),
                "count": len(qs), "order": subject.get("order", 50)}
        summary.append(info)
        if out is None:
            continue
        packed = []
        for q in qs:
            x = {k: v for k, v in q.items() if k not in ("sources", "origin", "label", "topic") and v not in (None, "", [])}
            x["promptH"] = md.render(q["prompt"])
            if (q.get("explanation") or "").strip():
                x["explH"] = md.render(q["explanation"])
            x.pop("prompt", None)
            x.pop("explanation", None)
            if q.get("label"):
                x["label"] = q["label"]
            packed.append(x)
        (out / "theory" / f"{sid}.json").write_text(
            json.dumps({"subject": subject, "books": books, "questions": packed}, ensure_ascii=False), encoding="utf-8")
        if (d / "books").exists():
            shutil.copytree(d / "books", out / "theory" / sid / "books")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        raise SystemExit(f"이론 문제 검사 실패: 오류 {len(errors)}건")
    summary.sort(key=lambda s: (s["order"], s["id"]))
    print("이론: " + (" · ".join(f"{s['title']} {s['count']}" for s in summary) or "과목 없음"))
    return summary


if __name__ == "__main__":
    build(None)
    sys.exit(0)
