"""
CS 구현 문제 17개 (이론 탭 "CS 전공 면접" 책의 "풀러 가기"가 여는 자작 문제).

build_problems.py 가 이 모듈의 PROBLEMS 를 불러 뒤에 붙인다. 항목 형식은 build_problems.py 와 같다.
- ref: 정답 함수, examples: 보이는 입출력 예(args 리스트), hidden: 숨은 테스트 입력을 만드는 함수
숨은 테스트는 문제마다 따로 만든 난수 생성기(random.Random(고정 씨앗))만 쓴다. 전역 random 은 건드리지 않는다.

문제의 목적은 개념을 손으로 만들어 보는 것이라, 용량·옮긴 횟수·교환 횟수·칸 상태 같은 내부 값을 함께 돌려받는다.
"""
import random
from collections import OrderedDict, deque


def _tpl(params, hint):
    return f"def solution({', '.join(params)}):\n    # {hint}\n    answer = []\n    return answer\n"


# ---------- 1. 동적 배열 ----------
def ref_dynamic_array(commands):
    cap, size = 1, 0
    arr = [None] * cap
    results, copies, shifts = [], 0, 0

    def grow():
        nonlocal arr, cap, copies
        new = [None] * (cap * 2)
        for k in range(size):
            new[k] = arr[k]
        copies += size
        arr, cap = new, cap * 2

    for c in commands:
        op = c[0]
        if op == "append":
            if size == cap:
                grow()
            arr[size] = c[1]
            size += 1
        elif op == "insert":
            i, x = c[1], c[2]
            if size == cap:
                grow()
            for k in range(size, i, -1):
                arr[k] = arr[k - 1]
            shifts += size - i
            arr[i] = x
            size += 1
        elif op == "pop":
            if size == 0:
                results.append(-1)
            else:
                size -= 1
                results.append(arr[size])
                arr[size] = None
        else:
            i = c[1]
            results.append(arr[i] if 0 <= i < size else -1)
    return [results, cap, copies, shifts]


def hidden_dynamic_array():
    rng = random.Random(7101)
    cases = [
        [[["pop"], ["get", 0]]],
        [[["get", -1], ["pop"], ["pop"]]],
        [[["append", 1], ["insert", 0, 2], ["get", 0], ["get", 1]]],
        [[["append", 1], ["append", 2], ["insert", 1, 3], ["get", 1], ["get", 2]]],
        [[["append", 1], ["append", 2], ["append", 3], ["append", 4], ["insert", 4, 5]]],
        [[["append", k] for k in range(1, 9)]],
        [[["append", k] for k in range(1, 10)] + [["get", 8], ["get", 9]]],
        [[["append", 1], ["append", 2], ["append", 3], ["append", 4], ["pop"], ["pop"], ["pop"], ["pop"], ["pop"],
          ["append", 9], ["get", 0]]],
        [[["append", 5], ["append", 6], ["get", 2], ["get", -1], ["get", -3], ["get", 1]]],
        [[["insert", 0, 7], ["insert", 0, 8], ["insert", 0, 9], ["insert", 3, 1], ["get", 0], ["get", 3]]],
        [[["append", -1000000000], ["append", 1000000000], ["pop"], ["pop"], ["pop"]]],
    ]
    for _ in range(14):
        cmds, size = [], 0
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            if r < 0.4:
                cmds.append(["append", rng.randint(-50, 50)])
                size += 1
            elif r < 0.6:
                cmds.append(["insert", rng.randint(0, size), rng.randint(-50, 50)])
                size += 1
            elif r < 0.8:
                cmds.append(["pop"])
                size = max(0, size - 1)
            else:
                cmds.append(["get", rng.randint(-2, size + 1)])
        cases.append([cmds])
    cases.append([[["append", 7]] * 100000])
    cmds, size, ins = [], 0, 0
    for _ in range(15000):
        r = rng.random()
        if r < 0.6:
            cmds.append(["append", rng.randint(0, 9)])
            size += 1
        elif r < 0.62 and ins < 1000:
            cmds.append(["insert", max(0, size - rng.randint(0, 400)), 5])
            size += 1
            ins += 1
        elif r < 0.75:
            cmds.append(["pop"])
            size = max(0, size - 1)
        else:
            cmds.append(["get", rng.randint(-1, size)])
    cases.append([cmds])
    return cases


# ---------- 2. 단일 연결 리스트 ----------
class _Node:
    __slots__ = ("val", "next")

    def __init__(self, val, nxt=None):
        self.val = val
        self.next = nxt


def ref_linked_list(commands):
    head = tail = None
    size = 0
    results, hops = [], 0
    for c in commands:
        op = c[0]
        if op == "push_front" or (op == "insert" and c[1] == 0):
            x = c[1] if op == "push_front" else c[2]
            head = _Node(x, head)
            if tail is None:
                tail = head
            size += 1
        elif op == "push_back" or (op == "insert" and c[1] == size):
            x = c[1] if op == "push_back" else c[2]
            node = _Node(x)
            if tail is None:
                head = tail = node
            else:
                tail.next = node
                tail = node
            size += 1
        elif op == "insert":
            i, x = c[1], c[2]
            prev = head
            for _ in range(i - 1):
                prev = prev.next
            hops += i - 1
            prev.next = _Node(x, prev.next)
            size += 1
        elif op == "get":
            i = c[1]
            if not 0 <= i < size:
                results.append(-1)
                continue
            cur = head
            for _ in range(i):
                cur = cur.next
            hops += i
            results.append(cur.val)
        else:
            i = c[1]
            if not 0 <= i < size:
                results.append(-1)
                continue
            if i == 0:
                results.append(head.val)
                head = head.next
                if head is None:
                    tail = None
            else:
                prev = head
                for _ in range(i - 1):
                    prev = prev.next
                hops += i - 1
                gone = prev.next
                results.append(gone.val)
                prev.next = gone.next
                if gone is tail:
                    tail = prev
            size -= 1
    out, cur = [], head
    while cur is not None:
        out.append(cur.val)
        cur = cur.next
    return [results, hops, out]


def hidden_linked_list():
    rng = random.Random(7102)
    cases = [
        [[["get", 0], ["remove", 0], ["get", -1]]],
        [[["push_back", 1], ["remove", 0], ["push_back", 2], ["get", 0]]],
        [[["push_front", 1], ["remove", 0], ["push_front", 3], ["push_back", 4]]],
        [[["push_back", 1], ["push_back", 2], ["push_back", 3], ["remove", 2], ["push_back", 4], ["get", 2]]],
        [[["push_back", 1], ["push_back", 2], ["insert", 2, 3], ["insert", 3, 4], ["get", 3]]],
        [[["insert", 0, 5], ["insert", 1, 6], ["insert", 1, 7], ["remove", 3], ["remove", 2], ["get", 1]]],
        [[["push_back", 1], ["push_back", 2], ["remove", 2], ["get", 2], ["remove", -1]]],
        [[["push_back", 1], ["push_back", 2], ["remove", 1], ["remove", 0], ["push_back", 5], ["push_front", 4]]],
        [[["push_front", 3], ["push_front", 2], ["push_front", 1], ["get", 2], ["get", 1], ["get", 0]]],
    ]
    for _ in range(15):
        cmds, size = [], 0
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            if r < 0.2:
                cmds.append(["push_front", rng.randint(-9, 9)])
                size += 1
            elif r < 0.45:
                cmds.append(["push_back", rng.randint(-9, 9)])
                size += 1
            elif r < 0.6:
                cmds.append(["insert", rng.randint(0, size), rng.randint(-9, 9)])
                size += 1
            elif r < 0.8:
                cmds.append(["get", rng.randint(-1, size)])
            else:
                i = rng.randint(-1, size)
                cmds.append(["remove", i])
                if 0 <= i < size:
                    size -= 1
        cases.append([cmds])
    cases.append([[["push_back", k % 10] for k in range(50000)]])
    cmds, size = [], 0
    for _ in range(10000):
        r = rng.random()
        if r < 0.5:
            cmds.append([rng.choice(["push_back", "push_front"]), rng.randint(0, 9)])
            size += 1
        elif r < 0.85:
            cmds.append(["get", rng.randint(0, min(size, 30))])
        else:
            i = rng.choice([0, size - 1, size, rng.randint(0, min(size, 30))])
            cmds.append(["remove", i])
            if 0 <= i < size:
                size -= 1
    cases.append([cmds])
    return cases


# ---------- 3. 원형 큐 ----------
def ref_circular_queue(capacity, commands):
    slots = [None] * capacity
    front = count = 0
    results = []
    for c in commands:
        if c[0] == "enqueue":
            if count == capacity:
                results.append(False)
            else:
                slots[(front + count) % capacity] = c[1]
                count += 1
                results.append(True)
        else:
            if count == 0:
                results.append(-1)
            else:
                results.append(slots[front])
                slots[front] = None
                front = (front + 1) % capacity
                count -= 1
    return [results, slots, front]


def hidden_circular_queue():
    rng = random.Random(7103)
    E = lambda x: ["enqueue", x]
    D = ["dequeue"]
    cases = [
        [1, [E(1), E(2), D, D, E(3), E(4), D]],
        [1, [D]],
        [3, [E(1), E(2), E(3), E(4), E(5)]],
        [3, [D, D, E(1), D, D]],
        [3, [E(1), E(2), E(3), D, D, D, E(4), E(5), E(6), E(7)]],
        [4, [E(1), E(2), D, E(3), E(4), E(5), E(6), E(7), D, D, D, D, D]],
        [2, [E(1), D, E(2), D, E(3), D, E(4), D, E(5)]],
        [5, [E(k) for k in range(5)] + [D, D] + [E(k) for k in range(10, 14)]],
        [3, [E(1), E(1), D, E(0), D, D, D]],
    ]
    for _ in range(15):
        cap = rng.randint(1, 6)
        cmds = [E(rng.randint(-9, 9)) if rng.random() < 0.55 else D for _ in range(rng.randint(1, 30))]
        cases.append([cap, cmds])
    cmds = []
    for _ in range(30000):
        cmds.append(E(rng.randint(0, 9)) if rng.random() < 0.52 else D)
    cases.append([1000, cmds])
    return cases


# ---------- 4. 스택 두 개로 큐 ----------
def ref_queue_two_stacks(commands):
    inbox, outbox = [], []
    results, moves = [], 0
    for c in commands:
        if c[0] == "enqueue":
            inbox.append(c[1])
            continue
        if not outbox:
            while inbox:
                outbox.append(inbox.pop())
                moves += 1
        if not outbox:
            results.append(-1)
        elif c[0] == "dequeue":
            results.append(outbox.pop())
        else:
            results.append(outbox[-1])
    return [results, moves]


def hidden_queue_two_stacks():
    rng = random.Random(7104)
    E = lambda x: ["enqueue", x]
    D, P = ["dequeue"], ["peek"]
    cases = [
        [[D, P, D]],
        [[E(1), E(2), D, E(3), E(4), D, D, D, D]],
        [[E(1), E(2), P, D, D, P]],
        [[E(5), P, P, D, P]],
        [[E(1), D, E(2), D, E(3), P, E(4), D, D]],
        [[E(1), E(2), E(3), D, E(4), E(5), D, D, D, D, D]],
        [[E(0), E(0), P, D, P, D, P]],
    ]
    for _ in range(16):
        cmds = []
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            cmds.append(E(rng.randint(-9, 9)) if r < 0.5 else (D if r < 0.8 else P))
        cases.append([cmds])
    cases.append([[E(k % 10) for k in range(20000)] + [D] * 20000])
    cmds = []
    for _ in range(20000):
        r = rng.random()
        cmds.append(E(rng.randint(0, 9)) if r < 0.5 else (D if r < 0.85 else P))
    cases.append([cmds])
    return cases


# ---------- 5. 큐 두 개로 스택 ----------
def ref_stack_two_queues(commands):
    main, aux = deque(), deque()
    results, moves = [], 0
    for c in commands:
        if c[0] == "push":
            main.append(c[1])
            continue
        if not main:
            results.append(-1)
            continue
        while len(main) > 1:
            aux.append(main.popleft())
            moves += 1
        x = main.popleft()
        main, aux = aux, main
        if c[0] == "top":
            main.append(x)
        results.append(x)
    return [results, moves]


def hidden_stack_two_queues():
    rng = random.Random(7105)
    U = lambda x: ["push", x]
    O, T = ["pop"], ["top"]
    cases = [
        [[O, T, O]],
        [[U(1), O, O]],
        [[U(1), U(2), U(3), T, O, O]],
        [[U(1), U(2), T, T, O]],
        [[U(1), U(2), O, O, O, U(3), U(4), O, T]],
        [[U(7), T, T, O, T]],
        [[U(1), U(2), U(3), O, U(4), T, O, O, O, O]],
    ]
    for _ in range(16):
        cmds = []
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            cmds.append(U(rng.randint(-9, 9)) if r < 0.5 else (O if r < 0.75 else T))
        cases.append([cmds])
    cases.append([[U(k % 10) for k in range(1000)] + [O] * 500 + [T] * 500])
    cmds = []
    for _ in range(2000):
        r = rng.random()
        cmds.append(U(rng.randint(0, 9)) if r < 0.6 else (O if r < 0.8 else T))
    cases.append([cmds])
    return cases


# ---------- 6. 최소 힙 ----------
def ref_min_heap(commands):
    h = [None]
    results, swaps = [], 0
    for c in commands:
        if c[0] == "push":
            h.append(c[1])
            i = len(h) - 1
            while i > 1 and h[i] < h[i // 2]:
                h[i], h[i // 2] = h[i // 2], h[i]
                swaps += 1
                i //= 2
            continue
        if len(h) == 1:
            results.append(-1)
            continue
        results.append(h[1])
        last = h.pop()
        if len(h) == 1:
            continue
        h[1] = last
        n, i = len(h) - 1, 1
        while 2 * i <= n:
            j = 2 * i
            if j + 1 <= n and h[j + 1] < h[j]:
                j += 1
            if h[j] < h[i]:
                h[i], h[j] = h[j], h[i]
                swaps += 1
                i = j
            else:
                break
    return [results, h[1:], swaps]


def hidden_min_heap():
    rng = random.Random(7106)
    U = lambda x: ["push", x]
    O = ["pop"]
    cases = [
        [[O, U(3), O, O]],
        [[U(4), U(4), U(4), U(4), O, O]],
        [[U(1), U(3), U(2), U(5), O]],
        [[U(1), U(2), U(5), U(3), U(4), U(7), U(6), O]],
        [[U(1), U(5), U(3), U(6), U(7), U(4), O]],
        [[U(k) for k in range(1, 9)]],
        [[U(k) for k in range(8, 0, -1)]],
        [[U(2), U(1), O, O, U(5), U(-5), O]],
        [[U(1), U(4), U(2), U(4), U(4), U(3), O, O]],
    ]
    for _ in range(15):
        cmds = []
        for _ in range(rng.randint(1, 40)):
            cmds.append(U(rng.randint(-5, 5)) if rng.random() < 0.65 else O)
        cases.append([cmds])
    cases.append([[U(k) for k in range(30000, 0, -1)] + [O] * 10000])
    cmds = []
    for _ in range(30000):
        cmds.append(U(rng.randint(0, 999)) if rng.random() < 0.6 else O)
    cases.append([cmds])
    return cases


# ---------- 7. 이진 탐색 트리 ----------
def ref_bst(keys, queries):
    root = None
    left, right = {}, {}
    height = 0
    for k in keys:
        if root is None:
            root = k
            height = 1
            continue
        cur, depth = root, 1
        while True:
            if k == cur:
                break
            side = left if k < cur else right
            depth += 1
            if cur in side:
                cur = side[cur]
            else:
                side[cur] = k
                height = max(height, depth)
                break
    out = []
    for q in queries:
        cur, visited, found = root, 0, False
        while cur is not None:
            visited += 1
            if q == cur:
                found = True
                break
            cur = (left if q < cur else right).get(cur)
        out.append([found, visited])
    return [height, out]


def hidden_bst():
    rng = random.Random(7107)
    cases = [
        [[], [1, 0, -5]],
        [[7], [7, 3, 9]],
        [[5, 3, 8, 3, 5, 8, 1], [1, 3, 8, 2]],
        [[50, 30, 70, 20, 40, 60, 80, 35], [35, 36, 34, 81, 19, 50]],
        [[10, 5, 15, 5, 10, 15], [5, 10, 15]],
        [[3, 2, 1], [1, 0, 4, 2]],
        [[4, 2, 6, 1, 3, 5, 7], [0, 8, 4, 3]],
        [[-1, -3, 2, 0], [0, -2, 1, -3]],
    ]
    for _ in range(16):
        n = rng.randint(0, 30)
        keys = [rng.randint(-20, 20) for _ in range(n)]
        qs = [rng.randint(-22, 22) for _ in range(rng.randint(1, 15))]
        cases.append([keys, qs])
    cases.append([list(range(1, 2001)), [2000, 1, 2001, 1000, 0] + [rng.randint(0, 2001) for _ in range(150)]])
    keys = rng.sample(range(-100000, 100000), 2000)
    cases.append([keys, [rng.choice(keys) if rng.random() < 0.5 else rng.randint(-100000, 100000) for _ in range(2000)]])
    return cases


# ---------- 8. 해시 테이블: 체이닝 ----------
def ref_hash_chaining(m, commands):
    buckets = [[] for _ in range(m)]

    def h(key):
        s = 0
        for ch in key:
            s += ord(ch)
        return s % m

    results = []
    for c in commands:
        b = buckets[h(c[1])]
        pos = -1
        for k, pair in enumerate(b):
            if pair[0] == c[1]:
                pos = k
                break
        if c[0] == "put":
            if pos >= 0:
                b[pos][1] = c[2]
            else:
                b.append([c[1], c[2]])
        elif c[0] == "get":
            results.append(b[pos][1] if pos >= 0 else -1)
        else:
            if pos >= 0:
                results.append(b[pos][1])
                del b[pos]
            else:
                results.append(-1)
    return [results, buckets]


def _rkey(rng, alpha="abcde", n=3):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(1, n)))


def hidden_hash_chaining():
    rng = random.Random(7108)
    P = lambda k, v: ["put", k, v]
    G = lambda k: ["get", k]
    R = lambda k: ["remove", k]
    cases = [
        [5, [P("ab", 1), P("ba", 2), G("ab"), G("ba"), R("ab"), G("ba")]],
        [1, [P("a", 1), P("b", 2), P("c", 3), P("a", 9), G("a"), R("b"), G("c")]],
        [4, [P("x", 1), P("y", 2), P("x", 3), G("x")]],
        [3, [P("ab", 1), P("ba", 2), P("c", 3), P("ab", 5)]],
        [3, [G("none"), R("none"), P("a", 0), G("a"), R("a"), G("a"), R("a")]],
        [2, [P("a", 1), P("c", 2), P("e", 3), R("a"), P("a", 4)]],
        [7, [P("abc", 1), P("bca", 2), P("cab", 3), R("bca"), P("bca", 0), G("cab")]],
        [1000, [P("zzzzzzzzzz", 7), G("zzzzzzzzzz"), P("a", 0), G("b")]],
    ]
    for _ in range(16):
        m = rng.choice([1, 2, 3, 5, 7, 11])
        cmds = []
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            k = _rkey(rng)
            cmds.append(P(k, rng.randint(0, 99)) if r < 0.5 else (G(k) if r < 0.75 else R(k)))
        cases.append([m, cmds])
    cmds = []
    for _ in range(20000):
        r = rng.random()
        k = _rkey(rng, "abcdefghij", 4)
        cmds.append(P(k, rng.randint(0, 999)) if r < 0.5 else (G(k) if r < 0.8 else R(k)))
    cases.append([97, cmds])
    return cases


# ---------- 9. 해시 테이블: 선형 조사 ----------
def ref_linear_probing(m, commands):
    slots = [None] * m
    results = []
    for c in commands:
        key = c[1]
        i = key % m
        found, first_del, empty = -1, -1, -1
        for _ in range(m):
            s = slots[i]
            if s is None:
                empty = i
                break
            if s == "DEL":
                if first_del < 0:
                    first_del = i
            elif s[0] == key:
                found = i
                break
            i = (i + 1) % m
        if c[0] == "put":
            if found >= 0:
                slots[found] = [key, c[2]]
                results.append(True)
            elif first_del >= 0:
                slots[first_del] = [key, c[2]]
                results.append(True)
            elif empty >= 0:
                slots[empty] = [key, c[2]]
                results.append(True)
            else:
                results.append(False)
        elif c[0] == "get":
            results.append(slots[found][1] if found >= 0 else -1)
        else:
            if found >= 0:
                slots[found] = "DEL"
                results.append(True)
            else:
                results.append(False)
    return [results, slots]


def hidden_linear_probing():
    rng = random.Random(7109)
    P = lambda k, v: ["put", k, v]
    G = lambda k: ["get", k]
    R = lambda k: ["remove", k]
    cases = [
        [5, [P(1, 1), P(6, 2), P(11, 3), R(6), G(11), G(6)]],
        [5, [P(1, 1), P(6, 2), R(1), P(16, 3), G(6), G(16)]],
        [5, [P(1, 1), P(6, 2), P(11, 3), R(1), P(11, 9), G(11), R(11), G(11)]],
        [3, [P(0, 1), P(1, 2), P(2, 3), P(3, 4), P(1, 5), G(1)]],
        [3, [P(0, 1), P(1, 2), P(2, 3), R(1), R(2), G(5), G(0), R(7)]],
        [3, [P(0, 1), P(1, 2), P(2, 3), R(0), R(1), R(2), G(4), P(4, 4), G(4)]],
        [4, [P(3, 1), P(7, 2), P(11, 3), G(11), R(7), G(11)]],
        [1, [P(5, 1), P(6, 2), G(5), R(5), G(5), P(6, 3), G(6), P(7, 1)]],
        [2, [G(0), R(0), P(0, 0), R(0), R(0), P(2, 1), G(0), G(2)]],
        [6, [P(4, 1), P(10, 2), P(16, 3), P(22, 4), R(10), R(16), P(22, 5), G(22), P(28, 6)]],
    ]
    for _ in range(15):
        m = rng.randint(1, 7)
        cmds = []
        for _ in range(rng.randint(1, 40)):
            r = rng.random()
            k = rng.randint(0, 20)
            cmds.append(P(k, rng.randint(0, 99)) if r < 0.5 else (G(k) if r < 0.75 else R(k)))
        cases.append([m, cmds])
    cmds = []
    for _ in range(5000):
        r = rng.random()
        k = rng.randint(0, 3000)
        cmds.append(P(k, rng.randint(0, 99)) if r < 0.55 else (G(k) if r < 0.8 else R(k)))
    cases.append([1000, cmds])
    return cases


# ---------- 10. 라운드 로빈 ----------
def ref_round_robin(processes, quantum):
    n = len(processes)
    order = sorted(range(n), key=lambda i: (processes[i][0], i))
    remain = [p[1] for p in processes]
    finish = [0] * n
    q = deque()
    nxt, t, last, switches, done = 0, 0, None, 0, 0
    while done < n:
        if not q:
            t = max(t, processes[order[nxt]][0])
            while nxt < n and processes[order[nxt]][0] <= t:
                q.append(order[nxt])
                nxt += 1
        p = q.popleft()
        if last is not None and last != p:
            switches += 1
        last = p
        run = min(quantum, remain[p])
        t += run
        remain[p] -= run
        while nxt < n and processes[order[nxt]][0] <= t:
            q.append(order[nxt])
            nxt += 1
        if remain[p]:
            q.append(p)
        else:
            finish[p] = t
            done += 1
    return [finish, switches]


def hidden_round_robin():
    rng = random.Random(7110)
    cases = [
        [[[0, 7]], 3],
        [[[5, 3]], 1],
        [[[0, 2], [1, 3], [2, 1]], 10],
        [[[0, 2], [5, 2], [5, 1]], 2],
        [[[3, 2], [3, 2], [3, 2]], 1],
        [[[0, 4], [2, 1]], 2],
        [[[0, 3], [1, 1]], 1],
        [[[2, 1], [0, 1]], 1],
        [[[0, 1], [100, 1], [100, 3]], 2],
        [[[0, 6], [4, 2], [4, 2]], 4],
    ]
    for _ in range(15):
        n = rng.randint(1, 8)
        procs = [[rng.randint(0, 15), rng.randint(1, 8)] for _ in range(n)]
        cases.append([procs, rng.randint(1, 5)])
    procs = [[rng.randint(0, 1000000), rng.randint(1, 1000)] for _ in range(1000)]
    cases.append([procs, 50])
    procs = [[rng.randint(0, 2000), rng.randint(1, 20)] for _ in range(1000)]
    cases.append([procs, 1])
    return cases


# ---------- 11. 교착 상태 찾기 ----------
def ref_deadlock(holds, waits):
    owner = {}
    for p, r in holds:
        owner[r] = p
    to = {}
    for p, r in waits:
        if r in owner:
            to[p] = owner[r]
    state = {}  # 1: 지금 따라가는 길 위, 2: 끝남
    cyc = []
    for s in to:
        if s in state:
            continue
        path, cur = [], s
        while cur is not None and cur not in state:
            state[cur] = 1
            path.append(cur)
            cur = to.get(cur)
        if cur is not None and state[cur] == 1:
            k = len(path) - 1
            while path[k] != cur:
                k -= 1
            cyc.extend(path[k:])
        for v in path:
            state[v] = 2
    return sorted(cyc)


def hidden_deadlock():
    rng = random.Random(7111)
    cases = [
        [[[1, "A"], [2, "B"], [3, "C"]], [[1, "B"], [2, "C"]]],
        [[[1, "A"], [2, "B"], [3, "C"], [4, "D"]], [[1, "B"], [2, "A"], [3, "D"], [4, "C"]]],
        [[[1, "A"], [2, "B"], [3, "C"], [4, "D"], [5, "E"]], [[5, "D"], [4, "C"], [3, "A"], [1, "B"], [2, "C"]]],
        [[[1, "A"]], [[2, "Z"], [1, "Y"]]],
        [[[7, "X"]], [[7, "X"]]],
        [[[1, "A"], [2, "B"]], [[1, "A"], [2, "A"]]],
        [[], []],
        [[[1, "A"], [2, "B"]], []],
        [[[3, "r3"], [1, "r1"], [2, "r2"]], [[1, "r2"], [2, "r3"], [3, "r1"]]],
        [[[10, "a"], [20, "b"], [30, "c"]], [[30, "a"], [20, "a"], [10, "b"]]],
    ]
    for _ in range(14):
        n = rng.randint(1, 12)
        ps = rng.sample(range(1, 30), n)
        res = [f"R{k}" for k in range(n + 3)]
        rng.shuffle(res)
        holds = [[p, res[k]] for k, p in enumerate(ps) if rng.random() < 0.85]
        waits = [[p, rng.choice(res)] for p in ps if rng.random() < 0.8]
        rng.shuffle(holds)
        rng.shuffle(waits)
        cases.append([holds, waits])
    # 큰 입력: 길이 8,000인 고리 + 거기 매달린 길이 12,000인 꼬리 + 따로 떨어진 길이 8,000인 사슬
    holds, waits = [], []
    cyc = list(range(1, 8001))
    for k, p in enumerate(cyc):
        holds.append([p, str(p)])
        waits.append([p, str(cyc[(k + 1) % len(cyc)])])
    tail = list(range(8001, 20001))
    for k, p in enumerate(tail):
        holds.append([p, str(p)])
        waits.append([p, str(tail[k + 1]) if k + 1 < len(tail) else "4000"])
    chain = list(range(20001, 28001))
    for k, p in enumerate(chain):
        holds.append([p, str(p)])
        if k + 1 < len(chain):
            waits.append([p, str(chain[k + 1])])
    rng.shuffle(waits)
    cases.append([holds, waits])
    return cases


# ---------- 12. 페이지 교체 ----------
def ref_page_replacement(frames, refs, policy):
    mem = OrderedDict()
    faults = 0
    for p in refs:
        if p in mem:
            if policy == "LRU":
                mem.move_to_end(p)
            continue
        faults += 1
        if len(mem) == frames:
            mem.popitem(last=False)
        mem[p] = True
    return [faults, list(mem)]


def hidden_page_replacement():
    rng = random.Random(7112)
    belady = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    cases = [
        [1, [1, 2, 1, 1, 3, 3], "FIFO"],
        [1, [1, 2, 1, 1, 3, 3], "LRU"],
        [3, [4, 4, 4, 4], "FIFO"],
        [3, [4, 4, 4, 4], "LRU"],
        [5, [1, 2, 3, 2, 1], "FIFO"],
        [5, [1, 2, 3, 2, 1], "LRU"],
        [2, [1, 2, 1, 3, 1, 4], "FIFO"],
        [2, [1, 2, 1, 3, 1, 4], "LRU"],
        [3, [1, 1, 2, 1, 3, 4, 1], "FIFO"],
        [3, [1, 1, 2, 1, 3, 4, 1], "LRU"],
        [4, belady, "LRU"],
        [3, [0, 1000000, 0, 7, 1000000, 8], "LRU"],
    ]
    for _ in range(14):
        f = rng.randint(1, 5)
        refs = [rng.randint(0, 7) for _ in range(rng.randint(1, 30))]
        cases.append([f, refs, rng.choice(["FIFO", "LRU"])])
    refs = [rng.randint(0, 79999) for _ in range(100000)]
    cases.append([50000, refs, "LRU"])
    refs = [rng.randint(0, 29999) for _ in range(30000)]
    cases.append([20000, refs, "FIFO"])
    return cases


# ---------- 13. 조인 ----------
def ref_join(left, right, li, ri, how):
    idx = {}
    for row in right:
        k = row[ri]
        if k is None:
            continue
        idx.setdefault(k, []).append(row)
    width = len(right[0])
    out = []
    for row in left:
        k = row[li]
        matches = idx.get(k, []) if k is not None else []
        for r in matches:
            out.append(row + r)
        if not matches and how == "left":
            out.append(row + [None] * width)
    return out


def hidden_join():
    rng = random.Random(7113)
    L = [[1, "a", 10], [2, "b", None], [3, "c", 30], [4, "d", 40]]
    R = [[10, "x"], [None, "y"], [30, "z"], [30, "w"], [50, "v"]]
    cases = [
        [L, R, 2, 0, "inner"],
        [L, R, 2, 0, "left"],
        [[[None, 1]], [[None, 2]], 0, 0, "inner"],
        [[[None, 1]], [[None, 2]], 0, 0, "left"],
        [[], [[1, 2]], 0, 0, "left"],
        [[], [[1, 2]], 0, 0, "inner"],
        [[[1], [2], [1]], [[1, "p"], [1, "q"], [1, "r"]], 0, 0, "inner"],
        [[[1], [2], [1]], [[1, "p"], [1, "q"], [1, "r"]], 0, 0, "left"],
        [[["k1", 5], ["k2", 6]], [["x", "k2", 1], ["y", "k3", 2]], 0, 1, "left"],
        [[[0], [""], ["0"]], [[0, "zero"], ["", "empty"]], 0, 0, "inner"],
    ]
    for _ in range(14):
        lw, rw = rng.randint(1, 3), rng.randint(1, 3)
        li, ri = rng.randrange(lw), rng.randrange(rw)
        vals = [None, 1, 2, 3, 4]

        def row(w, kpos):
            r = [rng.randint(0, 99) for _ in range(w)]
            r[kpos] = rng.choice(vals)
            return r

        left = [row(lw, li) for _ in range(rng.randint(0, 8))]
        right = [row(rw, ri) for _ in range(rng.randint(1, 8))]
        cases.append([left, right, li, ri, rng.choice(["inner", "left"])])
    left = [[i, i * 7 % 25000] for i in range(20000)]
    right = [[k, k % 10] for k in range(20000)]
    rng.shuffle(right)
    cases.append([left, right, 1, 0, "left"])
    cases.append([[[i + 10000, "L"] for i in range(20000)], right, 0, 0, "inner"])
    return cases


# ---------- 14. 작은 트랜잭션 저장소 ----------
def ref_mini_tx(commands):
    store, changes, locks = {}, {}, {}
    results = []
    for c in commands:
        op, t = c[0], c[1]
        if op == "BEGIN":
            changes[t] = {}
        elif op == "SET":
            key, value = c[2], c[3]
            holder = locks.get(key)
            if holder is not None and holder != t:
                results.append("LOCKED")
            else:
                changes[t][key] = value
                locks[key] = t
                results.append("OK")
        elif op == "GET":
            key = c[2]
            if key in changes[t]:
                results.append(changes[t][key])
            else:
                results.append(store.get(key, -1))
        else:
            if op == "COMMIT":
                for k, v in changes[t].items():
                    store[k] = v
            for k in changes[t]:
                del locks[k]
            del changes[t]
    return [results, [[k, store[k]] for k in sorted(store)]]


def _gen_tx(rng, n, max_tx, keys):
    cmds, active, ever = [], [], 0
    for _ in range(n):
        r = rng.random()
        if not active or (r < 0.15 and len(active) < max_tx):
            free = [t for t in range(1, max_tx * 2 + 1) if t not in active]
            t = rng.choice(free)
            active.append(t)
            cmds.append(["BEGIN", t])
            continue
        t = rng.choice(active)
        if r < 0.5:
            cmds.append(["SET", t, rng.choice(keys), rng.randint(0, 99)])
        elif r < 0.85:
            cmds.append(["GET", t, rng.choice(keys)])
        else:
            cmds.append([rng.choice(["COMMIT", "ROLLBACK"]), t])
            active.remove(t)
    return cmds


def hidden_mini_tx():
    rng = random.Random(7114)
    cases = [
        [[["BEGIN", 1], ["SET", 1, "a", 1], ["COMMIT", 1], ["BEGIN", 2], ["SET", 2, "a", 2], ["ROLLBACK", 2],
          ["BEGIN", 3], ["GET", 3, "a"]]],
        [[["BEGIN", 1], ["SET", 1, "a", 1], ["SET", 1, "b", 2], ["GET", 1, "a"]]],
        [[["BEGIN", 1], ["SET", 1, "k", 1], ["SET", 1, "k", 2], ["GET", 1, "k"], ["COMMIT", 1]]],
        [[["BEGIN", 1], ["BEGIN", 2], ["SET", 1, "k", 1], ["SET", 2, "k", 2], ["GET", 2, "k"], ["COMMIT", 1],
          ["GET", 2, "k"], ["SET", 2, "k", 3], ["GET", 2, "k"], ["COMMIT", 2]]],
        [[["BEGIN", 1], ["SET", 1, "a", 9], ["COMMIT", 1], ["BEGIN", 2], ["BEGIN", 3], ["SET", 2, "a", 5],
          ["GET", 3, "a"], ["GET", 2, "a"], ["COMMIT", 2], ["GET", 3, "a"]]],
        [[["BEGIN", 1], ["SET", 1, "a", 1], ["SET", 1, "b", 2], ["SET", 1, "c", 3], ["BEGIN", 2],
          ["SET", 2, "a", 4], ["SET", 2, "b", 5], ["ROLLBACK", 1], ["SET", 2, "a", 6], ["SET", 2, "b", 7],
          ["SET", 2, "c", 8], ["COMMIT", 2]]],
        [[["BEGIN", 5], ["SET", 5, "x", 1], ["COMMIT", 5], ["BEGIN", 5], ["GET", 5, "x"], ["SET", 5, "x", 2],
          ["ROLLBACK", 5], ["BEGIN", 5], ["GET", 5, "x"], ["COMMIT", 5]]],
        [[["BEGIN", 1], ["BEGIN", 2], ["SET", 1, "a", 0], ["SET", 2, "b", 0], ["SET", 1, "b", 1],
          ["SET", 2, "a", 1], ["COMMIT", 1], ["COMMIT", 2]]],
        [[["BEGIN", 1], ["GET", 1, "z"], ["COMMIT", 1]]],
    ]
    for _ in range(15):
        cases.append([_gen_tx(rng, rng.randint(1, 40), rng.randint(1, 3), ["a", "b", "c"])])
    cases.append([_gen_tx(rng, 10000, 100, [chr(97 + i) + chr(97 + j) for i in range(26) for j in range(4)])])
    return cases


# ---------- 15. 정렬 인덱스 ----------
def ref_sorted_index(rows, queries):
    idx = sorted((v, i) for i, v in enumerate(rows))
    n = len(idx)

    def lower(x):  # 값이 x 이상인 첫 자리
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if idx[mid][0] < x:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def upper(x):  # 값이 x 초과인 첫 자리
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if idx[mid][0] <= x:
                lo = mid + 1
            else:
                hi = mid
        return lo

    out = []
    for q in queries:
        lo, hi = (q[1], q[1]) if q[0] == "eq" else (q[1], q[2])
        a, b = lower(lo), upper(hi)
        out.append([b - a, idx[a][1]] if b > a else [0, -1])
    return out


def hidden_sorted_index():
    rng = random.Random(7115)
    cases = [
        [[1, 3, 5], [["eq", 2], ["eq", 0], ["eq", 6], ["eq", 5], ["eq", 1]]],
        [[4, 4, 4, 4], [["eq", 4], ["range", 4, 4], ["range", 0, 3], ["range", 5, 9]]],
        [[5, -2, 9, 3], [["range", -10, 10], ["range", -10, -3], ["range", 10, 20], ["range", 9, 9]]],
        [[7, 3, 7, 3, 1], [["range", 2, 3], ["range", 3, 7], ["range", 4, 6], ["eq", 7]]],
        [[10, 20, 30], [["range", 15, 30], ["range", 10, 10], ["range", 30, 30], ["range", 31, 31]]],
        [[-1000000000, 1000000000], [["range", -1000000000, 1000000000], ["eq", -1000000000], ["eq", 0]]],
        [[2, 1, 2, 1, 0], [["range", 1, 2], ["eq", 2], ["range", 0, 0], ["range", -1, -1]]],
        [[0], [["eq", 0], ["range", 1, 1], ["range", -1, 0]]],
    ]
    for _ in range(16):
        n = rng.randint(1, 20)
        rows = [rng.randint(-10, 10) for _ in range(n)]
        qs = []
        for _ in range(rng.randint(1, 15)):
            if rng.random() < 0.4:
                qs.append(["eq", rng.randint(-12, 12)])
            else:
                a, b = sorted([rng.randint(-12, 12), rng.randint(-12, 12)])
                qs.append(["range", a, b])
        cases.append([rows, qs])
    rows = [rng.randint(0, 99999) for _ in range(50000)]
    qs = []
    for _ in range(20000):
        if rng.random() < 0.4:
            qs.append(["eq", rng.randint(0, 99999)])
        else:
            a = rng.randint(0, 99999)
            qs.append(["range", a, a + rng.randint(0, 50)])
    cases.append([rows, qs])
    return cases


# ---------- 16. HTTP 요청 메시지 ----------
_HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}


def ref_http_parse(raw):
    pos = raw.find("\r\n\r\n")
    if pos < 0:
        return "400"
    head, body = raw[:pos], raw[pos + 4:]
    lines = head.split("\r\n")
    parts = lines[0].split(" ")
    if len(parts) != 3:
        return "400"
    method, target, version = parts
    if method not in _HTTP_METHODS or not target.startswith("/") or not version.startswith("HTTP/"):
        return "400"
    path, _, qs = target.partition("?")
    query = {}
    for piece in qs.split("&"):
        if piece == "":
            continue
        name, _, value = piece.partition("=")
        query[name] = value
    headers = {}
    for line in lines[1:]:
        if ":" not in line:
            return "400"
        name, _, value = line.partition(":")
        if name == "" or name != name.strip():
            return "400"
        headers[name.lower()] = value.strip()
    if "content-length" in headers:
        cl = headers["content-length"]
        if cl == "" or any(ch not in "0123456789" for ch in cl) or int(cl) != len(body):
            return "400"
    return {"method": method, "path": path, "query": query, "version": version, "headers": headers, "body": body}


def _http(start, headers=(), body=""):
    return start + "\r\n" + "".join(h + "\r\n" for h in headers) + "\r\n" + body


def hidden_http_parse():
    rng = random.Random(7116)
    H = "Host: example.com"
    cases = [
        _http("GET /a/b HTTP/1.1", [H]),
        _http("GET /list? HTTP/1.1", [H]),
        _http("GET /p?a=b=c&x HTTP/1.1", [H]),
        _http("GET /p?&&a=1&&b=&a=2& HTTP/1.1", [H]),
        _http("GET / HTTP/1.1", ["Host: example.com:8080", "Referer: http://example.com:80/x"]),
        _http("GET / HTTP/1.1", ["HoSt: example.com", "X-Trace-ID:   abc  ", "ACCEPT:*/*"]),
        _http("POST /m HTTP/1.1", [H, "Content-Length: 12"], "line1\r\n\r\nend"),
        _http("POST /m HTTP/1.1", [H], "a\r\n\r\nb\r\n\r\n"),
        _http("POST /m HTTP/1.1", [H, "Content-Length: 5"], "1234"),
        _http("POST /m HTTP/1.1", [H, "Content-Length: abc"], "abc"),
        _http("POST /m HTTP/1.1", [H, "Content-Length: -3"], "abc"),
        _http("POST /m HTTP/1.1", [H, "Content-Length: 0"]),
        _http("PUT /m HTTP/1.1", [H, "content-length: 3"], "xyz"),
        _http("get / HTTP/1.1", [H]),
        _http("CONNECT / HTTP/1.1", [H]),
        _http("GET /only-two", [H]),
        _http("GET / HTTP/1.1 extra", [H]),
        _http("GET  / HTTP/1.1", [H]),
        _http("GET example.com/ HTTP/1.1", [H]),
        _http("GET / HTTPS/1.1", [H]),
        _http("DELETE /items/3 HTTP/1.0"),
        _http("GET / HTTP/1.1", [H, "NoColonHere"]),
        _http("GET / HTTP/1.1", [H, ": empty-name"]),
        _http("GET / HTTP/1.1", [H, "Bad Name : x"]),
        _http("GET / HTTP/1.1", [H, " Leading: x"]),
        "GET / HTTP/1.1\r\nHost: example.com\r\n",
        _http("OPTIONS /x?y=1 HTTP/2", [H, "Accept: a", "accept: b"]),
        _http("HEAD /?q=%20&q=last HTTP/1.1", ["Host:example.com", "Empty:"]),
    ]
    out = [[c] for c in cases]
    for _ in range(2):
        method = rng.choice(sorted(_HTTP_METHODS))
        q = "&".join(f"{rng.choice('abc')}={rng.randint(0, 99)}" for _ in range(rng.randint(0, 3)))
        target = "/" + rng.choice(["", "users", "a/b"]) + ("?" + q if q else "")
        body = "".join(rng.choice("xy=&\n ") for _ in range(rng.randint(0, 10)))
        hs = [H, f"Content-Length: {len(body)}"] if body else [H]
        out.append([_http(f"{method} {target} HTTP/1.1", hs, body)])
    return out


# ---------- 17. 세션 저장소 ----------
def ref_session_store(ttl, events):
    sessions = {}  # id -> [user, last]
    results, seq = [], 0
    for t, kind, value in events:
        if kind == "login":
            seq += 1
            sid = f"s{seq}"
            sessions[sid] = [value, t]
            results.append(sid)
            continue
        s = sessions.get(value)
        alive = s is not None and t < s[1] + ttl
        if s is not None and not alive:
            del sessions[value]
        if kind == "request":
            if alive:
                s[1] = t
                results.append(s[0])
            else:
                results.append("401")
        else:
            if alive:
                del sessions[value]
            results.append(alive)
    end = events[-1][0]
    return [results, [sid for sid, s in sessions.items() if end < s[1] + ttl]]


def hidden_session_store():
    rng = random.Random(7117)
    cases = [
        [10, [[0, "login", "kim"], [10, "request", "s1"]]],
        [10, [[0, "login", "kim"], [9, "request", "s1"], [18, "request", "s1"], [27, "request", "s1"], [37, "request", "s1"]]],
        [5, [[0, "login", "kim"], [1, "logout", "s1"], [2, "request", "s1"], [2, "request", "s7"], [3, "logout", "s1"]]],
        [5, [[0, "login", "kim"], [5, "logout", "s1"], [6, "request", "s1"]]],
        [5, [[0, "login", "kim"], [6, "request", "s1"], [7, "request", "s1"], [8, "logout", "s1"]]],
        [10, [[0, "login", "kim"], [3, "login", "kim"], [11, "request", "s2"], [12, "request", "s1"], [12, "logout", "s2"]]],
        [3, [[0, "login", "a"], [1, "login", "b"], [2, "request", "s1"], [4, "login", "c"]]],
        [3, [[0, "login", "a"], [5, "login", "b"], [5, "request", "s2"]]],
        [1, [[0, "login", "a"], [0, "request", "s1"], [1, "request", "s1"], [1, "login", "a"], [1, "request", "s2"]]],
        [1000000, [[0, "login", "a"], [999999, "request", "s1"], [1999998, "request", "s1"], [1000000000, "login", "b"]]],
    ]
    for _ in range(14):
        ttl = rng.randint(1, 6)
        t, n, seq, evs = 0, rng.randint(1, 30), 0, []
        for _ in range(n):
            t += rng.choice([0, 1, 1, 2, 3, 5])
            r = rng.random()
            if r < 0.3 or seq == 0:
                seq += 1
                evs.append([t, "login", rng.choice(["kim", "lee", "park"])])
            else:
                sid = f"s{rng.randint(1, seq + 1)}"
                evs.append([t, "request" if r < 0.8 else "logout", sid])
        cases.append([ttl, evs])
    t, seq, evs = 0, 0, []
    for _ in range(30000):
        t += rng.choice([0, 1, 2, 3])
        r = rng.random()
        if r < 0.2 or seq == 0:
            seq += 1
            evs.append([t, "login", "u"])
        else:
            evs.append([t, "request" if r < 0.9 else "logout", f"s{max(1, seq - rng.randint(0, 30))}"])
    cases.append([40, evs])
    return cases


# ---------- 문제 목록 ----------
PROBLEMS = [
    {
        "id": "cs-dynamic-array",
        "title": "동적 배열 직접 만들기",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["commands"],
        "template": _tpl(["commands"], "고정 길이 리스트와 size 변수로 동적 배열을 직접 관리해 보세요."),
        "ref": ref_dynamic_array,
        "examples": [
            [[["append", 1], ["append", 2], ["append", 3], ["get", 1], ["pop"], ["get", 2]]],
            [[["append", 5], ["append", 6], ["insert", 0, 4], ["insert", 1, 9], ["append", 7], ["get", 1], ["pop"]]],
            [[["pop"], ["get", 0], ["append", 8], ["pop"], ["pop"]]],
        ],
        "hidden": hidden_dynamic_array,
        "description": """
<h3>문제 설명</h3>
<p>파이썬의 <code>list</code>는 원소를 계속 붙여도 알아서 늘어납니다. 그 속에서는 정해진 크기의 칸을 미리 잡아 두었다가, 칸이 모자라면 더 큰 칸을 새로 잡아 원소를 모두 옮기는 일이 일어납니다. 이 동작을 직접 만들어, 칸을 몇 번 옮겼는지까지 세어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. 명령은 다음 네 가지입니다.</p>
<ul>
  <li><code>["append", x]</code>: 맨 뒤에 x를 넣습니다.</li>
  <li><code>["insert", i, x]</code>: i번 자리에 x를 넣습니다. i번부터 끝까지의 원소를 한 칸씩 뒤로 민 뒤 넣습니다.</li>
  <li><code>["pop"]</code>: 맨 뒤 원소를 꺼냅니다.</li>
  <li><code>["get", i]</code>: i번 원소를 봅니다.</li>
</ul>
<p>배열은 다음 규칙으로 관리합니다.</p>
<ul>
  <li><b>용량 1</b>인 빈 배열로 시작합니다. 용량만큼의 칸을 가진 고정 길이 리스트(<code>[None] * 용량</code>)와 원소 수 <code>size</code>로 관리합니다.</li>
  <li>가득 찬 상태(<code>size == 용량</code>)에서 append나 insert가 오면, 먼저 <b>용량이 2배</b>인 새 배열을 만들어 원소를 모두 옮깁니다. 이때 옮긴 원소 수를 <code>copies</code>에 더합니다.</li>
  <li>insert에서 뒤로 민 원소 수(<code>size − i</code>)를 <code>shifts</code>에 더합니다. 가득 찬 상태라면 용량을 먼저 늘린 뒤 밉니다. 0 ≤ i ≤ size가 보장됩니다.</li>
  <li>pop은 꺼낸 값을, 배열이 비어 있으면 <code>-1</code>을 결과에 넣습니다. 원소가 줄어도 <b>용량은 줄이지 않습니다</b>.</li>
  <li>get은 i번 원소를 결과에 넣습니다. 범위 밖(<code>i &lt; 0</code> 또는 <code>i ≥ size</code>)이면 <code>-1</code>을 넣습니다.</li>
</ul>
<p><code>[results, capacity, copies, shifts]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 pop과 get의 결과를 차례로 담은 리스트, <code>capacity</code>는 모든 명령을 마친 뒤의 용량입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 100,000</li>
  <li>insert 명령은 1,000개 이하이고, insert로 민 원소 수의 합은 1,000,000 이하입니다.</li>
  <li>넣는 값은 -10<sup>9</sup> 이상 10<sup>9</sup> 이하의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1을 넣으면 용량 1이 꽉 찹니다. 2를 넣을 때 용량을 2로 늘리며 1개를 옮기고, 3을 넣을 때 용량을 4로 늘리며 2개를 옮깁니다(copies 3). get 1은 2, pop은 3을 꺼내고, 그다음 get 2는 원소가 2개뿐이라 -1입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>[5, 6]으로 꽉 찬 상태(용량 2)에서 insert 0이 오면 용량을 4로 늘리며 2개를 옮긴 뒤, 2개를 뒤로 밀고 4를 넣습니다. [4, 5, 6]에서 insert 1, 9는 5와 6 두 원소를 밀어 [4, 9, 5, 6]이 됩니다. 이어서 7을 넣을 때 용량이 8이 되며 4개를 옮깁니다. copies는 1 + 2 + 4 = 7, shifts는 2 + 2 = 4입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>빈 배열의 pop과 get은 -1입니다. 8을 넣었다 꺼낸 뒤 다시 pop하면 -1입니다. 용량은 1에서 바뀌지 않았습니다.</p>
""",
    },
    {
        "id": "cs-linked-list",
        "title": "단일 연결 리스트 직접 만들기",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["commands"],
        "template": _tpl(["commands"], "값과 다음 노드를 가진 노드 클래스를 만들고 head·tail을 두어 보세요."),
        "ref": ref_linked_list,
        "examples": [
            [[["push_back", 1], ["push_back", 2], ["push_back", 3], ["get", 2], ["insert", 1, 9], ["remove", 3]]],
            [[["push_front", 5], ["insert", 1, 6], ["insert", 0, 4], ["get", 0], ["remove", 0], ["remove", 5]]],
            [[["push_back", 7], ["remove", 0], ["push_back", 8], ["push_back", 9], ["remove", 1], ["push_back", 3], ["get", 1]]],
        ],
        "hidden": hidden_linked_list,
        "description": """
<h3>문제 설명</h3>
<p>연결 리스트는 원소마다 "다음 원소가 어디 있는지"를 들고 있는 노드를 줄줄이 이은 자료구조입니다. 맨 앞과 맨 뒤에는 바로 붙일 수 있지만, 가운데의 i번째 원소에 가려면 맨 앞부터 다음 노드를 따라 한 칸씩 넘어가야 합니다. 이 넘어간 횟수를 세면서 단일 연결 리스트를 직접 만들어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. 명령은 다음 다섯 가지이고, 번호는 맨 앞 노드가 0번입니다.</p>
<ul>
  <li><code>["push_front", x]</code>: 맨 앞에 x를 붙입니다.</li>
  <li><code>["push_back", x]</code>: 맨 뒤에 x를 붙입니다.</li>
  <li><code>["insert", i, x]</code>: x가 i번 노드가 되도록 넣습니다. 0 ≤ i ≤ size가 보장됩니다.</li>
  <li><code>["get", i]</code>: i번 노드의 값을 결과에 넣습니다.</li>
  <li><code>["remove", i]</code>: i번 노드를 지우고 그 값을 결과에 넣습니다.</li>
</ul>
<p>규칙은 다음과 같습니다.</p>
<ul>
  <li>노드 클래스(값, 다음 노드)를 만들고 맨 앞 노드 <code>head</code>와 맨 뒤 노드 <code>tail</code>을 둡니다. 파이썬 <code>list</code>에 값을 담아 흉내 내지 않습니다.</li>
  <li><code>hops</code>는 <b>한 노드에서 다음 노드로 넘어간 횟수</b>의 합입니다.
    <ul>
      <li>get i는 head에서 i번 넘어갑니다.</li>
      <li>가운데 insert i(0 &lt; i &lt; size)와 remove i(i &gt; 0)는 바로 앞 노드까지 가므로 i − 1번 넘어갑니다.</li>
      <li>push_front, push_back, insert 0, insert size(tail 뒤에 바로 붙임), remove 0은 넘어가지 않습니다.</li>
    </ul>
  </li>
  <li>get과 remove의 i가 범위 밖(<code>i &lt; 0</code> 또는 <code>i ≥ size</code>)이면 결과에 <code>-1</code>을 넣고 아무것도 하지 않습니다(hops도 늘지 않습니다).</li>
</ul>
<p><code>[results, hops, values]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 get과 remove의 결과를 차례로 담은 리스트, <code>values</code>는 모든 명령을 마친 뒤 리스트의 값을 앞에서부터 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 50,000</li>
  <li>hops의 합이 1,000,000을 넘지 않는 입력만 주어집니다.</li>
  <li>값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1 → 2 → 3에서 get 2는 두 번 넘어가 3을 얻습니다. insert 1, 9는 0번 노드(1) 바로 뒤에 붙이므로 넘어가지 않습니다(1 − 1 = 0). 1 → 9 → 2 → 3에서 remove 3은 2번 노드까지 두 번 넘어가 3을 지웁니다. hops는 2 + 0 + 2 = 4입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>5 하나뿐일 때 insert 1은 size와 같으니 tail 뒤에 붙입니다. insert 0은 맨 앞에 붙입니다. get 0과 remove 0은 넘어가지 않습니다. 남은 것이 5 → 6이라 remove 5는 범위 밖이므로 -1입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>하나뿐인 7을 지우면 head와 tail이 함께 비어야 합니다. 8 → 9에서 마지막 노드(9)를 지우면 tail이 8을 가리켜야 그 뒤에 3이 제대로 붙습니다. get 1은 한 번 넘어가 3을 얻습니다.</p>
""",
    },
    {
        "id": "cs-circular-queue",
        "title": "원형 큐",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["capacity", "commands"],
        "template": _tpl(["capacity", "commands"], "길이가 capacity인 리스트와 front, 원소 수로 원형 큐를 관리해 보세요."),
        "ref": ref_circular_queue,
        "examples": [
            [3, [["enqueue", 1], ["enqueue", 2], ["enqueue", 3], ["enqueue", 4], ["dequeue"], ["enqueue", 4], ["dequeue"]]],
            [2, [["dequeue"], ["enqueue", 7], ["dequeue"], ["enqueue", 8], ["enqueue", 9]]],
        ],
        "hidden": hidden_circular_queue,
        "description": """
<h3>문제 설명</h3>
<p>배열로 큐를 만들면, 앞에서 꺼낼 때마다 뒤의 원소를 모두 당기거나 앞쪽 칸을 버려야 합니다. 원형 큐는 배열의 끝 다음 칸을 다시 0번 칸으로 보아, 꺼내고 생긴 앞쪽 빈칸을 다시 씁니다. 길이가 정해진 배열로 원형 큐를 만들어 봅시다.</p>
<p>큐의 크기 <code>capacity</code>와 명령 목록 <code>commands</code>가 주어집니다. 큐는 다음 규칙으로 관리합니다.</p>
<ul>
  <li>길이가 <code>capacity</code>로 고정된 배열 <code>slots</code>(처음엔 모두 <code>None</code>), 맨 앞 원소의 위치 <code>front</code>, 들어 있는 원소 수로 관리합니다. <code>front</code>는 0에서 시작합니다.</li>
  <li><code>["enqueue", x]</code>: 가득 찼으면 <code>False</code>를 결과에 넣습니다. 아니면 <code>(front + 원소 수) % capacity</code> 칸에 x를 넣고 <code>True</code>를 결과에 넣습니다.</li>
  <li><code>["dequeue"]</code>: 비었으면 <code>-1</code>을 결과에 넣습니다. 아니면 <code>front</code> 칸의 값을 꺼내 결과에 넣고, 그 칸을 <code>None</code>으로 비운 뒤 <code>front</code>를 한 칸 옮깁니다. 마지막 칸 다음은 0번 칸입니다.</li>
</ul>
<p><code>[results, slots, front]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 명령마다의 결과, <code>slots</code>는 모든 명령을 마친 뒤 배열의 칸 상태입니다.</p>
<p class="callout">결과의 <code>True</code>/<code>False</code>와 정수는 구분해서 채점합니다. <code>1</code>과 <code>True</code>는 다른 값입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>capacity</code> ≤ 1,000</li>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 100,000</li>
  <li>넣는 값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1, 2, 3을 넣으면 가득 차서 4는 들어가지 못합니다. 1을 꺼내면 0번 칸이 비고 front는 1이 됩니다. 이제 4는 (1 + 2) % 3 = 0번 칸에 들어갑니다. 2를 꺼내면 1번 칸이 비고 front는 2입니다. 칸 상태는 [4, None, 3]입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>빈 큐에서 꺼내면 -1입니다. 7을 넣었다 꺼내면 front가 1이 됩니다. 8은 1번 칸에, 9는 (1 + 1) % 2 = 0번 칸에 들어갑니다.</p>
""",
    },
    {
        "id": "cs-queue-two-stacks",
        "title": "스택 두 개로 큐 만들기",
        "type": "스택/큐",
        "level": "Lv. 2",
        "params": ["commands"],
        "template": _tpl(["commands"], "리스트 두 개를 append와 pop()만 쓰는 스택으로 다뤄 보세요."),
        "ref": ref_queue_two_stacks,
        "examples": [
            [[["enqueue", 1], ["enqueue", 2], ["dequeue"], ["enqueue", 3], ["dequeue"], ["dequeue"], ["dequeue"]]],
            [[["enqueue", 4], ["peek"], ["enqueue", 5], ["peek"], ["dequeue"], ["peek"]]],
        ],
        "hidden": hidden_queue_two_stacks,
        "description": """
<h3>문제 설명</h3>
<p>스택은 마지막에 넣은 것이 먼저, 큐는 먼저 넣은 것이 먼저 나옵니다. 스택 두 개를 이어 붙이면 순서가 두 번 뒤집혀 큐처럼 동작합니다. 스택 두 개로 큐를 만들고, 원소를 몇 번 옮겼는지 세어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. 명령은 <code>["enqueue", x]</code>, <code>["dequeue"]</code>, <code>["peek"]</code> 세 가지입니다.</p>
<ul>
  <li>리스트 두 개를 스택으로만 씁니다(<code>append</code>와 <code>pop()</code>만). 하나는 <b>들어오는 스택</b>, 하나는 <b>나가는 스택</b>입니다.</li>
  <li>enqueue는 들어오는 스택에 넣기만 합니다.</li>
  <li>dequeue와 peek는 <b>나가는 스택이 비었을 때에만</b> 들어오는 스택의 원소를 하나씩 꺼내 나가는 스택에 전부 옮깁니다. 옮긴 원소 수를 <code>moves</code>에 더합니다.</li>
  <li>그다음 dequeue는 나가는 스택의 맨 위를 꺼내 결과에 넣고, peek는 꺼내지 않고 그 값을 결과에 넣습니다. 큐가 비었으면 <code>-1</code>을 넣습니다.</li>
</ul>
<p><code>[results, moves]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 dequeue와 peek의 결과를 차례로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 100,000</li>
  <li>넣는 값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1, 2를 넣고 dequeue하면 나가는 스택이 비어 있으니 2개를 옮겨 1을 꺼냅니다. 3을 넣고 dequeue하면 나가는 스택에 2가 남아 있으므로 옮기지 않고 2를 꺼냅니다. 다음 dequeue에서 3 하나를 옮겨 꺼내고, 마지막은 비어서 -1입니다. moves는 2 + 1 = 3입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>첫 peek에서 4를 옮깁니다. 5를 넣은 뒤의 peek는 나가는 스택에 4가 있으므로 옮기지 않습니다. 4를 꺼낸 뒤의 peek에서 5를 옮깁니다. moves는 2입니다.</p>
""",
    },
    {
        "id": "cs-stack-two-queues",
        "title": "큐 두 개로 스택 만들기",
        "type": "스택/큐",
        "level": "Lv. 2",
        "params": ["commands"],
        "template": "from collections import deque\n\n\ndef solution(commands):\n    # deque 두 개를 append와 popleft만 쓰는 큐로 다뤄 보세요.\n    answer = []\n    return answer\n",
        "ref": ref_stack_two_queues,
        "examples": [
            [[["push", 1], ["push", 2], ["push", 3], ["pop"], ["pop"], ["pop"], ["pop"]]],
            [[["push", 4], ["push", 5], ["top"], ["push", 6], ["pop"], ["top"]]],
        ],
        "hidden": hidden_stack_two_queues,
        "description": """
<h3>문제 설명</h3>
<p>큐는 앞에서만 꺼낼 수 있어서, 마지막에 넣은 원소를 꺼내려면 그 앞의 원소를 모두 다른 곳으로 비켜 두어야 합니다. 큐 두 개로 스택을 만들고, 원소를 몇 번 옮겼는지 세어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. 명령은 <code>["push", x]</code>, <code>["pop"]</code>, <code>["top"]</code> 세 가지입니다.</p>
<ul>
  <li><code>collections.deque</code> 두 개를 큐로만 씁니다(<code>append</code>와 <code>popleft</code>만). 하나는 원소를 담는 <b>주 큐</b>, 하나는 <b>보조 큐</b>입니다.</li>
  <li>push는 주 큐에 넣기만 합니다.</li>
  <li>pop은 주 큐에 원소가 하나만 남을 때까지 앞에서 꺼내 보조 큐에 넣습니다(옮긴 수를 <code>moves</code>에 더합니다). 남은 하나를 꺼내 결과에 넣은 뒤, <b>두 큐의 역할을 바꿉니다</b>.</li>
  <li>top은 pop과 같은 방법으로 값을 꺼내 결과에 넣은 뒤, 그 값을 (역할을 바꾼 뒤의) 주 큐에 다시 넣습니다. 다시 넣는 것은 moves에 세지 않습니다.</li>
  <li>스택이 비었으면 pop과 top은 <code>-1</code>을 결과에 넣습니다.</li>
</ul>
<p><code>[results, moves]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 pop과 top의 결과를 차례로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 2,000</li>
  <li>넣는 값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>[1, 2, 3]에서 pop은 1, 2를 옮기고 3을 꺼냅니다. 다음 pop은 1을 옮기고 2를, 그다음은 옮길 것 없이 1을 꺼냅니다. 마지막은 비어서 -1입니다. moves는 2 + 1 + 0 = 3입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>[4, 5]에서 top은 4를 옮기고 5를 꺼낸 뒤 다시 넣어 주 큐가 [4, 5]가 됩니다. 6을 넣고 pop하면 4, 5를 옮기고 6을 꺼냅니다. 마지막 top은 4를 옮기고 5를 봅니다. moves는 1 + 2 + 1 = 4입니다.</p>
""",
    },
    {
        "id": "cs-min-heap",
        "title": "배열로 최소 힙 만들기",
        "type": "트리",
        "level": "Lv. 2",
        "params": ["commands"],
        "template": _tpl(["commands"], "heapq 없이 리스트로 힙을 만들어 보세요. 1번 칸을 루트로 쓰면 계산이 쉽습니다."),
        "ref": ref_min_heap,
        "examples": [
            [[["push", 5], ["push", 3], ["push", 8], ["push", 1], ["pop"], ["pop"]]],
            [[["pop"], ["push", 2], ["push", 2], ["push", 1], ["pop"], ["push", 4]]],
            [[["push", 1], ["push", 5], ["push", 2], ["push", 7], ["push", 6], ["push", 3], ["pop"]]],
        ],
        "hidden": hidden_min_heap,
        "description": """
<h3>문제 설명</h3>
<p>최소 힙은 부모가 언제나 자식보다 작거나 같은 완전 이진 트리입니다. 완전 이진 트리라서 배열 하나에 빈틈없이 담을 수 있고, 넣고 뺄 때는 원소를 부모·자식과 맞바꾸며 제자리를 찾아 줍니다. <code>heapq</code> 없이 배열로 최소 힙을 만들고, 맞바꾼 횟수를 세어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. 명령은 <code>["push", x]</code>와 <code>["pop"]</code> 두 가지입니다.</p>
<ul>
  <li>배열의 1번 칸을 루트로 씁니다. i번 칸의 부모는 <code>i // 2</code>번, 자식은 <code>2i</code>번과 <code>2i + 1</code>번입니다.</li>
  <li>push: 맨 끝에 넣고, 부모보다 <b>작은 동안</b> 부모와 바꾸며 올라갑니다. 부모와 같으면 멈춥니다.</li>
  <li>pop: 루트의 값을 결과에 넣고, 맨 끝 원소를 떼어 루트에 올립니다. 그 뒤 두 자식 가운데 더 작은 쪽(같으면 왼쪽)이 자기보다 <b>작은 동안</b> 그 자식과 바꾸며 내려갑니다. 힙이 비었으면 <code>-1</code>을 결과에 넣습니다.</li>
  <li>두 원소를 바꿀 때마다 <code>swaps</code>를 1 늘립니다.</li>
</ul>
<p><code>[results, heap, swaps]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 pop의 결과를 차례로 담은 리스트, <code>heap</code>은 모든 명령을 마친 뒤의 힙 배열을 루트부터 담은 리스트입니다. 쓰지 않는 0번 칸은 넣지 않습니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 100,000</li>
  <li>넣는 값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>3을 넣을 때 5와 한 번 바꿉니다. 1은 4번 칸에 들어가 부모 5, 그다음 부모 3과 바꿔 루트까지 오릅니다(2번). pop은 1을 꺼내고 맨 끝의 5를 루트에 올린 뒤 더 작은 자식 3과 바꿉니다. 다음 pop은 3을 꺼내고 8을 올려 자식 5와 바꿉니다. 모두 5번 바꿨습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>빈 힙의 pop은 -1입니다. 2 다음의 2는 부모와 같아 바꾸지 않습니다. 1은 부모 2와 한 번 바꿉니다. pop에서 맨 끝의 2를 루트에 올리면 자식 2와 같으므로 내려가지 않습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>[1, 5, 2, 7, 6, 3]은 넣는 동안 바꿀 일이 없습니다. pop으로 1을 꺼내고 3을 루트에 올리면, 자식 5와 2 가운데 작은 2와 바꿉니다. 3이 내려간 3번 칸의 자식(6번 칸)은 이제 없으니 멈춥니다.</p>
""",
    },
    {
        "id": "cs-bst",
        "title": "이진 탐색 트리: 넣고 찾기",
        "type": "트리",
        "level": "Lv. 2",
        "params": ["keys", "queries"],
        "template": _tpl(["keys", "queries"], "노드를 직접 만들고, 재귀 대신 반복문으로 내려가 보세요."),
        "ref": ref_bst,
        "examples": [
            [[8, 3, 10, 1, 6, 14], [6, 7, 8]],
            [[1, 2, 3, 4, 5], [5, 0]],
            [[5, 5, 2, 5], [2, 9]],
        ],
        "hidden": hidden_bst,
        "description": """
<h3>문제 설명</h3>
<p>이진 탐색 트리는 모든 노드에서 왼쪽에는 더 작은 값, 오른쪽에는 더 큰 값이 오도록 만든 트리입니다. 찾을 때 한 번 견줄 때마다 한쪽을 통째로 버릴 수 있어 빠르지만, 넣는 순서에 따라 트리가 한쪽으로 길게 치우치기도 합니다. 트리를 직접 만들고, 높이와 찾을 때 거친 노드 수를 세어 봅시다.</p>
<p>넣을 값의 목록 <code>keys</code>와 찾을 값의 목록 <code>queries</code>가 주어집니다.</p>
<ul>
  <li><code>keys</code>의 값을 앞에서부터 차례로 넣습니다. 루트부터 견주며 작으면 왼쪽, 크면 오른쪽으로 내려가 빈자리에 붙입니다. <b>이미 있는 값은 넣지 않습니다.</b> 균형은 맞추지 않습니다.</li>
  <li>높이는 루트에서 가장 깊은 노드까지의 <b>노드 수</b>입니다. 빈 트리는 0, 루트만 있으면 1입니다.</li>
  <li>찾을 때는 루트부터 내려가며 견준 노드 수를 셉니다. 찾은 노드도 셉니다. 없는 값이면 더 내려갈 곳이 없을 때까지 본 노드 수입니다.</li>
  <li>트리의 깊이가 2,000까지 갈 수 있으니 재귀 대신 반복문으로 내려가세요.</li>
</ul>
<p><code>[height, found_list]</code>를 return 하도록 solution 함수를 완성해주세요. <code>found_list</code>는 찾는 값마다 <code>[찾았는지(True/False), 본 노드 수]</code>를 차례로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>keys</code>의 길이 ≤ 2,000</li>
  <li>1 ≤ <code>queries</code>의 길이 ≤ 2,000</li>
  <li>값은 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>8 아래 왼쪽에 3, 오른쪽에 10이 붙고, 1과 6은 3 아래, 14는 10 아래에 붙어 높이는 3입니다. 6은 8 → 3 → 6으로 3개를 보고 찾습니다. 7은 8 → 3 → 6까지 보고 6의 오른쪽이 비어 있어 못 찾습니다. 8은 루트라 1개입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>오름차순으로 넣으면 오른쪽으로만 이어져 높이가 5가 됩니다. 5를 찾으려면 노드 5개를 모두 거칩니다. 0은 루트 1의 왼쪽이 비어 있어 1개만 봅니다.</p>
<p><b>입출력 예 #3</b></p>
<p>5는 한 번만 들어가고 2가 왼쪽에 붙어 높이는 2입니다.</p>
""",
    },
    {
        "id": "cs-hash-chaining",
        "title": "해시 테이블: 체이닝",
        "type": "해시",
        "level": "Lv. 2",
        "params": ["m", "commands"],
        "template": _tpl(["m", "commands"], "dict 없이, 길이 m인 리스트에 버킷(리스트)을 두어 만들어 보세요."),
        "ref": ref_hash_chaining,
        "examples": [
            [3, [["put", "ab", 1], ["put", "ba", 2], ["put", "c", 3], ["get", "ba"], ["put", "ab", 7], ["remove", "ab"], ["get", "ab"]]],
            [2, [["get", "x"], ["remove", "x"], ["put", "x", 5], ["put", "z", 6], ["remove", "x"]]],
        ],
        "hidden": hidden_hash_chaining,
        "description": """
<h3>문제 설명</h3>
<p>해시 테이블은 키를 해시 함수로 칸 번호로 바꿔 그 칸에 값을 둡니다. 서로 다른 키가 같은 칸에 떨어지는 것을 충돌이라 하는데, 체이닝은 칸마다 목록(버킷)을 두어 충돌한 키를 그 목록에 이어 담습니다. <code>dict</code> 없이 체이닝 해시 테이블을 만들어 봅시다.</p>
<p>버킷 수 <code>m</code>과 명령 목록 <code>commands</code>가 주어집니다. 키는 영문 소문자 문자열입니다.</p>
<ul>
  <li>길이 <code>m</code>인 리스트에 빈 버킷(리스트) m개를 두고 시작합니다.</li>
  <li>해시 함수는 <b>키의 글자 코드(<code>ord</code>)를 모두 더해 m으로 나눈 나머지</b>입니다. 내장 <code>hash()</code>는 실행할 때마다 값이 달라지므로 쓰지 않습니다.</li>
  <li><code>["put", key, value]</code>: 버킷에 같은 키가 있으면 값만 바꿉니다(버킷 안의 자리는 그대로). 없으면 버킷의 끝에 <code>[key, value]</code>를 붙입니다.</li>
  <li><code>["get", key]</code>: 값을 결과에 넣습니다. 없으면 <code>-1</code>을 넣습니다.</li>
  <li><code>["remove", key]</code>: 그 쌍을 버킷에서 지우고 값을 결과에 넣습니다. 없으면 <code>-1</code>을 넣습니다.</li>
</ul>
<p><code>[results, buckets]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 get과 remove의 결과를 차례로 담은 리스트, <code>buckets</code>는 모든 명령을 마친 뒤 버킷 m개의 상태(버킷마다 <code>[key, value]</code> 쌍의 리스트)입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>m</code> ≤ 1,000</li>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 20,000</li>
  <li>키의 길이는 1 이상 10 이하, value는 0 이상의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>"ab"와 "ba"는 글자 코드의 합이 195로 같고, "c"는 99입니다. 셋 다 3으로 나눈 나머지가 0이라 0번 버킷에 차례로 붙습니다. "ab"를 다시 put하면 자리는 그대로 두고 값만 7로 바꿉니다. remove는 7을 돌려주고, 그 뒤의 get은 -1입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>없는 키의 get과 remove는 -1입니다. "x"(120)와 "z"(122)는 모두 0번 버킷에 들어가고, "x"를 지우면 "z"만 남습니다.</p>
""",
    },
    {
        "id": "cs-hash-linear-probing",
        "title": "해시 테이블: 선형 조사와 삭제 표시",
        "type": "해시",
        "level": "Lv. 3",
        "params": ["m", "commands"],
        "template": _tpl(["m", "commands"], "길이 m인 리스트 하나로, 빈칸(None)과 지운 칸(\"DEL\")을 구분해 관리해 보세요."),
        "ref": ref_linear_probing,
        "examples": [
            [5, [["put", 1, 10], ["put", 6, 60], ["put", 11, 110], ["remove", 6], ["get", 11], ["put", 16, 160]]],
            [3, [["put", 0, 1], ["put", 3, 2], ["put", 6, 3], ["put", 9, 4], ["remove", 3], ["put", 6, 9], ["put", 9, 4]]],
            [4, [["put", 2, 5], ["remove", 2], ["get", 2], ["put", 6, 7], ["get", 6]]],
        ],
        "hidden": hidden_linear_probing,
        "description": """
<h3>문제 설명</h3>
<p>개방 주소법은 버킷 없이 배열 한 줄에 키를 바로 담습니다. 자기 칸이 차 있으면 다음 칸, 그다음 칸을 차례로 보며 빈칸을 찾는데, 이를 선형 조사라 합니다. 이때 키를 지운 칸을 그냥 비워 버리면 그 뒤로 밀려나 있던 키를 찾지 못하게 되므로 "지웠음" 표시를 남겨야 합니다. 선형 조사 해시 테이블을 만들어 봅시다.</p>
<p>칸 수 <code>m</code>과 명령 목록 <code>commands</code>가 주어집니다. 키는 0 이상의 정수이고 해시 함수는 <code>key % m</code>입니다.</p>
<ul>
  <li>길이 <code>m</code>인 배열로 시작합니다. 칸은 빈칸 <code>None</code>, 지운 칸 <code>"DEL"</code>, 쓰는 칸 <code>[key, value]</code> 셋 중 하나입니다.</li>
  <li>탐색은 <code>key % m</code>번 칸부터 다음 칸으로 차례로 봅니다. 끝 칸 다음은 0번 칸입니다. <b>한 번의 탐색에서 칸을 m개까지만</b> 봅니다.</li>
  <li>탐색은 그 키가 있는 칸이나 빈칸(<code>None</code>)을 만나면 멈춥니다. 지운 칸(<code>"DEL"</code>)은 멈추지 않고 지나갑니다.</li>
  <li><code>["put", key, value]</code>: 탐색해서 키가 이미 있으면 값을 바꾸고 <code>True</code>. 없으면 탐색하며 <b>처음 만난 <code>"DEL"</code> 칸</b>에, 그런 칸이 없었으면 멈춘 빈칸에 넣고 <code>True</code>. 넣을 곳이 없으면 <code>False</code>.</li>
  <li><code>["get", key]</code>: 값을 결과에 넣습니다. 없으면 <code>-1</code>.</li>
  <li><code>["remove", key]</code>: 있으면 그 칸을 <code>"DEL"</code>로 바꾸고 <code>True</code>, 없으면 <code>False</code>.</li>
</ul>
<p><code>[results, slots]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 명령마다의 결과, <code>slots</code>는 모든 명령을 마친 뒤 칸 m개의 상태입니다.</p>
<p class="callout">put은 처음 만난 <code>"DEL"</code> 칸에 바로 넣지 않습니다. 그 뒤에 같은 키가 이미 있을 수 있으니, 끝까지 탐색해 키가 없다는 것을 확인한 뒤 넣습니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>m</code> ≤ 1,000</li>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 5,000</li>
  <li>value는 0 이상의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1, 6, 11은 모두 1번 칸이 자기 칸이라 1, 2, 3번 칸에 차례로 들어갑니다. 6을 지우면 2번 칸이 "DEL"이 됩니다. 11을 찾을 때는 "DEL"을 지나 3번 칸에서 찾습니다. 16을 넣을 때는 1번, 2번("DEL"), 3번을 지나 4번 빈칸에서 멈추고, 16이 없으니 처음 만난 "DEL"인 2번 칸에 넣습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>0, 3, 6으로 세 칸이 모두 차서 9는 넣을 곳이 없습니다. 3을 지운 뒤 6을 put하면 1번 칸("DEL")을 지나 2번 칸에서 6을 찾아 값만 바꿉니다. 9는 세 칸을 다 보아도 없으므로 처음 만난 "DEL"인 1번 칸에 들어갑니다.</p>
<p><b>입출력 예 #3</b></p>
<p>2를 지우면 2번 칸이 "DEL"이 되어 get 2는 -1입니다. 6은 2번 칸("DEL")을 지나 3번 빈칸에서 멈추고, 처음 만난 "DEL"인 2번 칸에 들어갑니다.</p>
""",
    },
    {
        "id": "cs-round-robin",
        "title": "라운드 로빈 스케줄러",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["processes", "quantum"],
        "template": _tpl(["processes", "quantum"], "준비 큐와 현재 시각을 두고 한 조각씩 실행해 보세요."),
        "ref": ref_round_robin,
        "examples": [
            [[[0, 5], [1, 3], [2, 1]], 2],
            [[[0, 3], [10, 2]], 2],
            [[[0, 4], [2, 2]], 2],
        ],
        "hidden": hidden_round_robin,
        "description": """
<h3>문제 설명</h3>
<p>코어 하나로 여러 프로세스를 함께 돌리는 운영체제는 프로세스마다 정해진 시간(퀀텀)만큼만 실행하고 다음 프로세스에게 차례를 넘깁니다. 이 방식을 라운드 로빈이라 합니다. 프로세스가 언제 끝나는지, 실행하는 프로세스가 몇 번 바뀌는지 계산해 봅시다.</p>
<p>프로세스 목록 <code>processes</code>와 퀀텀 <code>quantum</code>이 주어집니다. <code>processes[i] = [도착 시각, 실행 시간]</code>이고, i가 프로세스 번호입니다.</p>
<ul>
  <li>준비 큐는 먼저 들어온 순서로 꺼냅니다. 도착 시각이 같으면 번호가 작은 프로세스가 먼저 큐에 들어갑니다.</li>
  <li>큐의 맨 앞 프로세스를 <code>min(quantum, 남은 실행 시간)</code>만큼 실행합니다.</li>
  <li>그 실행이 끝난 시각<b>까지</b>(그 시각 포함) 도착한 프로세스를 먼저 큐에 넣고, 그다음에 방금 실행한 프로세스를 (아직 남았으면) 큐의 뒤에 넣습니다.</li>
  <li>큐가 비었고 아직 도착하지 않은 프로세스가 있으면, CPU는 쉬고 시각은 다음 도착 시각으로 건너뜁니다.</li>
  <li><code>switches</code>는 연달아 실행한 두 조각의 프로세스가 서로 다를 때 1 늘어납니다. 같은 프로세스가 이어서 실행하면 늘지 않습니다. CPU가 쉰 구간을 사이에 두어도 프로세스가 다르면 셉니다.</li>
</ul>
<p><code>[finish, switches]</code>를 return 하도록 solution 함수를 완성해주세요. <code>finish</code>는 프로세스마다 실행을 마친 시각을 입력 순서대로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>processes</code>의 길이 ≤ 1,000</li>
  <li>도착 시각은 0 이상 1,000,000 이하, 실행 시간은 1 이상 1,000 이하의 정수입니다.</li>
  <li>1 ≤ <code>quantum</code> ≤ 1,000</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>0번이 0~2를 실행하는 동안 1번(1초)과 2번(2초)이 도착해 먼저 큐에 들어가고, 그 뒤에 0번이 들어갑니다. 이후 1번 2~4, 2번 4~5(끝), 0번 5~7, 1번 7~8(끝), 0번 8~9(끝) 순입니다. 실행한 프로세스가 0 → 1 → 2 → 0 → 1 → 0으로 5번 바뀌었습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>0번은 0~2를 실행한 뒤 큐에 혼자라 2~3을 이어서 실행하고 끝납니다(전환 아님). CPU는 3~10에 쉬고, 10에 도착한 1번이 10~12를 실행합니다. 쉬는 구간을 사이에 두었지만 프로세스가 바뀌었으니 1번입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>1번이 0번의 첫 조각이 끝나는 바로 그 시각(2)에 도착합니다. 새로 도착한 1번이 먼저 큐에 들어가므로 1번이 2~4, 0번이 4~6을 실행합니다.</p>
""",
    },
    {
        "id": "cs-deadlock-detect",
        "title": "교착 상태 찾기",
        "type": "그래프",
        "level": "Lv. 3",
        "params": ["holds", "waits"],
        "template": _tpl(["holds", "waits"], "'누가 누구를 기다리는지' 그래프를 만들고, 재귀 대신 반복문으로 따라가 보세요."),
        "ref": ref_deadlock,
        "examples": [
            [[[1, "A"], [2, "B"]], [[1, "B"], [2, "A"]]],
            [[[1, "A"], [2, "B"], [3, "C"]], [[1, "B"], [2, "C"]]],
            [[[1, "A"], [2, "B"], [3, "C"]], [[1, "B"], [2, "A"], [3, "A"], [4, "D"]]],
        ],
        "hidden": hidden_deadlock,
        "description": """
<h3>문제 설명</h3>
<p>프로세스 1이 자원 A를 쥔 채 B를 기다리고, 프로세스 2가 B를 쥔 채 A를 기다리면 둘 다 영원히 나아가지 못합니다. 이것이 교착 상태입니다. "누가 누구를 기다리는지"를 화살표로 이으면, 교착 상태는 화살표를 따라가다 제자리로 돌아오는 고리로 나타납니다. 고리에 갇힌 프로세스를 찾아봅시다.</p>
<p>쥐고 있는 자원 목록 <code>holds</code>와 기다리는 자원 목록 <code>waits</code>가 주어집니다.</p>
<ul>
  <li><code>holds</code>의 각 원소 <code>[프로세스, 자원]</code>은 그 프로세스가 그 자원을 쥐고 있다는 뜻입니다. 자원 하나는 한 프로세스만 쥡니다.</li>
  <li><code>waits</code>의 각 원소 <code>[프로세스, 자원]</code>은 그 프로세스가 그 자원을 기다린다는 뜻입니다. 프로세스 하나는 자원을 하나만 기다립니다.</li>
  <li>p가 기다리는 자원을 q가 쥐고 있으면 "p가 q를 기다린다"고 합니다. 아무도 쥐지 않은 자원을 기다리는 것은 누구도 기다리는 것이 아닙니다.</li>
  <li>기다림을 따라가다 자기 자신으로 돌아오는 <b>고리 위에 있는 프로세스만</b> 답에 넣습니다. 고리에 있는 프로세스를 기다리기만 하는(고리에 매달린) 프로세스는 넣지 않습니다.</li>
  <li>자기가 쥔 자원을 자기가 기다리는 프로세스는 길이 1인 고리로 봅니다.</li>
  <li>기다림의 사슬이 100,000까지 길어질 수 있으니 재귀 대신 반복문으로 따라가세요.</li>
</ul>
<p>교착 상태에 있는 프로세스 번호를 오름차순으로 담은 리스트를 return 하도록 solution 함수를 완성해주세요. 없으면 빈 리스트를 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>프로세스 번호는 1 이상 100,000 이하의 정수, 자원 이름은 문자열입니다.</li>
  <li><code>holds</code>와 <code>waits</code>의 길이는 각각 0 이상 100,000 이하입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1은 2가 쥔 B를, 2는 1이 쥔 A를 기다립니다. 1 → 2 → 1로 돌아오는 고리입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>1 → 2 → 3으로 이어지지만 3은 아무것도 기다리지 않습니다. 3이 끝나면 차례로 풀리므로 교착 상태가 아닙니다.</p>
<p><b>입출력 예 #3</b></p>
<p>1과 2는 서로를 기다리는 고리입니다. 3은 1이 쥔 A를 기다려 고리에 매달려 있을 뿐이고, 4가 기다리는 D는 아무도 쥐지 않았습니다. 답은 [1, 2]입니다.</p>
""",
    },
    {
        "id": "cs-page-replacement",
        "title": "페이지 교체: FIFO와 LRU",
        "type": "구현",
        "level": "Lv. 3",
        "params": ["frames", "refs", "policy"],
        "template": _tpl(["frames", "refs", "policy"], "참조 한 번을 O(1)에 처리할 자료구조를 골라 보세요."),
        "ref": ref_page_replacement,
        "examples": [
            [3, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], "FIFO"],
            [3, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], "LRU"],
            [4, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], "FIFO"],
        ],
        "hidden": hidden_page_replacement,
        "description": """
<h3>문제 설명</h3>
<p>메모리에는 page를 담을 frame이 몇 개밖에 없습니다. 필요한 page가 메모리에 없으면(page fault) 디스크에서 가져와야 하고, frame이 꽉 찼다면 무엇을 내보낼지 골라야 합니다. 두 가지 교체 방식으로 page fault 횟수를 세어 봅시다.</p>
<p>frame 수 <code>frames</code>, 참조하는 page 번호의 목록 <code>refs</code>, 교체 방식 <code>policy</code>(<code>"FIFO"</code> 또는 <code>"LRU"</code>)가 주어집니다.</p>
<ul>
  <li>참조한 page가 메모리에 없으면 page fault입니다. 빈 frame이 있으면 그냥 싣고, 없으면 page 하나를 내보내고 싣습니다.</li>
  <li><b>FIFO</b>는 메모리에 올라온 지 가장 오래된 page를 내보냅니다. 메모리에 있는 page가 다시 참조되어도 순서는 바뀌지 않습니다.</li>
  <li><b>LRU</b>는 가장 오래전에 참조된 page를 내보냅니다. 참조될 때마다 그 page의 순서가 맨 뒤로 갑니다.</li>
</ul>
<p><code>[faults, memory]</code>를 return 하도록 solution 함수를 완성해주세요. <code>faults</code>는 page fault 횟수, <code>memory</code>는 모든 참조를 마친 뒤 메모리에 있는 page를 <b>다음에 쫓겨날 순서대로</b> 담은 리스트입니다(FIFO면 올라온 순서, LRU면 마지막으로 참조된 순서).</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>frames</code> ≤ 50,000</li>
  <li>1 ≤ <code>refs</code>의 길이 ≤ 200,000</li>
  <li>page 번호는 0 이상 1,000,000 이하의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1, 2, 3을 싣고(3번), 4가 오면 가장 먼저 올라온 1을, 1이 오면 2를, 2가 오면 3을 내보냅니다(6번). 5가 오면 4를 내보내고(7번), 1과 2는 메모리에 있습니다. 3이 오면 1을, 4가 오면 2를 내보내 모두 9번입니다. 5는 메모리에 있으니 fault가 아닙니다. 남은 page는 올라온 순서로 5, 3, 4입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>같은 참조열을 LRU로 처리하면 1, 2가 다시 참조될 때 뒤로 가서 5가 올 때 3이 쫓겨납니다. 모두 10번입니다. 마지막에 참조된 순서는 3, 4, 5입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>FIFO에서 frame을 4개로 늘렸는데 fault가 10번으로 오히려 늘었습니다. 이런 현상을 Belady의 모순이라 합니다.</p>
""",
    },
    {
        "id": "cs-join",
        "title": "조인 직접 만들기: INNER와 LEFT",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["left", "right", "li", "ri", "how"],
        "template": _tpl(["left", "right", "li", "ri", "how"], "행마다 right 전체를 훑지 않도록, 미리 무엇을 만들어 둘지 생각해 보세요."),
        "ref": ref_join,
        "examples": [
            [[[1, "DB 정복", 2], [2, "광산 탐방", 4], [3, "무제", None]], [[1, "먹방"], [2, "개발"], [4, "여행"]], 2, 0, "inner"],
            [[[1, "DB 정복", 2], [2, "광산 탐방", 4], [3, "무제", None]], [[1, "먹방"], [2, "개발"], [4, "여행"]], 2, 0, "left"],
            [[[1, 7], [2, 7]], [[7, "a"], [7, "b"], [None, "c"]], 1, 0, "inner"],
        ],
        "hidden": hidden_join,
        "description": """
<h3>문제 설명</h3>
<p>데이터베이스의 조인은 두 표에서 정해진 칸의 값이 같은 행끼리 이어 붙이는 연산입니다. INNER JOIN은 짝이 있는 행만, LEFT JOIN은 짝이 없는 왼쪽 표의 행도 빈 값을 붙여 내보냅니다. 두 표를 받아 조인 결과를 직접 만들어 봅시다.</p>
<p>왼쪽 표 <code>left</code>, 오른쪽 표 <code>right</code>, 조인할 칸의 번호 <code>li</code>, <code>ri</code>, 조인 방식 <code>how</code>가 주어집니다.</p>
<ul>
  <li>표는 행(리스트)의 목록입니다. <code>left</code>의 행의 <code>li</code>번 칸과 <code>right</code>의 행의 <code>ri</code>번 칸이 같으면 짝입니다.</li>
  <li><code>how</code>는 <code>"inner"</code> 또는 <code>"left"</code>입니다.</li>
  <li>결과 행은 left의 행 뒤에 right의 행을 이어 붙인 리스트입니다.</li>
  <li>결과는 left의 행 순서대로 나옵니다. 한 행에 짝이 여러 개면 right의 순서대로 모두 나옵니다.</li>
  <li><code>"left"</code>일 때 짝이 없는 left 행은 right의 칸 수만큼 <code>None</code>을 붙여 내보냅니다. <code>"inner"</code>일 때는 내보내지 않습니다.</li>
  <li>조인 칸의 값이 <code>None</code>인 행은 누구와도 짝이 되지 않습니다. <code>None</code>끼리도 짝이 아닙니다.</li>
</ul>
<p>조인한 결과 행의 리스트를 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>left</code>의 행 수 ≤ 20,000, 1 ≤ <code>right</code>의 행 수 ≤ 20,000</li>
  <li>결과는 20,000행을 넘지 않습니다.</li>
  <li>한 표의 행은 모두 칸 수가 같습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>영상 표의 2번 칸(카테고리 번호)과 카테고리 표의 0번 칸을 견줍니다. "DB 정복"은 2번 "개발"과, "광산 탐방"은 4번 "여행"과 짝입니다. "무제"는 카테고리가 None이라 짝이 없어 빠집니다.</p>
<p><b>입출력 예 #2</b></p>
<p>LEFT JOIN이라 짝이 없는 "무제"도 오른쪽 칸 2개를 None으로 채워 나옵니다.</p>
<p><b>입출력 예 #3</b></p>
<p>왼쪽의 두 행 모두 오른쪽의 두 행과 짝이라 2 × 2 = 4행이 나옵니다. 오른쪽의 None 행은 누구와도 짝이 아닙니다.</p>
""",
    },
    {
        "id": "cs-mini-transaction",
        "title": "작은 트랜잭션 저장소",
        "type": "구현",
        "level": "Lv. 3",
        "params": ["commands"],
        "template": _tpl(["commands"], "커밋된 저장소, 트랜잭션마다의 변경, key마다의 잠금을 따로 두어 보세요."),
        "ref": ref_mini_tx,
        "examples": [
            [[["BEGIN", 1], ["SET", 1, "a", 5], ["BEGIN", 2], ["GET", 2, "a"], ["COMMIT", 1], ["GET", 2, "a"], ["COMMIT", 2]]],
            [[["BEGIN", 1], ["BEGIN", 2], ["SET", 1, "x", 1], ["SET", 2, "x", 2], ["ROLLBACK", 1], ["SET", 2, "x", 2], ["GET", 2, "x"], ["COMMIT", 2]]],
            [[["BEGIN", 1], ["SET", 1, "k", 3], ["GET", 1, "k"], ["ROLLBACK", 1], ["BEGIN", 2], ["GET", 2, "k"], ["COMMIT", 2]]],
        ],
        "hidden": hidden_mini_tx,
        "description": """
<h3>문제 설명</h3>
<p>트랜잭션은 여러 변경을 "모두 반영하거나 하나도 반영하지 않는" 한 묶음으로 다룹니다. 진행 중인 변경은 다른 트랜잭션에게 보이지 않아야 하고, 두 트랜잭션이 같은 데이터를 동시에 고치지 못하게 잠금을 겁니다. key-value 저장소에 이 동작을 작게 만들어 봅시다.</p>
<p>명령 목록 <code>commands</code>가 주어집니다. <code>t</code>는 트랜잭션 번호입니다.</p>
<ul>
  <li><code>["BEGIN", t]</code>: 트랜잭션 t를 시작합니다.</li>
  <li><code>["SET", t, key, value]</code>: 진행 중인 <b>다른</b> 트랜잭션이 그 key를 SET해 잠가 두었으면 <code>"LOCKED"</code>를 기록하고 아무것도 바꾸지 않습니다. 아니면 t의 변경에 적고 그 key를 t의 이름으로 잠근 뒤 <code>"OK"</code>를 기록합니다. 자기가 잠근 key는 다시 SET할 수 있습니다.</li>
  <li><code>["GET", t, key]</code>: t가 바꾼 값이 있으면 그 값, 없으면 커밋된 저장소의 값, 그것도 없으면 <code>-1</code>을 기록합니다. 다른 트랜잭션이 아직 커밋하지 않은 값은 보이지 않습니다. GET은 잠금과 상관없습니다.</li>
  <li><code>["COMMIT", t]</code>: t의 변경을 저장소에 한꺼번에 반영하고 t의 잠금을 모두 풉니다.</li>
  <li><code>["ROLLBACK", t]</code>: t의 변경을 버리고 t의 잠금을 모두 풉니다.</li>
  <li>BEGIN, COMMIT, ROLLBACK은 아무것도 기록하지 않습니다.</li>
</ul>
<p>명령은 항상 올바르게 주어집니다(진행 중인 트랜잭션만 SET·GET·COMMIT·ROLLBACK을 내리고, 끝난 트랜잭션의 번호는 다시 BEGIN될 수 있습니다). 끝까지 COMMIT하지 않은 트랜잭션의 변경은 저장소에 없습니다.</p>
<p><code>[results, store]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 SET과 GET의 기록을 차례로 담은 리스트, <code>store</code>는 모든 명령을 마친 뒤 커밋된 저장소의 <code>[key, value]</code>를 key 순으로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 10,000</li>
  <li>동시에 진행 중인 트랜잭션은 100개 이하입니다.</li>
  <li>key는 영문 소문자, value는 0 이상의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>1이 a를 5로 SET했지만 아직 커밋하지 않았으므로 2의 GET은 -1입니다. 1이 커밋한 뒤 2가 다시 읽으면 5가 보입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>1이 x를 잠갔으므로 2의 SET은 LOCKED입니다. 1이 롤백하며 잠금이 풀리자 2의 SET이 성공하고, 2가 커밋해 저장소에 x = 2가 남습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>1은 자기가 바꾼 3을 읽지만, 롤백했으므로 저장소에는 남지 않습니다. 2의 GET은 -1입니다.</p>
""",
    },
    {
        "id": "cs-sorted-index",
        "title": "정렬 인덱스로 찾기",
        "type": "이분탐색",
        "level": "Lv. 3",
        "params": ["rows", "queries"],
        "template": _tpl(["rows", "queries"], "(값, 행 번호)를 정렬해 인덱스를 만들고, 이진 탐색을 직접 짜 보세요."),
        "ref": ref_sorted_index,
        "examples": [
            [[30, 10, 20, 10, 50], [["eq", 10], ["range", 15, 30], ["eq", 40], ["range", 60, 70]]],
            [[5], [["range", 0, 5], ["range", 6, 9]]],
        ],
        "hidden": hidden_sorted_index,
        "description": """
<h3>문제 설명</h3>
<p>데이터베이스는 인덱스 없이 조건에 맞는 행을 찾으려면 표 전체를 처음부터 훑어야 합니다. 인덱스는 컬럼 값과 행의 위치를 값 순으로 정렬해 둔 것이라, 이진 탐색으로 조건에 맞는 구간의 시작과 끝을 바로 찾을 수 있습니다. 정렬 인덱스를 만들어 쿼리에 답해 봅시다.</p>
<p>컬럼 값의 목록 <code>rows</code>와 쿼리 목록 <code>queries</code>가 주어집니다. <code>rows[i]</code>는 행 번호 i인 행의 값입니다.</p>
<ul>
  <li>쿼리는 <code>["eq", x]</code>(값이 x인 행) 또는 <code>["range", lo, hi]</code>(값이 lo 이상 hi 이하인 행)입니다. lo ≤ hi가 보장됩니다.</li>
  <li>(값, 행 번호) 쌍을 값 순으로, 값이 같으면 행 번호 순으로 정렬해 인덱스를 만듭니다.</li>
  <li>쿼리마다 이진 탐색으로 조건에 맞는 구간의 시작과 끝을 찾습니다. 이진 탐색은 직접 짭니다.</li>
  <li>쿼리마다 <code>[조건에 맞는 행의 수, 그 가운데 값이 가장 작은 행의 행 번호]</code>를 구합니다. 값이 가장 작은 행이 여럿이면 행 번호가 가장 작은 것을 고릅니다. 맞는 행이 없으면 <code>[0, -1]</code>입니다.</li>
</ul>
<p>쿼리마다의 답을 차례로 담은 리스트를 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>rows</code>의 길이 ≤ 100,000</li>
  <li>1 ≤ <code>queries</code>의 길이 ≤ 100,000</li>
  <li>값은 -10<sup>9</sup> 이상 10<sup>9</sup> 이하의 정수입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>인덱스는 (10, 1), (10, 3), (20, 2), (30, 0), (50, 4)입니다. 값이 10인 행은 2개이고 그중 행 번호가 작은 것은 1입니다. 15 이상 30 이하는 (20, 2), (30, 0) 두 개이고 값이 가장 작은 행은 2번입니다. 40과 60~70에 해당하는 행은 없습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>0 이상 5 이하에는 끝값 5와 같은 0번 행이 들어갑니다.</p>
""",
    },
    {
        "id": "cs-http-parse",
        "title": "HTTP 요청 메시지 읽기",
        "type": "문자열",
        "level": "Lv. 2",
        "params": ["raw"],
        "template": "def solution(raw):\n    # 시작 줄, 헤더, 본문을 차례로 나눠 보세요.\n    answer = {}\n    return answer\n",
        "ref": ref_http_parse,
        "examples": [
            ["GET /search?q=cs&page=2 HTTP/1.1\r\nHost: example.com\r\nAccept: */*\r\n\r\n"],
            ["POST /users HTTP/1.1\r\nHost: example.com:8080\r\nContent-Length: 9\r\n\r\nname=kim\n"],
            ["FETCH / HTTP/1.1\r\nHost: example.com\r\n\r\n"],
        ],
        "hidden": hidden_http_parse,
        "description": """
<h3>문제 설명</h3>
<p>브라우저가 서버에 보내는 HTTP 요청은 사실 정해진 형식의 글자 덩어리입니다. 첫 줄(시작 줄)에 무엇을 어디에 요청하는지, 그 아래 줄들(헤더)에 부가 정보, 빈 줄 하나 뒤에 본문이 옵니다. 서버가 하는 것처럼 요청 메시지를 읽어 칸별로 나눠 봅시다.</p>
<p>요청 메시지 전체 <code>raw</code>가 주어집니다. 다음 규칙으로 읽습니다.</p>
<ul>
  <li>줄은 <code>\\r\\n</code>으로 나뉩니다. 헤더와 본문 사이에는 빈 줄이 있습니다. 즉 <b>처음 나오는</b> <code>\\r\\n\\r\\n</code> 앞이 시작 줄과 헤더, 뒤가 본문입니다. <code>\\r\\n\\r\\n</code>이 없으면 형식이 틀린 메시지입니다.</li>
  <li>시작 줄은 빈칸 하나로 나뉜 정확히 세 토막(메서드, 대상, 버전)이어야 합니다. 메서드는 <code>GET</code>·<code>POST</code>·<code>PUT</code>·<code>PATCH</code>·<code>DELETE</code>·<code>HEAD</code>·<code>OPTIONS</code> 가운데 하나(대문자), 대상은 <code>/</code>로 시작, 버전은 <code>HTTP/</code>로 시작해야 합니다.</li>
  <li>대상을 첫 <code>?</code>에서 path와 쿼리 문자열로 나눕니다. 쿼리 문자열은 <code>&amp;</code>로 나누고, 조각마다 첫 <code>=</code>에서 이름과 값으로 나눕니다. <code>=</code>이 없으면 값은 빈 문자열이고, 빈 조각은 건너뜁니다. 같은 이름이 또 나오면 뒤의 값이 남습니다.</li>
  <li>헤더 줄은 첫 <code>:</code>에서 이름과 값으로 나눕니다. 이름은 소문자로 바꾸고, 값은 앞뒤 공백을 뗍니다. 같은 이름이 또 나오면 뒤의 값이 남습니다. <code>:</code>이 없거나, 이름이 비었거나, 이름의 앞뒤에 공백이 있으면 형식이 틀린 메시지입니다. 헤더가 하나도 없어도 됩니다.</li>
  <li><code>Content-Length</code> 헤더가 있으면 그 값은 숫자(0~9)로만 이루어져야 하고 본문의 글자 수와 같아야 합니다. 아니면 형식이 틀린 메시지입니다.</li>
  <li>본문은 빈 줄 뒤의 나머지 전부입니다(없으면 빈 문자열).</li>
</ul>
<p>다음 키를 가진 딕셔너리를 return 하도록 solution 함수를 완성해주세요. 형식이 틀린 메시지면 문자열 <code>"400"</code>을 return 합니다.</p>
<ul>
  <li><code>"method"</code>, <code>"path"</code>, <code>"version"</code>, <code>"body"</code>: 문자열</li>
  <li><code>"query"</code>: 쿼리 이름 → 값의 딕셔너리(쿼리 문자열이 없으면 빈 딕셔너리)</li>
  <li><code>"headers"</code>: 소문자 헤더 이름 → 값의 딕셔너리</li>
</ul>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>raw</code>의 길이 ≤ 10,000</li>
  <li>입출력 예의 <code>\\r\\n</code>은 두 글자(캐리지 리턴, 줄바꿈)이고 <code>\\n</code>은 줄바꿈 한 글자입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>대상 <code>/search?q=cs&amp;page=2</code>를 path <code>/search</code>와 쿼리 q = cs, page = 2로 나눕니다. 헤더 이름은 소문자로 바꿉니다. 빈 줄 뒤에 아무것도 없어 본문은 빈 문자열입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>Host 값의 <code>example.com:8080</code>은 첫 <code>:</code>에서만 나누므로 포트까지 그대로 남습니다. 본문 <code>name=kim\\n</code>은 9글자로 Content-Length와 같습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>FETCH는 허용된 메서드가 아니므로 "400"입니다.</p>
""",
    },
    {
        "id": "cs-session-store",
        "title": "세션 저장소",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["ttl", "events"],
        "template": _tpl(["ttl", "events"], "세션 ID마다 사용자와 마지막 사용 시각을 기억해 보세요."),
        "ref": ref_session_store,
        "examples": [
            [10, [[0, "login", "kim"], [5, "request", "s1"], [14, "request", "s1"], [24, "request", "s1"], [25, "login", "kim"]]],
            [5, [[0, "login", "lee"], [1, "login", "park"], [3, "logout", "s1"], [3, "request", "s1"], [4, "request", "s9"], [6, "logout", "s2"]]],
        ],
        "hidden": hidden_session_store,
        "description": """
<h3>문제 설명</h3>
<p>HTTP는 요청마다 따로 처리되어, 서버는 방금 요청한 사람이 아까 로그인한 사람인지 스스로 기억하지 못합니다. 그래서 로그인하면 서버가 세션을 만들어 ID를 건네고, 이후 요청에 그 ID가 실려 오면 누구인지 알아봅니다. 오래 쓰지 않은 세션은 만료시킵니다. 서버의 세션 저장소를 만들어 봅시다.</p>
<p>세션 유지 시간 <code>ttl</code>과 사건 목록 <code>events</code>가 주어집니다. 각 사건은 <code>[시각, 종류, 값]</code>이고, 시각은 줄어들지 않습니다.</p>
<ul>
  <li><code>"login"</code>(값은 사용자 이름): 새 세션 ID를 <code>"s1"</code>, <code>"s2"</code>, … 순서로 발급해 그 ID를 기록합니다. 같은 사용자가 다시 로그인해도 새 세션을 만들고, 예전 세션은 그대로 둡니다.</li>
  <li>세션은 <b>마지막으로 쓰인 시각 + ttl</b>이 되는 순간 만료됩니다. 즉 현재 시각 ≥ 마지막 사용 시각 + ttl이면 만료된 세션입니다. 로그인한 시각이 첫 사용 시각입니다.</li>
  <li><code>"request"</code>(값은 세션 ID): 세션이 살아 있으면 사용자 이름을 기록하고 마지막 사용 시각을 지금으로 고칩니다(만료가 미뤄집니다). 없는 ID이거나 만료되었으면 <code>"401"</code>을 기록합니다. 만료된 세션은 요청을 받아도 되살아나지 않습니다.</li>
  <li><code>"logout"</code>(값은 세션 ID): 살아 있는 세션이면 지우고 <code>True</code>, 아니면 <code>False</code>를 기록합니다.</li>
</ul>
<p><code>[results, alive]</code>를 return 하도록 solution 함수를 완성해주세요. <code>results</code>는 사건마다의 기록, <code>alive</code>는 마지막 사건의 시각에 살아 있는 세션 ID를 발급 순서로 담은 리스트입니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>events</code>의 길이 ≤ 100,000</li>
  <li>1 ≤ <code>ttl</code> ≤ 1,000,000, 시각은 0 이상 1,000,000,000 이하의 정수입니다.</li>
  <li>사용자 이름은 영문 소문자입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>kim의 세션 s1은 0에 만들어져 5와 14의 요청으로 만료가 24까지 미뤄집니다. 24의 요청은 14 + 10 = 24에 닿았으므로 만료되어 "401"입니다. 25에 다시 로그인하면 s2가 발급되고, 마지막 시각 25에 살아 있는 세션은 s2뿐입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>s1은 로그아웃했으니 그 뒤의 요청은 "401", s9는 없는 세션이라 "401"입니다. s2는 1에 만들어져 6에 만료되므로 6의 로그아웃은 False입니다.</p>
""",
    },
]
