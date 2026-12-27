#!/usr/bin/env python3
"""문제 풀이 기록 도구 — solve 스킬이 쓴다.

풀이 한 번에 필요한 정보(문제 정보, 시작 시각, 받은 코드, 힌트·제출 횟수, 사용자가 한 말)를
private/solve/<키>.json 한 파일에 모은다. 세션이 바뀌어도 이 파일만 읽으면 이어 갈 수 있고,
리뷰 글 뼈대(시간 표·실패한 코드·성공한 코드)를 기록에서 바로 만든다.

  solve.py login                                      연습장 로그인 (세션은 루트 .env)
  solve.py start <키> [--title T --tier G4 --url U] [--sql]
                                                      시작. 키: 121 | lc-121 | boj-1234 | prog-42584 | <자작 id> | sql-<자작 SQL id>
                                                      프로그래머스·해커랭크 등 SQL 문제는 --sql 을 붙인다 (리트코드 SQL·sql-… 는 저절로)
  solve.py desc                                       문제 설명만 출력 (해설·정답은 읽지 않는다)
  solve.py code [--file F] [--note 메모] [--submit ok|wrong|syntax|runtime]
                                                      받은 코드를 기록 (--file 없으면 표준 입력)
  solve.py hint | answer                              힌트 요청 / 정답 요청 횟수 +1
  solve.py submit ok|wrong|syntax|runtime             제출 결과 기록
  solve.py say "사용자가 한 말"                        감상 기록 (리뷰 글에는 넣지 않는다 — 느낀점은 사용자가 쓴다)
  solve.py miss "틀린 것" "올바른 것"                  실수 표 한 줄
  solve.py status [--codes] [--sync]                  로컬 요약, --sync 로 서버 새로 조회
  solve.py finish [--minutes 20]                      연습장 정답 코드와 시간·횟수 확정
  solve.py time 20 | time auto                        로컬 총 시간 지정(분) 또는 해제
  solve.py info                                       제목·링크·난이도·파일 경로
  solve.py draft --category Greedy --emoji 📈 [--failed 1,2] [--comment 메모]
  solve.py draft --keywords "JOIN,GROUP BY" [--emoji 📔] [--failed 1] [--comment 메모]   (SQL 문제)
                                                      리뷰 글 뼈대를 private/solve/<키>.md 에 쓴다
  solve.py copy                                       리뷰 글을 클립보드에 넣고 벨로그 제목을 출력
  solve.py pull <글 주소>                              벨로그 최종본을 받아 초안과 다른 줄만 출력
  solve.py save [--retry]                             풀이 글 저장 + 목록 등록 + 검사
  solve.py retry                                      등록된 풀이를 계정에 다시 풀 문제로 표시

키를 생략한 명령은 마지막에 start 한 문제를 쓴다. 다른 문제를 가리키려면 --key 를 붙인다.
"""
import argparse
import datetime
import difflib
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import solve_server

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "private" / "solve"   # private/ 는 gitignore — 풀이 기록은 저장소에 올리지 않는다
CURRENT = STATE_DIR / "current"
PAGE = "https://woochan0408.github.io/algorithm-solutions/#solve/"
LC_DIFF = {"E": "Easy", "M": "Medium", "H": "Hard"}
SUBMIT_LABELS = {"syntax": "문법 에러", "runtime": "실행 에러", "wrong": "오답"}


def die(message):
    sys.exit(f"오류: {message}")


def clock(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}분 {seconds % 60}초"


# ───────── 문제 정보 ─────────

def resolve(key, title=None, tier=None, url=None, sql=False):
    """키에서 사이트·번호를 읽고, 저장소에 있는 정보(리트코드·자작)는 찾아서 채운다. kind 는 algo | sql."""
    info = resolve_site(key, title, tier, url, sql)
    info["kind"] = info.get("kind") or ("sql" if sql else "algo")
    return info


def resolve_site(key, title, tier, url, sql):
    if key.startswith("sql-"):
        listing = json.loads((ROOT / "practice/sql/index.json").read_text(encoding="utf-8"))
        entry = next((p for p in listing if p["id"] == key), None) or die(f"자작 SQL 문제가 없다: {key} (practice/sql/index.json)")
        return {"key": key, "site": "자작", "number": "자작", "title": entry["title"], "link_title": entry["title"],
                "tier": f"Lv.{entry['lv']}" if entry.get("lv") else "", "url": PAGE + key, "practice": key,
                "kind": "sql", "emoji": entry.get("emoji", ""), "src": entry["src"]}
    if re.fullmatch(r"(lc-)?\d+", key):
        number = int(key.removeprefix("lc-"))
        listing = json.loads((ROOT / "private/lc/lists.json").read_text(encoding="utf-8"))["problems"]
        entry = next((p for p in listing if p["id"] == number), None) or die(f"리트코드 {number}번이 목록에 없다")
        problem_file = ROOT / f"private/lc/problems/p{number:04d}.py"
        korean, kind = entry["title"], None
        if problem_file.exists():
            source = problem_file.read_text(encoding="utf-8")
            match = re.search(r'^TITLE = "(.*)"$', source, re.M)
            korean = match.group(1) if match else korean
            kind = "sql" if re.search(r'^KIND = "sql"', source, re.M) else None
        return {
            "key": f"lc-{number}", "site": "리트코드", "number": str(number), "title": korean,
            "link_title": entry["title"], "tier": LC_DIFF.get(entry["diff"], entry["diff"]),
            "url": f"https://leetcode.com/problems/{entry['slug']}/description/", "practice": f"lc-{number}",
            "kind": kind,
        }
    for prefix, site in (("boj-", "백준"), ("prog-", "프로그래머스"), ("hr-", "해커랭크")):
        if key.startswith(prefix):
            number = key.removeprefix(prefix)
            if site == "백준":
                url = url or f"https://boj.kr/{number}"
            elif site == "프로그래머스" and sql:
                url = url or f"https://school.programmers.co.kr/learn/courses/30/lessons/{number}"
            return {"key": key, "site": site, "number": number, "title": title, "link_title": title,
                    "tier": tier, "url": url, "practice": None}
    problem_file = ROOT / f"practice/problems/{key}.json"
    if not problem_file.exists():
        die(f"키를 알 수 없다: {key} (121 | lc-121 | boj-1234 | prog-42584 | hr-이름 | 자작 id | sql-자작 SQL id)")
    problem = json.loads(problem_file.read_text(encoding="utf-8"))
    return {"key": key, "site": "자작", "number": "자작", "title": problem["title"], "link_title": problem["title"],
            "tier": problem.get("level", "").replace(" ", ""), "url": PAGE + key, "practice": key}


def is_sql(state):
    return state.get("kind") == "sql"


def missing_info(state):
    # SQL 목록에는 난이도 칸이 없다
    return [name for name in (("title", "url") if is_sql(state) else ("title", "tier", "url")) if not state.get(name)]


def description(state):
    if state["site"] == "리트코드":
        source = (ROOT / f"private/lc/problems/p{int(state['number']):04d}.py").read_text(encoding="utf-8")
        match = re.search(r'^DESCRIPTION = """\n(.*?)\n"""', source, re.M | re.S) or die("DESCRIPTION 이 없다")
        raw = match.group(1)
    elif state.get("src"):
        text = (ROOT / "practice/sql" / state["src"]).read_text(encoding="utf-8")
        return re.split(r"^## .*(실습 코드|CREATE & INSERT)", text, maxsplit=1, flags=re.M)[0].strip()
    elif state["site"] == "자작":
        raw = json.loads((ROOT / f"practice/problems/{state['key']}.json").read_text(encoding="utf-8"))["description"]
    else:
        die("백준·프로그래머스 문제 본문은 저장소에 없다. 사용자가 붙여 준 내용을 쓴다")
    text = re.sub(r"</(p|li|h\d|tr|pre)>|<br\s*/?>", "\n", raw)
    text = re.sub(r"<li>", "- ", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# ───────── 기록 ─────────

def state_path(key):
    return STATE_DIR / f"{key}.json"


def load(args):
    key = getattr(args, "key", None) or (CURRENT.read_text(encoding="utf-8").strip() if CURRENT.exists() else None)
    if not key:
        die("진행 중인 문제가 없다. solve.py start <키> 로 시작한다")
    path = state_path(key)
    if not path.exists():
        die(f"기록이 없다: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_path(state["key"]).write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


def elapsed(state):
    if "minutes" in state:
        return state["minutes"] * 60
    server = state.get("server", {})
    if server.get("seconds") is not None:
        return server["seconds"]
    timer = server.get("timer")
    if timer is not None:
        running = timer.get("running") and timer.get("startedAt")
        now = state.get("finished") or time.time()
        delta = max(0, now - timer["startedAt"] / 1000) if running else 0
        return timer.get("elapsed", 0) + delta
    return (state.get("finished") or time.time()) - state["started"]


def submissions(state):
    # 같은 제출을 대화와 웹에서 각각 기록해도 서버의 전체 건수 한 번만 반영한다.
    return state["server"]["results"] if "server" in state else state["submits"]


def status_line(state):
    submits = submissions(state)
    failed = sum(1 for result in submits if result != "ok")
    source = ""
    if state.get("practice"):
        source = " · 서버" if "server" in state else " · 로컬"
        if state.get("sync_error"):
            source += f"({state['sync_error']})"
    if "minutes" in state:
        source += " · 시간 지정"
    return f"⏱ {clock(elapsed(state))} · 힌트 {state['hints']} · 제출 {len(submits)}(실패 {failed})" + (
        f" · 정답 요청 {state['answers']}" if state["answers"] else "") + source


def sync(state, finish=False):
    if not state.get("practice"):
        if finish:
            die("연습장 문제만 finish를 쓸 수 있다")
        return
    try:
        record = solve_server.read_record(state["practice"], finish)
    except solve_server.SyncError as e:
        if finish:
            raise
        state["sync_error"] = str(e)
        return
    state.pop("sync_error", None)
    if finish:
        code = record.pop("code")
        state["finished"] = record["at"]
        if not state["codes"] or state["codes"][-1]["code"] != code:
            state["codes"].append({"at": record["seconds"] or 0, "code": code, "note": ""})
    elif state.get("server", {}).get("at"):
        # 단순 상태 조회가 확정한 정답 시각을 바꾸지 않도록 한다.
        for key in ("at", "seconds"):
            record[key] = state["server"][key]
    state["server"] = record


def minutes(value):
    if not value.isdecimal():
        raise argparse.ArgumentTypeError("분 단위 정수를 입력하세요")
    return int(value)


def cmd_finish(args):
    state = load(args)
    sync(state, finish=True)
    if args.minutes is not None:
        state["minutes"] = args.minutes
    save_state(state)
    print(f"정답 코드 {len(state['codes'])}번 · {status_line(state)}")


def cmd_time(args):
    state = load(args)
    if args.value == "auto":
        state.pop("minutes", None)
    else:
        state["minutes"] = args.value
    if state.get("draft") and not state.get("velog"):
        path = draft_file(state)
        body, count = re.subn(r"^\| 총 풀이 시간 \| .*? \|$",
                              f"| 총 풀이 시간 | **{clock(elapsed(state))}** |",
                              path.read_text(), flags=re.M)
        if count == 1:
            path.write_text(body)
    save_state(state)
    print(status_line(state))


def cmd_start(args):
    info = resolve(args.problem, args.title, args.tier, args.url, args.sql)
    path = state_path(info["key"])
    if path.exists() and not args.restart:
        state = json.loads(path.read_text(encoding="utf-8"))
        for name in ("title", "tier", "url"):
            if getattr(args, name):
                state[name] = getattr(args, name)
                state["link_title"] = state["title"] if name == "title" else state.get("link_title")
        state.setdefault("kind", info["kind"])
        note = "이어서"
    else:
        state = {**info, "started": time.time(), "finished": None, "hints": 0, "answers": 0,
                 "submits": [], "codes": [], "says": [], "misses": []}
        note = "시작"
    sync(state)
    save_state(state)
    CURRENT.write_text(state["key"], encoding="utf-8")
    began = datetime.datetime.fromtimestamp(state["started"]).strftime("%H:%M:%S")
    label = f"{state['site']} {state['number']} {state['title'] or ''} ({state['tier'] or '난이도 미정'})"
    print(f"{note} {began} · {label}" + (f" · {status_line(state)}" if state.get("practice") else ""))
    if missing_info(state):
        print("나중에 필요: " + ", ".join(missing_info(state)) + " (start 에 --title/--tier/--url 로 다시 넣는다)")


def cmd_desc(args):
    print(description(load(args)))


def cmd_code(args):
    state = load(args)
    code = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    code = code.strip("\n")
    if not code.strip():
        die("코드가 비어 있다")
    at = elapsed(state)
    if not state["codes"] or state["codes"][-1]["code"] != code:
        state["codes"].append({"at": at, "code": code, "note": args.note or ""})
    elif args.note:
        state["codes"][-1]["note"] = args.note
    if args.submit:
        state["submits"].append(args.submit)
        sync(state)
        if args.submit == "ok":
            state["finished"] = time.time()
    save_state(state)
    print(f"코드 {len(state['codes'])}번 기록 · {status_line(state)}")


def cmd_count(args):
    state = load(args)
    if args.command == "hint":
        state["hints"] += 1
    elif args.command == "answer":
        state["answers"] += 1
    else:
        state["submits"].append(args.result)
        sync(state)
        if args.result == "ok":
            state["finished"] = time.time()
    save_state(state)
    print(status_line(state))


def cmd_say(args):
    state = load(args)
    state["says"].append(args.text)
    save_state(state)


def cmd_miss(args):
    state = load(args)
    state["misses"].append([args.wrong, args.right])
    save_state(state)


def cmd_status(args):
    state = load(args)
    if args.sync:
        sync(state)
        save_state(state)
    print(status_line(state))
    if args.codes:
        for index, snapshot in enumerate(state["codes"], 1):
            lines = snapshot["code"].count("\n") + 1
            print(f"  코드 {index}: {clock(snapshot['at'])} · {lines}줄 · {snapshot['note'] or '메모 없음'}")


# ───────── 리뷰 글 ─────────

def names(state, emoji):
    title = state["title"]
    if is_sql(state):
        lead = f"{emoji} {title}" if emoji else title
        compact = title.replace(" ", "")
        if state["site"] == "자작":
            return (f"자작 문제 {lead} SQL", f"자작 문제 {lead}", f"자작문제_{compact}.md")
        return (f"{state['site']} {state['number']} {lead} SQL",
                f"{state['site']} {state['number']} {emoji + ' ' if emoji else ''}{state.get('link_title') or title}",
                f"{state['site']}_{state['number']}.md")
    if state["site"] == "자작":
        return (f"자작 문제 {emoji} {title} 파이썬", f"자작 문제 {emoji} {title}", f"{title.replace(' ', '')}_자작.md")
    return (f"{state['site']} {state['number']} {emoji} {title} 파이썬",
            f"{state['site']} {state['number']} {emoji} {state.get('link_title') or title}",
            f"{title.replace(' ', '')}_{state['number']}.md")


def cmd_info(args):
    state = load(args)
    print(json.dumps({k: state.get(k) for k in ("site", "number", "title", "tier", "url", "practice", "kind")},
                     ensure_ascii=False))
    if missing_info(state):
        print("빠진 정보: " + ", ".join(missing_info(state)))
    if state.get("draft"):
        print(json.dumps(state["draft"], ensure_ascii=False))


def code_block(code, lang="python"):
    return f"```{lang}\n{code}\n```"


def cmd_draft(args):
    state = load(args)
    if missing_info(state):
        die("빠진 정보가 있다: " + ", ".join(missing_info(state)))
    if not state["codes"]:
        die("기록된 코드가 없다. solve.py code 로 마지막 코드를 넣는다")
    if state["finished"] is None:
        state["finished"] = time.time()
    sql = is_sql(state)
    if sql and not args.keywords:
        die("SQL 문제는 --keywords 가 필요하다 (예: \"JOIN,GROUP BY\")")
    if not sql and not (args.category and args.emoji):
        die("--category 와 --emoji 가 필요하다")
    emoji = args.emoji or state.get("emoji", "")
    velog_title, link_text, file_name = names(state, emoji)
    lang = "sql" if sql else "python"
    failed = [int(n) for n in args.failed.split(",")] if args.failed else []
    submits = submissions(state)
    counts = ", ".join(f"{label} {submits.count(result)}번" for result, label in SUBMIT_LABELS.items())
    if "server" in state:
        counts = f"정답 {submits.count('ok')}번, 실패 {submits.count('wrong')}번"
    out = [f"> 문제: [{link_text}]({state['url']})", "", "## 느낀점", "> - "]
    out += ["", "## 풀이 시간", "", "| 항목 | 기록 |", "|---|---|",
            f"| 총 풀이 시간 | **{clock(elapsed(state))}** |",
            f"| 제출 횟수 | {len(submits)}번 ({counts}) |", f"| 힌트 요청 | {state['hints']}번 |", ""]
    if failed:
        out.append("---")
        for order, index in enumerate(failed, 1):
            snapshot = state["codes"][index - 1]
            suffix = f" {order}" if len(failed) > 1 else ""
            out += ["", f"## 실패한 코드 흐름{suffix}", "TODO 접근 방식과 문제점을 번호 목록으로",
                    "", f"## 실패한 코드{suffix}", code_block(snapshot["code"], lang), "",
                    f"**문제점**: {snapshot['note'] or 'TODO 한 줄'}"]
        out += ["", "---", "", "## 성공한 코드 흐름", "", "TODO 번호 목록", "", "## 성공한 코드"]
    else:
        out += ["## 흐름", "", "TODO 번호 목록", "", "## 코드"]
    out += [code_block(state["codes"][-1]["code"], lang), ""] + (["---", ""] if failed else [])
    out += ["## 질문 & 실수 정리", "",
            "### 새로 배운 것", "", "TODO 처음 알게 된 알고리즘·문법 개념만. 없으면 이 소제목째 지운다", "",
            "### 실수했던 부분", "", "|틀린 것|올바른 것|", "|---|---|"]
    out += [f"|{wrong}|{right}|" for wrong, right in state["misses"]] or ["|TODO|TODO|"]
    out += ["", "## AI 코드 리뷰", "", "### 개선할 점", "", "TODO 번호 목록", "", "## 수정된 코드",
            code_block("TODO", lang), ""]
    draft_path = STATE_DIR / f"{state['key']}.md"
    draft_path.write_text("\n".join(out), encoding="utf-8")
    state["draft"] = {"velog_title": velog_title, "category": args.category, "emoji": emoji,
                      "file": f"SQL/solves/{file_name}" if sql else f"solutions/{args.category}/{file_name}",
                      "keywords": args.keywords or "", "comment": args.comment or ""}
    save_state(state)
    print(f"뼈대: {draft_path}")
    print(f"제목: {velog_title}")
    print("채울 곳: TODO 가 있는 줄만 Edit 으로 채운다 (코드·시간 표는 이미 들어 있다)")


def draft_file(state):
    path = STATE_DIR / f"{state['key']}.md"
    if not path.exists():
        die("리뷰 글이 없다. solve.py draft 를 먼저 실행한다")
    return path


def cmd_copy(args):
    state = load(args)
    body = draft_file(state).read_text(encoding="utf-8")
    if "TODO" in body:
        die("아직 TODO 가 남아 있다: " + ", ".join(str(i) for i, line in enumerate(body.split("\n"), 1) if "TODO" in line))
    subprocess.run(["pbcopy"], input=body.encode("utf-8"), check=True)
    print(f"클립보드에 본문 {len(body)}자 · 제목: {state['draft']['velog_title']}")


def velog_post(url):
    match = re.fullmatch(r"https://velog\.io/@([\w.-]+)/([^/?#]+)/?(?:[?#].*)?", url)
    if not match:
        die("벨로그 글 주소가 아니다")
    slug = urllib.parse.quote(urllib.parse.unquote(match[2]), safe="")
    request = urllib.request.Request(f"https://velog.io/@{match[1]}/{slug}",
                                     headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            page = response.read().decode()
        # 공개 글에 포함된 post 데이터에서 문자열만 읽는다. HTML 미리보기는 원문이 아니다.
        # JS의 \x3C 등을 JSON 표기로 바꾸되 코드 안의 리터럴 \\x3C는 유지한다.
        page = re.sub(r'\\\\|\\x([0-9a-fA-F]{2})',
                      lambda m: "\\u00" + m[1] if m[1] else m[0], page)
        start = re.search(r'\bpost:(?:\$R\[\d+\]=)?\{id:"[^"]+",title:', page)
        if start:
            decoder = json.JSONDecoder()
            title, pos = decoder.raw_decode(page, start.end())
            body_start = re.match(r',released_at:[^{}]*?,body:', page[pos:])
            if body_start:
                body, _ = decoder.raw_decode(page, pos + body_start.end())
                if isinstance(title, str) and isinstance(body, str) and body.strip():
                    return {"title": title, "body": body}
    except (OSError, ValueError) as error:
        die(f"벨로그 원문 조회 실패: {error}")
    die("벨로그 공개 글에서 마크다운 원문을 찾지 못했다")


def cmd_pull(args):
    state = load(args)
    post = velog_post(args.url)
    final_path = STATE_DIR / f"{state['key']}.velog.md"
    final_path.write_text(post["body"].rstrip("\n") + "\n", encoding="utf-8")
    state["velog"] = {"url": args.url, "title": post["title"]}
    save_state(state)
    before = draft_file(state).read_text(encoding="utf-8").rstrip("\n").split("\n")
    after = post["body"].rstrip("\n").split("\n")
    changed = [line for line in difflib.unified_diff(before, after, "초안", "벨로그", n=0, lineterm="")][2:]
    print(f"최종본: {final_path} · 제목: {post['title']}")
    print("\n".join(changed) if changed else "초안과 같다")


def cmd_save(args):
    state = load(args)
    draft = state.get("draft") or die("solve.py draft 를 먼저 실행한다")
    final_path = STATE_DIR / f"{state['key']}.velog.md"
    source = final_path if final_path.exists() else draft_file(state)
    title = (state.get("velog") or {}).get("title") or draft["velog_title"]
    target = ROOT / draft["file"]
    if target.exists():
        die(f"이미 있는 파일은 덮어쓰지 않는다: {draft['file']}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f"# {title}\n" + source.read_text(encoding="utf-8"), encoding="utf-8")
    date = datetime.datetime.fromtimestamp(state["started"]).strftime("%Y-%m-%d")
    command = [sys.executable, "scripts/add.py", "--file", draft["file"], "--title", state["title"],
               "--url", state["url"], "--source", state["site"], "--date", date, "--comment", draft["comment"]]
    if is_sql(state):
        command += ["--keywords", draft["keywords"]]
    else:
        command += ["--emoji", draft["emoji"], "--tier", state["tier"]]
    command += ["--practice", state["practice"]] if state["practice"] else []
    for step in (command, [sys.executable, "scripts/build.py"], ["git", "diff", "--check"], ["git", "status", "--short"]):
        result = subprocess.run(step, cwd=ROOT, capture_output=True, text=True)
        tail = "\n".join((result.stdout + result.stderr).strip().split("\n")[-6:])
        print(tail) if tail else None
        if result.returncode:
            die(f"실패: {' '.join(step[:3])}")
    print(f"저장: {draft['file']} (출처: {'벨로그 최종본' if source == final_path else '초안'})")
    if args.retry:
        cmd_retry(args)


def cmd_retry(args):
    from add import mark_registered
    draft = load(args).get("draft") or die("등록한 풀이 경로가 없다")
    mark_registered(draft["file"])


def main():
    parser = argparse.ArgumentParser(description="문제 풀이 기록 도구", epilog=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--key", help="마지막에 시작한 문제 대신 가리킬 키")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("login").set_defaults(run=lambda args: solve_server.login())
    start = commands.add_parser("start")
    start.add_argument("problem")
    start.add_argument("--title")
    start.add_argument("--tier")
    start.add_argument("--url")
    start.add_argument("--restart", action="store_true", help="기존 기록을 버리고 새로 시작")
    start.add_argument("--sql", action="store_true", help="SQL 문제 (프로그래머스·해커랭크 등)")
    start.set_defaults(run=cmd_start)

    commands.add_parser("desc").set_defaults(run=cmd_desc)

    code = commands.add_parser("code")
    code.add_argument("--file")
    code.add_argument("--note", help="이 코드가 왜 틀렸는지 한 줄 (실패한 코드의 '문제점'으로 쓴다)")
    code.add_argument("--submit", choices=["ok", *SUBMIT_LABELS])
    code.set_defaults(run=cmd_code)

    commands.add_parser("hint").set_defaults(run=cmd_count)
    commands.add_parser("answer").set_defaults(run=cmd_count)
    submit = commands.add_parser("submit")
    submit.add_argument("result", choices=["ok", *SUBMIT_LABELS])
    submit.set_defaults(run=cmd_count)

    say = commands.add_parser("say")
    say.add_argument("text")
    say.set_defaults(run=cmd_say)
    miss = commands.add_parser("miss")
    miss.add_argument("wrong")
    miss.add_argument("right")
    miss.set_defaults(run=cmd_miss)

    status = commands.add_parser("status")
    status.add_argument("--codes", action="store_true")
    status.add_argument("--sync", action="store_true")
    status.set_defaults(run=cmd_status)
    finish = commands.add_parser("finish")
    finish.add_argument("--minutes", type=minutes)
    finish.set_defaults(run=cmd_finish)
    adjust = commands.add_parser("time")
    adjust.add_argument("value", type=lambda s: s if s == "auto" else minutes(s))
    adjust.set_defaults(run=cmd_time)
    commands.add_parser("info").set_defaults(run=cmd_info)

    draft = commands.add_parser("draft")
    draft.add_argument("--category", help="solutions/ 아래 폴더 (알고리즘)")
    draft.add_argument("--emoji", help="알고리즘은 필수, SQL 은 선택 (자작 SQL 은 문제의 이모지)")
    draft.add_argument("--keywords", help="SQL 키워드, 쉼표로 (SQL 문제)")
    draft.add_argument("--failed", help="사용자가 실패한 코드 흐름에 넣으라고 명시한 코드 번호 (예: 1,2)")
    draft.add_argument("--comment", help="목록에 남길 한 줄 메모")
    draft.set_defaults(run=cmd_draft)

    commands.add_parser("copy").set_defaults(run=cmd_copy)
    pull = commands.add_parser("pull")
    pull.add_argument("url")
    pull.set_defaults(run=cmd_pull)
    save = commands.add_parser("save")
    save.add_argument("--retry", action="store_true")
    save.set_defaults(run=cmd_save)
    commands.add_parser("retry").set_defaults(run=cmd_retry)

    args = parser.parse_args()
    try:
        args.run(args)
    except solve_server.SyncError as e:
        die(str(e))


if __name__ == "__main__":
    main()
