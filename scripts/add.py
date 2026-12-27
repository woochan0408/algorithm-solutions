#!/usr/bin/env python3
"""풀이를 목록(data/problems.json, data/sql.json)에 등록한다.

1) 표 한 줄을 그대로 붙여 넣기 (기존 방식의 줄도, SQL 줄도 받는다)
     python scripts/add.py '| 구현 | Lv.1 | <a href="https://...">🚦 노란불 신호등</a> | Prog | <a href="./solutions/Implementation/노란불신호등_468371.md">풀&#8288;이</a> | 2026&#8209;07&#8209;23 |  |  |'

2) 항목을 직접 지정
     python scripts/add.py --file solutions/DP/징검다리건너기_자작.md --title "징검다리 건너기" --emoji 🪨 \
         --url https://... --source 자작 --tier Lv.2 --date 2026-12-02 --comment "불가능 상태는 -inf"
     python scripts/add.py --file SQL/solves/프로그래머스_59047.md --title "..." --url https://... \
         --source 프로그래머스 --keywords "JOIN,GROUP BY" --date 2026-03-02

난이도(--tier): 백준은 solved.ac 숫자(11) 또는 G5 처럼, 프로그래머스는 Lv.2, 그 밖은 적은 글자 그대로 저장한다.
등록한 뒤에는 python scripts/build.py 로 README 를 다시 만든다(올리면 GitHub Actions 가 대신 해 준다).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {"Prog": "프로그래머스", "BOJ": "백준"}


def parse_tier(raw: str) -> dict:
    raw = raw.strip()
    m = re.search(r"tier_small/(\d+)", raw) or re.fullmatch(r"(\d+)", raw)
    if m:
        return {"kind": "boj", "level": int(m.group(1))}
    m = re.fullmatch(r"([BSGPDR])([1-5])", raw, re.I)
    if m:
        return {"kind": "boj", "level": "BSGPDR".index(m.group(1).upper()) * 5 + 6 - int(m.group(2))}
    m = re.fullmatch(r"Lv\.?\s*(\d)", raw, re.I)
    if m:
        return {"kind": "prog", "level": int(m.group(1))}
    return {"kind": "etc", "label": raw}


def split_title(t: str):
    t = html.unescape(t).strip()
    m = re.match(r"^(\S+)\s+(.*)$", t)
    if m and not re.match(r"[\w(\[]", m.group(1)):
        return m.group(1), m.group(2)
    return "", t


def cells(row: str):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def link(cell: str):
    m = re.search(r'<a href="([^"]+)"[^>]*>(.*)</a>', cell) or re.search(r"\[(.*)\]\(([^)]+)\)", cell)
    if not m:
        return None, html.unescape(cell)
    a, b = m.group(1), m.group(2)
    return (html.unescape(a), b) if cell.lstrip().startswith("<a") else (b, a)


def norm_date(s: str) -> str:
    s = html.unescape(s).replace("‑", "-").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        sys.exit(f"날짜 형식은 YYYY-MM-DD 입니다: {s}")
    return s


def from_row(row: str):
    c = cells(row)
    if len(c) == 8:  # 알고리즘: 유형|티어|문제|출처|풀이|날짜|Comment|(마지막 칸은 쓰지 않는다)
        url, title = link(c[2])
        emoji, name = split_title(title)
        f, _ = link(c[4])
        f = unquote(html.unescape(f or "")).lstrip("./")
        return "algo", {"category": f.split("/")[1] if f.count("/") >= 2 else "", "tier": parse_tier(c[1]), "emoji": emoji,
                        "title": name, "url": url, "source": SOURCES.get(c[3], c[3]), "file": f, "date": norm_date(c[5]),
                        "comment": html.unescape(c[6])}
    if len(c) == 7:  # SQL: 키워드|문제|출처|풀이|날짜|Comment|(마지막 칸은 쓰지 않는다)
        kws = [unquote(k) for k in re.findall(r"badge/([^-\"]+)-", c[0])] or [k.strip("` ") for k in re.split(r"[,\s]{2,}|,", c[0]) if k.strip("` ")]
        url, title = link(c[1])
        f, _ = link(c[3])
        f = unquote(html.unescape(f or "")).lstrip("./")
        if not f.startswith("SQL/"):
            f = "SQL/" + f
        return "sql", {"keywords": kws, "title": html.unescape(title).strip(), "url": url, "source": SOURCES.get(c[2], c[2]),
                       "file": f, "date": norm_date(c[4]), "comment": html.unescape(c[5])}
    sys.exit(f"표 한 줄로 읽을 수 없습니다(칸 {len(c)}개). 알고리즘은 8칸, SQL은 7칸입니다.")


def from_args(a):
    f = a.file.lstrip("./")
    if f.startswith("SQL/"):
        return "sql", {"keywords": [k.strip() for k in (a.keywords or "").split(",") if k.strip()], "title": a.title, "url": a.url,
                       "source": a.source, "file": f, "date": norm_date(a.date), "comment": a.comment}
    return "algo", {"category": f.split("/")[1], "tier": parse_tier(a.tier or ""), "emoji": a.emoji or "", "title": a.title, "url": a.url,
                    "source": SOURCES.get(a.source, a.source), "file": f, "date": norm_date(a.date), "comment": a.comment}


def main():
    ap = argparse.ArgumentParser(description="풀이를 목록에 등록")
    ap.add_argument("row", nargs="?", help="README 표 한 줄")
    ap.add_argument("--file"); ap.add_argument("--title"); ap.add_argument("--emoji"); ap.add_argument("--url")
    ap.add_argument("--source", default="백준"); ap.add_argument("--tier"); ap.add_argument("--keywords")
    ap.add_argument("--date", default=date.today().isoformat()); ap.add_argument("--comment", default="")
    ap.add_argument("--retry", action="store_true", help="연습장 계정에 다시 풀 문제로 표시 (등록된 풀이면 --file만 지정)")
    ap.add_argument("--practice", help="자작 문제 id (practice/problems/<id>.json), 자작 SQL id(sql-…) 또는 프리미엄 문제 id(lc-146). 지정하면 페이지에서 '여기서 풀기'가 붙는다")
    a = ap.parse_args()
    if a.retry and a.file and not a.title and not a.row:
        mark_registered(a.file.removeprefix("./"))
        return
    if a.row:
        kind, e = from_row(a.row)
    elif a.file and a.title:
        kind, e = from_args(a)
    else:
        ap.error("표 한 줄을 주거나 --file 과 --title 을 지정하세요")
    if a.practice:
        sql_ids = {p["id"] for p in json.loads((ROOT / "practice/sql/index.json").read_text(encoding="utf-8"))}
        if not re.fullmatch(r"lc-\d+", a.practice) and a.practice not in sql_ids \
                and not (ROOT / "practice/problems" / f"{a.practice}.json").is_file():
            sys.exit(f"자작 문제가 없습니다: {a.practice} (practice/problems/ 또는 practice/sql/index.json)")
        e["practice"] = a.practice
    if not (ROOT / e["file"]).is_file():
        sys.exit(f"풀이 파일이 없습니다: {e['file']} (먼저 파일을 제자리에 넣으세요)")
    path = ROOT / ("data/problems.json" if kind == "algo" else "data/sql.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    if any(x.get("file") == e["file"] and x["date"] == e["date"] for x in data):
        sys.exit(f"이미 등록된 풀이입니다: {e['file']} ({e['date']})")
    i = next((i for i, x in enumerate(data) if x["date"] <= e["date"]), len(data))  # 날짜 내림차순 유지, 같은 날은 맨 위
    data.insert(i, e)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"등록: {e['title']} ({e['date']}) → {path.relative_to(ROOT)} {i + 1}번째")
    if a.retry:
        mark_registered(e["file"])


def mark_registered(file):
    import solve_server

    path = ROOT / ("data/sql.json" if file.startswith("SQL/") else "data/problems.json")
    if not any(e.get("file") == file for e in json.loads(path.read_text(encoding="utf-8"))):
        sys.exit(f"등록되지 않은 풀이: {file}")
    try:
        changed = solve_server.mark_retry(file)
    except solve_server.SyncError as error:
        sys.exit(f"풀이 등록됨 · 다시 풀기 확인 실패: {error}\n표시만 재시도: python3 scripts/add.py --file '{file}' --retry")
    print("다시 풀 문제: " + ("표시 완료" if changed else "이미 표시됨"))


if __name__ == "__main__":
    main()
