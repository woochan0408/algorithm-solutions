"""연습장 계정으로 본인의 문제 기록만 읽는다. .env는 Git에서 제외한다."""
import fcntl
import getpass
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"
# 로그인 정보는 연습장이 사용하는 Supabase 프로젝트에만 보낸다.
ORIGIN = "https://zpyofithluboiknotgbw.supabase.co"


class SyncError(Exception):
    pass


def config():
    if not ENV.exists():
        raise SyncError("연습장 로그인 필요")
    if ENV.is_symlink() or ENV.stat().st_mode & 0o077:
        raise SyncError(".env 권한 확인 필요 (chmod 600 .env)")
    cfg = dict(line.split("=", 1) for line in ENV.read_text().splitlines()
               if line.startswith("SOLVE_") and "=" in line)
    if not cfg.get("SOLVE_EMAIL") or not cfg.get("SOLVE_PUBLISHABLE_KEY"):
        raise SyncError("연습장 로그인 필요")
    return cfg


def store_session(session):
    if session["user"]["email"] != config()["SOLVE_EMAIL"]:
        raise SyncError("연습장 계정 불일치")
    fields = {"SOLVE_USER_ID": session["user"]["id"],
              "SOLVE_ACCESS_TOKEN": session["access_token"],
              "SOLVE_REFRESH_TOKEN": session["refresh_token"],
              "SOLVE_EXPIRES_AT": str(session["expires_at"])}
    lines = [s for s in ENV.read_text().splitlines() if s.partition("=")[0] not in fields]
    lines.extend(f"{k}={v}" for k, v in fields.items())
    with tempfile.NamedTemporaryFile(mode="w", dir=ROOT, prefix=".env.", suffix=".tmp",
                                     delete=False) as file:
        file.write("\n".join(lines) + "\n")
    os.replace(file.name, ENV)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise SyncError("서버 주소 확인 필요")


def request(cfg, path, body=None):
    headers = {"apikey": cfg["SOLVE_PUBLISHABLE_KEY"], "Content-Type": "application/json"}
    if body is None:
        headers["Authorization"] = "Bearer " + cfg["SOLVE_ACCESS_TOKEN"]
    req = urllib.request.Request(ORIGIN + path, data=json.dumps(body).encode() if body else None,
                                 headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if body and e.code in (400, 401):
            raise SyncError("연습장 로그인 필요") from None
        raise SyncError(f"서버 HTTP {e.code}") from None
    except (OSError, ValueError):
        raise SyncError("서버 연결 실패") from None


def login():
    if not sys.stdin.isatty():
        raise SyncError("터미널에서 login을 실행하세요")
    if not ENV.exists():
        source = (ROOT / "site/template.html").read_text()
        key = re.search(r"const SYNC=\{url:'" + re.escape(ORIGIN) + r"',key:'([^']+)'", source)
        if not key:
            raise SyncError("연습장 주소와 공개 키 확인 필요")
        with os.fdopen(os.open(ENV, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
            file.write(f"SOLVE_EMAIL=woochan0408@woochan0408.github.io\nSOLVE_PUBLISHABLE_KEY={key[1]}\n")
    cfg = config()
    email = cfg["SOLVE_EMAIL"]
    print(f"코딩 연습장 · {email.split('@')[0]} · {ORIGIN}")
    print("비밀번호는 저장하지 않습니다. 로그인 세션은 코딩 프로젝트의 .env에만 저장합니다.")
    password = getpass.getpass("연습장 비밀번호 (입력 내용은 표시되지 않음): ")
    if not password:
        raise SyncError("입력 취소")
    store_session(request(cfg, "/auth/v1/token?grant_type=password",
                          {"email": email, "password": password}))
    print("연습장 로그인 완료. 이 창을 닫아도 됩니다.")


def credentials():
    # 세션 갱신 중 다른 풀이 명령이 같은 갱신 토큰을 재사용하지 않도록 한다.
    with Path(__file__).open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cfg = config()
        if not cfg.get("SOLVE_REFRESH_TOKEN"):
            raise SyncError("연습장 로그인 필요")
        expiry = cfg.get("SOLVE_EXPIRES_AT", "")
        if (not expiry.isdecimal() or int(expiry) <= time.time() + 60
                or not cfg.get("SOLVE_USER_ID") or not cfg.get("SOLVE_ACCESS_TOKEN")):
            store_session(request(cfg, "/auth/v1/token?grant_type=refresh_token",
                                  {"refresh_token": cfg["SOLVE_REFRESH_TOKEN"]}))
            cfg = config()
        return cfg


def read_record(problem, finish=False):
    """PostgREST로 제출 메타데이터만 읽고 완료 시 선택한 정답 하나만 가져온다."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", problem):
        raise SyncError("연습장 문제 ID 확인 필요")
    cfg = credentials()
    base = f"data->problems->{problem}"
    path = base + "->submissions"
    revision = None

    def select(columns):
        query = {"user_id": "eq." + cfg["SOLVE_USER_ID"], "select": ",".join(columns)}
        if revision is not None:
            query["rev"] = "eq." + str(revision)
        rows = request(cfg, "/rest/v1/user_records?" + urllib.parse.urlencode(query, safe=",:>"))
        if not rows:
            raise SyncError("조회 중 기록 변경, 다시 조회 필요" if revision is not None else "계정 기록 없음")
        return rows[0]

    attempts = {}
    fields = ("at", "passed", "total", "elapsed")
    batch = 8
    for offset in range(0, 10000, batch):
        columns = [] if offset else ["rev", f"timer:{base}->timer", f"cut:data->cut->p->{problem}", f"m:{base}->m"]
        columns.extend(f"{name}{i}:{path}->{i}->{name}"
                       for i in range(offset, offset + batch) for name in fields)
        row = select(columns)
        if not offset:
            revision = row["rev"]
            cut = row["cut"] or 0
            timer = row["timer"] if not cut or (row["m"] or 0) > cut else None
        for i in range(offset, offset + batch):
            at, passed, total, elapsed = (row[f"{k}{i}"] for k in fields)
            if at is None:
                break
            if at > cut:
                attempts[at, passed, total] = (i, elapsed)
        else:
            continue
        break
    else:
        raise SyncError("제출 기록 범위 초과")
    results = []
    accepted = None
    for (at, passed, total), (index, seconds) in sorted(attempts.items()):
        ok = total > 0 and passed == total
        results.append("ok" if ok else "wrong")
        if ok:
            accepted = (at, index, seconds)
    record = {"results": results, "timer": timer, "revision": revision}
    if finish:
        if not accepted:
            raise SyncError("서버에 정답 제출 없음")
        at, index, seconds = accepted
        code = select([f"code:{path}->{index}->code"])["code"]
        if not code or not code.strip():
            raise SyncError("정답 코드 없음")
        record.update(code=code.strip("\n"), at=at / 1000, seconds=seconds)
    return record
