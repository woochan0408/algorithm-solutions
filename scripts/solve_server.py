"""본인 계정의 풀이 기록을 조회하고 요청한 풀이에만 다시 풀기 표시를 켠다."""
import datetime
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


def request(cfg, path, body=None, *, method=None):
    headers = {"apikey": cfg["SOLVE_PUBLISHABLE_KEY"], "Content-Type": "application/json"}
    auth = path.startswith("/auth/")
    if not auth:
        headers["Authorization"] = "Bearer " + cfg["SOLVE_ACCESS_TOKEN"]
    if method == "PATCH":
        headers["Prefer"] = "return=representation"
    payload = json.dumps(body, ensure_ascii=False, allow_nan=False).encode() if body is not None else None
    req = urllib.request.Request(ORIGIN + path, data=payload, headers=headers, method=method)
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if auth and e.code in (400, 401):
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


def mark_retry(file):
    """페이지의 setRetry와 같은 키와 시각을 사용한다. 이미 켜져 있으면 쓰지 않는다."""
    cfg = credentials()
    path = "/rest/v1/user_records?user_id=eq." + urllib.parse.quote(cfg["SOLVE_USER_ID"], safe="")
    stamp = int(time.time() * 1000)
    # data는 JSONB 한 열이다. syncNow처럼 읽은 버전이 그대로일 때만 전체 열을 교체한다.
    for _ in range(5):
        rows = request(cfg, path + "&select=rev,data")
        if not rows:
            raise SyncError("계정 기록 없음. 연습장에서 한 번 동기화하세요")
        rev, data = rows[0]["rev"], rows[0]["data"]
        if not isinstance(data, dict) or not isinstance(data.setdefault("retry", {}), dict):
            raise SyncError("연습장 기록 형식 확인 필요")
        flags = data["retry"]
        old = flags.get(file) or {}
        if old.get("on"):
            return False
        if old.get("m", 0) >= stamp:
            raise SyncError("더 최근에 해제한 표시가 있어 변경하지 않았습니다")
        flags[file] = {"on": True, "m": stamp}
        body = {"data": data, "rev": rev + 1,
                "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        if request(cfg, path + f"&rev=eq.{rev}&select=rev", body, method="PATCH"):
            return True
    raise SyncError("다른 기기에서 기록 변경 중. 다시 시도하세요")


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
