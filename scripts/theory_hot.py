#!/usr/bin/env python3
"""문제마다 붙이는 빈출 표시(hot, 1~3)를 매기고 검사할 때 쓰는 도구.

쪽의 별(stars)은 쪽끼리의 중요도이고, hot 은 **한 쪽 안에서** 어느 문제가 시험·면접에 더 자주 나오는지다.
값은 private/theory/<책 id>/hot.json 에 {문제 id: 1|2|3} 으로 둔다(없는 문제는 2 로 본다). 내 문제 묶음은
private/theory-src/<책 id>/bank/hot.json 에 두고 묶음을 다시 만들 때 문제에 넣는다.

  python3 scripts/theory_hot.py dump <책 id> [i/n]        쪽마다 문제를 짧게 보여 준다(i/n 은 n 묶음 가운데 i 번째)
  python3 scripts/theory_hot.py dump-bank <책 id> [i/n]   내 문제 묶음을 단원마다 보여 준다
  python3 scripts/theory_hot.py check <책 id> [i/n]       hot*.json 을 합쳐 빠진 문제·치우친 쪽을 알려 준다
  python3 scripts/theory_hot.py check-bank <책 id> [i/n]
  python3 scripts/theory_hot.py merge <책 id>             hot.*.json 조각을 hot.json 하나로 합친다(조각은 지운다)
  python3 scripts/theory_hot.py merge-bank <책 id>

한 무리(쪽 또는 단원)의 규칙: 문제가 4개 이상이면 3 은 20~50%, 1 은 하나 이상. 2~3개면 3 이 하나 이상이고 모두 같지 않게.
"""
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import theory_build  # noqa: E402
import theory_lock  # noqa: E402

ROOT = theory_build.ROOT


def groups(sid):
    """[(무리 id, 제목, 별, [문제…])] — 목차 순서. 쪽이 없는 문제는 단원으로 묶는다."""
    d = theory_build.subject_dirs()[sid]
    errors, warns = [], []
    subject, qs = theory_build.load_subject(d, errors, warns)
    nd = theory_lock.new_dir(sid, d)
    out = []
    if nd:
        toc = theory_lock.build_toc(sid, nd, qs, errors, warns)
        for l in toc["lessons"]:
            g = [q for q in qs if q.get("lesson") == l["id"]]
            if g:
                out.append((l["id"], l["title"], l["stars"], g))
    units = {u["id"]: u.get("title", u["id"]) for u in subject.get("units", [])}
    rest = {}
    for q in qs:
        if not (nd and q.get("lesson")):
            rest.setdefault(q.get("unit"), []).append(q)
    for u, g in rest.items():
        for i in range(0, len(g), 12):                      # 쪽이 없는 문제는 단원 안에서 12개씩 끊어 견준다
            out.append((f"(쪽 없음) {u} #{i // 12 + 1}", units.get(u, str(u)), None, g[i:i + 12]))
    return d, out


def bank_groups(sid):
    d = ROOT / "private/theory-src" / sid / "bank"
    data = json.loads((d / "questions.json").read_text(encoding="utf-8"))
    units = {u["id"]: u.get("title", u["id"]) for u in data.get("units", [])}
    by = {}
    for q in data["questions"]:
        by.setdefault(q.get("unit"), []).append(q)
    out = []
    for u, g in by.items():
        for i in range(0, len(g), 12):
            out.append((f"{u} #{i // 12 + 1}", units.get(u, str(u)), None, g[i:i + 12]))
    return d, out


def part(gs, spec):
    if not spec:
        return gs
    i, n = map(int, spec.split("/"))
    total = sum(len(g[3]) for g in gs)
    out, acc = [], 0
    for g in gs:                                            # 문제 수가 고르게 나뉘도록 이어진 무리끼리 묶는다
        if min(n - 1, acc * n // max(total, 1)) == i - 1:
            out.append(g)
        acc += len(g[3])
    return out


def short(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n] + "…"


def answer_of(q):
    if q.get("type") == "mcq":
        c = q.get("correct")
        ch = q.get("choices") or []
        return " / ".join(str(ch[i]) for i in (c if isinstance(c, list) else [c]) if isinstance(i, int) and i < len(ch))
    return q.get("answer") or ", ".join((q.get("rubric") or [])[:2])


def dump(gs):
    for gid, title, stars, g in gs:
        print(f"\n## {gid} | {title}" + (f" | 별 {stars}" if stars is not None else "") + f" | {len(g)}문제")
        for q in g:
            print(f"- {q['id']} [{q.get('type')}] {short(q.get('prompt'), 260)} => {short(answer_of(q), 70)}")


def load_hot(d):
    hot = {}
    for f in sorted(d.glob("hot*.json")):
        hot.update(json.loads(f.read_text(encoding="utf-8")))
    return hot


def check(d, gs, every):
    hot = load_hot(d)
    bad = 0
    known = {q["id"] for g in every for q in g[3]}
    for k, v in hot.items():
        if k not in known:
            print(f"없는 문제 id: {k}"); bad += 1
        elif v not in (1, 2, 3):
            print(f"{k}: 값은 1·2·3 이어야 합니다 ({v!r})"); bad += 1
    dist = {1: 0, 2: 0, 3: 0}
    for gid, _, _, g in gs:
        miss = [q["id"] for q in g if q["id"] not in hot]
        if miss:
            print(f"{gid}: 빠진 문제 {len(miss)}개 ({', '.join(miss[:4])}{'…' if len(miss) > 4 else ''})"); bad += 1
            continue
        v = [hot[q["id"]] for q in g]
        for x in v:
            if x in dist:
                dist[x] += 1
        n, n3, n1 = len(v), v.count(3), v.count(1)
        if n >= 4 and not (max(1, math.ceil(n * 0.2)) <= n3 <= max(1, math.floor(n * 0.5))):
            print(f"{gid}: {n}문제 가운데 3 이 {n3}개 (20~50%여야 합니다)"); bad += 1
        elif n >= 4 and n1 < 1:
            print(f"{gid}: 1 이 하나도 없습니다"); bad += 1
        elif 2 <= n <= 3 and (n3 < 1 or len(set(v)) == 1):
            print(f"{gid}: 3 이 하나 이상이고 값이 모두 같지 않아야 합니다 ({v})"); bad += 1
    print(f"무리 {len(gs)} · 문제 {sum(len(g[3]) for g in gs)} · 분포 3:{dist[3]} 2:{dist[2]} 1:{dist[1]} · 고칠 곳 {bad}")
    return bad


def merge(d, every):
    hot = load_hot(d)
    known = [q["id"] for g in every for q in g[3]]
    out = {k: hot[k] for k in known if k in hot}
    (d / "hot.json").write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    for f in d.glob("hot.*.json"):
        f.unlink()
    print(f"hot.json: {len(out)} / {len(known)}")


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    cmd, sid, spec = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
    d, every = bank_groups(sid) if cmd.endswith("-bank") else groups(sid)
    gs = part(every, spec)
    if cmd.startswith("dump"):
        dump(gs)
    elif cmd.startswith("check"):
        sys.exit(1 if check(d, gs, every) else 0)
    elif cmd.startswith("merge"):
        merge(d, every)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
