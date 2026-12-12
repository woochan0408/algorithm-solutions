#!/usr/bin/env python3
"""저장소에 올리지 않는 내 문제 묶음을 이론 탭에 올릴 파일로 만든다.

  python3 scripts/theory_bank.py <책 id> <문제 JSON> [결과 파일]

문제 JSON 은 {"units": [{"id", "title"}…], "questions": [문제…]} 이고 문제의 꼴은 책의 questions*.json 과 같다
(private/theory/QUESTIONS.md). 책의 문제와 같은 방식으로 다듬고(마크다운 → HTML), 이론 탭의 잠금과 같은 열쇠로 암호화한다.
결과 파일(기본 private/theory-bank/<책 id>.bank)을 이론 탭의 톱니 → "내 문제 올리기"에서 고르면 DB 의 주인 전용 칸
(theory_bank)에 올라가고, 그 책의 문제집·모의고사에 함께 나온다. 저장소와 페이지에는 아무것도 더해지지 않는다.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import theory_build  # noqa: E402
import theory_lock  # noqa: E402

ROOT = theory_build.ROOT
LOCK = theory_lock.OUT                               # 페이지의 잠금(시험할 때는 THEORY_LOCK_OUT · THEORY_LOCK_PASS)


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sid, src = sys.argv[1], Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "private/theory-bank" / f"{sid}.bank"
    dirs = theory_build.subject_dirs()
    if sid not in dirs:
        raise SystemExit(f"없는 책: {sid}")
    errors, warns = [], []
    subject, own = theory_build.load_subject(dirs[sid], errors, warns)
    data = json.loads(src.read_text(encoding="utf-8"))
    units, qs = data.get("units") or [], data.get("questions") or []
    if (src.parent / "hot.json").exists():                  # 문제별 빈출 표시(scripts/theory_hot.py check-bank)
        hot = json.loads((src.parent / "hot.json").read_text(encoding="utf-8"))
        for q in qs:
            if hot.get(q.get("id")) in (1, 2, 3):
                q["hot"] = hot[q["id"]]
    known = {u["id"] for u in subject.get("units") or []} | {u["id"] for u in units}
    taken, bad = {q["id"] for q in own}, []
    for q in qs:
        qid = q.get("id")
        if not qid or qid in taken:
            bad.append(f"{qid}: id 가 없거나 겹친다")
        taken.add(qid)
        if q.get("unit") not in known:
            bad.append(f"{qid}: 모르는 단원 {q.get('unit')}")
        if not (q.get("prompt") or "").strip():
            bad.append(f"{qid}: 문제 글이 없다")
        if q.get("type") == "mcq":
            ch, c = q.get("choices") or [], q.get("correct")
            picks = c if isinstance(c, list) else [c]
            if len(ch) < 2 or not picks or any(not isinstance(x, int) or not 0 <= x < len(ch) for x in picks):
                bad.append(f"{qid}: 보기나 정답 번호가 맞지 않는다")
        elif q.get("type") not in ("short", "calc", "output", "essay", "interview", "task"):
            bad.append(f"{qid}: 올릴 수 없는 유형 {q.get('type')}")
        if "/Users/" in json.dumps(q, ensure_ascii=False):
            bad.append(f"{qid}: 컴퓨터의 파일 경로가 들어 있다")
    if bad:
        raise SystemExit("\n".join(bad[:20]) + f"\n오류 {len(bad)}건")
    md = theory_lock.renderer()
    pack = {"sid": sid, "units": units, "questions": [theory_build.pack_question(q, md) for q in qs]}
    with tempfile.TemporaryDirectory() as tmp:
        plain, sealed = Path(tmp) / "plain", Path(tmp) / "out"
        plain.mkdir()
        sealed.mkdir()
        (plain / "bank.json").write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
        shutil.copy(LOCK / "key.json", sealed / "key.json")          # 페이지와 같은 소금 → 같은 열쇠
        subprocess.run(["node", str(ROOT / "scripts/theory_lock.mjs"), str(plain), str(sealed), str(theory_lock.PASS)], check=True, stdout=subprocess.DEVNULL)
        if (sealed / "key.json").read_bytes() != (LOCK / "key.json").read_bytes():
            raise SystemExit("비밀번호가 페이지의 잠금과 다릅니다. private/theory/password.txt 를 확인하세요.")
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(sealed / "bank.json.bin", out)
    print(f"{subject['title']}: 문제 {len(qs)}개 · {out.stat().st_size // 1024}KB → {out}")


if __name__ == "__main__":
    main()
