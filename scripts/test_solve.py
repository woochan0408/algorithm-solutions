"""python3 -m unittest discover -s scripts -p test_solve.py"""
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import solve
import solve_server as server


class SolveTest(unittest.TestCase):
    def setUp(self):
        self.state = dict(practice="lc-49", started=10, hints=1, answers=0,
                          codes=[], submits=["wrong"])
        self.rows = [(30, 1, 2, 4), (40, 2, 2, 8)]
        self.calls = []
        self.cut = 0

    def query(self, cfg, path):
        params = parse_qs(urlsplit(path).query)
        columns = params["select"][0].split(",")
        self.calls.append(columns)
        if "rev" not in columns:
            self.assertEqual(params["rev"], ["eq.5"])
        row = {"rev": 5, "timer": {"running": True, "startedAt": 10000, "elapsed": 5},
               "m": 100, "cut": self.cut}
        for column in columns:
            if "->submissions->" not in column:
                continue
            name, path = column.split(":")
            _, i, field = path.rsplit("->", 2)
            i = int(i)
            if field == "code":
                row[name] = f"solution {i}"
            else:
                values = self.rows[i] if i < len(self.rows) else [None] * 4
                row[name] = values[["at", "passed", "total", "elapsed"].index(field)]
        return [row]

    def sync(self, finish=False):
        with patch.object(server, "credentials", return_value={"SOLVE_USER_ID": "user"}), \
                patch.object(server, "request", self.query):
            solve.sync(self.state, finish)

    def test_start_and_repeat_finish(self):
        self.sync()
        self.assertEqual(len(self.calls), 1)
        self.assertNotIn("->code", str(self.calls))
        with patch("time.time", return_value=12):
            self.assertEqual(solve.elapsed(self.state), 7)
        self.sync(True)
        self.sync(True)
        self.assertEqual(len(self.state["codes"]), 1)
        self.assertEqual(solve.submissions(self.state), ["wrong", "ok"])
        self.assertEqual(solve.elapsed(self.state), 8)
        self.state["minutes"] = 20
        self.sync()
        self.assertEqual(solve.elapsed(self.state), 1200)
        del self.state["minutes"]
        self.assertEqual(solve.elapsed(self.state), 8)

    def test_pagination_cut_duplicate_and_last_pass(self):
        self.cut = 3
        self.rows = [(i, 0, 1, i) for i in range(1, 11)] + self.rows * 2 + [(50, 0, 2, 9)]
        self.sync(True)
        self.assertEqual(len(solve.submissions(self.state)), 10)
        self.assertEqual(self.state["codes"][0]["code"], "solution 13")
        self.assertEqual(len(self.calls), 3)

    def test_no_pass(self):
        self.rows = self.rows[:1]
        with self.assertRaises(server.SyncError):
            self.sync(True)
        self.assertFalse(self.state["codes"])

    def test_offline_and_external(self):
        with patch.object(server, "read_record", side_effect=server.SyncError("연결 실패")) as read:
            solve.sync(self.state)
            self.assertIn("로컬", solve.status_line(self.state))
            self.assertEqual(solve.submissions(self.state), ["wrong"])
            self.state["practice"] = None
            solve.sync(self.state)
            read.assert_called_once()

    def test_session_refresh(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(server, "ENV", Path(folder)/".env"):
            server.ENV.write_text("OTHER=keep\nSOLVE_EMAIL=test\nSOLVE_PUBLISHABLE_KEY=key\nSOLVE_REFRESH_TOKEN=old\n")
            server.ENV.chmod(0o600)
            session = {"user": {"id": "u", "email": "test"}, "access_token": "new",
                       "refresh_token": "next", "expires_at": 4102444800}
            with patch.object(server, "request", return_value=session) as req:
                self.assertEqual(server.credentials()["SOLVE_REFRESH_TOKEN"], "next")
                server.credentials()
                req.assert_called_once()
            self.assertIn("OTHER=keep", server.ENV.read_text())
            self.assertEqual(server.ENV.stat().st_mode & 0o777, 0o600)

    def test_review_time_rows(self):
        args = SimpleNamespace(category="String", emoji="🪞", failed=None, comment="", keywords=None)
        self.state.update(key="test", site="백준", number="1", title="테스트", url="https://boj.kr/1",
                          tier="S3", finished=70, codes=[{"code": "print(1)"}], misses=[])
        with tempfile.TemporaryDirectory() as folder, patch.object(solve, "STATE_DIR", Path(folder)), \
                patch.object(solve, "load", return_value=self.state), patch("builtins.print"):
            for old_time in (None, 15):
                self.state["examples_at"] = old_time
                solve.cmd_draft(args)
                table = solve.draft_file(self.state).read_text().split("## 풀이 시간")[1].split("## 흐름")[0]
                self.assertEqual([r.split("|")[1].strip() for r in table.strip().splitlines()[2:]],
                                 ["총 풀이 시간", "제출 횟수", "힌트 요청"])

    def test_velog_markdown(self):
        page = r'post:$R[17]={id:"abc",title:"제목",released_at:"date",tags:$R[18]=[],body:"a \x3C b\n\\x3C \"ok\""}'
        with patch("urllib.request.urlopen", return_value=io.BytesIO(page.encode())) as fetch:
            post = solve.velog_post("https://velog.io/@user/한글-%23?abc=1")
            self.assertEqual(fetch.call_args.args[0].full_url, "https://velog.io/@user/%ED%95%9C%EA%B8%80-%23")
            self.assertEqual(post, {"title": "제목", "body": 'a < b\n\\x3C "ok"'})
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b'<title>preview</title>')):
            with self.assertRaises(SystemExit):
                solve.velog_post("https://velog.io/@user/slug")

    @patch.object(server, "credentials", return_value={"SOLVE_USER_ID": "user"})
    def test_retry_revision_conflict(self, _):
        rows = [[{"rev": 5, "data": {}}], [], [{"rev": 6, "data": {
            "problems": {"new": 1}, "retry": {"other": {"on": False, "m": 2}}}}], [{"rev": 7}]]
        with patch.object(server, "request", side_effect=rows) as req, patch("time.time", return_value=42):
            self.assertTrue(server.mark_retry("풀이.md"))
            _, path, body = req.call_args.args
            self.assertEqual(req.call_args.kwargs["method"], "PATCH")
            self.assertIn("user_id=eq.user&rev=eq.6", path)
            self.assertEqual(body["rev"], 7)
            self.assertEqual(body["data"], {"problems": {"new": 1}, "retry": {
                "other": {"on": False, "m": 2}, "풀이.md": {"on": True, "m": 42000}}})

    @patch.object(server, "credentials", return_value={"SOLVE_USER_ID": "user"})
    def test_retry_preserves_existing_or_newer_choice(self, _):
        for on in (True, False):
            row = {"rev": 3, "data": {"retry": {"f": {"on": on, "m": 43000}}}}
            with patch.object(server, "request", return_value=[row]) as req, patch("time.time", return_value=42):
                if on:
                    self.assertFalse(server.mark_retry("f"))
                else:
                    with self.assertRaises(server.SyncError):
                        server.mark_retry("f")
                req.assert_called_once()
