#!/usr/bin/env python3
"""코드 읽기 문제(C · Java)를 검증하고 practice/problems/ 에 싣는다.

문제 하나 = practice/code/<id>.md. 페이지에서는 실행하지 않고(브라우저에 C·Java 실행기가 없다) 글자로 채점하므로,
여기서 실제로 컴파일·실행해 정답이 맞는지 먼저 확인한다.

    uv run --no-project --with-requirements requirements.txt python practice/tools/build_code.py [id …]
    python3 practice/tools/build_code.py --check [id …]     컴파일·실행 검증만 (파일을 쓰지 않는다. markdown-it 없이 돈다)

문제 글의 형식:

    # 제목
    - id: c-ptr-walk          영문 소문자·숫자·하이픈. c- 또는 java- 로 시작 (파일 이름과 같다)
    - lang: c                 c | java
    - kind: trace             trace(출력 쓰기) | blank(빈칸 채우기)
    - level: 1                1~3
    - topic: 포인터와 배열       목록의 검색어·풀이 화면의 꼬리표

    ## 문제 설명               마크다운
    ## 코드                    ```c 또는 ```java 블록 하나. Java 는 public class Main.
    ## 출력                    ``` 블록 하나. 코드를 실행한 표준 출력 그대로. trace 는 이것이 정답이고, blank 는 문제에 보여 준다.
    ## 빈칸                    blank 만. 한 줄에 "① 정답 | 같은 뜻의 다른 답 | …"
    ## 오답                    blank 만(선택). "① 틀린 답 | …" — 넣어 보면 컴파일이 안 되거나 출력이 달라야 한다.
    ## 해설                    마크다운. 손으로 따라가는 표가 중심.

빈칸은 코드 안에 주석 한 쌍으로 표시한다:  sum += /*①*/arr[i]/*①*/;   → 페이지에서는 그 자리가 ( ① ) 로 보인다.
검증: 코드를 그대로 돌린 출력이 '출력'과 같아야 하고, 빈칸의 다른 답을 하나씩 넣어도 같은 출력이 나와야 한다.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "practice/code"
OUT = ROOT / "practice/problems"
MARKS = "①②③④⑤⑥"
LANG = {"c": "C", "java": "Java"}
KIND = {"trace": "출력 쓰기", "blank": "빈칸 채우기"}


def norm(s):
    lines = [l.rstrip() for l in s.replace("\r", "").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


def tight(s):
    """빈칸 답을 견줄 때: 공백을 모두 지운다(페이지의 채점과 같다)."""
    return re.sub(r"\s+", "", s)


def parse(path):
    text = path.read_text(encoding="utf-8")
    head, *secs = re.split(r"^## +", text, flags=re.M)
    m = re.match(r"\s*# +(.+)", head)
    if not m:
        raise ValueError("첫 줄에 '# 제목'이 필요합니다")
    p = {"title": m.group(1).strip()}
    for k, v in re.findall(r"^- *(\w+) *: *(.+)$", head, flags=re.M):
        p[k] = v.strip()
    sec = {}
    for s in secs:
        name, _, body = s.partition("\n")
        sec[name.strip()] = body.strip("\n")
    for k in ("id", "lang", "kind", "level", "topic"):
        if k not in p:
            raise ValueError(f"머리말에 '- {k}: …'가 필요합니다")
    if p["id"] != path.stem or not re.fullmatch(r"(c|java)-[a-z0-9-]+", p["id"]):
        raise ValueError("id 는 파일 이름과 같고 c- 또는 java- 로 시작해야 합니다")
    if p["lang"] not in LANG or p["kind"] not in KIND or p["level"] not in "123" or not p["id"].startswith(p["lang"] + "-"):
        raise ValueError("lang(c|java) · kind(trace|blank) · level(1~3) 을 확인합니다. id 는 lang 으로 시작합니다")
    for k in ("문제 설명", "코드", "출력", "해설"):
        if not sec.get(k, "").strip():
            raise ValueError(f"'## {k}' 단락이 필요합니다")
    code = re.search(r"```(\w+)\n(.*?)\n```", sec["코드"], re.S)
    if not code or code.group(1) != p["lang"]:
        raise ValueError(f"'## 코드'에 ```{p['lang']} 블록이 필요합니다")
    out = re.search(r"```[^\n]*\n(.*?)\n?```", sec["출력"], re.S)
    if not out:
        raise ValueError("'## 출력'에 ``` 블록이 필요합니다")
    p.update(code=code.group(2), output=norm(out.group(1)), desc=sec["문제 설명"], editorial=sec["해설"])

    def marked(body):
        d = {}
        for line in body.splitlines():
            line = line.strip()
            if line and line[0] in MARKS:
                d[line[0]] = [re.sub(r"^`|`$", "", x.strip()) for x in line[1:].split("|") if x.strip()]
        return d

    used = [c for c in MARKS if f"/*{c}*/" in p["code"]]
    if p["kind"] == "blank":
        p["blanks"], p["wrong"] = marked(sec.get("빈칸", "")), marked(sec.get("오답", ""))
        if not used or list(p["blanks"]) != used or used != list(MARKS[:len(used)]):
            raise ValueError("코드의 /*①*/…/*①*/ 표시와 '## 빈칸'의 줄이 ①부터 차례로 맞아야 합니다")
        for c in used:
            inner = re.findall(re.escape(f"/*{c}*/") + r"(.*?)" + re.escape(f"/*{c}*/"), p["code"], re.S)
            if len(inner) != 1 or "\n" in inner[0]:
                raise ValueError(f"빈칸 {c} 은 한 줄 안에서 주석 한 쌍으로 감쌉니다")
            if tight(inner[0]) != tight(p["blanks"][c][0]):
                raise ValueError(f"빈칸 {c} 의 첫 답({p['blanks'][c][0]})이 코드에 적힌 것({inner[0]})과 다릅니다")
    elif used:
        raise ValueError("trace 문제의 코드에는 빈칸 표시를 넣지 않습니다")
    return p


def execute(lang, code, work):
    """(표준 출력, 오류). 컴파일 경고는 오류로 치지 않는다."""
    if lang == "c":
        (work / "main.c").write_text(code, encoding="utf-8")
        c = subprocess.run(["clang", "-std=c11", "-w", "-o", str(work / "a.out"), str(work / "main.c")], capture_output=True, text=True)
        if c.returncode:
            return None, "컴파일 실패: " + c.stderr.strip()[:300]
        cmd = [str(work / "a.out")]
    else:
        if not re.search(r"public\s+class\s+Main\b", code):
            return None, "Java 코드는 public class Main 이어야 합니다"
        (work / "Main.java").write_text(code, encoding="utf-8")
        c = subprocess.run(["javac", "-nowarn", "-d", str(work), str(work / "Main.java")], capture_output=True, text=True)
        if c.returncode:
            return None, "컴파일 실패: " + c.stderr.strip()[:300]
        cmd = ["java", "-cp", str(work), "Main"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return None, "10초 안에 끝나지 않았습니다"
    if r.returncode:
        return None, f"종료 코드 {r.returncode}: {r.stderr.strip()[:200]}"
    return norm(r.stdout), ""


def fill(code, mark, text):
    return re.sub(re.escape(f"/*{mark}*/") + r".*?" + re.escape(f"/*{mark}*/"), lambda _: text, code, flags=re.S)


def verify(p):
    errs = []
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)
        out, err = execute(p["lang"], p["code"], work)
        if err:
            return [err]
        if out != p["output"]:
            return [f"실행한 출력이 '## 출력'과 다릅니다.\n--- 실행\n{out}\n--- 문제 글\n{p['output']}"]
        if not out.strip():
            errs.append("출력이 비어 있습니다")
        if p["kind"] == "blank":
            for c, alts in p["blanks"].items():
                for a in alts[1:]:
                    o, e = execute(p["lang"], fill(p["code"], c, a), work)
                    if e or o != p["output"]:
                        errs.append(f"빈칸 {c} 의 다른 답 `{a}` 을 넣으면 {'실행되지 않습니다: ' + e if e else '출력이 달라집니다'}")
            for c, alts in p["wrong"].items():
                for a in alts:
                    o, e = execute(p["lang"], fill(p["code"], c, a), work)
                    if not e and o == p["output"]:
                        errs.append(f"빈칸 {c} 의 오답 `{a}` 을 넣어도 같은 출력이 나옵니다(정답으로 받아야 합니다)")
    return errs


def render(p):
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

    md = MarkdownIt("commonmark", {"html": False, "highlight": hl}).enable("table")
    code = p["code"]
    marks = [c for c in MARKS if f"/*{c}*/" in code]
    for i, c in enumerate(marks):
        code = fill(code, c, f"BLANKx{i}x")
    code_html = md.render(f"```{p['lang']}\n{code}\n```\n")
    for i, c in enumerate(marks):
        code_html = code_html.replace(f"BLANKx{i}x", f'<span class="cblank">{c}</span>')
    lines = len(p["output"].split("\n"))
    desc = md.render(p["desc"]) + "<h3>코드</h3>" + code_html
    if p["kind"] == "blank":
        desc += "<h3>실행 결과</h3>" + md.render(f"```\n{p['output']}\n```\n")
        desc += f"<h3>답 쓰는 법</h3><p>오른쪽 칸에 빈칸 {marks[0]}{'~' + marks[-1] if len(marks) > 1 else ''}에 들어갈 코드를 <b>한 줄에 하나씩</b> 순서대로 씁니다. 공백은 채점하지 않습니다.</p>"
        template = "".join(f"{c} \n" for c in marks)
    else:
        desc += f"<h3>답 쓰는 법</h3><p>오른쪽 칸에 프로그램이 화면에 찍는 내용을 <b>그대로</b> 씁니다. 줄바꿈과 띄어쓰기도 출력의 일부입니다{'' if lines == 1 else f'(이 문제의 출력은 {lines}줄)'}.</p>"
        template = ""
    data = {"id": p["id"], "title": p["title"], "kind": p["kind"], "lang": p["lang"], "type": f"{LANG[p['lang']]} 코드 읽기",
            "level": f"Lv. {p['level']}", "topic": p["topic"], "description": desc, "template": template,
            "editorial": md.render(p["editorial"]), "output": p["output"]}
    if p["kind"] == "blank":
        data["blanks"] = [p["blanks"][c] for c in marks]
    return data


def main():
    args = sys.argv[1:]
    check = "--check" in args
    want = [a for a in args if not a.startswith("--")]
    files = sorted(SRC.glob("*.md"))
    if want:
        files = [f for f in files if f.stem in want]
        missing = set(want) - {f.stem for f in files}
        if missing:
            sys.exit(f"없는 문제: {', '.join(sorted(missing))}")
    bad, built = 0, []
    for f in files:
        try:
            p = parse(f)
            errs = verify(p)
        except ValueError as e:
            p, errs = None, [str(e)]
        if errs:
            bad += 1
            print(f"✗ {f.stem}")
            for e in errs:
                print("    " + e.replace("\n", "\n    "))
            continue
        extra = "" if p["kind"] == "trace" else " · 빈칸 " + ", ".join(f"{c} {len(a)}개" + (f"(오답 {len(p['wrong'].get(c, []))})" if p["wrong"].get(c) else "") for c, a in p["blanks"].items())
        print(f"✓ {p['id']} · {LANG[p['lang']]} {KIND[p['kind']]} · 출력 {len(p['output'].splitlines())}줄{extra}")
        built.append(p)
    if bad:
        sys.exit(f"\n{bad}개 문제 실패 / {len(files)}")
    print(f"\n{len(files)}개 문제 모두 통과")
    if check:
        return
    for p in built:
        d = render(p)
        (OUT / f"{p['id']}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # 색인: 파이썬 자작 문제(build_problems.py 가 쓴다)는 그대로 두고, 코드 읽기 문제만 바꿔 넣는다
    ip = OUT / "index.json"
    index = json.loads(ip.read_text(encoding="utf-8"))
    mine = {p["id"]: p for p in built}
    all_ids = {f.stem for f in SRC.glob("*.md")}
    index = [x for x in index if not x.get("kind") or (x["id"] in all_ids and x["id"] not in mine)]
    order = {"c": 0, "java": 1}
    index += [{"id": p["id"], "title": p["title"], "type": f"{LANG[p['lang']]} 코드 읽기", "level": f"Lv. {p['level']}", "kind": p["kind"], "lang": p["lang"], "topic": p["topic"]} for p in built]
    plain = [x for x in index if not x.get("kind")]
    code = sorted((x for x in index if x.get("kind")), key=lambda x: (order[x["lang"]], int(x["level"][-1]), x["id"]))
    ip.write_text(json.dumps(plain + code, ensure_ascii=False, indent=2), encoding="utf-8")
    for f in OUT.glob("*.json"):                                # 글이 없어진 문제의 파일은 지운다
        if f.stem != "index" and re.match(r"(c|java)-", f.stem) and f.stem not in all_ids:
            try:
                if json.loads(f.read_text(encoding="utf-8")).get("kind"):
                    f.unlink()
            except Exception:
                pass
    print(f"practice/problems 에 {len(built)}개 씀 · 색인의 코드 읽기 문제 {len(code)}개")


if __name__ == "__main__":
    main()
