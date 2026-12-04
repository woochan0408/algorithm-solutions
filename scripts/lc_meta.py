#!/usr/bin/env python3
"""리트코드에서 읽어 온 부가 정보를 private/lc/lists.json 에 합친다.

    python3 scripts/lc_meta.py <브라우저 출력 파일…>

기업 목록 화면에서 읽은 줄(@@F <기업>-<기간> <개수> … @@EF)을 찾아 문제마다 freq 를 채운다.
    freq = {"1": {"A": [빈도, 순위 변화, 급상승, 새로 들어옴]}, "3": {...}, "6": {...}}
    rank / rank1 / rank6 도 빈도순 순위로 다시 계산한다. (예전 값은 문제 번호순이었다.)
문제 화면에서 읽은 줄(@@T <주소> … @@ET)이 있으면 문제마다 다음을 채운다.
    tags = [최근 3개월에 낸 기업 수, 3~6개월, 그 이전]   (화면이 기간마다 보여 주는 상위 기업 기준)
    cos  = {"3": {기업: 횟수}, "6": {...}, "old": {...}}
    sim  = [비슷한 문제 번호…]   (목록에 있는 문제만)
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LISTS = ROOT / "private/lc/lists.json"
CO = {"amazon": "A", "google": "G", "facebook": "M", "microsoft": "S"}
WIN = {"thirty-days": ("1", "rank1"), "three-months": ("3", "rank"), "six-months": ("6", "rank6")}


def parse_tags(text):
    """문제 화면 아래쪽 글에서 기업 태그와 비슷한 문제 제목을 읽는다."""
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    cos, sim, sec, key = {}, [], None, None
    names = {"0 - 3 months": "3", "0 - 6 months": "6", "6 months ago": "old"}
    i = 0
    while i < len(lines):
        x = lines[i]
        if x in ("Topics", "Companies", "Similar Questions") or re.fullmatch(r"Hint \d+", x):
            sec = x
        elif sec == "Companies" and x in names:
            key = names[x]
            cos[key] = {}
        elif sec == "Companies" and key and i + 1 < len(lines) and lines[i + 1].isdigit():
            cos[key][x] = int(lines[i + 1])
            i += 1
        elif sec == "Similar Questions" and i + 1 < len(lines) and lines[i + 1] in ("Easy", "Medium", "Hard"):
            sim.append(x)
            i += 1
        i += 1
    return cos, sim


def main():
    d = json.loads(LISTS.read_text(encoding="utf-8"))
    byid = {p["id"]: p for p in d["problems"]}
    lists, tags = {}, {}
    for pat in sys.argv[1:]:
        for f in glob.glob(pat):
            for it in json.loads(Path(f).read_text(encoding="utf-8")):
                for m in re.finditer(r"@@F (\S+) (\d+)\n(.*?)\n@@EF \1", it.get("text", ""), re.S):
                    rows = [r.split(",", 9) for r in m.group(3).split("\n") if r.strip()]
                    if len(rows) != int(m.group(2)):
                        raise SystemExit(f"{m.group(1)}: {len(rows)}줄, 화면에는 {m.group(2)}개")
                    lists[m.group(1)] = rows
                for m in re.finditer(r"@@T (\S+)\n(.*?)\n@@ET \1", it.get("text", ""), re.S):
                    tags[m.group(1)] = m.group(2)
    if tags:
        byslug = {p["slug"]: p for p in d["problems"]}
        bytitle = {p["title"]: p["id"] for p in d["problems"]}
        for slug, text in tags.items():
            cos, sim = parse_tags(text)
            p = byslug[slug]
            p["cos"] = cos
            p["tags"] = [len(cos.get(k, {})) for k in ("3", "6", "old")]
            p["sim"] = sorted(bytitle[t] for t in sim if t in bytitle)
        print(f"기업 태그 {len(tags)}문제 · 태그 없는 문제 {sum(1 for p in d['problems'] if not p.get('cos'))}")
    if not lists:
        tmp = LISTS.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
        tmp.replace(LISTS)
        return
    want = {f"{c}-{w}" for c in CO for w in WIN}
    if set(lists) != want:
        raise SystemExit(f"목록이 모자람: {sorted(want - set(lists))}")
    for p in d["problems"]:
        p["freq"] = {}
        p["rank"], p["rank1"], p["rank6"] = {}, {}, {}
    new = 0
    for name, rows in lists.items():
        co, win = name.split("-", 1)
        wk, rk = WIN[win]
        rows.sort(key=lambda r: -float(r[1]))
        for i, r in enumerate(rows, 1):
            pid = int(r[0])
            if pid not in byid:
                new += 1
                byid[pid] = {"id": pid, "slug": r[8], "title": r[9], "diff": r[6], "ac": float(r[7]),
                             "rank": {}, "rank6": {}, "rank1": {}, "freq": {}}
                d["problems"].append(byid[pid])
            p = byid[pid]
            p["paid"] = r[5] == "1"
            p["ac"] = float(r[7])
            p[rk][CO[co]] = i
            p["freq"].setdefault(wk, {})[CO[co]] = [float(r[1]), int(r[2]) if r[2] not in ("", "null") else None, int(r[3]), int(r[4])]
    gone = [p["id"] for p in d["problems"] if not p["freq"]]
    d["problems"].sort(key=lambda p: p["id"])
    tmp = LISTS.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
    tmp.replace(LISTS)
    print({k: len(v) for k, v in sorted(lists.items())})
    print(f"문제 {len(d['problems'])} · 새 문제 {new} · 이번 목록에 없는 문제 {len(gone)} {gone[:20]}")


if __name__ == "__main__":
    main()
