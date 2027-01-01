#!/usr/bin/env python3
"""이론 탭 자료(문제·해설·개념서)를 암호화해 practice/theory-lock/ 에 쓴다. 페이지에는 이 폴더만 올라간다.

원본은 private/theory/<과목 id>/ 에 있다(저장소에 올리지 않는다):
  subject.json · questions.json · extra*.json · overrides/   문제 (형식은 scripts/theory_build.py)
  subject.json 의 cover(표지 색: butter·sky·apricot·mint·lav·rose·sand 또는 #색값) · order(책장에서의 순서)는 선택이다
  toc.json                 새 개념서의 목차: {"stages": [...], "lessons": [...]}
                           쪽의 stars(중요도 0~4) · src(교안의 쪽 범위 "44-47")가 페이지까지 간다
  lessons/<쪽 id>.html      개념서 한 쪽. site/kit 의 틀을 쓰는 혼자 열리는 HTML. 아직 쓰지 않은 쪽은 "준비 중"으로 실린다
  research/freq.json       출제 빈도 조사 (쪽마다 최근 12회 출제 표시와 점수를 여기서 계산한다)
  subject.json 에 "draft": true 가 있으면 만드는 중인 책이다: 표지만 "준비 중"으로 실린다(THEORY_DRAFTS=1 로 빌드하면 내용까지 실어 미리 본다)
  과목 공통 비밀번호는 루트 .env의 THEORY_PASSWORD를 읽는다. 기존 private/theory/password.txt도 지원한다.

  python3 scripts/theory_lock.py           검사 후 암호화
  python3 scripts/theory_lock.py --init    비밀번호 파일이 없으면 새로 만든다(값은 화면에 찍지 않는다)

markdown-it 이 필요하다: pip install -r requirements.txt
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import theory_films  # noqa: E402
import theory_build  # noqa: E402

ROOT = theory_build.ROOT
OUT = Path(os.environ.get("THEORY_LOCK_OUT") or ROOT / "practice/theory-lock")      # 시험할 때는 다른 폴더·다른 비밀번호로 만들 수 있다
PRIV = ROOT / "private/theory"
PLAIN = PRIV / ".plain"
PASS = Path(os.environ.get("THEORY_LOCK_PASS") or PRIV / "password.txt")
NEW_ROOTS = [PRIV, ROOT / "private/theory-src"]     # toc.json 과 lessons/ 를 찾는 곳
if os.environ.get("THEORY_EXTRA_ROOT"):             # 시험용 책 (scripts/theory_build.py)
    NEW_ROOTS.append(Path(os.environ["THEORY_EXTRA_ROOT"]))
RECENT = 12                                         # 출제 표시에 쓰는 최근 회차 수


def renderer():
    from markdown_it import MarkdownIt
    from pygments import highlight
    from pygments.formatters import HtmlFormatter
    from pygments.lexers import TextLexer, get_lexer_by_name
    from pygments.util import ClassNotFound

    fmt = HtmlFormatter(nowrap=True)

    def hl(code, lang, attrs):
        try:
            lexer = get_lexer_by_name(lang) if lang else TextLexer()
        except ClassNotFound:
            lexer = TextLexer()
        return highlight(code, lexer, fmt)

    return MarkdownIt("commonmark", {"html": False, "breaks": True, "highlight": hl}).enable("table").enable("strikethrough")


def new_dir(sid: str, d: Path) -> Path | None:
    """목차(toc.json)가 있는 폴더. 예전 개념서(books/)가 있는 과목은 쪽이 하나라도 있어야 새 개념서로 바꾼다."""
    old = (d / "books/index.json").exists()
    found = [r / sid for r in NEW_ROOTS if (r / sid / "toc.json").exists()]
    for nd in found:
        if any((nd / "lessons").glob("*.html")):
            return nd
    return found[0] if found and not old else None


def load_freq(sid: str, nd: Path) -> list:
    for f in (nd / "research/freq.json", ROOT / "private/theory-drafts/research/freq.json" if sid == "ipe" else None):
        if f and f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    return []


def build_toc(sid: str, nd: Path, qs: list, errors: list, warns: list) -> dict:
    toc = json.loads((nd / "toc.json").read_text(encoding="utf-8"))
    toc.setdefault("stages", [])
    freq = load_freq(sid, nd)
    by_name = {c["concept"]: c for c in freq}
    rounds = sorted({r for c in freq for r in c.get("rounds", [])})
    recent = rounds[-RECENT:]
    stage_ids = {s["id"] for s in toc.get("stages", [])}
    by_id = {q["id"]: q for q in qs}
    claimed, seen, lessons = {}, set(), []
    for q in qs:                                    # 문제에 쪽을 직접 적어 둔 것이 먼저다
        if q.get("lesson"):
            claimed[q["id"]] = q["lesson"]
    for l in toc.get("lessons", []):
        lid = l.get("id")
        if not lid or lid in seen:
            errors.append(f"{sid}/toc: 쪽 id 가 없거나 겹칩니다 ({lid})")
            continue
        seen.add(lid)
        if not (l.get("title") or "").strip():
            errors.append(f"{sid}/toc/{lid}: 쪽 제목(title)이 없습니다")
            continue
        if l.get("stage") not in stage_ids:
            errors.append(f"{sid}/toc/{lid}: 없는 단계 {l.get('stage')!r}")
        try:
            star = 1 if l.get("stars") is None else int(l["stars"])       # 0 은 별 없음(cs 교안). 적지 않았으면 1
        except (TypeError, ValueError):
            star = -1
        if not 0 <= star <= 4:
            errors.append(f"{sid}/toc/{lid}: stars 는 0~4 여야 합니다 ({l.get('stars')!r})")
            star = 1
        got = set()
        score = 0
        for name in l.get("freq") or []:
            c = by_name.get(name) or next((v for k, v in by_name.items() if k.startswith(name) or name.startswith(k)), None)
            if not c:
                warns.append(f"{sid}/toc/{lid}: 빈도 조사에 없는 개념 {name!r}")
                continue
            got |= set(c.get("rounds", []))
            score += c.get("score", 0)
        for qid in l.get("bank") or []:
            if qid not in by_id:
                warns.append(f"{sid}/toc/{lid}: 없는 문제 id {qid}")
            else:
                claimed.setdefault(qid, lid)
        f = nd / "lessons" / f"{lid}.html"
        item = {"id": lid, "title": l["title"], "stage": l.get("stage"), "order": l.get("order", 0), "type": l.get("type", ""),
                "stars": star, "must": bool(l.get("must")), "score": score, "cnt": len(got), "all": len(rounds),
                "dots": "".join("1" if r in got else "0" for r in recent), "has": f.exists()}
        if str(l.get("src") or "").strip():           # 교안의 쪽 범위. 화면에 "교안 44~47쪽"으로 보인다
            item["src"] = str(l["src"]).strip()
        lessons.append(item)
    stars = {l["id"]: l["stars"] for l in lessons}
    count = {}
    for q in qs:
        lid = claimed.get(q["id"])
        if lid and lid not in stars:
            warns.append(f"{sid}/{q['id']}: 목차에 없는 쪽 {lid}")
            lid = None
        q["lesson"] = lid
        if lid:
            q["importance"] = min(3, max(1, stars[lid]))    # 문제의 중요도는 1~3 (별 0·1 → 1, 2 → 2, 3 이상 → 3)
            count[lid] = count.get(lid, 0) + 1
    for l in lessons:
        l["q"] = count.get(l["id"], 0)
    stage_no = {s["id"]: i for i, s in enumerate(toc["stages"])}
    lessons.sort(key=lambda l: (stage_no.get(l["stage"], 99), l["order"]))        # 같으면 목차에 적힌 순서
    return {"stages": toc["stages"], "lessons": lessons, "recent": recent}


def password(init=False):
    # 시험용 파일 지정 시 실제 비밀번호를 읽지 않는다.
    env = ROOT / ".env"
    if not os.environ.get("THEORY_LOCK_PASS") and env.exists():
        if env.is_symlink() or env.stat().st_mode & 0o077:
            raise SystemExit(".env 권한 확인 필요 (chmod 600 .env)")
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("THEORY_PASSWORD="):
                return line.partition("=")[2].strip().encode()
    if init and not PASS.exists():
        PRIV.mkdir(parents=True, exist_ok=True)
        with open(PASS, "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as f:
            f.write(secrets.token_urlsafe(24) + "\n")
        print(f"비밀번호 파일을 만들었습니다: {PASS}")
    if not PASS.exists():
        raise SystemExit(f"비밀번호 파일이 없습니다: {PASS}  (--init 으로 만듭니다)")
    return PASS.read_bytes().strip()


def lock_files(plain, out, secret, **kwargs):
    subprocess.run(["node", str(ROOT / "scripts/theory_lock.mjs"), str(plain), str(out), "-"],
                   input=secret, check=True, **kwargs)


def main():
    secret = password("--init" in sys.argv)
    md = renderer()
    errors, warns, summary = [], [], []
    if PLAIN.exists():
        shutil.rmtree(PLAIN)
    PLAIN.mkdir(parents=True)
    films = theory_films.pack(PLAIN, OUT)
    for sid, d in theory_build.subject_dirs().items():
        subject, qs = theory_build.load_subject(d, errors, warns)
        nd = new_dir(sid, d)
        toc, books = None, []
        draft = bool(subject.get("draft")) and not os.environ.get("THEORY_DRAFTS")
        if draft:                                    # 만드는 중인 책: 표지만 "준비 중"으로 싣는다 (THEORY_DRAFTS=1 이면 미리 본다)
            qs, nd = [], None
            subject = {k: v for k, v in subject.items() if k != "draft"}
        if nd:
            toc = build_toc(sid, nd, qs, errors, warns)
            for l in toc["lessons"]:
                if not l["has"]:
                    continue
                text = (nd / "lessons" / f"{l['id']}.html").read_text(encoding="utf-8")
                if "/Users/" in text:
                    errors.append(f"{sid}/lessons/{l['id']}: 컴퓨터의 파일 경로(/Users/…)가 들어 있습니다")
                dst = PLAIN / sid / "l" / f"{l['id']}.html"
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(text, encoding="utf-8")
        elif not draft and (d / "books/index.json").exists():      # 새 개념서가 아직 없는 과목은 예전 개념서를 그대로 싣는다
            books = json.loads((d / "books/index.json").read_text(encoding="utf-8"))
            for b in books:
                dst = PLAIN / sid / "books" / f"{b['id']}.json"
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(d / "books" / f"{b['id']}.json", dst)
            if (d / "books/assets").exists():        # 직접 그린 그림뿐이라 그대로 둔다
                shutil.copytree(d / "books/assets", OUT / sid / "assets", dirs_exist_ok=True)
        old = {f"{b['id']}/{x['id']}" for b in books for x in b.get("lessons", [])}
        for q in qs:
            if q.get("book") and "/" not in q["book"]:
                hit = [x for x in old if x.endswith("/" + q["book"])]
                q["book"] = hit[0] if hit else None
            if q.get("book") and q["book"] not in old:
                q["book"] = None
        papers = subject.get("papers", [])
        paper_ids = {p["id"] for p in papers}
        if len(paper_ids) != len(papers):
            errors.append(f"{sid}: 모의시험 id 중복")
        for p in papers:
            if not any(q.get("paper") == p["id"] for q in qs) or not 5 <= p["minutes"] <= 300:
                errors.append(f"{sid}: 모의시험 문항 또는 시간 확인 필요 ({p['id']})")
        fixed = [q for q in qs if q.get("paper")]
        if any(q["paper"] not in paper_ids or q.get("lesson") or q["type"] == "code" for q in fixed):
            errors.append(f"{sid}: 모의시험 전용 문항의 시험 id·쪽·유형 확인 필요")
        qs = [q for q in qs if not q.get("paper")]
        pack = {"subject": subject, "toc": toc, "books": books, "questions": [theory_build.pack_question(q, md) for q in qs]}
        if films.get(sid) and not draft:
            pack["films"] = films[sid]
            lids = {l["id"] for l in toc["lessons"]}
            for film in films[sid]:
                if not lids.issuperset(film["lessons"]):
                    errors.append(f"{sid} 영상 {film['id']}의 개념서 연결 확인 필요")
        # 기존 시험의 문항 키는 유지하되 새 문제집·출제 목록에는 포함하지 않는다.
        history = d / "exam-history.json"
        if not draft and history.is_file():
            seen = {q["id"] for q in qs + fixed}
            for q in json.loads(history.read_text(encoding="utf-8")):
                if not q.get("id") or q["id"] in seen or q.get("lesson") or not q.get("paper"):
                    errors.append(f"{sid}: 이전 시험 문항 id·쪽·시험 구분 확인 필요")
                    continue
                seen.add(q["id"])
                fixed.append(dict(q, archived=True))
        if fixed:
            pack["paperQuestions"] = [theory_build.pack_question(q, md) for q in fixed]
        (PLAIN / f"{sid}.json").write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
        item = {"id": sid, "title": subject["title"], "emoji": subject.get("emoji", ""), "desc": subject.get("desc", ""),
                "count": len(qs), "order": subject.get("order", 50),                 # lessons = 읽을 수 있는 쪽 수
                "lessons": sum(1 for l in toc["lessons"] if l["has"]) if toc else sum(len(b.get("lessons") or []) for b in books)}
        if subject.get("cover"):
            item["cover"] = str(subject["cover"])
        summary.append(item)
    for w in warns:
        print(f"⚠ {w}")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        raise SystemExit(f"이론 자료 검사 실패: 오류 {len(errors)}건")
    summary.sort(key=lambda s: (s["order"], s["id"]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lock_files(PLAIN, OUT, secret)
    shutil.rmtree(PLAIN)
    print("이론: " + " · ".join(f"{s['title']} 문제 {s['count']}" + (f"·개념서 {s['lessons']}쪽" if s["lessons"] else "") for s in summary))


if __name__ == "__main__":
    main()
