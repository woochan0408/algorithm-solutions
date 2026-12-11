# 채점 하니스. 브라우저(Pyodide)와 scripts/lc_build.py 가 같은 파일을 쓴다.
#
# __run(code, cases_json, judge_json="{}", compute=False)
#   cases: [{"args": [...], "expected": ...}]
#   judge: 문제별 채점 방식. 비어 있으면 solution(*args) 의 반환값을 기대값과 그대로 비교한다.
#     entry    함수 이름 (기본 "solution")
#     types    인자별 변환: "ListNode" | "TreeNode" | "ListNode[]" | null
#     ret      반환값 변환: "ListNode" | "TreeNode" | null
#     inplace  반환값 대신, 호출 뒤 이 번호의 인자를 결과로 본다 (제자리 수정 문제)
#     compare  "exact"(기본) | "unordered" | "unordered_nested" | "float"
#     checker  check(args, got, expected) 를 정의하는 파이썬 코드. 정답이 여러 개일 때 쓴다.
#              True 면 정답, False 나 문자열(이유)이면 오답.
#     kind     "class" 면 args = [연산 이름 목록, 인자 목록] 으로 클래스를 만들어 차례로 호출한다.
#     adapter  run(ns, args) 를 정의하는 파이썬 코드. 위 방식으로 안 되는 문제의 호출을 직접 쓴다.
#   compute=True 면 비교하지 않고 결과만 돌려준다 (기대값을 만들 때 쓴다).
import copy, io, json, sys, time, traceback
from collections import deque

# 재귀 풀이(DFS, 연결 리스트 재귀)가 깊은 입력에서 터지지 않게 한다. 리트코드도 한도를 높게 둔다.
sys.setrecursionlimit(300000)

_NODE_LIMIT = 1_000_000


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return "ListNode(%r)" % (self.val,)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return "TreeNode(%r)" % (self.val,)


def to_list(arr):
    head = None
    for v in reversed(arr):
        head = ListNode(v, head)
    return head


def from_list(node):
    out = []
    while node is not None:
        if not isinstance(node, ListNode):
            raise TypeError("ListNode 가 아닌 값(%r)이 연결되어 있어요." % (node,))
        out.append(node.val)
        node = node.next
        if len(out) > _NODE_LIMIT:
            raise ValueError("연결 리스트가 끝나지 않아요. 순환이 생겼는지 확인해 보세요.")
    return out


def to_tree(arr):
    """리트코드 표기: 레벨 순서, 없는 자식은 None."""
    if not arr or arr[0] is None:
        return None
    root = TreeNode(arr[0])
    q = deque([root])
    i = 1
    while q and i < len(arr):
        node = q.popleft()
        if i < len(arr) and arr[i] is not None:
            node.left = TreeNode(arr[i])
            q.append(node.left)
        i += 1
        if i < len(arr) and arr[i] is not None:
            node.right = TreeNode(arr[i])
            q.append(node.right)
        i += 1
    return root


def from_tree(root):
    if root is None:
        return []
    out = []
    q = deque([root])
    count = 0
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
            continue
        if not isinstance(node, TreeNode):
            raise TypeError("TreeNode 가 아닌 값(%r)이 연결되어 있어요." % (node,))
        count += 1
        if count > _NODE_LIMIT:
            raise ValueError("트리가 끝나지 않아요. 순환이 생겼는지 확인해 보세요.")
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def _conv_in(v, t):
    if t == "ListNode":
        return to_list(v)
    if t == "TreeNode":
        return to_tree(v)
    if t == "ListNode[]":
        return [to_list(x) for x in v]
    return v


def _conv_out(v, t):
    if t == "ListNode":
        return from_list(v)
    if t == "TreeNode":
        return from_tree(v)
    if t == "ListNode[]":
        return [from_list(x) for x in v]
    return v


def _plain(v):
    """JSON 으로 옮길 수 있는 값으로 바꾼다 (튜플 → 리스트). 안 되면 repr 문자열."""
    try:
        return json.loads(json.dumps(v))
    except Exception:
        return repr(v)


def _same(a, b):
    """값 비교. True/False 와 1/0 은 다른 값으로 본다."""
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        for x, y in zip(a, b):
            if not _same(x, y):
                return False
        return True
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    return a == b


def _key(x):
    return json.dumps(x, sort_keys=True)


def _close(a, b, eps=1e-5):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_close(x, y, eps) for x, y in zip(a, b))
    num = (int, float)
    if isinstance(a, num) and isinstance(b, num) and not isinstance(a, bool) and not isinstance(b, bool):
        return abs(a - b) <= eps
    return _same(a, b)


def _compare(mode, got, expected):
    if mode == "unordered":
        if not isinstance(got, list):
            return False
        return sorted(map(_key, got)) == sorted(map(_key, expected))
    if mode == "unordered_nested":
        if not isinstance(got, list) or not all(isinstance(x, list) for x in got):
            return False
        norm = lambda rows: sorted(_key(sorted(map(_key, r))) for r in rows)
        return norm(got) == norm(expected)
    if mode == "float":
        return _close(got, expected)
    return _same(got, expected)


def _clean_tb(limit_lines=6):
    lines = traceback.format_exc().splitlines()
    keep = [l for l in lines if "in __run" not in l and "in _call" not in l and 'File "<exec>"' not in l
            and "pyodide" not in l and "harness.py" not in l]
    return "\n".join(l.replace('File "<solution>"', "내 코드") for l in keep[-limit_lines:])


def _helpers():
    return {"ListNode": ListNode, "TreeNode": TreeNode, "to_list": to_list, "from_list": from_list,
            "to_tree": to_tree, "from_tree": from_tree}


def _call(ns, judge, args, extra):
    """풀이를 한 번 호출하고 (결과, 걸린 ms) 를 돌려준다."""
    if "adapter" in judge:
        t0 = time.perf_counter()
        got = extra["adapter"](ns, args)
        return _plain(got), (time.perf_counter() - t0) * 1000
    if judge.get("kind") == "class":
        ops, argl = args
        t0 = time.perf_counter()
        obj = ns[ops[0]](*argl[0])
        out = [None]
        for name, a in zip(ops[1:], argl[1:]):
            out.append(getattr(obj, name)(*a))
        return _plain(out), (time.perf_counter() - t0) * 1000
    types = judge.get("types") or []
    conv = [_conv_in(v, types[i] if i < len(types) else None) for i, v in enumerate(args)]
    fn = ns[judge.get("entry", "solution")]
    t0 = time.perf_counter()
    got = fn(*conv)
    ms = (time.perf_counter() - t0) * 1000
    if "inplace" in judge:
        k = judge["inplace"]
        got = _conv_out(conv[k], types[k] if k < len(types) else None)
    else:
        got = _conv_out(got, judge.get("ret"))
    return _plain(got), ms


def __run(code, cases_json, judge_json="{}", compute=False, progress=None):
    cases = json.loads(cases_json)
    judge = json.loads(judge_json or "{}") or {}
    ns = {"__name__": "__solution__", "ListNode": ListNode, "TreeNode": TreeNode}
    exec("from typing import *", ns)
    extra = {}
    for name, fn in (("adapter", "run"), ("checker", "check")):
        if name in judge:
            env = _helpers()
            exec(judge[name], env)
            extra[name] = env[fn]
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    try:
        exec(compile(code, "<solution>", "exec"), ns)
    except BaseException:
        sys.stdout = old
        return json.dumps({"error": _clean_tb(), "stdout": buf.getvalue()[-2000:]})
    sys.stdout = old
    if judge.get("kind") != "class":
        entry = judge.get("entry", "solution")
        if entry not in ns:
            return json.dumps({"error": "%s 함수가 없어요. def %s(...)으로 정의해 주세요." % (entry, entry), "stdout": ""})
    mode = judge.get("compare", "exact")
    results = []
    for case in cases:
        buf = io.StringIO()
        sys.stdout = buf
        t0 = time.perf_counter()
        try:
            got, ms = _call(ns, judge, copy.deepcopy(case["args"]), extra)
            sys.stdout = old
            res = {"ms": round(ms, 1), "stdout": buf.getvalue()[-2000:]}
            if compute:
                res["got"] = got
            else:
                why = None
                if "checker" in extra:
                    verdict = extra["checker"](copy.deepcopy(case["args"]), got, case.get("expected"))
                    ok = verdict is True
                    if isinstance(verdict, str):
                        why = verdict
                else:
                    ok = _compare(mode, got, case.get("expected"))
                res["ok"] = ok
                if why:
                    res["why"] = why
                shown = json.dumps(got, ensure_ascii=False)
                res["got"] = got if len(shown) <= 20000 else shown[:300] + " … (%d자)" % len(shown)
            results.append(res)
        except BaseException:
            ms = (time.perf_counter() - t0) * 1000
            sys.stdout = old
            results.append({"ok": False, "error": _clean_tb(), "ms": round(ms, 1), "stdout": buf.getvalue()[-2000:]})
        if progress is not None:      # 테스트 하나가 끝날 때마다 알린다 (페이지가 진행률을 그린다)
            last = results[-1]
            progress(len(results), len(cases), bool(last.get("ok")), "error" in last, last["ms"])
    sys.stdout = old
    return json.dumps({"results": results})
