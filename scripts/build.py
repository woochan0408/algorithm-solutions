#!/usr/bin/env python3
"""문제 목록(data/*.json)에서 README·목록 문서·찾아보기 페이지를 만든다.

  python scripts/build.py            검사 + README.md, LIST.md, SQL/README.md 갱신
  python scripts/build.py --site     위에 더해 _site/ (GitHub Pages) 생성
  python scripts/build.py --check    검사만 하고 파일은 쓰지 않음

문제 정보의 원본은 data/problems.json 과 data/sql.json 이다.
README.md, LIST.md, SQL/README.md 는 이 스크립트가 만드는 결과물이므로 직접 고치지 않는다.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
REPO = "woochan0408/algorithm-solutions"
SITE_URL = "https://woochan0408.github.io/algorithm-solutions/"
BLOB = f"https://github.com/{REPO}/blob/main/"
BOJ_HANDLE = "tesabel48"

# (폴더, 표시 이름, 묶음) — 새 분류는 여기에 한 줄 추가하고 solutions/<폴더>/ 를 만든다.
CATEGORIES = [
    ("BFS_DFS", "BFS/DFS", "탐색"),
    ("Binary_Search", "이분탐색", "탐색"),
    ("Brute_Force", "브루트포스", "탐색"),
    ("Graph", "그래프", "그래프"),
    ("Shortest_Path", "최단경로", "그래프"),
    ("Topological_Sort", "위상정렬", "그래프"),
    ("Union_Find", "유니온파인드", "그래프"),
    ("Stack_Queue", "스택/큐", "자료구조"),
    ("Linked_List", "연결리스트", "자료구조"),
    ("Tree", "트리", "자료구조"),
    ("Segment_Tree", "세그먼트트리", "자료구조"),
    ("DP", "DP", "최적화"),
    ("Greedy", "그리디", "최적화"),
    ("Divide_Conquer", "분할정복", "최적화"),
    ("Implementation", "구현", "기법"),
    ("Backtracking", "백트래킹", "기법"),
    ("Bitmask", "비트마스킹", "기법"),
    ("Two_Pointer", "투포인터", "기법"),
    ("Sliding_Window", "슬라이딩윈도우", "기법"),
    ("String", "문자열", "기법"),
    ("Sorting", "정렬", "기법"),
    ("Math", "수학", "기법"),
    ("Prefix_Sum", "누적합", "기법"),
    ("Etc", "기타", "기법"),
]
CAT_LABEL = {f: l for f, l, _ in CATEGORIES}

TIER_NAMES = ["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Ruby"]
TIER_COLORS = ["#ad5600", "#435f7a", "#ec9a00", "#27b88a", "#00a3e6", "#e0004f"]
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def tier_text(t: dict) -> str:
    """난이도를 짧은 글자로: 백준 G4, 프로그래머스 Lv.2, 그 밖은 적힌 그대로."""
    if t["kind"] == "boj":
        lv = t["level"]
        return "?" if lv == 0 else TIER_NAMES[(lv - 1) // 5][0] + str(5 - (lv - 1) % 5)
    if t["kind"] == "prog":
        return f"Lv.{t['level']}"
    return t.get("label", "")


def tier_group(t: dict) -> str:
    if t["kind"] == "boj":
        return "?" if t["level"] == 0 else TIER_NAMES[(t["level"] - 1) // 5]
    if t["kind"] == "prog":
        return f"Lv.{t['level']}"
    return "기타"


def load():
    problems = json.loads((ROOT / "data/problems.json").read_text(encoding="utf-8"))
    sql = json.loads((ROOT / "data/sql.json").read_text(encoding="utf-8"))
    return problems, sql


def validate(problems, sql):
    errors, warnings = [], []
    listed = set()
    for i, e in enumerate(problems):
        where = f"problems.json #{i + 1} {e.get('title', '?')}"
        for k in ("category", "tier", "title", "source", "date", "comment"):
            if k not in e:
                errors.append(f"{where}: '{k}' 항목이 없습니다")
        if e.get("category") not in CAT_LABEL:
            errors.append(f"{where}: 모르는 분류 '{e.get('category')}' (scripts/build.py 의 CATEGORIES 에 추가)")
        if not DATE_RE.fullmatch(e.get("date", "")):
            errors.append(f"{where}: 날짜 형식은 YYYY-MM-DD ({e.get('date')})")
        t = e.get("tier", {})
        if t.get("kind") not in ("boj", "prog", "etc"):
            errors.append(f"{where}: tier.kind 는 boj/prog/etc")
        f = e.get("file")
        if f is None:
            warnings.append(f"{where}: 풀이 파일이 없습니다 (file: null)")
        elif not (ROOT / f).is_file():
            errors.append(f"{where}: 풀이 파일을 찾을 수 없습니다 → {f}")
        else:
            listed.add(f)
            if f.split("/")[1] != e.get("category"):
                errors.append(f"{where}: 분류({e.get('category')})와 파일 폴더가 다릅니다 → {f}")
    for i, e in enumerate(sql):
        where = f"sql.json #{i + 1} {e.get('title', '?')}"
        if not DATE_RE.fullmatch(e.get("date", "")):
            errors.append(f"{where}: 날짜 형식은 YYYY-MM-DD ({e.get('date')})")
        f = e.get("file")
        if not f or not (ROOT / f).is_file():
            errors.append(f"{where}: 풀이 파일을 찾을 수 없습니다 → {f}")
        else:
            listed.add(f)
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "solutions").glob("*/*.md")}
    on_disk |= {p.relative_to(ROOT).as_posix() for p in (ROOT / "SQL/solves").glob("*.md")}
    for f in sorted(on_disk - listed):
        warnings.append(f"목록에 없는 풀이 파일: {f} (python scripts/add.py 로 등록)")
    return errors, warnings


# ───────────────────────── 난이도 그림 (저장소 안에 둔다) ─────────────────────────

def write_tier_svgs():
    d = ROOT / "assets/tier"
    d.mkdir(parents=True, exist_ok=True)
    for lv in range(1, 31):
        color = TIER_COLORS[(lv - 1) // 5]
        text = tier_text({"kind": "boj", "level": lv})
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="34" height="20" viewBox="0 0 34 20" role="img" aria-label="{text}">'
            f'<rect width="34" height="20" rx="5" fill="{color}"/>'
            f'<text x="17" y="14.3" text-anchor="middle" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" '
            f'font-size="11.5" font-weight="700" fill="#fff">{text}</text></svg>\n'
        )
        p = d / f"{lv}.svg"
        if not p.exists() or p.read_text(encoding="utf-8") != svg:
            p.write_text(svg, encoding="utf-8")
    # 프로그래머스 레벨: 레벨마다 색을 달리한 같은 모양의 배지
    for lv, color in enumerate(["#2f8fd8", "#2f9e55", "#e2703a", "#d6423a", "#9b4fd0"], start=1):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="38" height="20" viewBox="0 0 38 20" role="img" aria-label="Lv.{lv}">'
            f'<rect width="38" height="20" rx="5" fill="{color}"/>'
            f'<text x="19" y="14.3" text-anchor="middle" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" '
            f'font-size="11.5" font-weight="700" fill="#fff">Lv.{lv}</text></svg>\n'
        )
        p = d / f"lv{lv}.svg"
        if not p.exists() or p.read_text(encoding="utf-8") != svg:
            p.write_text(svg, encoding="utf-8")


# ───────────────────────── 마크다운 문서 ─────────────────────────

def md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def md_link(text: str, target: str | None) -> str:
    return f"[{md_escape(text)}]({target})" if target else md_escape(text)


def nb(date: str) -> str:
    """표에서 날짜가 줄바꿈되지 않게 한다."""
    return date.replace("-", "&#8209;")


def file_link(f: str | None, prefix: str = "") -> str:
    return f"[풀&#8288;이]({prefix}{quote(f)})" if f else "—"


def tier_md(t: dict, prefix: str = "") -> str:
    if t["kind"] == "boj" and t["level"]:
        return f'<img src="{prefix}assets/tier/{t["level"]}.svg" height="18" alt="{tier_text(t)}">'
    if t["kind"] == "prog" and 1 <= t["level"] <= 5:
        return f'<img src="{prefix}assets/tier/lv{t["level"]}.svg" height="18" alt="Lv.{t["level"]}">'
    return tier_text(t)


def problem_row(e: dict, prefix: str = "") -> str:
    name = (e["emoji"] + " " if e.get("emoji") else "") + e["title"]
    return "| {} | {} | {} | {} | {} | {} | {} |".format(
        nb(e["date"]), tier_md(e["tier"], prefix), md_link(name, e.get("url")), CAT_LABEL[e["category"]],
        e["source"], file_link(e.get("file"), prefix), md_escape(e["comment"]),
    )


GENERATED = "<!-- 이 파일은 scripts/build.py 가 data/ 에서 만듭니다. 직접 고치지 마세요. -->\n"


# README 에서 링크는 글자 대신 버튼(배지)으로 보여 준다.
CAT_COLOR = {"BFS/DFS": "00C853", "분할정복": "7C4DFF", "DP": "FF5252", "그리디": "FFA000", "이분탐색": "00BCD4", "정렬": "FFCA28", "구현": "FF69B4", "브루트포스": "E91E63", "누적합": "9E9E9E", "백트래킹": "FF6F00", "최단경로": "2196F3", "유니온파인드": "5C6BC0", "스택/큐": "3F51B5", "트리": "8BC34A", "비트마스킹": "607D8B", "투포인터": "009688", "기타": "9E9E9E", "그래프": "5C6BC0", "수학": "673AB7", "세그먼트트리": "795548", "슬라이딩윈도우": "00ACC1", "문자열": "F44336", "위상정렬": "4CAF50"}
KW_COLOR = {"GROUP BY": "9B59B6", "NULL 처리": "F44336", "CTE": "3F51B5", "CASE WHEN": "FF9800", "JOIN": "4A90D9", "윈도우 함수": "E91E63", "HAVING": "8E44AD", "날짜": "009688", "문자열": "4CAF50", "서브쿼리": "2E86AB", "집합 연산": "00BCD4"}


def _sh(t: str) -> str:
    return quote(str(t).replace("-", "--").replace("_", "__"), safe="")


def button(label: str, msg: str, href: str, color: str = "24292F") -> str:
    """큰 버튼: 이동용 링크."""
    return f'<a href="{href}"><img src="https://img.shields.io/badge/{_sh(label)}-{_sh(msg)}-{color}?style=for-the-badge" alt="{label} {msg}"></a>'


def chip(label: str, msg, href: str | None, color: str) -> str:
    """작은 버튼: 분류·키워드."""
    name = _sh(label) + (f"-{_sh(msg)}" if msg != "" else "")
    img = f'<img src="https://img.shields.io/badge/{name}-{color}?style=flat-square" alt="{label}">'
    return f'<a href="{href}">{img}</a>' if href else img


def render_readme(problems, sql) -> str:
    last = max(e["date"] for e in problems + sql)
    counts = Counter(e["category"] for e in problems)
    out = [GENERATED, "# Algorithm Solutions\n"]
    out.append(f"코딩테스트 문제 풀이 기록입니다. 알고리즘 **{len(problems)}**문제, SQL **{len(sql)}**문제 · 마지막 풀이 {last}\n")
    out.append(" ".join([
        button("풀이 찾아보기", "페이지 열기", SITE_URL, "1F6FEB"),
        button("전체 목록", f"{len(problems)}문제", "LIST.md"),
        button("SQL", f"{len(sql)}문제", "SQL/README.md"),
        f'<a href="https://solved.ac/{BOJ_HANDLE}"><img src="http://mazassumnida.wtf/api/mini/generate_badge?boj={BOJ_HANDLE}" height="28" alt="solved.ac"></a>',
    ]) + "\n")
    out.append("페이지에서 문제 이름·번호·풀이 본문 검색, 분류·난이도·출처 필터, 다시 풀 문제 모아 보기를 하고, 자작 문제는 그 자리에서 풀고 채점합니다.\n")
    out.append("## 최근 푼 문제\n")
    out.append("| 날&#8288;짜 | 난이도 | 문제 | 분류 | 풀&#8288;이 | 메모 |")
    out.append("|:--:|:--:|:--|:--:|:--:|:--|")
    for e in problems[:10]:
        name = (e["emoji"] + " " if e.get("emoji") else "") + e["title"]
        memo = md_escape(e["comment"])
        out.append(f"| {nb(e['date'])} | {tier_md(e['tier'])} | {md_link(name, e.get('url'))} | {CAT_LABEL[e['category']]} | {file_link(e.get('file'))} | {memo.strip()} |")
    out.append("\n" + button("전체 목록", "LIST.md", "LIST.md") + " " + button("검색 · 필터", "페이지에서 보기", SITE_URL, "1F6FEB") + "\n")
    out.append("## 분류\n")
    out.append("| 묶음 | 분류 (문제 수) |")
    out.append("|:--:|:--|")
    for g in dict.fromkeys(g for _, _, g in CATEGORIES):
        cells = [chip(l, counts.get(f, 0), f"solutions/{f}", CAT_COLOR.get(l, "6E7781")) for f, l, gg in CATEGORIES if gg == g]
        out.append(f"| {g} | {' '.join(cells)} |")
    out.append("\n## SQL\n")
    out.append(f"SQL 풀이 {len(sql)}문제\n")
    out.append(button("SQL 목록", "SQL/README.md", "SQL/README.md") + " " + button("SQL", "페이지에서 보기", SITE_URL + "#sql", "1F6FEB") + "\n")
    out.append("## 풀이 추가하기\n")
    out.append("풀이 파일을 `solutions/<분류>/`에 넣고 `python scripts/add.py`로 목록에 등록합니다. "
               "`main`에 올리면 GitHub Actions가 목록을 검사하고 이 README와 페이지를 다시 만듭니다.\n")
    out.append(button("자세한 절차", "CLAUDE.md", "CLAUDE.md") + "\n")
    return "\n".join(out)


def render_list(problems) -> str:
    out = [GENERATED, f"# 알고리즘 풀이 전체 목록 ({len(problems)}문제)\n",
           button("검색 · 필터", "페이지에서 보기", SITE_URL, "1F6FEB") + " " + button("처음으로", "README", "README.md") + "\n",
           "| 날&#8288;짜 | 난이도 | 문제 | 분류 | 출처 | 풀&#8288;이 | 메모 |", "|:--:|:--:|:--|:--:|:--:|:--:|:--|"]
    out += [problem_row(e) for e in problems]
    return "\n".join(out) + "\n"


def render_sql_readme(sql) -> str:
    out = [GENERATED, f"# SQL 문제 풀이 ({len(sql)}문제)\n",
           button("검색 · 키워드 필터", "페이지에서 보기", SITE_URL + "#sql", "1F6FEB") + " " + button("알고리즘", "README", "../README.md") + "\n",
           "| 날&#8288;짜 | 문제 | 키워드 | 출&#8288;처 | 풀&#8288;이 | 메모 |", "|:--:|:--|:--|:--:|:--:|:--|"]
    for e in sorted(sql, key=lambda e: e["date"], reverse=True):
        kws = " ".join(chip(k, "", None, KW_COLOR.get(k, "6E7781")) for k in e["keywords"])
        f = quote(e["file"][len("SQL/"):])
        out.append(f"| {nb(e['date'])} | {md_link(e['title'], e.get('url'))} | {kws} | {"&#8288;".join(e['source'])} | [풀&#8288;이]({f}) | {md_escape(e['comment'])} |")
    return "\n".join(out) + "\n"


def write_if_changed(path: Path, text: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


# ───────────────────────── 찾아보기 페이지 ─────────────────────────

def slug(f: str) -> str:
    return hashlib.sha1(f.encode("utf-8")).hexdigest()[:10]


def build_site(problems, sql, out: Path):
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

    md = MarkdownIt("commonmark", {"html": False, "linkify": True, "highlight": hl}).enable("linkify").enable("table").enable("strikethrough")

    if out.exists():
        shutil.rmtree(out)
    (out / "p").mkdir(parents=True)
    search = {}

    def render(f):
        s = slug(f)
        if s in search:
            return s
        text = (ROOT / f).read_text(encoding="utf-8")
        body = re.sub(r"\A\s*# [^\n]*\n", "", text)  # 제목 줄은 화면 머리에 따로 보여 준다
        (out / "p" / f"{s}.html").write_text(md.render(body), encoding="utf-8")
        search[s] = re.sub(r"\s+", " ", text).lower()
        return s

    seen = Counter()

    def pack(e, kind):
        d = dict(e)
        d["kind"] = kind
        d["slug"] = render(e["file"]) if e.get("file") else None
        base = d["slug"] or slug(e["title"])
        seen[(base, e["date"])] += 1
        n = seen[(base, e["date"])]
        d["id"] = f"{base}-{e['date']}" + (f"-{n}" if n > 1 else "")
        if kind == "algo":
            d["cat"] = CAT_LABEL[e["category"]]
            d["tierText"] = tier_text(e["tier"])
            d["tierGroup"] = tier_group(e["tier"])
            m = re.search(r"(\d{3,})", (e.get("url") or "") + " " + (e.get("file") or ""))
            d["num"] = m.group(1) if m else ""
        else:
            m = re.search(r"(\d{3,})", (e.get("url") or "") + " " + e["file"])
            d["num"] = m.group(1) if m else ""
        return d

    # 자작 문제(이 사이트에서 직접 푸는 문제). 풀이 글이 아직 없는 문제도 목록에 올린다.
    pidx = json.loads((ROOT / "practice/problems/index.json").read_text(encoding="utf-8"))
    algo = [pack(e, "algo") for e in problems]
    linked = {e.get("practice") for e in problems}
    by_label = {l: f for f, l, _ in CATEGORIES}
    by_label.update({f: f for f, _, _ in CATEGORIES})
    by_label.update({"BFS": "BFS_DFS", "DFS": "BFS_DFS"})
    for e in problems:
        if e.get("practice") and not re.fullmatch(r"lc-\d+", e["practice"]) and e["practice"] not in {x["id"] for x in pidx}:
            raise SystemExit(f"::error::{e['title']}: practice/problems 에 {e['practice']} 문제가 없습니다")
    for x in pidx:
        if x["id"] in linked:
            continue
        folder = by_label.get(x["type"], CATEGORIES[-1][0])
        lv = re.search(r"(\d)", x["level"])
        tier = {"kind": "prog", "level": int(lv.group(1))} if lv else {"kind": "etc", "label": x["level"]}
        # 코드 읽기 문제(C · Java, practice/tools/build_code.py)는 분류 대신 "C 코드 읽기" 같은 이름으로 묶는다
        algo.insert(0, {"kind": "algo", "slug": None, "id": "practice-" + x["id"], "practice": x["id"], "todo": True,
                        "category": folder, "cat": x["type"] if x.get("kind") else CAT_LABEL[folder], "tier": tier, "tierText": tier_text(tier),
                        "tierGroup": tier_group(tier), "emoji": "", "title": x["title"], "url": None, "source": "자작",
                        "file": None, "date": "", "comment": "", "num": ""})
    shutil.copytree(ROOT / "practice/problems", out / "problems")
    for f in ("worker.js", "harness.py", "sqlworker.js", "sqlcompat.js"):
        shutil.copy(ROOT / "practice" / f, out / f)
    for f in ("theory.js", "theory.css", "theory-films.js", "theory-films.css", "theory-books.js", "theory-books.css"):
        if (ROOT / "site" / f).exists():
            shutil.copy(ROOT / "site" / f, out / f)
    # 이론 탭: 암호화된 파일만 올라간다 (원본은 private/theory, scripts/theory_lock.py 가 만든다). kit 은 개념서 쪽의 틀이다
    theory = []
    if (ROOT / "practice/theory-lock/index.json").exists():
        shutil.copytree(ROOT / "practice/theory-lock", out / "thl")
        theory = json.loads((ROOT / "practice/theory-lock/index.json").read_text(encoding="utf-8"))
    if (ROOT / "site/kit").exists():
        shutil.copytree(ROOT / "site/kit", out / "kit")
    # 홈 화면에 추가했을 때의 이름·아이콘
    shutil.copy(ROOT / "site/manifest.webmanifest", out / "manifest.webmanifest")
    shutil.copytree(ROOT / "site/icons", out / "icons")
    # 리트코드 연습: 암호화된 파일만 올라간다 (원본은 private/lc, scripts/lc_build.py 가 만든다)
    has_lc = (ROOT / "practice/lc/key.json").exists()
    if has_lc:
        shutil.copytree(ROOT / "practice/lc", out / "lc")

    # 자작 SQL 문제: practice/sql/<이름>.md (벨로그 글과 같은 형식) → 문제 설명·표 만들기 코드·기대 결과
    sidx = json.loads((ROOT / "practice/sql/index.json").read_text(encoding="utf-8"))
    (out / "sqlp").mkdir()
    md_plain = MarkdownIt("commonmark", {"html": False, "highlight": hl}).enable("table")

    def table_row(line):
        return [c.strip() for c in line.strip().strip("|").split("|")]

    for x in sidx:
        text = (ROOT / "practice/sql" / x["src"]).read_text(encoding="utf-8")
        cut = re.search(r"^##\s*💻?\s*(실습 코드|SQL 작성용)", text, re.M)
        res = re.search(r"^##\s*✅?\s*(예시 결과|기대 출력|실행 후 결과)", text, re.M)
        code = re.search(r"```sql\n(.*?)```", text[cut.start():], re.S) if cut else None
        if not (cut and res and code):
            raise SystemExit(f"::error::practice/sql/{x['src']}: '예시 결과'(또는 '기대 출력') 표와 '실습 코드' sql 블록이 필요합니다")
        rows = []  # 제목 바로 아래의 첫 표만 기대 결과로 읽는다 (뒤에 해설 표가 더 있을 수 있다)
        for l in text[res.start():cut.start()].splitlines()[1:]:
            if l.strip().startswith("|"):
                rows.append(table_row(l))
            elif rows:
                break
        expected = {"columns": rows[0], "rows": [[None if v == "NULL" else v for v in r] for r in rows[2:]]}
        # 문제 글의 정렬 규칙이 두 가지로 읽힐 때, 예시 표에서 두 행을 맞바꾼 결과도 정답으로 받는다 (index.json 의 altSwap)
        alts = []
        for a, b in x.get("altSwap", []):
            r2 = [list(r) for r in expected["rows"]]
            r2[a], r2[b] = r2[b], r2[a]
            alts.append({"columns": expected["columns"], "rows": r2})
        body = re.sub(r"\n-{3,}\s*$", "\n", text[:cut.start()].rstrip())
        # 실습 문제(INSERT·CREATE·GRANT …): 제출한 문장을 실행한 뒤 '확인 쿼리'를 돌려 그 결과를 표와 견준다
        chk = re.search(r"^##\s*🔎?\s*확인 쿼리.*?```sql\n(.*?)```", text[cut.start():], re.S | re.M)
        packed = {
            "id": x["id"], "title": x["title"], "description": md_plain.render(body), "setup": code.group(1),
            "expected": expected, "expectedAlt": alts, "template": x.get("template", "-- 코드를 입력하세요\nSELECT \n"),
        }
        if chk:
            packed["after"] = chk.group(1).strip()
            packed["description"] += md_plain.render("### 채점 방법\n\n제출한 문장을 실행한 뒤 아래 확인 쿼리를 돌려, 그 결과를 **실행 후 결과** 표와 비교합니다.\n\n```sql\n" + packed["after"] + "\n```\n")
        (out / "sqlp" / f"{x['id']}.json").write_text(json.dumps(packed, ensure_ascii=False), encoding="utf-8")
    sql_packed = [pack(e, "sql") for e in sorted(sql, key=lambda e: e["date"], reverse=True)]
    slinked = {e.get("practice") for e in sql}
    for e in sql:
        if e.get("practice") and e["practice"] not in {x["id"] for x in sidx}:
            raise SystemExit(f"::error::{e['title']}: practice/sql/index.json 에 {e['practice']} 문제가 없습니다")
    for x in reversed(sidx):
        if x["id"] not in slinked:
            sql_packed.insert(0, {"kind": "sql", "slug": None, "id": "practice-" + x["id"], "practice": x["id"], "todo": True,
                                  "keywords": x.get("kw", []), "emoji": x.get("emoji", ""), "title": x["title"], "url": x.get("url"), "source": "자작",
                                  "file": None, "date": "", "comment": "", "num": ""})
    for e in sql_packed:
        if e.get("practice") and not e.get("emoji"):
            e["emoji"] = next((x.get("emoji", "") for x in sidx if x["id"] == e["practice"]), "")
    # 자작 문제의 난이도(Lv.1~5)와 도메인은 practice/sql/index.json 의 lv · domain 에서 온다
    sby = {x["id"]: x for x in sidx}
    for e in sql_packed:
        x = sby.get(e.get("practice"))
        if x:
            if x.get("lv"):
                e["lv"] = x["lv"]
            if x.get("domain"):
                e["domain"] = x["domain"]

    data = {
        "algo": algo,
        "practice": pidx,
        # 정처기 실습은 이론 책에서 열 수 있도록 풀이용 색인에만 남긴다.
        "sql": [e for e in sql_packed if e.get("domain") != "정처기 실습"],
        "sqlPractice": [{"id": x["id"], "title": x["title"]} for x in sidx],
        "categories": [l for _, l, _ in CATEGORIES] + sorted({x["type"] for x in pidx if x.get("kind")}),
        "blob": BLOB,
        "repo": f"https://github.com/{REPO}",
        "boj": BOJ_HANDLE,
        "lc": has_lc,
        "theory": theory,
    }
    (out / "search.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")
    tpl = (ROOT / "site/template.html").read_text(encoding="utf-8")
    # 책장 화면이 바뀌면 이전 배포의 스크립트 캐시를 재사용하지 않는다.
    for asset in ("theory.js", "theory.css", "theory-films.js", "theory-films.css"):
        if (out / asset).exists():
            version = hashlib.sha256((out / asset).read_bytes()).hexdigest()[:12]
            tpl = tpl.replace(f'"{asset}"', f'"{asset}?v={version}"')
    light = HtmlFormatter(style="xcode").get_style_defs(".md pre")
    dark = HtmlFormatter(style="github-dark").get_style_defs("[data-theme=dark] .md pre")
    dark = "\n".join(l for l in dark.splitlines() if "background" not in l.split("{")[0] or ".md pre ." in l)
    page = (tpl.replace("/*__PYGMENTS_LIGHT__*/", light)
               .replace("/*__PYGMENTS_DARK__*/", dark)
               .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site: {out} · 풀이 {len(search)}개 · 알고리즘 {len(problems)} · SQL {len(sql)}")


def main():
    args = set(sys.argv[1:])
    problems, sql = load()
    errors, warnings = validate(problems, sql)
    for w in warnings:
        print(f"::warning::{w}")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        print(f"검사 실패: 오류 {len(errors)}건")
        sys.exit(1)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import theory_build
    if "--site" not in args:
        theory_build.build(None)
    print(f"검사 통과: 알고리즘 {len(problems)} · SQL {len(sql)} · 경고 {len(warnings)}건")
    if "--check" in args:
        return
    write_tier_svgs()
    changed = [name for name, text in (
        ("README.md", render_readme(problems, sql)),
        ("LIST.md", render_list(problems)),
        ("SQL/README.md", render_sql_readme(sql)),
    ) if write_if_changed(ROOT / name, text)]
    print("갱신:", ", ".join(changed) if changed else "변경 없음")
    if "--site" in args:
        build_site(problems, sql, ROOT / "_site")


if __name__ == "__main__":
    main()
