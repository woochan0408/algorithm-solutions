"""
구현 문제 10개 (서비스를 만들며 자주 만나는 판단을 일반적인 상황으로 옮긴 자작 문제).

build_problems.py 가 이 모듈의 PROBLEMS 를 불러 뒤에 붙인다. 항목 형식은 build_problems.py 와 같다.
- ref: 정답 함수, examples: 보이는 입출력 예(args 리스트), hidden: 숨은 테스트 입력을 만드는 함수
숨은 테스트는 문제마다 따로 만든 난수 생성기(random.Random(고정 씨앗))만 쓴다. 전역 random 은 건드리지 않는다.
"""
import random
from bisect import bisect_right


def _tpl(params, hint, init="[]"):
    return f"def solution({', '.join(params)}):\n    # {hint}\n    answer = {init}\n    return answer\n"


def _name(rng, alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


# ---------- 1. 두 칸 교대 배포 ----------
def ref_two_slot_deploy(initial, commands):
    slot, cur, prev = "A", initial, ""
    for c in commands:
        if c[0] == "deploy":
            if c[2] == "ok":
                slot = "B" if slot == "A" else "A"
                prev, cur = cur, c[1]
        elif prev:
            slot = "B" if slot == "A" else "A"
            prev, cur = cur, prev
    return [slot, cur, prev]


def hidden_two_slot_deploy():
    rng = random.Random(8101)

    def D(v, r="ok"):
        return ["deploy", v, r]

    R = ["rollback"]
    cases = [
        ["v1", [R]],
        ["v1", [R, R, D("v2")]],
        ["v1", [D("v2", "fail"), D("v3", "fail"), D("v4", "fail")]],
        ["v1", [D("v2", "fail"), R]],
        ["v1", [D("v2"), D("v3", "fail"), R]],
        ["v1", [D("v2"), D("v3", "fail")]],
        ["v1", [D("v2"), D("v3", "fail"), D("v4", "fail"), R, R]],
        ["v1", [D("v1")]],
        ["v1", [D("v1"), R]],
        ["v1", [D("v2"), R]],
        ["v1", [D("v2"), D("v3"), R, R, R]],
        ["v1", [D("v2"), D("v2", "fail"), R, R]],
        ["1.0", [D("1.1"), D("1.2", "fail"), D("1.2")]],
        ["a", [D("b"), D("c"), D("d")]],
        ["x9.Z", [D("y"), R, D("z", "fail"), R, R, R]],
    ]
    pool = ["v1", "v2", "v3", "1.0.0", "2.1", "rc.7", "B", "A9"]
    for _ in range(9):
        cmds = []
        for _ in range(rng.randint(1, 30)):
            r = rng.random()
            if r < 0.35:
                cmds.append(R)
            else:
                cmds.append(D(rng.choice(pool), "ok" if rng.random() < 0.6 else "fail"))
        cases.append([rng.choice(pool), cmds])
    cmds = []
    for k in range(1000):
        r = rng.random()
        if r < 0.3:
            cmds.append(R)
        else:
            v = _name(rng, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.", 1, 20)
            cmds.append(D(v, "ok" if rng.random() < 0.5 else "fail"))
    cases.append(["start.0", cmds])
    cases.append(["v1", [D("v2")] + [R] * 999])
    return cases


# ---------- 2. 표별 행 수 대조 ----------
def ref_table_count_diff(before, after):
    b = {n: c for n, c in before}
    a = {n: c for n, c in after}
    out = []
    for n in sorted(set(b) | set(a)):
        x, y = b.get(n, -1), a.get(n, -1)
        if x != y:
            out.append([n, x, y])
    return out


def hidden_table_count_diff():
    rng = random.Random(8102)
    alpha = "abcdefghijklmnopqrstuvwxyz0123456789_"
    cases = [
        [[], []],
        [[["a", 0]], []],
        [[], [["a", 0]]],
        [[["a", 0]], [["a", 0]]],
        [[["a", 0], ["b", 0]], [["b", 0], ["c", 0]]],
        [[["a", 1], ["b", 2], ["c", 3]], [["c", 3], ["b", 2], ["a", 1]]],
        [[["a", 1], ["b", 2]], [["b", 1], ["a", 2]]],
        [[["users", 2000000000]], [["users", 1999999999]]],
        [[["z", 5], ["a_1", 5], ["a1", 5], ["a", 5]], [["a", 4], ["a1", 6], ["a_1", 5], ["z", 0]]],
        [[["log", 3]], [["log", 3], ["log_old", 0]]],
        [[["x", 7], ["y", 8]], [["y", 8]]],
        [[["t10", 1], ["t2", 1], ["t1", 1]], [["t1", 2], ["t2", 2], ["t10", 2]]],
    ]
    for _ in range(12):
        names = list({_name(rng, alpha, 1, 6) for _ in range(rng.randint(0, 25))})
        before, after = [], []
        for n in names:
            r = rng.random()
            c = rng.choice([0, 0, 1, 2, rng.randint(0, 100)])
            if r < 0.15:
                before.append([n, c])
            elif r < 0.3:
                after.append([n, c])
            else:
                before.append([n, c])
                after.append([n, c if rng.random() < 0.6 else rng.choice([0, c + 1, max(0, c - 1)])])
        rng.shuffle(before)
        rng.shuffle(after)
        cases.append([before, after])
    names = set()
    while len(names) < 12000:
        names.add(_name(rng, alpha, 4, 12))
    names = sorted(names)
    rng.shuffle(names)
    before = [[n, rng.randint(0, 2000000000)] for n in names[:10000]]
    after = [[n, c if rng.random() < 0.97 else rng.randint(0, 2000000000)] for n, c in before[1000:]]
    after += [[n, rng.randint(0, 3)] for n in names[10000:11000]]
    rng.shuffle(after)
    cases.append([before, after])
    return cases


# ---------- 3. 예약 종료와 주기 점검 ----------
def ref_auto_off_ticks(events, period, end):
    on, since, dl, cur, total = False, 0, 0, 0, 0

    def check_at(lo):  # lo 이상인 첫 점검 시각
        return -(-lo // period) * period

    for e in events:
        t = e[0]
        if on:
            T = check_at(max(dl, cur))
            if T < t:
                total += T - since
                on = False
        cur = t
        kind = e[1]
        if kind == "on":
            if on:
                dl = max(dl, t + e[2])
            else:
                on, since, dl = True, t, t + e[2]
        elif kind == "extend":
            if on:
                dl = max(dl, t + e[2])
        elif on:
            total += t - since
            on = False
    if on:
        total += min(check_at(max(dl, cur)), end) - since
    return total


def hidden_auto_off_ticks():
    rng = random.Random(8103)
    cases = [
        [[], 5, 60],
        [[[0, "on", 20]], 5, 20],
        [[[0, "on", 20]], 7, 60],
        [[[0, "on", 21]], 7, 60],
        [[[3, "on", 20]], 1, 60],
        [[[0, "on", 20], [10, "extend", 15]], 5, 60],
        [[[0, "on", 20], [20, "extend", 1]], 5, 60],
        [[[0, "on", 20], [21, "extend", 10]], 5, 100],
        [[[0, "on", 20], [25, "extend", 10]], 5, 100],
        [[[0, "on", 10], [12, "off"], [13, "extend", 50]], 5, 100],
        [[[0, "on", 10], [30, "extend", 50]], 5, 100],
        [[[0, "on", 10], [10, "on", 30]], 10, 100],
        [[[0, "on", 30], [5, "on", 1]], 10, 100],
        [[[0, "on", 100]], 60, 50],
        [[[50, "on", 1]], 60, 50],
        [[[0, "on", 5], [3, "off"], [3, "on", 2], [3, "off"]], 4, 30],
        [[[0, "off"], [1, "extend", 5], [2, "on", 3], [9, "on", 1]], 3, 30],
        [[[6, "on", 4], [10, "extend", 1], [10, "extend", 2], [12, "on", 1]], 5, 40],
        [[[0, "on", 100000]], 60, 100000],
        [[[1, "on", 1]], 60, 100000],
    ]
    for _ in range(7):
        period = rng.randint(1, 12)
        end = rng.randint(1, 120)
        ev, t = [], 0
        for _ in range(rng.randint(0, 15)):
            t = min(end, t + rng.choice([0, 0, 1, 2, 3, 5, 8]))
            r = rng.random()
            if r < 0.35:
                ev.append([t, "on", rng.randint(1, 25)])
            elif r < 0.8:
                ev.append([t, "extend", rng.randint(1, 25)])
            else:
                ev.append([t, "off"])
        cases.append([ev, period, end])
    ev, t = [], 0
    for _ in range(1000):
        t = min(100000, t + rng.randint(0, 200))
        r = rng.random()
        if r < 0.3:
            ev.append([t, "on", rng.randint(1, 300)])
        elif r < 0.9:
            ev.append([t, "extend", rng.randint(1, 300)])
        else:
            ev.append([t, "off"])
    cases.append([ev, 7, 100000])
    return cases


# ---------- 4. 실패가 퍼졌는지 판정 ----------
def ref_failure_window(records, window):
    cnt = {}
    fails = 0
    left = 0
    for i, (t, u, ok) in enumerate(records):
        if not ok:
            fails += 1
            cnt[u] = cnt.get(u, 0) + 1
        lim = t - window
        while records[left][0] <= lim:
            _, ou, ook = records[left]
            if not ook:
                fails -= 1
                c = cnt[ou] - 1
                if c:
                    cnt[ou] = c
                else:
                    del cnt[ou]
            left += 1
        if len(cnt) >= 3 and fails * 2 >= i - left + 1:
            return t
    return -1


def hidden_failure_window():
    rng = random.Random(8104)
    cases = [
        [[[5, "a", 0]], 1],
        [[[1, "a", 0], [2, "a", 0], [3, "a", 0], [4, "a", 0], [5, "a", 0]], 100],
        [[[1, "a", 0], [2, "b", 0], [3, "c", 0]], 2],
        [[[1, "a", 0], [2, "b", 0], [3, "c", 0]], 3],
        [[[1, "a", 0], [2, "b", 0], [11, "c", 0]], 10],
        [[[1, "a", 0], [2, "b", 0], [11, "c", 0], [11, "a", 0]], 10],
        [[[1, "a", 0], [2, "b", 0], [2, "x", 1], [3, "y", 1], [4, "z", 1], [5, "w", 1], [6, "c", 0]], 100],
        [[[1, "a", 0], [2, "b", 0], [3, "x", 1], [4, "y", 1], [5, "z", 1], [6, "c", 0]], 100],
        [[[1, "a", 0], [2, "b", 0], [3, "x", 1], [4, "y", 1], [5, "c", 0]], 100],
        [[[7, "a", 0], [7, "b", 0], [7, "c", 0], [7, "d", 0]], 1],
        [[[7, "x", 1], [7, "x", 1], [7, "a", 0], [7, "b", 0], [7, "c", 0], [7, "d", 0]], 1],
        [[[1, "a", 0], [2, "b", 0], [3, "a", 0], [50, "c", 0], [51, "a", 0], [52, "b", 0]], 10],
        [[[0, "a", 0], [0, "b", 0], [1000000, "c", 0]], 1000000],
        [[[0, "a", 0], [0, "b", 0], [999999, "c", 0]], 1000000],
        [[[1, "s", 1], [2, "s", 1], [3, "s", 1], [4, "s", 1]], 5],
        [[[1, "u1", 0], [1, "u2", 0], [1, "s", 1], [1, "s", 1], [1, "s", 1], [2, "u3", 0], [3, "u1", 0]], 5],
    ]
    users = ["a", "b", "c", "d", "e", "kim", "lee"]
    for _ in range(8):
        recs, t = [], 0
        for _ in range(rng.randint(1, 40)):
            t += rng.choice([0, 0, 1, 2, 3, 7])
            recs.append([t, rng.choice(users[:rng.randint(2, 7)]), 1 if rng.random() < 0.55 else 0])
        cases.append([recs, rng.randint(1, 12)])
    # 최대 크기: 창이 전부를 덮고, 마지막 기록에서야 세 번째 사용자가 실패한다
    n = 50000
    recs = []
    for i in range(n - 1):
        r = i % 4
        recs.append([i, "a" if r == 0 else "b" if r == 1 else "s", 0 if r < 2 else 1])
    recs.append([n - 1, "c", 0])
    cases.append([recs, 1000000])
    # 큰 입력: 작은 창, 성공이 많아 끝까지 퍼지지 않는다
    recs, t = [], 0
    for _ in range(15000):
        t += rng.randint(0, 3)
        recs.append([t, "u%d" % rng.randint(0, 40), 0 if rng.random() < 0.3 else 1])
    cases.append([recs, 40])
    return cases


# ---------- 5. 고른 번호 바로잡기 ----------
def ref_pick_candidate(valid, choice):
    n = len(valid)
    inside = 1 <= choice <= n
    if inside and valid[choice - 1]:
        return [choice, False]
    if True in valid:
        return [valid.index(True) + 1, True]
    if inside:
        return [choice, False]
    return [1, True]


def hidden_pick_candidate():
    rng = random.Random(8105)
    T, F = True, False
    cases = [
        [[T], 1], [[T], 0], [[T], -1], [[T], 2], [[F], 1], [[F], 0], [[F], 2], [[F], -100],
        [[T, T, T], 3], [[F, T, T], 1], [[T, T, F], 3], [[F, F, T], 0], [[F, F, T], -1],
        [[F, T, F], 4], [[T, F, T], 100], [[F, F, F], 3], [[F, F, F], 4],
        [[T] * 10, 10], [[F] * 9 + [T], 10], [[F] * 9 + [T], 9], [[F] * 10, 10], [[F] * 10, 11],
    ]
    for _ in range(6):
        n = rng.randint(1, 10)
        cases.append([[rng.random() < 0.4 for _ in range(n)], rng.choice([rng.randint(-100, 100), rng.randint(-1, n + 1)])])
    return cases


# ---------- 6. 앞부분이 같으면 싸다 ----------
def ref_prefix_cache_hits(requests, ttl):
    root = {}
    total = 0
    for t, toks in requests:
        node, depth = root, 0
        for x in toks:
            nxt = node.get(x)
            if nxt is None or nxt[0] < t - ttl:
                break
            node = nxt[1]
            depth += 1
        total += depth
        node = root
        for x in toks:
            nxt = node.get(x)
            if nxt is None:
                nxt = node[x] = [t, {}]
            else:
                nxt[0] = t
            node = nxt[1]
    return total


def hidden_prefix_cache_hits():
    rng = random.Random(8106)
    cases = [
        [[[0, [5]]], 0],
        [[[0, [1, 2, 3]], [10, [1, 2, 3]]], 10],
        [[[0, [1, 2, 3]], [11, [1, 2, 3]]], 10],
        [[[0, [1, 2, 3]], [0, [1, 2, 3]]], 0],
        [[[0, [1, 2, 3]], [1, [1, 2, 3]]], 0],
        [[[0, [1, 9, 3, 4]], [1, [1, 2, 3, 4]]], 5],
        [[[0, [9, 2, 3, 4]], [1, [1, 2, 3, 4]]], 5],
        [[[0, [1, 2, 3, 4, 5]], [1, [7, 7]], [2, [1, 2, 3, 4, 6]]], 5],
        [[[0, [1, 2]], [1, [1, 2, 3, 4]], [2, [1, 2, 3]]], 5],
        [[[0, [1, 2, 3, 4]], [5, [1, 2]], [9, [1, 2, 3, 4]]], 5],
        [[[0, [1, 2, 3, 4]], [5, [1, 2]], [11, [1, 2, 3, 4]]], 5],
        [[[0, [4, 4, 4]], [3, [4, 4, 4]], [6, [4, 4, 4]], [9, [4, 4, 4]]], 3],
        [[[0, [0, 100000]], [1000000, [0, 100000]], [2000001, [0, 100000]]], 1000000],
        [[[5, [1, 1, 1, 2]], [5, [1, 1, 2, 2]], [6, [1, 1, 1, 1]]], 1],
    ]
    for _ in range(10):
        reqs, t = [], 0
        for _ in range(rng.randint(1, 25)):
            t += rng.choice([0, 1, 2, 3, 5, 10])
            k = rng.randint(1, 3)
            reqs.append([t, [rng.randint(1, k) for _ in range(rng.randint(1, 8))]])
        cases.append([reqs, rng.choice([0, 1, 3, 5, 10, 1000000])])
    # 최대 크기: 같은 머리말 뒤에 갈래가 많은 요청 300개
    reqs, t = [], 0
    base = [rng.randint(0, 100000) for _ in range(100)]
    for _ in range(300):
        t += rng.randint(0, 5000)
        cut = rng.randint(0, 100)
        reqs.append([t, base[:cut] + [rng.randint(0, 3) for _ in range(100 - cut)]])
    cases.append([reqs, 20000])
    reqs = [[i, [7] * 100] for i in range(300)]
    cases.append([reqs, 1000000])
    return cases


# ---------- 7. 근거 문장 확인 ----------
def ref_quote_check(turns, marks):
    parts, starts, pos = [], [], 0
    for q, a in turns:
        for s in (q, a):
            starts.append(pos)
            parts.append(s)
            pos += len(s) + 1
    joined = "\x00".join(parts)
    out = []
    for k, verdict, evs in marks:
        if not 1 <= k <= len(turns):
            out.append("bad_turn")
            continue
        if verdict == "fail" and not evs:
            out.append("no_evidence")
            continue
        missing = future = False
        for ev in evs:
            p = joined.find(ev) if ev else -1
            if p < 0:
                missing = True
            elif (bisect_right(starts, p) - 1) // 2 >= k:
                future = True
        out.append("missing" if missing else "future" if future else "ok")
    return out


def hidden_quote_check():
    rng = random.Random(8107)
    t2 = [["안녕", "반가워"], ["졸려", "일찍 자"]]
    cases = [
        [t2, [[1, "pass", ["반가워"]], [1, "pass", ["반가워요"]], [1, "na", ["안녕"]], [2, "fail", ["일찍 자"]]]],
        [t2, [[0, "fail", []], [-1, "pass", ["안녕"]], [3, "fail", ["x"]], [2, "na", []]]],
        [t2, [[1, "fail", [""]], [1, "pass", [""]], [2, "fail", ["안녕", ""]], [1, "na", []]]],
        [t2, [[1, "fail", ["일찍"]], [1, "pass", ["졸려"]], [2, "fail", ["졸려"]], [1, "fail", ["안녕", "일찍", "없음"]]]],
        [t2, [[1, "fail", ["녕반"]], [1, "fail", ["안녕반가워"]], [1, "fail", ["안녕 반가워"]], [1, "fail", ["가"]]]],
        [[["a", "b"]], [[1, "pass", []], [1, "na", []], [1, "fail", []], [1, "fail", ["a", "b", "ab"]]]],
        [[["회의는 언제야", "내일 세 시"], ["장소는", "삼층 회의실"], ["알겠어", "고마워"]],
         [[1, "fail", ["세 시"]], [1, "fail", ["회의실"]], [2, "pass", ["회의"]], [3, "fail", ["고마워", "내일"]],
          [2, "fail", ["고마워"]], [1, "pass", ["회의는 언제야"]], [4, "pass", []], [2, "na", ["삼층", "알겠"]]]],
        [[["x", "y"], ["y", "z"]], [[1, "fail", ["y"]], [1, "fail", ["z"]], [2, "fail", ["z", "x"]], [1, "fail", ["zz"]]]],
    ]
    syl = "가나다라마바사아자차카타파하 "
    for _ in range(15):
        nt = rng.randint(1, 6)
        turns = [[_name(rng, syl[:6], 1, 8), _name(rng, syl[:6], 1, 8)] for _ in range(nt)]
        marks = []
        for _ in range(rng.randint(1, 12)):
            k = rng.randint(0, nt + 1)
            verdict = rng.choice(["pass", "fail", "na"])
            evs = []
            for _ in range(rng.choice([0, 0, 1, 1, 2, 3])):
                r = rng.random()
                if r < 0.1:
                    evs.append("")
                elif r < 0.7:
                    s = turns[rng.randrange(nt)][rng.randrange(2)]
                    i = rng.randrange(len(s))
                    evs.append(s[i:rng.randint(i + 1, len(s))])
                else:
                    evs.append(_name(rng, syl[:7], 1, 3))
            marks.append([k, verdict, evs])
        cases.append([turns, marks])
    # 최대 크기
    nt = 200
    turns = [[_name(rng, syl, 200, 200), _name(rng, syl, 200, 200)] for _ in range(nt)]
    marks = []
    for _ in range(1000):
        k = rng.randint(-2, nt + 2)
        verdict = rng.choice(["pass", "fail", "na"])
        evs = []
        for _ in range(rng.randint(0, 5)):
            r = rng.random()
            if r < 0.03:
                evs.append("")
            elif r < 0.8:
                s = turns[rng.randrange(nt)][rng.randrange(2)]
                i = rng.randrange(150)
                evs.append(s[i:i + rng.randint(8, 50)])
            else:
                evs.append(_name(rng, syl, 10, 60))
        marks.append([k, verdict, evs])
    cases.append([turns, marks])
    return cases


# ---------- 8. 판정할 수 있었던 것만 센다 ----------
def ref_rubric_rate(rows, priority):
    rank = {k: i for i, k in enumerate(priority)}
    owner = {}
    for _, item, v, iss in rows:
        if v == "fail" and iss:
            o = owner.get(iss)
            if o is None or rank[item] < rank[o]:
                owner[iss] = item
    fail = {k: 0 for k in priority}
    den = {k: 0 for k in priority}
    for item in owner.values():
        fail[item] += 1
        den[item] += 1
    for _, item, v, iss in rows:
        if v == "fail":
            if not iss:
                fail[item] += 1
                den[item] += 1
        elif v == "pass":
            den[item] += 1
    return [[k, fail[k], den[k], fail[k] * 1000 // den[k] if den[k] else -1] for k in priority]


def hidden_rubric_rate():
    rng = random.Random(8108)
    cases = [
        [[], ["q"]],
        [[], ["q", "r", "s"]],
        [[[1, "q", "unknown", ""], [2, "q", "na", ""], [3, "r", "pass", ""]], ["q", "r"]],
        [[[1, "q", "fail", "x"], [1, "r", "fail", "x"], [1, "s", "fail", "x"]], ["s", "q", "r"]],
        [[[1, "q", "fail", "x"], [1, "r", "fail", "x"], [1, "s", "fail", "x"], [2, "q", "pass", ""], [2, "r", "pass", ""]], ["r", "q", "s"]],
        [[[1, "q", "fail", ""], [2, "q", "fail", ""], [1, "r", "fail", ""]], ["q", "r"]],
        [[[1, "q", "fail", "x"], [2, "q", "fail", "x"], [3, "q", "pass", ""]], ["q"]],
        [[[1, "r", "fail", "x"], [2, "q", "fail", "y"], [3, "r", "fail", "y"], [3, "q", "pass", ""], [4, "r", "pass", ""]], ["q", "r"]],
        [[[1, "q", "pass", ""], [2, "q", "pass", ""], [3, "q", "fail", ""]], ["q"]],
        [[[1, "a", "fail", ""], [2, "a", "pass", ""], [3, "a", "pass", ""], [4, "a", "unknown", ""], [5, "a", "na", ""]], ["a"]],
        [[[i, "a", "fail" if i == 0 else "pass", ""] for i in range(7)], ["a", "b"]],
        [[[1, "b", "fail", "k1"], [1, "c", "fail", "k1"], [2, "c", "fail", "k2"], [2, "a", "unknown", ""], [3, "b", "na", ""]], ["a", "b", "c"]],
    ]
    vals = ["pass", "pass", "fail", "unknown", "na"]
    for _ in range(10):
        items = ["q", "r", "s", "t", "u"][:rng.randint(1, 5)]
        rows = []
        for i in range(rng.randint(0, 30)):
            v = rng.choice(vals)
            iss = rng.choice(["", "", "x", "y", "z"]) if v == "fail" else ""
            rows.append([rng.randint(1, 8), rng.choice(items), v, iss])
        pr = items[:]
        rng.shuffle(pr)
        cases.append([rows, pr])
    items = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"]
    rows = []
    for i in range(50000):
        v = rng.choice(vals)
        iss = ("k%d" % rng.randint(0, 3000)) if v == "fail" and rng.random() < 0.6 else ""
        rows.append([rng.randint(1, 999), rng.choice(items), v, iss])
    pr = items[:]
    rng.shuffle(pr)
    cases.append([rows, pr])
    return cases


# ---------- 9. 설정 목록 검사 ----------
def ref_config_catalog(catalog, env, values):
    cat = {n: (req, envs) for n, req, envs in catalog}
    given = set()
    out = []
    for n, v in values:
        given.add(n)
        if n not in cat:
            out.append("unknown:" + n)
        elif env not in cat[n][1]:
            out.append("not_allowed:" + n)
        elif v == "":
            out.append("empty:" + n)
    for n, (req, envs) in cat.items():
        if req and env in envs and n not in given:
            out.append("missing:" + n)
    return sorted(out)


def hidden_config_catalog():
    rng = random.Random(8109)
    T, F = True, False
    c3 = [["A", T, ["dev", "main"]], ["B", F, ["main"]], ["C", T, ["main"]]]
    cases = [
        [c3, "dev", []],
        [c3, "main", []],
        [c3, "test", []],
        [c3, "main", [["A", "1"], ["C", "2"]]],
        [c3, "dev", [["A", "1"]]],
        [c3, "dev", [["A", ""]]],
        [c3, "dev", [["B", ""], ["Z", ""]]],
        [c3, "main", [["A", ""], ["B", ""], ["C", ""]]],
        [c3, "main", [["ZZ", "1"], ["Q", "1"], ["C", "x"], ["A", "y"], ["AA", ""]]],
        [[["Z", T, ["dev"]], ["Y", T, ["dev"]], ["X", F, ["dev"]]], "dev", [["X", ""]]],
        [[["DB_HOST", T, ["dev", "main"]], ["DB_PASS", T, ["main"]], ["DEBUG", F, ["dev"]]], "main",
         [["DEBUG", "1"], ["DB_HOST", "h"], ["LOG", "x"], ["DB_PASS", ""]]],
        [[["K", F, ["a", "b", "c", "d", "e"]]], "e", [["K", " "]]],
        [[["M", T, ["x"]], ["N", T, ["y"]]], "y", [["M", "1"], ["N", "0"]]],
    ]
    envs = ["dev", "main", "test", "stage"]
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    for _ in range(10):
        names = list({_name(rng, "ABCDE", 1, 2) for _ in range(rng.randint(1, 12))})
        catalog = [[n, rng.random() < 0.5, rng.sample(envs, rng.randint(1, 3))] for n in names]
        pool = names + [_name(rng, "XYZ", 1, 2) for _ in range(3)]
        chosen = list(dict.fromkeys(rng.choice(pool) for _ in range(rng.randint(0, 10))))
        values = [[n, rng.choice(["", "1", "on", "x y"])] for n in chosen]
        cases.append([catalog, rng.choice(envs), values])
    names = set()
    while len(names) < 700:
        names.add(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + _name(rng, alpha, 3, 20))
    names = list(names)
    catalog = [[n, rng.random() < 0.5, rng.sample(envs, rng.randint(1, 4))] for n in names[:500]]
    chosen = rng.sample(names[:500], 450) + names[500:550]
    rng.shuffle(chosen)
    values = [[n, "" if rng.random() < 0.1 else _name(rng, "abcxyz019", 1, 30)] for n in chosen]
    cases.append([catalog, "main", values])
    return cases


# ---------- 10. 두 기록 잇기 ----------
def ref_trace_join(edge, origin, limit):
    proc = {}
    for rid, p in origin:
        if rid not in proc:
            proc[rid] = p
    cnt = {}
    unmatched = 0
    for rid, region, total in edge:
        p = proc.get(rid)
        if p is None:
            unmatched += 1
        elif max(0, total - p) > limit:
            cnt[region] = cnt.get(region, 0) + 1
    out = sorted(([r, c] for r, c in cnt.items()), key=lambda x: (-x[1], x[0]))
    out.append(["(unmatched)", unmatched])
    return out


def hidden_trace_join():
    rng = random.Random(8110)
    cases = [
        [[], [], 0],
        [[], [["r1", 5]], 0],
        [[["r1", "x", 5]], [], 0],
        [[["r1", "x", 1000]], [["r1", 0]], 1000],
        [[["r1", "x", 1001]], [["r1", 0]], 1000],
        [[["r1", "x", 10], ["r2", "x", 10]], [["r1", 50], ["r2", 10]], -1],
        [[["r1", "x", 10]], [["r1", 50]], -1],
        [[["r1", "x", 10]], [["r1", 50]], 0],
        [[["r1", "x", 100], ["r2", "y", 100]], [["r1", 0], ["r1", 100], ["r2", 100], ["r2", 0]], 50],
        [[["r1", "b", 9], ["r2", "a", 9], ["r3", "c", 9], ["r4", "b", 9]], [["r1", 0], ["r2", 0], ["r3", 0], ["r4", 0]], 5],
        [[["r1", "y", 9], ["r2", "x", 9]], [["r2", 0], ["r1", 0]], 5],
        [[["r1", "x", 10000000], ["r2", "x", 0]], [["r1", 10000000], ["r2", 10000000]], -1],
        [[["r1", "z", 100], ["r2", "z", 100], ["r3", "z", 100]], [["r9", 0], ["r1", 0]], 10],
        [[["a", "x", 50], ["b", "y", 50]], [["b", 0], ["c", 0], ["a", 0], ["a", 49], ["b", 49]], 40],
    ]
    for _ in range(10):
        n = rng.randint(0, 20)
        ids = ["r%d" % i for i in range(n + 5)]
        rng.shuffle(ids)
        edge = [[ids[i], rng.choice("xyzw"), rng.randint(0, 50)] for i in range(n)]
        origin = [[rng.choice(ids), rng.randint(0, 50)] for _ in range(rng.randint(0, n + 5))]
        cases.append([edge, origin, rng.choice([-1, 0, 5, 10, 20, 30])])
    # 최대 크기: 짝이 없는 요청이 대부분이라, 이중 반복문은 거의 매번 끝까지 훑는다
    n = 40000
    alpha = "0123456789abcdefghijklmnopqrstuvwxyz"
    ids = set()
    while len(ids) < 2 * n:
        ids.add(_name(rng, alpha, 4, 4))
    ids = list(ids)
    rng.shuffle(ids)
    regions = ["r%d" % i for i in range(12)]
    edge = [[ids[i], rng.choice(regions), rng.randint(0, 9999)] for i in range(n)]
    origin = [[ids[i], rng.randint(0, 9999)] for i in range(n - 4000, n + 36000)]
    rng.shuffle(origin)
    cases.append([edge, origin, 3000])
    return cases


PROBLEMS = [
    {
        "id": "jar-two-slot-deploy",
        "title": "두 칸 교대 배포",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["initial", "commands"],
        "template": _tpl(["initial", "commands"], "보이는 칸, 보이는 판, 이전 판을 변수 세 개로 들고 다녀 보세요."),
        "ref": ref_two_slot_deploy,
        "examples": [
            ["v1", [["deploy", "v2", "ok"]]],
            ["v1", [["deploy", "v2", "fail"]]],
            ["v1", [["deploy", "v2", "ok"], ["rollback"], ["rollback"]]],
        ],
        "hidden": hidden_two_slot_deploy,
        "description": """
<h3>문제 설명</h3>
<p>가게 앞에 진열대가 A, B 두 칸 있고, 손님에게는 한 번에 한 칸만 보입니다. 보이지 않는 칸을 「쉬는 칸」이라고 부릅니다. 처음에는 A칸이 보이고 그 칸에 <code>initial</code> 판이 걸려 있습니다. 쉬는 칸은 비어 있고, 「이전 판」은 없습니다.</p>
<p>새 판은 보이는 칸에 바로 걸지 않습니다. 쉬는 칸에 먼저 걸어 검사해 보고, 통과하면 보이는 칸을 바꿉니다. 그래서 문제가 생기면 이전 판으로 금방 되돌릴 수 있습니다. 명령 목록 <code>commands</code>를 앞에서부터 처리합니다.</p>
<ul>
  <li><code>["deploy", 판, "ok"]</code>: 쉬는 칸에 판을 걸었고 검사를 통과했습니다. 보이는 칸을 쉬는 칸으로 바꿉니다. 방금까지 보이던 판이 이전 판이 됩니다.</li>
  <li><code>["deploy", 판, "fail"]</code>: 쉬는 칸에 판을 걸었지만 검사에 떨어졌습니다. 쉬는 칸을 비웁니다. 보이는 칸, 보이는 판, 이전 판은 <b>모두 그대로</b>입니다.</li>
  <li><code>["rollback"]</code>: 이전 판이 있으면 그 판을 쉬는 칸에 걸고 보이는 칸을 바꿉니다. 방금까지 보이던 판이 새 이전 판이 됩니다. 이전 판이 없으면 아무 일도 일어나지 않습니다.</li>
</ul>
<p>모든 명령을 처리한 뒤 <code>[보이는 칸, 보이는 판, 이전 판]</code>을 return 하도록 solution 함수를 완성해주세요. 보이는 칸은 <code>"A"</code> 또는 <code>"B"</code>이고, 이전 판이 없으면 빈 문자열 <code>""</code>입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 1,000</li>
  <li>판 이름(<code>initial</code> 포함)은 영문, 숫자, 점(<code>.</code>)으로 이루어진 길이 1 이상 20 이하의 문자열입니다.</li>
  <li>보이는 판과 같은 이름의 판을 다시 올릴 수도 있습니다. 이름이 같아도 위 규칙대로 똑같이 처리합니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>v2를 쉬는 칸 B에 걸고 검사를 통과해 B칸이 보입니다. 방금까지 보이던 v1이 이전 판입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>v2가 검사에 떨어졌으므로 A칸의 v1이 그대로 보이고, 이전 판은 아직 없습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>배포 뒤에는 B칸에 v2, 이전 판은 v1입니다. 첫 되돌리기에서 v1을 쉬는 칸 A에 걸고 A칸이 보이며, 이전 판은 v2가 됩니다. 두 번째 되돌리기로 다시 B칸에 v2가 보이고 이전 판은 v1입니다.</p>
""",
    },
    {
        "id": "jar-table-count-diff",
        "title": "표별 행 수 대조",
        "type": "구현",
        "level": "Lv. 1",
        "params": ["before", "after"],
        "template": _tpl(["before", "after"], "표 이름으로 바로 찾을 수 있게 정리해 두면 편합니다."),
        "ref": ref_table_count_diff,
        "examples": [
            [[["a", 3], ["b", 5]], [["b", 5], ["a", 3]]],
            [[["a", 3], ["b", 5]], [["a", 2], ["c", 0]]],
        ],
        "hidden": hidden_table_count_diff,
        "description": """
<h3>문제 설명</h3>
<p>자료를 새 저장소로 옮기기 전과 옮긴 뒤에 표마다 행 수를 세어 두었습니다. <code>before</code>는 옮기기 전, <code>after</code>는 옮긴 뒤의 목록이고, 원소는 <code>[표 이름, 행 수]</code>입니다. 두 목록의 순서는 서로 다를 수 있고, 한쪽 목록에만 있는 표도 있을 수 있습니다.</p>
<p>두 목록을 견줘 행 수가 어긋난 표를 찾으려고 합니다. 어긋난 표마다 <code>[표 이름, 옮기기 전 행 수, 옮긴 뒤 행 수]</code>를 담되, 한쪽 목록에 없는 표는 그쪽의 행 수를 <code>-1</code>로 적습니다. 한쪽에만 있는 표는 언제나 어긋난 표입니다.</p>
<p class="callout">행 수가 0인 표는 「있지만 비어 있는 표」입니다. 목록에 없는 표(<code>-1</code>)와는 다릅니다.</p>
<p>어긋난 표를 표 이름 오름차순(파이썬 문자열 비교 순서)으로 담아 return 하도록 solution 함수를 완성해주세요. 어긋난 표가 없으면 빈 리스트를 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>before</code>, <code>after</code>의 길이 ≤ 10,000</li>
  <li>표 이름은 영문 소문자, 숫자, 밑줄(<code>_</code>)로 이루어진 길이 1 이상 20 이하의 문자열입니다. 한 목록 안에서 표 이름은 겹치지 않습니다.</li>
  <li>0 ≤ 행 수 ≤ 2,000,000,000</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>순서만 다를 뿐 a는 3행, b는 5행으로 같습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>a는 3행에서 2행으로 줄었습니다. b는 옮긴 뒤 목록에 없고, c는 옮기기 전 목록에 없습니다. c는 0행이지만 옮기기 전에는 아예 없었으므로 어긋난 표입니다.</p>
""",
    },
    {
        "id": "jar-auto-off-ticks",
        "title": "예약 종료와 주기 점검",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["events", "period", "end"],
        "template": _tpl(["events", "period", "end"], "켜진 시각과 꺼질 시각을 들고, 사건과 점검을 시각 순서로 처리해 보세요.", "0"),
        "ref": ref_auto_off_ticks,
        "examples": [
            [[[0, "on", 20]], 5, 60],
            [[[3, "on", 20]], 5, 60],
            [[[0, "on", 20], [10, "extend", 5]], 5, 60],
            [[[0, "on", 20], [20, "extend", 10]], 5, 60],
        ],
        "hidden": hidden_auto_off_ticks,
        "description": """
<h3>문제 설명</h3>
<p>시간 단위로 빌려 쓰는 기계가 한 대 있습니다. 기계를 켤 때 「꺼질 시각」을 정해 두지만, 기계가 그 시각에 스스로 꺼지지는 않습니다. 관리자가 <code>period</code>분마다(0분, <code>period</code>분, 2×<code>period</code>분, …) 한 번씩 돌아보며, 꺼질 시각이 지난 기계를 끕니다. 0분부터 <code>end</code>분까지 기계가 켜져 있던 시간(분)을 구하려고 합니다.</p>
<p>기계는 0분에 꺼져 있습니다. 사건 목록 <code>events</code>의 사건은 다음 세 가지입니다.</p>
<ul>
  <li><code>[t, "on", m]</code>: 꺼져 있으면 t분에 켜고, 꺼질 시각을 t + m으로 정합니다. 이미 켜져 있으면 <code>"extend"</code>와 같게 처리합니다.</li>
  <li><code>[t, "extend", m]</code>: 켜져 있을 때만, 꺼질 시각을 max(지금 꺼질 시각, t + m)으로 바꿉니다. 더 이른 시각으로는 당겨지지 않습니다. 꺼져 있으면 아무 일도 일어나지 않습니다.</li>
  <li><code>[t, "off"]</code>: 켜져 있으면 t분에 바로 끕니다.</li>
</ul>
<p>점검 시각 T에 기계가 켜져 있고 꺼질 시각이 T 이하이면, T분에 기계를 끕니다.</p>
<p class="callout">꺼질 시각이 지났더라도 다음 점검 전까지는 켜져 있는 것으로 봅니다(그 사이의 <code>"extend"</code>도 반영됩니다). 같은 시각에 사건과 점검이 있으면 그 시각의 사건을 주어진 순서대로 모두 처리한 뒤 점검합니다.</p>
<p>켜진 시각부터 꺼진 시각까지를 켜져 있던 시간으로 칩니다. <code>end</code>분에 아직 켜져 있으면 <code>end</code>분까지만 셉니다. 켜져 있던 시간의 합을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>events</code>의 길이 ≤ 1,000</li>
  <li>사건의 시각 t는 0 이상 <code>end</code> 이하의 정수이고, 앞의 사건보다 작지 않습니다.</li>
  <li>1 ≤ m ≤ 100,000</li>
  <li>1 ≤ <code>period</code> ≤ 60</li>
  <li>1 ≤ <code>end</code> ≤ 100,000</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>0분에 켜고 꺼질 시각은 20분입니다. 20분 점검에서 20 ≤ 20이므로 끕니다. 20분 동안 켜져 있었습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>3분에 켜고 꺼질 시각은 23분입니다. 20분 점검에서는 아직 아니고, 25분 점검에서 끕니다. 3분부터 25분까지 22분입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>10분의 연장은 꺼질 시각을 15분으로 당기려는 것이라 무시합니다. 20분 점검에서 끄므로 20분입니다.</p>
<p><b>입출력 예 #4</b></p>
<p>20분에 연장해 꺼질 시각이 30분이 됩니다. 같은 시각의 사건이 점검보다 먼저라 20분 점검을 넘기고, 30분 점검에서 끕니다. 30분입니다.</p>
""",
    },
    {
        "id": "jar-failure-window",
        "title": "실패가 퍼졌는지 판정",
        "type": "구현",
        "level": "Lv. 3",
        "params": ["records", "window"],
        "template": _tpl(["records", "window"], "창에 들어오고 나가는 기록만 반영해, 매번 처음부터 세지 않게 해 보세요.", "-1"),
        "ref": ref_failure_window,
        "examples": [
            [[[1, "a", 0], [2, "b", 0], [3, "c", 0]], 10],
            [[[1, "a", 0], [2, "a", 0], [3, "a", 0], [4, "b", 0]], 10],
            [[[1, "a", 0], [2, "b", 0], [12, "c", 0]], 10],
        ],
        "hidden": hidden_failure_window,
        "description": """
<h3>문제 설명</h3>
<p>바깥 서비스를 부른 기록이 시각 순서대로 쌓여 있습니다. 한 사람의 요청만 계속 실패하는 것은 그 사람의 문제일 수 있지만, 여러 사람의 요청이 함께 실패하기 시작하면 바깥 서비스 자체에 문제가 생긴 것입니다. 실패가 처음으로 「퍼졌다」고 볼 수 있는 시각을 찾으려고 합니다.</p>
<p><code>records</code>의 원소는 <code>[시각, 사용자, 성공 여부]</code>이고, 성공 여부는 성공이면 <code>1</code>, 실패면 <code>0</code>입니다. 기록을 앞에서부터 하나씩 반영하며, 기록 하나를 반영할 때마다 다음을 판정합니다. 방금 반영한 기록의 시각을 t라고 합니다.</p>
<ul>
  <li>지금까지 반영한 기록 가운데 시각이 <b>t − <code>window</code>보다 크고 t 이하</b>인 기록만 봅니다. 시각이 정확히 t − <code>window</code>인 기록은 보지 않습니다.</li>
  <li>그 기록들 가운데 실패한 기록의 <b>서로 다른 사용자</b>가 3명 이상이고,</li>
  <li>실패한 기록 수 × 2 ≥ 보는 기록 전체 수이면 「퍼졌다」고 봅니다.</li>
</ul>
<p>시각이 같은 기록이 여러 개 있어도 하나씩 반영하며, 아직 반영하지 않은 기록은 보지 않습니다. 조건을 처음 만족한 기록의 시각을 return 하도록 solution 함수를 완성해주세요. 끝까지 만족하지 않으면 <code>-1</code>을 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>records</code>의 길이 ≤ 50,000</li>
  <li>시각은 0 이상 10<sup>9</sup> 이하의 정수이고, 앞의 기록보다 작지 않습니다.</li>
  <li>1 ≤ <code>window</code> ≤ 1,000,000</li>
  <li>사용자는 영문 소문자와 숫자로 이루어진 길이 1 이상 10 이하의 문자열입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>시각 3의 기록을 반영하면 a, b, c 세 사람이 실패했고 실패 3건 × 2 ≥ 전체 3건입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>실패는 4건이지만 실패한 사용자는 a, b 두 명뿐입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>시각 12의 기록을 반영할 때 보는 기록은 시각이 2보다 크고 12 이하인 것뿐이라, 실패한 사용자는 c 한 명입니다.</p>
""",
    },
    {
        "id": "jar-pick-candidate",
        "title": "고른 번호 바로잡기",
        "type": "구현",
        "level": "Lv. 1",
        "params": ["valid", "choice"],
        "template": _tpl(["valid", "choice"], "번호는 1부터, 리스트의 인덱스는 0부터라는 점에 주의하세요."),
        "ref": ref_pick_candidate,
        "examples": [
            [[True, False, True], 1],
            [[True, False, True], 2],
            [[False, False, True], 5],
            [[False, False], 2],
            [[False, False], 0],
        ],
        "hidden": hidden_pick_candidate,
        "description": """
<h3>문제 설명</h3>
<p>심사위원이 후보 가운데 하나를 번호로 골랐습니다. 후보 번호는 1번부터 시작합니다. 그런데 심사위원이 규칙 검사에서 떨어진 후보를 골랐거나, 없는 번호를 말했을 수도 있습니다. 다음 규칙으로 최종 번호를 정하려고 합니다.</p>
<p><code>valid[i]</code>는 (i + 1)번 후보가 규칙 검사를 통과했는지(<code>True</code>/<code>False</code>)이고, <code>choice</code>는 심사위원이 고른 번호입니다.</p>
<ul>
  <li><code>choice</code>가 1 이상 후보 수 이하이고 그 후보가 통과했다면 그대로 씁니다.</li>
  <li>그렇지 않으면 통과한 후보 가운데 번호가 가장 작은 후보로 바꿉니다.</li>
  <li>통과한 후보가 하나도 없다면, <code>choice</code>가 1 이상 후보 수 이하일 때는 그대로 쓰고, 범위 밖이면 1번으로 바꿉니다.</li>
</ul>
<p><code>[최종 번호, 바꿨는지]</code>를 return 하도록 solution 함수를 완성해주세요. 바꿨는지는 최종 번호가 <code>choice</code>와 다르면 <code>True</code>, 같으면 <code>False</code>입니다.</p>
<p class="callout">결과의 <code>True</code>/<code>False</code>와 정수는 구분해서 채점합니다. <code>1</code>과 <code>True</code>는 다른 값입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>valid</code>의 길이 ≤ 10</li>
  <li>-100 ≤ <code>choice</code> ≤ 100</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1번 후보는 통과했으므로 그대로 씁니다.</p>
<p><b>입출력 예 #2</b></p>
<p>2번 후보는 떨어졌으므로 통과한 후보 가운데 가장 앞인 1번으로 바꿉니다.</p>
<p><b>입출력 예 #3</b></p>
<p>5번 후보는 없으므로 통과한 3번으로 바꿉니다.</p>
<p><b>입출력 예 #4, #5</b></p>
<p>통과한 후보가 없습니다. 2번은 있는 번호라 그대로 쓰고, 0번은 없는 번호라 1번으로 바꿉니다.</p>
""",
    },
    {
        "id": "jar-prefix-cache-hits",
        "title": "앞부분이 같으면 싸다",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["requests", "ttl"],
        "template": _tpl(["requests", "ttl"], "앞선 요청 가운데 아직 유효한 것들과 견줘 보세요.", "0"),
        "ref": ref_prefix_cache_hits,
        "examples": [
            [[[0, [1, 2, 3, 4]], [5, [1, 2, 9, 4]]], 10],
            [[[0, [1, 2, 3]], [20, [1, 2, 3]]], 10],
            [[[0, [7, 1, 2]], [1, [1, 2]]], 10],
        ],
        "hidden": hidden_prefix_cache_hits,
        "description": """
<h3>문제 설명</h3>
<p>긴 글을 처리하는 서비스가 있습니다. 글은 토큰(정수)의 목록으로 바뀌어 들어오고, 서비스는 토큰을 앞에서부터 차례로 계산합니다. 요청의 <b>앞부분</b>이 얼마 전에 처리한 요청과 똑같으면, 그 부분은 다시 계산하지 않고 싸게 처리합니다. 모든 요청에서 싸게 처리되는 토큰 수의 합을 구하려고 합니다.</p>
<p><code>requests</code>의 원소는 <code>[시각, 토큰 목록]</code>이고 시각 순서대로 주어집니다.</p>
<ul>
  <li>두 토큰 목록의 「공통 접두 길이」는 맨 앞에서부터 연속으로 같은 토큰의 개수입니다. 한 번 어긋나면 그 뒤가 같아도 세지 않습니다.</li>
  <li>어떤 요청이 싸게 처리하는 토큰 수는, 그보다 <b>앞에 있는</b> 요청 가운데 시각 차가 <code>ttl</code> 이하인 요청들과의 공통 접두 길이 중 최댓값입니다. 그런 요청이 없으면 0입니다.</li>
  <li>앞선 요청이 유효한지는 그 요청의 시각만으로 정합니다. 나중에 같은 앞부분이 다시 쓰여도 앞선 요청의 유효 시간이 늘어나지는 않습니다.</li>
</ul>
<p>싸게 처리되는 토큰 수의 합을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>requests</code>의 길이 ≤ 300</li>
  <li>시각은 0 이상 10<sup>9</sup> 이하의 정수이고, 앞의 요청보다 작지 않습니다.</li>
  <li>1 ≤ 토큰 목록의 길이 ≤ 100, 토큰은 0 이상 100,000 이하의 정수입니다.</li>
  <li>0 ≤ <code>ttl</code> ≤ 1,000,000</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>두 번째 요청은 첫 요청과 시각 차가 5이고, 앞의 1, 2가 같고 세 번째 토큰에서 어긋납니다. 네 번째 토큰 4는 같지만 세지 않습니다. 합은 2입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>시각 차가 20이라 첫 요청은 이미 유효하지 않습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>[1, 2]는 첫 요청 안에 들어 있지만 맨 앞의 7과 1이 달라 공통 접두 길이는 0입니다.</p>
""",
    },
    {
        "id": "jar-quote-check",
        "title": "근거 문장 확인",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["turns", "marks"],
        "template": _tpl(["turns", "marks"], "판정마다 조건을 위에서부터 차례로 확인해 보세요."),
        "ref": ref_quote_check,
        "examples": [
            [[["안녕", "반가워"], ["졸려", "일찍 자"]],
             [[1, "fail", ["반가"]], [1, "fail", ["일찍"]], [2, "fail", []], [2, "pass", []], [3, "na", []]]],
        ],
        "hidden": hidden_quote_check,
        "description": """
<h3>문제 설명</h3>
<p>두 사람의 대화 기록을 읽은 검토자가 턴마다 판정과 근거 문장을 적어 냈습니다. 근거로 든 문장이 실제로 <b>그 시점까지의</b> 대화에 있었는지 확인하려고 합니다.</p>
<p><code>turns[i]</code>는 (i + 1)번째 턴의 <code>[묻는 쪽의 말, 답하는 쪽의 말]</code>입니다. <code>marks</code>의 원소는 <code>[턴 번호, 판정, 근거 문장 목록]</code>이고, 턴 번호는 1부터 셉니다. 판정은 <code>"pass"</code>, <code>"fail"</code>, <code>"na"</code> 중 하나입니다.</p>
<p>근거 문장이 어떤 말에 「있다」는 것은 그 말의 <b>부분 문자열</b>이라는 뜻입니다(말 하나 안에서만 찾고, 두 말에 걸쳐 찾지 않습니다). 빈 문자열은 어디에도 없는 것으로 봅니다.</p>
<p>각 판정마다 아래에서 <b>위에서부터 먼저 해당하는 것 하나</b>를 결과로 냅니다.</p>
<ol>
  <li><code>"bad_turn"</code>: 턴 번호가 1 이상 턴 수 이하가 아닙니다.</li>
  <li><code>"no_evidence"</code>: 판정이 <code>"fail"</code>인데 근거 문장이 하나도 없습니다.</li>
  <li><code>"missing"</code>: 근거 문장 가운데 대화의 어떤 말에도 없는 것(빈 문자열 포함)이 있습니다.</li>
  <li><code>"future"</code>: 근거 문장 가운데 1번 턴부터 그 턴까지의 말(그 턴의 두 말 포함)에는 없고, 그 뒤의 턴에만 있는 것이 있습니다.</li>
  <li><code>"ok"</code>: 위 어디에도 해당하지 않습니다.</li>
</ol>
<p><code>"pass"</code>와 <code>"na"</code>는 근거가 없어도 됩니다. 하지만 근거를 적었다면 똑같이 검사합니다. 판정마다의 결과를 차례로 담아 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>turns</code>의 길이 ≤ 200, 말의 길이는 1 이상 200 이하입니다.</li>
  <li>1 ≤ <code>marks</code>의 길이 ≤ 1,000</li>
  <li>턴 번호는 -1,000 이상 1,000 이하의 정수입니다.</li>
  <li>근거 문장은 판정마다 0개 이상 5개 이하이고, 각각 길이 0 이상 100 이하입니다.</li>
  <li>말과 근거 문장에는 한글, 영문, 숫자, 공백, 문장부호가 들어갈 수 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>"반가"는 1번 턴의 답 "반가워"의 부분 문자열이라 ok입니다. "일찍"은 2번 턴에만 있으니 1번 턴의 근거로는 future입니다. 2번 턴의 fail에는 근거가 없어 no_evidence, pass는 근거가 없어도 ok입니다. 3번 턴은 없어서 bad_turn입니다.</p>
""",
    },
    {
        "id": "jar-rubric-rate",
        "title": "판정할 수 있었던 것만 센다",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["rows", "priority"],
        "template": _tpl(["rows", "priority"], "같은 문제 번호의 fail이 어느 항목으로 갈지 먼저 정해 보세요."),
        "ref": ref_rubric_rate,
        "examples": [
            [[[1, "q", "fail", ""], [2, "q", "pass", ""], [3, "q", "unknown", ""], [1, "r", "na", ""]], ["q", "r"]],
            [[[1, "q", "fail", "x"], [1, "r", "fail", "x"], [2, "r", "pass", ""]], ["q", "r"]],
        ],
        "hidden": hidden_rubric_rate,
        "description": """
<h3>문제 설명</h3>
<p>여러 항목에 걸쳐 검토한 결과가 <code>[턴, 항목, 값, 문제 번호]</code>의 줄로 쌓여 있습니다. 항목별 위반율을 구하려고 하는데, 두 가지를 조심해야 합니다.</p>
<ul>
  <li>판단하지 못한 줄은 위반율에 넣지 않습니다. 값은 <code>"pass"</code>, <code>"fail"</code>, <code>"unknown"</code>, <code>"na"</code> 중 하나이고, 분모는 <code>"pass"</code>와 <code>"fail"</code> 줄의 수입니다. <code>"unknown"</code>과 <code>"na"</code>는 분자에도 분모에도 넣지 않습니다.</li>
  <li>한 문제를 여러 번 세지 않습니다. 문제 번호가 빈 문자열이 아닌 <code>"fail"</code> 줄은 문제 번호가 같은 것끼리 묶어 <b>fail 하나</b>로 칩니다. 그 fail은 묶인 줄들의 항목 가운데 <code>priority</code>에서 가장 앞선 항목에 넣고, 나머지 줄은 버립니다(분모에서도 뺍니다). 같은 항목에 같은 문제 번호가 여러 번 나와도 하나로 칩니다.</li>
</ul>
<p>문제 번호가 빈 문자열인 <code>"fail"</code> 줄은 묶지 않고 하나하나 셉니다.</p>
<p><code>priority</code>의 순서대로 항목마다 <code>[항목, fail 수, 분모, 위반율]</code>을 담아 return 하도록 solution 함수를 완성해주세요. 위반율은 fail 수 × 1000 ÷ 분모의 소수점 아래를 버린 정수(천분율)이고, 분모가 0이면 <code>-1</code>입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>rows</code>의 길이 ≤ 50,000</li>
  <li>1 ≤ <code>priority</code>의 길이 ≤ 10. 항목 이름은 겹치지 않고, <code>rows</code>의 항목은 모두 <code>priority</code>에 있습니다.</li>
  <li>턴은 1 이상 1,000 이하의 정수입니다.</li>
  <li>문제 번호는 <code>"fail"</code> 줄에만 붙고, 다른 줄의 문제 번호는 빈 문자열입니다. 항목 이름과 문제 번호는 영문과 숫자로 이루어져 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>q는 fail 1, pass 1, unknown 1이라 분모가 2이고 위반율은 500입니다. r은 na뿐이라 분모가 0이고 위반율은 -1입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>문제 x는 q와 r에 걸렸습니다. q가 앞서므로 q에만 fail 하나로 남기고 r의 fail 줄은 버립니다. r은 pass 하나만 남아 0 / 1 = 0입니다.</p>
""",
    },
    {
        "id": "jar-config-catalog",
        "title": "설정 목록 검사",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["catalog", "env", "values"],
        "template": _tpl(["catalog", "env", "values"], "넣으려는 설정 쪽에서 한 번, 카탈로그 쪽에서 한 번 확인해 보세요."),
        "ref": ref_config_catalog,
        "examples": [
            [[["A", True, ["dev", "main"]], ["B", False, ["main"]], ["C", True, ["main"]]], "dev",
             [["A", "1"], ["B", "2"], ["X", "3"]]],
            [[["A", True, ["dev", "main"]], ["C", True, ["main"]]], "main", [["A", ""]]],
        ],
        "hidden": hidden_config_catalog,
        "description": """
<h3>문제 설명</h3>
<p>프로그램이 쓰는 설정 이름을 모아 둔 목록(카탈로그)이 있습니다. 어떤 환경에 실제로 넣으려는 설정 묶음이 카탈로그와 맞는지 검사해, 문제를 모두 알려 주려고 합니다.</p>
<p><code>catalog</code>의 원소는 <code>[이름, 필수 여부, 쓰는 환경 목록]</code>이고, 필수 여부는 <code>True</code>/<code>False</code>입니다. <code>env</code>는 검사할 환경, <code>values</code>의 원소는 넣으려는 설정 <code>[이름, 값]</code>입니다.</p>
<ul>
  <li><code>"unknown:이름"</code>: 넣으려는 설정의 이름이 카탈로그에 없습니다.</li>
  <li><code>"not_allowed:이름"</code>: 카탈로그에는 있지만, 그 이름의 쓰는 환경 목록에 <code>env</code>가 없습니다.</li>
  <li><code>"empty:이름"</code>: 카탈로그에 있고 <code>env</code>에서 쓰는 이름인데, 값이 빈 문자열입니다. unknown이나 not_allowed인 이름은 값이 비어 있어도 empty를 따로 알리지 않습니다.</li>
  <li><code>"missing:이름"</code>: 필수이고 <code>env</code>에서 쓰는 이름인데, <code>values</code>에 없습니다. 값이 빈 문자열이어도 <code>values</code>에 있으면 missing이 아니라 empty입니다.</li>
</ul>
<p>필수가 아닌 이름이 없거나, 다른 환경에서만 필수인 이름이 없는 것은 문제가 아닙니다. 찾은 문제를 문자열 오름차순(파이썬 문자열 비교 순서)으로 정렬해 return 하도록 solution 함수를 완성해주세요. 문제가 없으면 빈 리스트를 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>catalog</code>의 길이 ≤ 500, 0 ≤ <code>values</code>의 길이 ≤ 500</li>
  <li>설정 이름은 영문 대문자, 숫자, 밑줄(<code>_</code>)로 이루어진 길이 1 이상 30 이하의 문자열입니다. 한 목록 안에서 이름은 겹치지 않습니다.</li>
  <li>환경 이름은 영문 소문자로 이루어진 길이 1 이상 10 이하의 문자열이고, 쓰는 환경 목록의 길이는 1 이상 5 이하입니다.</li>
  <li>값은 길이 0 이상 50 이하의 문자열입니다. 공백 한 칸(<code>" "</code>)도 빈 문자열이 아닙니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>B는 main에서만 쓰는 이름이라 dev에서는 not_allowed, X는 카탈로그에 없어 unknown입니다. C는 필수지만 main에서만 필수라 dev에서는 없어도 됩니다.</p>
<p><b>입출력 예 #2</b></p>
<p>A는 값이 비어 있어 empty, C는 main의 필수 이름인데 없어서 missing입니다.</p>
""",
    },
    {
        "id": "jar-trace-join",
        "title": "두 기록 잇기",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["edge", "origin", "limit"],
        "template": _tpl(["edge", "origin", "limit"], "요청 번호로 바로 찾을 수 있게 한쪽 기록을 먼저 정리해 보세요."),
        "ref": ref_trace_join,
        "examples": [
            [[["r1", "x", 5000], ["r2", "y", 30], ["r3", "x", 9000]], [["r1", 20], ["r2", 25]], 1000],
        ],
        "hidden": hidden_trace_join,
        "description": """
<h3>문제 설명</h3>
<p>요청 하나는 문 앞의 접수대와 안쪽의 창구를 차례로 지나며, 두 곳에서 각각 기록을 남깁니다. 접수대는 요청이 들어와서 나갈 때까지의 전체 시간을, 창구는 실제로 처리한 시간을 적습니다. 두 기록을 요청 번호로 이어, 두 곳 사이에서 시간이 많이 사라진 요청이 어느 지역에 몰려 있는지 찾으려고 합니다.</p>
<p><code>edge</code>(접수대 기록)의 원소는 <code>[요청 번호, 지역, 전체 시간]</code>, <code>origin</code>(창구 기록)의 원소는 <code>[요청 번호, 처리 시간]</code>입니다.</p>
<ul>
  <li><code>origin</code>에 같은 요청 번호가 여러 번 나오면 <b>처음 나온 것</b>만 씁니다.</li>
  <li>짝이 있는 요청의 사이 시간은 max(0, 전체 시간 − 처리 시간)입니다. 두 곳의 시계가 조금 달라 처리 시간이 전체 시간보다 클 수 있는데, 그때 사이 시간은 0입니다.</li>
  <li>사이 시간이 <code>limit</code><b>보다 큰</b> 요청을 지역별로 셉니다.</li>
  <li><code>edge</code>에만 있고 <code>origin</code>에 없는 요청은 이어지지 않은 요청으로 따로 셉니다. <code>origin</code>에만 있는 요청은 무시합니다.</li>
</ul>
<p>한 건 이상 센 지역마다 <code>[지역, 건수]</code>를 건수 내림차순, 건수가 같으면 지역 오름차순으로 담고, 맨 끝에 <code>["(unmatched)", 이어지지 않은 요청 수]</code>를 붙여 return 하도록 solution 함수를 완성해주세요. 이어지지 않은 요청이 없어도 0으로 붙입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>edge</code>, <code>origin</code>의 길이 ≤ 40,000</li>
  <li><code>edge</code>의 요청 번호는 겹치지 않습니다. 요청 번호와 지역은 영문 소문자와 숫자로 이루어진 길이 1 이상 10 이하의 문자열입니다.</li>
  <li>시간은 0 이상 10,000,000 이하의 정수입니다.</li>
  <li>-1 ≤ <code>limit</code> ≤ 10,000,000 (<code>limit</code>이 -1이면 짝이 있는 요청은 모두 셉니다)</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>r1은 5000 − 20 = 4980이 1000보다 커서 x에서 한 건입니다. r2는 30 − 25 = 5라 세지 않습니다. r3은 창구 기록이 없어 이어지지 않은 요청입니다.</p>
""",
    },
]
