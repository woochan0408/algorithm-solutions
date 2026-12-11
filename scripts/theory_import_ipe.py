#!/usr/bin/env python3
"""정보처리기사 학습 프로젝트의 문제은행을 이론 탭 형식으로 옮긴다 (한 번 쓰는 도구).

  python3 scripts/theory_import_ipe.py [원본 폴더]

원본: data/questions.json · data/units.json · notes/project-books/*.json
결과: practice/theory/ipe/subject.json · practice/theory/ipe/questions.json

- '기출 변형' 문제는 공개 저장소에 올리지 않는다(옮기지 않는다).
- 문제 id·문제 글·정답은 그대로 둔다. 해설을 고칠 때는 overrides/<단원>.json 에 쓴다.
- 옮긴 뒤에는 practice/theory/ipe/questions.json 이 원본이다. 다시 돌리면 덮어쓴다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents/ChatGPT/정보처리기사"
OUT = ROOT / "practice/theory/ipe"

TYPE = {
    "용어 회상": "short",
    "개념 서술": "essay",
    "사례 적용": "essay",
    "Python 코드": "output",
    "C 코드": "output",
    "Java 코드": "output",
    "SQL 결과": "output",
    "계산": "calc",
    "네트워크 계산": "calc",
    "테스트 설계": "short",
}
DIFF = {"기초": 1, "중": 2, "상": 3}
CHAPTER = {
    "1": "요구사항 확인", "2": "화면 설계", "3": "데이터 입출력 구현", "4": "통합 구현",
    "5": "인터페이스 구현", "6": "프로그래밍 언어 활용", "7": "SQL 응용", "8": "서버 프로그램 구현",
    "9": "소프트웨어 개발 보안 구축", "10": "애플리케이션 테스트 관리", "11": "응용 SW 기초 기술 활용",
    "12": "제품 소프트웨어 패키징",
}


def main():
    qs = json.loads((SRC / "data/questions.json").read_text(encoding="utf-8"))
    qs = qs if isinstance(qs, list) else qs["questions"]
    units = json.loads((SRC / "data/units.json").read_text(encoding="utf-8"))

    # 개념 → 개념서의 주제 (해설에서 개념서로 이어 준다)
    lesson_of = {}
    for f in sorted((SRC / "notes/project-books").glob("*.json")):
        book = json.loads(f.read_text(encoding="utf-8"))
        for lesson in book.get("lessons", []):
            for c in lesson.get("concepts", []):
                lesson_of.setdefault(c["id"], f"{book['id']}/{lesson['id']}")

    out, skipped = [], 0
    for q in qs:
        if q.get("origin") == "기출 변형":
            skipped += 1
            continue
        kind = TYPE[q["type"]]
        accepted = [a for a in (q.get("accepted_answers") or [q["answer"]]) if a]
        book = next((lesson_of[c] for c in q.get("concept_ids", []) if c in lesson_of), None)
        item = {
            "id": q["id"],
            "unit": q["unit"],
            "type": kind,
            "label": q["type"],
            "prompt": q["prompt"],
            "answer": q["answer"],
            "accepted": accepted if kind != "essay" else [],
            "rubric": [r for r in (q.get("rubric") or []) if r] if kind == "essay" else [],
            "hints": q.get("hints") or [],
            "explanation": q.get("explanation") or "",
            "mnemonic": q.get("mnemonic") or "",
            "difficulty": DIFF.get(q.get("difficulty"), 2),
            "importance": q.get("importance") or 2,
            "origin": q.get("origin") or "창작",
        }
        if book:
            item["book"] = book
        out.append(item)

    subject = {
        "id": "ipe",
        "title": "정보처리기사 실기",
        "emoji": "📘",
        "desc": "실기 필답형 대비. 용어·서술·코드·SQL·계산",
        "chapters": [{"id": k, "title": v} for k, v in CHAPTER.items()],
        "units": [{"id": u["id"], "title": u["title"], "chapter": u["id"].split("-")[0]} for u in units],
        # 실기: 20문항 · 150분 · 문항당 5점 · 60점 이상 합격
        "exam": {"label": "실기 형식", "count": 20, "minutes": 150, "pass": 60,
                 "mix": {"output": 8, "short": 7, "essay": 3, "calc": 2}},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "subject.json").write_text(json.dumps(subject, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (OUT / "questions.json").write_text(
        "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n]\n", encoding="utf-8")
    print(f"옮김 {len(out)}문제 · 제외(기출 변형) {skipped} · 개념서 연결 {sum(1 for x in out if x.get('book'))}")


if __name__ == "__main__":
    main()
