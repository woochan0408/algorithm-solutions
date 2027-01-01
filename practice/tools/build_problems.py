"""
문제 JSON 생성기.

새 문제를 추가하려면 PROBLEMS에 항목 하나를 추가하고 실행한다.
    python3 tools/build_problems.py

- ref: 정답 함수. 숨은 테스트의 기대값을 이걸로 계산한다.
- examples: 문제에 보이는 입출력 예 (args 리스트)
- checks: 직접 계산한 예제 정답 목록 (선택)
- hidden: 숨은 테스트 입력을 만드는 함수 (args 리스트들을 반환)
"""
import json
import random
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "problems"
random.seed(20261202)


# ---------- 1. 눈 치우기 로봇 ----------
def ref_snow(board, commands):
    n, m = len(board), len(board[0])
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    r = c = d = 0
    visited = {(0, 0)}
    total = int(board[0][0])
    for ch in commands:
        if ch == "L":
            d = (d - 1) % 4
        elif ch == "R":
            d = (d + 1) % 4
        else:
            nr, nc = r + directions[d][0], c + directions[d][1]
            if 0 <= nr < n and 0 <= nc < m and board[nr][nc] != "#":
                r, c = nr, nc
                if (r, c) not in visited:
                    visited.add((r, c))
                    total += int(board[r][c])
            else:
                d = (d + 1) % 4
    return total


def hidden_snow():
    cases = [[["7"], "F"], [["0"], "LLLL"], [["5#", "#9"], "FFFF"], [["123"], "FFFFRRF"]]
    for _ in range(25):
        n, m = random.randint(1, 8), random.randint(1, 8)
        rows = ["".join(random.choice("0123456789#") for _ in range(m)) for _ in range(n)]
        rows[0] = str(random.randint(0, 9)) + rows[0][1:]
        cmd = "".join(random.choice("FFFLR") for _ in range(random.randint(1, 60)))
        cases.append([rows, cmd])
    rows = ["".join(random.choice("0123456789" * 3 + "#") for _ in range(50)) for _ in range(50)]
    rows[0] = "9" + rows[0][1:]
    cases.append([rows, "".join(random.choice("FFFFLR") for _ in range(1000))])
    return cases


# ---------- 2. 징검다리 건너기 ----------
def ref_stones(stones):
    n = len(stones)
    neg = float("-inf")
    one = [neg] * n  # 1칸 점프로 도착(또는 시작)
    two = [neg] * n  # 2칸 점프로 도착
    one[0] = stones[0]
    for i in range(1, n):
        one[i] = max(one[i - 1], two[i - 1]) + stones[i]
        if i >= 2:
            two[i] = one[i - 2] + stones[i]
    return max(one[-1], two[-1])


def hidden_stones():
    cases = [[[5]], [[-3]], [[1, -1]], [[-5, -5, -5]], [[0, 0, 0, 0]], [[10, -100, -100, -100, 10]]]
    for _ in range(20):
        n = random.randint(1, 30)
        cases.append([[random.randint(-20, 20) for _ in range(n)]])
    cases.append([[random.randint(-10000, 10000) for _ in range(100000)]])
    cases.append([[-10000] * 100000])
    return cases


# ---------- 3. 지각 직전의 횡단보도 ----------
def ref_crosswalk(board):
    n, m = len(board), len(board[0])
    for i in range(n):
        for j in range(m):
            if board[i][j] == "S":
                s = (i, j)
    dist = [[[-1, -1] for _ in range(m)] for _ in range(n)]
    dist[s[0]][s[1]][0] = 0
    dq = deque([(s[0], s[1], 0)])
    while dq:
        r, c, p = dq.popleft()
        t = dist[r][c][p]
        if board[r][c] == "E":
            return t
        for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc, np_ = r + dr, c + dc, (t + 1) % 2
            if 0 <= nr < n and 0 <= nc < m and board[nr][nc] != "#":
                if board[nr][nc] == "C" and np_ == 1:
                    continue
                if dist[nr][nc][np_] == -1:
                    dist[nr][nc][np_] = t + 1
                    dq.append((nr, nc, np_))
    return -1


def rand_grid(n, m, wall=0.2, cross=0.2):
    g = [[random.choices(".#C", [1 - wall - cross, wall, cross])[0] for _ in range(m)] for _ in range(n)]
    cells = random.sample([(i, j) for i in range(n) for j in range(m)], 2)
    g[cells[0][0]][cells[0][1]] = "S"
    g[cells[1][0]][cells[1][1]] = "E"
    return ["".join(r) for r in g]


def hidden_crosswalk():
    cases = [[["SE"]], [["S#E"]], [["SCE"]], [["S", "C", "C", "E"]], [["SC", "CE"]]]
    for _ in range(25):
        cases.append([rand_grid(random.randint(1, 8), random.randint(2, 8))])
    big = rand_grid(300, 300, wall=0.15, cross=0.25)
    cases.append([big])
    return cases


# ---------- 4. 야근 분배 ----------
def ref_overtime(tasks, k):
    lo, hi = max(tasks), sum(tasks)
    while lo < hi:
        mid = (lo + hi) // 2
        cnt, cur = 1, 0
        for t in tasks:
            if cur + t > mid:
                cnt += 1
                cur = t
            else:
                cur += t
        if cnt <= k:
            hi = mid
        else:
            lo = mid + 1
    return lo


def hidden_overtime():
    cases = [[[5], 1], [[1, 1, 1], 1], [[1, 1, 1], 3], [[10, 1, 1, 1], 2], [[1, 2, 3, 4, 5], 5]]
    for _ in range(20):
        n = random.randint(1, 30)
        arr = [random.randint(1, 50) for _ in range(n)]
        cases.append([arr, random.randint(1, n)])
    arr = [random.randint(1, 10000) for _ in range(100000)]
    cases.append([arr, 37])
    cases.append([[10000] * 100000, 1])
    return cases


# ---------- 5. 길냥이의 귀가 본능 ----------
def _cat(board, k, any_dir):
    """any_dir=False: 진행 방향으로만 점프(출발 직후는 아무 방향). True: 꺾으면서도 점프(꺾는 비용 추가)."""
    import heapq
    n = len(board)
    D = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    dist = {}
    pq = [(0, 0, 0, -1, 0)]
    while pq:
        c, r, x, d, used = heapq.heappop(pq)
        if dist.get((r, x, d, used), 10**18) < c:
            continue
        if (r, x) == (n - 1, n - 1):
            return c
        for nd, (dr, dc) in enumerate(D):
            turn = 500 if d != -1 and nd != d else 0
            nr, nc = r + dr, x + dc
            if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == 0 and c + 100 + turn < dist.get((nr, nc, nd, used), 10**18):
                dist[(nr, nc, nd, used)] = c + 100 + turn
                heapq.heappush(pq, (c + 100 + turn, nr, nc, nd, used))
            if used < k and (any_dir or d == -1 or nd == d):
                nr, nc = r + 2 * dr, x + 2 * dc
                cost = c + 1200 + (turn if any_dir else 0)
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == 0 and cost < dist.get((nr, nc, nd, used + 1), 10**18):
                    dist[(nr, nc, nd, used + 1)] = cost
                    heapq.heappush(pq, (cost, nr, nc, nd, used + 1))
    return -1


def ref_cat(board, k):
    return _cat(board, k, False)


def hidden_cat():
    """문제 글이 '꺾으면서 점프'를 따로 정하지 않아, 두 해석의 답이 같은 입력만 숨은 테스트로 쓴다."""
    cases = [
        [[[0, 0, 0], [1, 1, 0], [0, 0, 0]], 0],
        [[[0, 1, 0], [1, 1, 0], [0, 0, 0]], 1],
        [[[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], 5],
    ]
    cases = [c for c in cases if _cat(c[0], c[1], False) == _cat(c[0], c[1], True) != -1]
    sizes = [3, 4, 5, 5, 6, 7, 8, 10, 12, 15, 18, 20, 22, 25, 25, 25, 25]
    while len(cases) < 30:
        n = random.choice(sizes)
        k = random.randint(0, 5)
        wall = random.choice([0.15, 0.25, 0.35, 0.45])
        g = [[1 if random.random() < wall else 0 for _ in range(n)] for _ in range(n)]
        g[0][0] = g[n - 1][n - 1] = 0
        a = _cat(g, k, False)
        if a != -1 and a == _cat(g, k, True):
            cases.append([g, k])
    return cases


PROBLEMS = [
    {
        "id": "snow-robot",
        "title": "눈 치우기 로봇",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["board", "commands"],
        "template": "def solution(board, commands):\n    answer = 0\n    return answer\n",
        "ref": ref_snow,
        "examples": [
            [["352", "1#4", "908"], "FFRFFRFF"],
            [["352", "1#4", "908"], "FFFF"],
            [["10", "#9"], "FLFRF"],
        ],
        "hidden": hidden_snow,
        "description": """
<h3>문제 설명</h3>
<p>밤새 눈이 내린 주차장을 로봇이 치우려고 합니다. 주차장은 격자 모양이고, <code>board</code>의 각 칸은 다음 중 하나입니다.</p>
<ul>
  <li><code>'0'</code> ~ <code>'9'</code>: 그 칸에 쌓인 눈의 양</li>
  <li><code>'#'</code>: 기둥. 로봇이 들어갈 수 없습니다.</li>
</ul>
<p>로봇은 왼쪽 위 칸 <code>(0, 0)</code>에서 <b>오른쪽(동쪽)</b>을 바라보며 시작하고, 시작 칸의 눈을 바로 치웁니다. 이후 <code>commands</code>의 명령을 앞에서부터 하나씩 수행합니다.</p>
<ul>
  <li><code>'F'</code>: 바라보는 방향으로 한 칸 이동합니다.</li>
  <li><code>'L'</code>: 제자리에서 왼쪽으로 90도 돕니다.</li>
  <li><code>'R'</code>: 제자리에서 오른쪽으로 90도 돕니다.</li>
</ul>
<p class="callout"><code>'F'</code>를 수행할 때 앞 칸이 격자 밖이거나 기둥이면, 로봇은 이동하지 않고 <b>오른쪽으로 90도 돕니다.</b></p>
<p>로봇은 어떤 칸에 처음 들어가면 그 칸의 눈을 모두 치웁니다. 이미 치운 칸에 다시 들어가면 치울 눈이 없습니다. 모든 명령을 수행한 뒤 로봇이 치운 눈의 총량을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>board</code>의 세로 길이, 가로 길이 ≤ 50</li>
  <li><code>board</code>의 모든 행은 길이가 같습니다.</li>
  <li><code>board[0][0]</code>은 <code>'#'</code>이 아닙니다.</li>
  <li>1 ≤ <code>commands</code>의 길이 ≤ 1,000</li>
  <li><code>commands</code>는 <code>'F'</code>, <code>'L'</code>, <code>'R'</code>로만 이루어져 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #2</b></p>
<p>시작 칸에서 3을 치우고, 오른쪽으로 두 칸 가며 5와 2를 치웁니다. 세 번째 <code>'F'</code>에서는 앞이 격자 밖이라 이동하지 않고 오른쪽으로 돌아 아래를 바라봅니다. 마지막 <code>'F'</code>로 한 칸 내려가 4를 치웁니다. 3 + 5 + 2 + 4 = 14입니다.</p>
""",
    },
    {
        "id": "stepping-stones",
        "title": "징검다리 건너기",
        "type": "DP",
        "level": "Lv. 2",
        "params": ["stones"],
        "template": "def solution(stones):\n    answer = 0\n    return answer\n",
        "ref": ref_stones,
        "examples": [[[3, -5, 4, -2, 6]], [[5, -1, -1, -1, 5]], [[2, -10, -10, 3]]],
        "hidden": hidden_stones,
        "description": """
<h3>문제 설명</h3>
<p>개울에 징검다리 돌이 한 줄로 놓여 있고, 각 돌에는 점수가 적혀 있습니다. 점수는 음수일 수도 있습니다. <code>stones[i]</code>는 i번째 돌의 점수입니다.</p>
<p>당신은 0번 돌 위에서 시작하고, 0번 돌의 점수를 얻습니다. 한 번에 <b>1칸 또는 2칸</b> 앞의 돌로 뛸 수 있으며, 밟은 돌의 점수를 얻습니다. 반드시 마지막 돌에 도착해야 합니다.</p>
<p class="callout">2칸 점프는 힘이 많이 들어서 <b>2칸 점프를 연속으로 두 번 할 수는 없습니다.</b> 2칸을 뛰었다면 다음 점프는 반드시 1칸이어야 합니다.</p>
<p>마지막 돌에 도착했을 때 얻을 수 있는 점수 합의 최댓값을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>stones</code>의 길이 ≤ 100,000</li>
  <li>-10,000 ≤ <code>stones[i]</code> ≤ 10,000</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>0번(3) → 2칸 → 2번(4) → 1칸 → 3번(-2) → 1칸 → 4번(6)으로 가면 3 + 4 - 2 + 6 = 11입니다. 2번에서 4번으로 바로 2칸을 뛰면 -2를 피할 수 있지만, 직전에도 2칸을 뛰었기 때문에 그렇게 할 수 없습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>0번(5) → 2칸 → 2번(-1) → 1칸 → 3번(-1) → 2칸 → 4번(5)으로 가면 8입니다. -1을 하나도 밟지 않는 방법은 없습니다.</p>
""",
    },
    {
        "id": "crosswalk",
        "title": "지각 직전의 횡단보도",
        "type": "BFS",
        "level": "Lv. 3",
        "params": ["board"],
        "template": "def solution(board):\n    answer = -1\n    return answer\n",
        "ref": ref_crosswalk,
        "examples": [[["SC.E"]], [["SCCE"]], [["S.CC.", ".#.#.", "...CE"]]],
        "hidden": hidden_crosswalk,
        "description": """
<h3>문제 설명</h3>
<p>우찬이는 출근길에 늦었습니다. 지도 <code>board</code>는 격자 모양이고, 각 칸은 다음 중 하나입니다.</p>
<ul>
  <li><code>'S'</code>: 출발점. 시각 0에 여기 있습니다.</li>
  <li><code>'E'</code>: 회사</li>
  <li><code>'.'</code>: 길</li>
  <li><code>'#'</code>: 건물. 들어갈 수 없습니다.</li>
  <li><code>'C'</code>: 횡단보도</li>
</ul>
<p>매 초마다 우찬이는 <b>상하좌우 한 칸으로 이동하거나, 제자리에서 1초 기다릴 수 있습니다.</b> 격자 밖으로는 나갈 수 없습니다.</p>
<p class="callout">횡단보도는 신호등 때문에 <b>시각이 짝수일 때만</b> 그 칸 위에 있을 수 있습니다. 홀수 시각에 횡단보도 칸에 들어가거나 머물러 있으면 안 됩니다.</p>
<p>회사에 도착하는 가장 빠른 시각을 return 하도록 solution 함수를 완성해주세요. 도착할 수 없으면 -1을 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>board</code>의 세로 길이, 가로 길이 ≤ 1,000</li>
  <li><code>board</code>의 모든 행은 길이가 같습니다.</li>
  <li><code>'S'</code>와 <code>'E'</code>는 정확히 하나씩 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>바로 오른쪽으로 가면 시각 1(홀수)에 횡단보도에 서게 되어 안 됩니다. 출발점에서 1초 기다린 뒤 시각 2에 횡단보도, 시각 3에 길, 시각 4에 회사에 도착합니다.</p>
<p><b>입출력 예 #2</b></p>
<p>왜 도착할 수 없는지 직접 생각해 보세요.</p>
""",
    },
    {
        "id": "overtime",
        "title": "야근 분배",
        "type": "이분탐색",
        "level": "Lv. 3",
        "params": ["tasks", "k"],
        "template": "def solution(tasks, k):\n    answer = 0\n    return answer\n",
        "ref": ref_overtime,
        "examples": [[[7, 2, 5, 10, 8], 2], [[1, 2, 3, 4, 5], 2], [[4, 4, 4, 4], 4]],
        "hidden": hidden_overtime,
        "description": """
<h3>문제 설명</h3>
<p>팀장인 당신은 오늘 처리해야 할 업무 목록을 받았습니다. <code>tasks[i]</code>는 i번째 업무에 걸리는 시간이고, 업무는 <b>주어진 순서대로</b> 처리해야 합니다.</p>
<p>팀원 <code>k</code>명에게 업무를 나눠 주려고 합니다. 각 팀원은 목록에서 <b>연속된 업무 묶음</b>을 맡습니다. 예를 들어 첫 번째 팀원이 0~2번, 두 번째 팀원이 3~4번을 맡는 식이며, 순서를 바꾸거나 건너뛸 수 없습니다. 업무를 하나도 맡지 않는 팀원이 있어도 됩니다.</p>
<p>모두가 일찍 퇴근할 수 있도록, <b>가장 오래 일하는 팀원의 업무 시간</b>을 최소로 만들려고 합니다. 그 최솟값을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>1 ≤ <code>tasks</code>의 길이 ≤ 100,000</li>
  <li>1 ≤ <code>tasks[i]</code> ≤ 10,000</li>
  <li>1 ≤ <code>k</code> ≤ <code>tasks</code>의 길이</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>[7, 2, 5] / [10, 8]로 나누면 두 팀원의 업무 시간은 14와 18이고, 가장 오래 일하는 팀원은 18시간 일합니다. 이보다 작게 만드는 방법은 없습니다.</p>
""",
    },
    {
        "id": "stray-cat",
        "title": "길냥이의 귀가 본능",
        "type": "최단경로",
        "level": "Lv. 3",
        "params": ["board", "k"],
        "template": "def solution(board, k):\n    answer = 0\n    return answer\n",
        "ref": ref_cat,
        "examples": [
            [[[0, 0, 0], [0, 0, 0], [0, 0, 0]], 1],
            [[[0, 0, 0, 0, 0], [1, 1, 1, 1, 0], [0, 0, 0, 0, 0], [0, 1, 1, 1, 1], [0, 0, 0, 0, 0]], 1],
            [[[0, 0, 0, 0, 0], [1, 1, 1, 1, 0], [0, 0, 0, 0, 0], [0, 1, 1, 1, 1], [0, 0, 0, 0, 0]], 0],
        ],
        "hidden": hidden_cat,
        "description": """
<h3>문제 설명</h3>
<p>길고양이 <code>나비</code>는 오늘도 동네를 돌아다니다가 해가 지기 전에 집으로 돌아가려 한다. 나비가 사는 동네는 <code>N × N</code> 크기의 정사각형 격자 <code>board</code>로 이루어져 있으며, 각 칸은 <code>0</code>(지나갈 수 있는 길) 또는 <code>1</code>(담장이나 건물이 있어서 지나갈 수 없는 곳)로 표시되어 있다.</p>
<p>나비는 좌측 상단 <code>(0, 0)</code>에서 출발하여 우측 하단 <code>(N-1, N-1)</code>에 있는 집까지 돌아가야 한다. 나비는 상, 하, 좌, 우로 인접한 빈 칸으로만 이동할 수 있다.</p>
<p>고양이에게도 체력이 필요하다:</p>
<ul>
  <li>인접한 칸으로 한 칸 이동할 때마다 체력 <b>100</b>이 소모된다.</li>
  <li>이전 이동 방향과 <b>다른 방향으로 꺾어서</b> 이동하면, 급격한 방향 전환으로 체력 <b>500</b>이 <b>추가로</b> 소모된다.</li>
</ul>
<p class="callout">그런데 나비에게는 비장의 무기가 있다. 바로 <b>고양이 점프</b>! 나비는 현재 이동 방향으로 <b>2칸 앞</b>이 빈 칸이면, 중간 칸의 담장을 뛰어넘어 바로 2칸 앞으로 착지할 수 있다. (중간 칸이 벽이든 빈 칸이든 상관없다.) 단, 점프 시에는 체력 <b>1200</b>이 소모된다.</p>
<p>나비는 이 점프를 최대 <code>k</code>번까지 사용할 수 있다. 나비가 집까지 돌아가는 데 필요한 <b>최소 체력</b>을 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>3 ≤ <code>board</code>의 한 변의 길이 N ≤ 25</li>
  <li><code>board</code>의 각 칸은 <code>0</code> 또는 <code>1</code>입니다.</li>
  <li>0 ≤ <code>k</code> ≤ 5</li>
  <li><code>(0, 0)</code>과 <code>(N-1, N-1)</code>의 값은 항상 <code>0</code>입니다.</li>
  <li>출발점에서 도착점까지 항상 도달할 수 있는 입력만 주어집니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>3×3 격자에 담장이 없다. 나비가 <code>(0,0) → (0,1) → (0,2) → (1,2) → (2,2)</code>로 이동하면 이동 4칸(400) + 방향 전환 1번(500) = <b>900</b>이 최소이다. 점프를 쓸 필요가 없다.</p>
<p><b>입출력 예 #2</b></p>
<p>담장이 가로로 길게 놓여 있어 일반 이동으로만 가면 크게 우회해야 한다. 하지만 점프를 1번 사용하면 담장을 뛰어넘어 우회를 줄일 수 있어 최소 체력이 <b>2300</b>이 된다.</p>
<p><b>입출력 예 #3</b></p>
<p>입출력 예 #2와 같은 격자이지만 k = 0이라 점프를 사용할 수 없다. 담장을 모두 돌아서 가야 하므로 최소 체력이 <b>3600</b>이다.</p>
""",
    },
]



# ====================================================================
# 반도체·공장자동화 코드 문제 (semi-*)
# 기존 문제의 숨은 테스트가 바뀌지 않도록 전역 random 대신 문제마다 따로 만든 Random을 쓰고,
# PROBLEMS 맨 끝에 덧붙인다.
# ====================================================================
import struct
from datetime import datetime, timedelta


def _hhmm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _fmt_hhmm(x):
    return "%02d:%02d" % (x // 60, x % 60)


def _near_half(x, digits=4):
    """반올림 경계(…5)에 너무 가까운 값인지. 풀이마다 계산 순서가 달라 반올림이 갈릴 수 있는 입력을 거른다."""
    if x is None:
        return False
    f = (abs(x) * 10 ** digits) % 1
    return abs(f - 0.5) < 1e-6


# ---------- semi 1. HSMS 메시지 헤더 해석 ----------
_STYPE_NAMES = {0: "Data", 1: "Select.req", 2: "Select.rsp", 3: "Deselect.req", 4: "Deselect.rsp",
                5: "Linktest.req", 6: "Linktest.rsp", 7: "Reject.req", 9: "Separate.req"}


def ref_hsms_header(message):
    data = bytes.fromhex(message)
    if len(data) < 14:
        return "ERROR"
    length = int.from_bytes(data[0:4], "big")
    if length != len(data) - 4:
        return "ERROR"
    if data[8] != 0:
        return "ERROR"
    return {
        "length": length,
        "session_id": int.from_bytes(data[4:6], "big"),
        "w": data[6] >= 0x80,
        "stream": data[6] & 0x7F,
        "function": data[7],
        "ptype": data[8],
        "stype": data[9],
        "stype_name": _STYPE_NAMES.get(data[9], "Unknown"),
        "system": int.from_bytes(data[10:14], "big"),
        "data": data[14:].hex().upper(),
    }


def _hsms_msg(session, wbit, stream, function, stype, system, body=b"", ptype=0, length=None):
    head = session.to_bytes(2, "big") + bytes([(0x80 if wbit else 0) | stream, function, ptype, stype]) + system.to_bytes(4, "big")
    n = len(head) + len(body) if length is None else length
    return (n.to_bytes(4, "big") + head + body).hex().upper()


def hidden_hsms_header():
    rng = random.Random(9101)
    m = _hsms_msg
    cases = [
        [""],                                                   # 빈 입력
        ["0000000AFFFF00000005000000"],                         # 13바이트
        [m(0xFFFF, False, 0, 0, 1, 1)],                         # Select.req
        [m(0xFFFF, False, 0, 0, 2, 1)],                         # Select.rsp
        [m(0xFFFF, False, 0, 0, 6, 0xFFFFFFFF)],               # Linktest.rsp, System Bytes 최댓값
        [m(0xFFFF, False, 0, 0, 9, 3)],                         # Separate.req
        [m(0xFFFF, False, 0, 0, 8, 3)],                         # 정의되지 않은 SType 8
        [m(0xFFFF, False, 0, 0, 255, 3)],                       # 정의되지 않은 SType 255
        [m(1, True, 1, 1, 0, 2)],                               # S1F1 W, 본문 없음
        [m(1, False, 1, 1, 0, 2)],                              # 0x01: W비트만 다름
        [m(1, False, 1, 2, 0, 2, bytes.fromhex("0100"))],     # S1F2
        [m(0, True, 6, 11, 0, 0x01020304, bytes.fromhex("010341044C4F5431"))],
        [m(0x1234, True, 127, 255, 0, 77, b"\x00")],            # 스트림 최댓값 127
        [m(1, True, 1, 13, 0, 1, b"", ptype=1)],                # PType 1
        [m(1, True, 1, 13, 7, 1, b"", ptype=0x80)],
        [m(1, True, 1, 13, 0, 1, b"\x01\x00", length=10)],      # 길이 필드가 작다
        [m(1, True, 1, 13, 0, 1, b"\x01\x00", length=14)],      # 길이 필드가 크다
        [m(1, True, 1, 13, 0, 1, b"\x01\x00", length=0)],
        [m(1, True, 1, 13, 0, 1, b"", length=0x0100000A)],      # 길이 필드 상위 바이트
        [m(0xFFFF, False, 0, 0, 7, 0x80000000, b"")],
        [m(0x8001, True, 5, 1, 0, 0x00ABCDEF, bytes(range(0, 200)))],
    ]
    for _ in range(6):
        body = bytes(rng.randrange(256) for _ in range(rng.randint(0, 20)))
        cases.append([m(rng.randrange(65536), rng.random() < 0.5, rng.randint(1, 20), rng.randint(0, 40), 0,
                        rng.randrange(2 ** 32), body)])
    cases.append([m(7, True, 6, 11, 0, 4242, bytes(rng.randrange(256) for _ in range(986)))])  # 최대 1000바이트
    return cases


# ---------- semi 2. SECS-II 아이템 디코딩 ----------
_SECS_FMT = {0o00: "L", 0o10: "B", 0o11: "BOOLEAN", 0o20: "A", 0o30: "I8", 0o31: "I1", 0o32: "I2", 0o34: "I4",
             0o40: "F8", 0o44: "F4", 0o50: "U8", 0o51: "U1", 0o52: "U2", 0o54: "U4"}
_SECS_CODE = {v: k for k, v in _SECS_FMT.items()}
_SECS_NUM = {"I8": (8, True), "I1": (1, True), "I2": (2, True), "I4": (4, True),
             "U8": (8, False), "U1": (1, False), "U2": (2, False), "U4": (4, False)}


def ref_secs_decode(message):
    data = bytes.fromhex(message)

    def item(i):
        if i >= len(data):
            raise ValueError
        fb = data[i]
        code, nlb = fb >> 2, fb & 3
        if nlb == 0 or code not in _SECS_FMT:
            raise ValueError
        if i + 1 + nlb > len(data):
            raise ValueError
        n = int.from_bytes(data[i + 1:i + 1 + nlb], "big")
        p = i + 1 + nlb
        t = _SECS_FMT[code]
        if t == "L":
            out = []
            for _ in range(n):
                sub, p = item(p)
                out.append(sub)
            return {"type": "L", "value": out}, p
        if p + n > len(data):
            raise ValueError
        raw = data[p:p + n]
        if t == "A":
            v = raw.decode("ascii")
        elif t == "B":
            v = list(raw)
        elif t == "BOOLEAN":
            v = [b != 0 for b in raw]
        elif t in ("F4", "F8"):
            sz = 4 if t == "F4" else 8
            if n % sz:
                raise ValueError
            v = [struct.unpack(">f" if sz == 4 else ">d", raw[k:k + sz])[0] for k in range(0, n, sz)]
        else:
            sz, signed = _SECS_NUM[t]
            if n % sz:
                raise ValueError
            v = [int.from_bytes(raw[k:k + sz], "big", signed=signed) for k in range(0, n, sz)]
        return {"type": t, "value": v}, p + n

    try:
        it, nxt = item(0)
    except ValueError:
        return "ERROR"
    return [it, nxt]


def _secs_enc(t, value, nlb=None):
    """테스트 입력을 만드는 인코더 (16진 문자열 아님, bytes)."""
    if t == "L":
        body = b"".join(value)
        n = len(value)
    elif t == "A":
        body = value.encode("ascii")
        n = len(body)
    elif t in ("B", "BOOLEAN"):
        body = bytes(value)
        n = len(body)
    elif t in ("F4", "F8"):
        body = b"".join(struct.pack(">f" if t == "F4" else ">d", x) for x in value)
        n = len(body)
    else:
        sz, signed = _SECS_NUM[t]
        body = b"".join(x.to_bytes(sz, "big", signed=signed) for x in value)
        n = len(body)
    if nlb is None:
        nlb = 1 if n < 256 else 2 if n < 65536 else 3
    return bytes([(_SECS_CODE[t] << 2) | nlb]) + n.to_bytes(nlb, "big") + body


def hidden_secs_decode():
    rng = random.Random(9102)
    e = _secs_enc
    H = lambda b: b.hex().upper()
    cases = [
        [""],                                                       # 빈 입력
        [H(e("L", []))],
        [H(e("A", ""))],                                            # 빈 ASCII
        [H(e("U4", []))],                                           # 빈 숫자 배열
        [H(e("A", "A" * 256))],                                     # 길이 바이트 2개
        [H(e("A", "LOT", nlb=2))],                                  # 짧아도 길이 바이트 2개로 쓸 수 있다
        [H(e("U1", [7], nlb=3))],                                   # 길이 바이트 3개
        [H(e("I1", [-1, 127, -128, 0]))],                           # 부호 있는 1바이트
        [H(e("U1", [255, 128, 0]))],
        [H(e("I2", [-2, 300]))],
        [H(e("I4", [-100000, 2147483647]))],
        [H(e("U4", [4294967295, 3]))],
        [H(e("I8", [-(2 ** 52), 9007199254740991]))],
        [H(e("F8", [-0.5, 1024.25]))],
        [H(e("F4", [2.5, -0.125, 0.0]))],
        [H(e("BOOLEAN", [1, 0, 255]))],
        [H(e("B", [0, 16, 255]))],
        [H(e("L", [e("L", [e("L", [e("U1", [1])]), e("L", [])]), e("A", "X")]))],     # 중첩 리스트
        [H(e("L", [e("U4", [5]), e("A", "AB")]) + b"\x01\x00")],     # 뒤에 바이트가 더 있어도 첫 아이템까지만
        ["4000"],                                                   # 길이 바이트 수 0
        ["45014A"],                                                 # 지원하지 않는 형식 코드(8진 21)
        ["B10300000A"],                                             # U4인데 3바이트
        ["4105414243"],                                             # 선언 길이 5, 실제 3
        ["42"],                                                     # 길이 바이트가 잘림
        ["4201"],
        [H(e("L", [e("U1", [1]), e("U1", [2])]))[:2] + "03" + H(e("L", [e("U1", [1]), e("U1", [2])]))[4:]],  # 리스트 원소 부족
        [H(e("L", [e("A", "OK"), bytes.fromhex("4000")]))],         # 안쪽 아이템이 잘못됨
    ]
    # 리스트 길이를 바이트 수로 착각하면 틀리는 입력: 원소 2개, 바이트로는 여러 개
    cases.append([H(e("L", [e("A", "WAFER-07"), e("U2", [25, 26, 27])]))])

    def rand_item(depth):
        t = rng.choice(["L", "A", "B", "BOOLEAN", "I1", "I2", "I4", "U1", "U2", "U4", "F4", "F8"] if depth < 3 else
                       ["A", "U1", "U4", "I2", "F4", "BOOLEAN"])
        if t == "L":
            return e("L", [rand_item(depth + 1) for _ in range(rng.randint(0, 4))])
        k = rng.randint(1, 3)
        if t == "A":
            return e("A", "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_ ") for _ in range(rng.randint(0, 10))))
        if t in ("B", "BOOLEAN"):
            return e(t, [rng.choice([0, 1, rng.randrange(256)]) for _ in range(k)])
        if t in ("F4", "F8"):
            return e(t, [rng.randint(-4000, 4000) / 8 for _ in range(k)])
        sz, signed = _SECS_NUM[t]
        lo, hi = (-(2 ** (8 * sz - 1)), 2 ** (8 * sz - 1) - 1) if signed else (0, 2 ** (8 * sz) - 1)
        return e(t, [rng.randint(lo, hi) for _ in range(k)])

    for _ in range(1):
        cases.append([H(rand_item(0))])
    # 최대 크기: 5,000바이트 안팎의 S6F11 비슷한 보고
    rpt = [e("L", [e("U4", [i]), e("A", "LOT-%04d" % i), e("F4", [i / 4]), e("BOOLEAN", [i % 2])]) for i in range(170)]
    cases.append([H(e("L", [e("U4", [1001]), e("L", rpt)]))])
    return cases


# ---------- semi 3. 랏별 공정 시간 ----------
def ref_lot_times(events):
    opened = {}
    done, anomalies = [], []
    for ev in sorted(events, key=lambda x: x["time"]):
        key = (ev["lot"], ev["eqp"])
        if ev["event"] == "PROCESS_START":
            if key in opened:
                if opened[key] == ev["time"]:
                    continue
                anomalies.append({"time": ev["time"], "lot": ev["lot"], "eqp": ev["eqp"], "type": "RESTART"})
            opened[key] = ev["time"]
        else:
            if key not in opened:
                anomalies.append({"time": ev["time"], "lot": ev["lot"], "eqp": ev["eqp"], "type": "NO_START"})
                continue
            start = opened.pop(key)
            sec = (datetime.fromisoformat(ev["time"]) - datetime.fromisoformat(start)).total_seconds()
            done.append({"lot": ev["lot"], "eqp": ev["eqp"], "start": start, "end": ev["time"], "minutes": round(sec / 60, 1)})
    done.sort(key=lambda d: (d["start"], d["lot"], d["eqp"]))
    still = sorted(({"lot": k[0], "eqp": k[1], "start": v} for k, v in opened.items()),
                   key=lambda d: (d["start"], d["lot"], d["eqp"]))
    return {"done": done, "open": still, "anomalies": anomalies}


def _ev(t, eqp, kind, lot, day="2026-12-01"):
    if "T" not in t:
        t = day + "T" + (t if t.count(":") == 2 else t + ":00")
    return {"time": t, "eqp": eqp, "event": "PROCESS_" + kind, "lot": lot}


def hidden_lot_times():
    rng = random.Random(9103)
    E = _ev
    cases = [
        [[]],                                                                       # 빈 입력
        [[E("09:00", "WB-01", "START", "LOT-A")]],                                  # START 하나
        [[E("09:00", "WB-01", "END", "LOT-A")]],                                    # START 없는 END
        [[E("09:42", "WB-01", "END", "LOT-A"), E("09:00", "WB-01", "START", "LOT-A")]],   # 시간 역순으로 들어옴
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:00", "WB-01", "START", "LOT-A"), E("09:30", "WB-01", "END", "LOT-A")]],  # 같은 시각 START 중복
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:10", "WB-01", "START", "LOT-A"), E("09:30", "WB-01", "END", "LOT-A")]],  # 다른 시각 START
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:50", "WB-01", "END", "LOT-A"),
          E("10:00", "WB-02", "START", "LOT-A"), E("10:20", "WB-02", "END", "LOT-A")]],    # 같은 랏, 다른 설비 차례로
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:05", "WB-02", "START", "LOT-A"),
          E("09:30", "WB-02", "END", "LOT-A"), E("09:40", "WB-01", "END", "LOT-A")]],      # 같은 랏이 두 설비에 동시에
        [[E("23:50", "DA-03", "START", "LOT-N", "2026-12-01"), E("00:20", "DA-03", "END", "LOT-N", "2026-12-02")]],  # 자정 넘김
        [[E("2026-12-31T23:59:30", "MD-01", "START", "LOT-Y"), E("2027-01-01T00:00:36", "MD-01", "END", "LOT-Y")]],  # 해 넘김, 초 단위
        [[E("09:00:00", "WB-01", "START", "LOT-A"), E("09:00:00", "WB-01", "END", "LOT-A")]],    # 0분
        [[E("09:00", "WB-01", "END", "LOT-A"), E("09:00", "WB-01", "START", "LOT-A")]],          # 같은 시각, END가 먼저 들어옴
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:10", "WB-01", "END", "LOT-A"), E("09:20", "WB-01", "END", "LOT-A")]],  # END 두 번
        [[E("09:00", "WB-02", "START", "LOT-B"), E("09:00", "WB-01", "START", "LOT-C"), E("09:00", "WB-01", "START", "LOT-A"),
          E("09:30", "WB-01", "END", "LOT-C"), E("09:30", "WB-02", "END", "LOT-B"), E("09:31", "WB-01", "END", "LOT-A")]],  # 시작 시각 같을 때 정렬
        [[E("09:00", "WB-01", "START", "LOT-A"), E("09:05", "WB-01", "START", "LOT-A"), E("09:05", "WB-01", "START", "LOT-A"),
          E("09:07", "WB-01", "START", "LOT-A")]],                                                  # 끝나지 않은 채 다시 시작 여러 번
    ]
    lots = ["LOT-%s" % c for c in "ABCDEFGH"]
    eqps = ["WB-01", "WB-02", "DA-01", "MD-02"]

    def rand_case(n):
        evs = []
        t0 = datetime(2026, 12, 1, 6, 0, 0)
        for _ in range(n):
            sec = rng.randrange(0, 20 * 3600, 6)
            tt = (t0 + timedelta(seconds=sec)).isoformat()
            evs.append({"time": tt, "eqp": rng.choice(eqps), "event": rng.choice(["PROCESS_START", "PROCESS_END"]),
                        "lot": rng.choice(lots)})
        # 같은 시각 START 중복도 섞는다
        for _ in range(n // 10):
            x = rng.choice(evs)
            if x["event"] == "PROCESS_START":
                evs.append(dict(x))
        rng.shuffle(evs)
        return evs

    for n in (6, 10, 15, 20, 30, 40, 60):
        cases.append([rand_case(n)])
    cases.append([rand_case(1000)])
    return cases


# ---------- semi 4. E10 상태 시간 ----------
_E10_STATES = {"PRD", "SBY", "ENG", "SDT", "UDT", "NST"}


def ref_e10(log, window_start, window_end):
    prev = None
    for t, s in log:
        if s not in _E10_STATES:
            return "ERROR"
        if prev is not None and _hhmm(t) < prev:
            return "ERROR"
        prev = _hhmm(t)
    ws, we = _hhmm(window_start), _hhmm(window_end)
    segs = []
    first = _hhmm(log[0][0]) if log else we
    if first > ws:
        segs.append((ws, first, "UNKNOWN"))
    for i, (t, s) in enumerate(log):
        segs.append((_hhmm(t), _hhmm(log[i + 1][0]) if i + 1 < len(log) else we, s))
    acc = {}
    for a, b, s in segs:
        a, b = max(a, ws), min(b, we)
        if b > a:
            acc[s] = acc.get(s, 0) + b - a
    denom = (we - ws) - acc.get("NST", 0)
    up = None if denom == 0 else round((acc.get("PRD", 0) + acc.get("SBY", 0) + acc.get("ENG", 0)) / denom, 4)
    return {"minutes": acc, "uptime_ratio": up}


def hidden_e10():
    rng = random.Random(9104)
    cases = [
        [[], "08:00", "12:00"],                                                     # 빈 로그 → 모두 UNKNOWN
        [[["08:00", "PRD"]], "08:00", "12:00"],                                     # 창 시작과 같은 시각
        [[["07:00", "PRD"]], "08:00", "09:00"],                                     # 창 앞 한 항목이 창 전체
        [[["09:00", "PRD"]], "08:00", "12:00"],                                     # 첫 항목 전 UNKNOWN
        [[["13:00", "PRD"]], "08:00", "12:00"],                                     # 창 뒤에만 있음
        [[["06:00", "SBY"], ["07:00", "PRD"], ["07:30", "UDT"]], "08:00", "10:00"],  # 창 앞에만 여러 개
        [[["07:00", "NST"]], "08:00", "12:00"],                                     # 창 전체 NST → None
        [[["08:00", "NST"], ["10:00", "PRD"]], "08:00", "12:00"],
        [[["08:00", "PRD"], ["09:00", "IDLE"]], "08:00", "12:00"],                  # 여섯 상태 밖
        [[["08:00", "prd"]], "08:00", "12:00"],                                     # 소문자
        [[["09:00", "PRD"], ["08:30", "SBY"]], "08:00", "12:00"],                   # 시각이 거꾸로
        [[["13:00", "PRD"], ["07:00", "SBY"]], "08:00", "12:00"],                   # 창 밖에서 거꾸로
        [[["08:00", "PRD"], ["09:00", "SBY"], ["09:00", "UDT"], ["10:00", "PRD"]], "08:00", "12:00"],  # 같은 시각 두 항목
        [[["08:00", "ENG"], ["10:00", "SDT"], ["11:00", "PRD"], ["11:30", "PRD"]], "08:00", "12:00"],  # 같은 상태 연속
        [[["07:30", "SBY"], ["08:30", "PRD"], ["12:30", "UDT"]], "08:00", "12:00"],  # 창 뒤 항목은 무시
        [[["00:00", "PRD"], ["06:00", "UDT"], ["06:45", "PRD"], ["18:00", "NST"]], "00:00", "23:59"],  # 하루 전체
        [[["10:00", "UDT"]], "10:00", "10:01"],                                     # 1분 창, 업타임 0
        [[["08:00", "SBY"], ["08:00", "NST"]], "08:00", "09:00"],
    ]
    states = sorted(_E10_STATES)
    while len(cases) < 28:
        n = rng.randint(1, 15)
        ts = sorted(rng.randint(0, 1439) for _ in range(n))
        log = [[_fmt_hhmm(t), rng.choice(states + ["PRD", "PRD", "SBY"])] for t in ts]
        a, b = sorted(rng.sample(range(0, 1440), 2))
        r = ref_e10(log, _fmt_hhmm(a), _fmt_hhmm(b))
        if r != "ERROR" and not _near_half(r["uptime_ratio"]):
            cases.append([log, _fmt_hhmm(a), _fmt_hhmm(b)])
    ts = sorted(rng.randint(0, 1439) for _ in range(1000))
    cases.append([[[_fmt_hhmm(t), rng.choice(states)] for t in ts], "00:00", "23:59"])
    return [c for c in cases if ref_e10(*c) == "ERROR" or not _near_half(ref_e10(*c)["uptime_ratio"])]


# ---------- semi 5. 알람 폭주와 지속 시간 ----------
def ref_alarm(alarms, window_min, threshold):
    opened, sets, dur, anomalies = {}, {}, {}, []
    for a in sorted(alarms, key=lambda x: _hhmm(x["time"])):
        k = (a["eqp"], a["alid"])
        if a["code"] == "SET":
            if k in opened:
                continue
            opened[k] = a["time"]
            sets.setdefault(k, []).append(_hhmm(a["time"]))
        else:
            if k not in opened:
                anomalies.append({"time": a["time"], "eqp": a["eqp"], "alid": a["alid"], "type": "NO_SET"})
                continue
            dur.setdefault(k, []).append(_hhmm(a["time"]) - _hhmm(opened.pop(k)))
    bursts = []
    for k in sorted(sets):
        ts = sets[k]
        j = 0
        for i, t in enumerate(ts):
            while j < len(ts) and ts[j] < t + window_min:
                j += 1
            if j - i >= threshold:
                bursts.append({"eqp": k[0], "alid": k[1], "window_start": _fmt_hhmm(t), "count": j - i})
                break
    return {
        "bursts": bursts,
        "durations": [{"eqp": k[0], "alid": k[1], "minutes": dur[k]} for k in sorted(dur)],
        "open": [{"eqp": k[0], "alid": k[1], "since": opened[k]} for k in sorted(opened)],
        "anomalies": anomalies,
    }


def _al(t, eqp, alid, code):
    return {"time": t, "eqp": eqp, "alid": alid, "code": code}


def hidden_alarm():
    rng = random.Random(9105)
    A = _al
    cases = [
        [[], 10, 3],                                                                # 빈 입력
        [[A("09:00", "WB-01", 1001, "SET")], 10, 1],                                # threshold 1
        [[A("09:00", "WB-01", 1001, "CLEAR")], 10, 1],                              # SET 없는 CLEAR
        [[A("09:00", "WB-01", 1001, "SET"), A("09:01", "WB-01", 1001, "CLEAR"), A("09:05", "WB-01", 1001, "SET"),
          A("09:06", "WB-01", 1001, "CLEAR"), A("09:10", "WB-01", 1001, "SET"), A("09:11", "WB-01", 1001, "CLEAR")], 10, 3],  # 정확히 t+10은 다른 창
        [[A("09:00", "WB-01", 1001, "SET"), A("09:01", "WB-01", 1001, "CLEAR"), A("09:05", "WB-01", 1001, "SET"),
          A("09:06", "WB-01", 1001, "CLEAR"), A("09:09", "WB-01", 1001, "SET"), A("09:11", "WB-01", 1001, "CLEAR")], 10, 3],  # 09:09는 같은 창
        [[A("09:00", "WB-01", 1001, "SET"), A("09:01", "WB-01", 1001, "SET"), A("09:02", "WB-01", 1001, "SET"),
          A("09:03", "WB-01", 1001, "CLEAR")], 10, 2],                              # 열린 알람에 SET 중복 → 세지 않음
        [[A("09:08", "WB-01", 1001, "SET"), A("09:00", "WB-01", 1001, "SET"), A("09:15", "WB-01", 1001, "CLEAR"),
          A("09:02", "WB-01", 1001, "CLEAR"), A("09:05", "WB-01", 1001, "CLEAR"), A("09:04", "WB-01", 1001, "SET")], 10, 3],  # 순서 섞임
        [[A("09:00", "WB-01", 1001, "SET"), A("09:00", "WB-01", 1001, "CLEAR"), A("09:00", "WB-01", 1001, "SET")], 5, 2],   # 같은 시각, 입력 순서대로
        [[A("09:00", "WB-01", 1001, "CLEAR"), A("09:00", "WB-01", 1001, "SET")], 5, 1],
        [[A("09:00", "WB-02", 7, "SET"), A("09:00", "WB-01", 7, "SET"), A("09:00", "WB-01", 3, "SET")], 5, 1],  # 정렬: 설비, 알람 번호
        [[A("09:00", "WB-01", 10, "SET"), A("09:01", "WB-01", 10, "CLEAR"), A("09:00", "WB-01", 9, "SET"),
          A("09:30", "WB-01", 9, "CLEAR")], 60, 1],                                 # 알람 번호는 숫자 순
        [[A("08:00", "DA-01", 5, "SET"), A("08:20", "DA-01", 5, "CLEAR"), A("08:21", "DA-01", 5, "SET"),
          A("08:40", "DA-01", 5, "CLEAR"), A("08:41", "DA-01", 5, "SET"), A("08:59", "DA-01", 5, "CLEAR"),
          A("09:00", "DA-01", 5, "SET"), A("09:01", "DA-01", 5, "CLEAR"), A("09:02", "DA-01", 5, "SET")], 15, 3],  # 앞쪽 창은 부족, 뒤에서 처음 성립
        [[A("10:00", "WB-01", 1, "SET"), A("10:01", "WB-01", 1, "CLEAR"), A("10:02", "WB-01", 1, "CLEAR"),
          A("10:03", "WB-01", 1, "CLEAR")], 10, 3],
    ]
    eqps = ["WB-01", "WB-02", "DA-01"]
    alids = [1001, 1002, 2001, 15]
    for n in (8, 12, 20, 30, 40, 60, 80, 120):
        evs = [A(_fmt_hhmm(rng.randint(480, 720)), rng.choice(eqps), rng.choice(alids), rng.choice(["SET", "SET", "CLEAR"]))
               for _ in range(n)]
        cases.append([evs, rng.choice([5, 10, 15, 30]), rng.randint(2, 4)])
    evs = [A(_fmt_hhmm(rng.randint(0, 1439)), rng.choice(eqps + ["MD-01", "MD-02"]), rng.choice(alids), rng.choice(["SET", "CLEAR"]))
           for _ in range(3000)]
    cases.append([evs, 20, 6])
    return cases


# ---------- semi 6. OEE ----------
def ref_oee(planned_min, downtime_min, ideal_ct_min, total_count, good_count):
    if min(planned_min, downtime_min, ideal_ct_min, total_count, good_count) < 0 or planned_min == 0:
        return "ERROR"
    if downtime_min > planned_min or good_count > total_count:
        return "ERROR"
    run = planned_min - downtime_min
    a = run / planned_min
    if run == 0:
        p = 0.0
    else:
        p = ideal_ct_min * total_count / run
        if p > 1:
            return "ERROR"
    q = good_count / total_count if total_count else 0.0
    return {"availability": round(a, 4), "performance": round(p, 4), "quality": round(q, 4), "oee": round(a * p * q, 4)}


def hidden_oee():
    rng = random.Random(9106)
    cases = [
        [480, 0, 1.0, 480, 480],          # 모두 1
        [480, 0, 1.0, 481, 400],          # 성능이 1을 넘음
        [480, 480, 0.5, 0, 0],            # 전부 정지
        [480, 480, 0.5, 10, 10],          # 가동 0인데 수량이 있음 → 성능 0
        [480, 60, 0.5, 0, 0],             # 생산 0 → 품질 0
        [480, 60, 0.5, 100, 101],         # 양품 > 전체
        [480, 500, 0.5, 100, 100],        # 정지 > 계획
        [480, -1, 0.5, 100, 100],         # 음수
        [480, 0, 0.5, 100, -1],
        [-480, 0, 0.5, 100, 100],
        [0, 0, 0.5, 0, 0],                # 계획 0
        [480, 30, 0.25, 1800, 1800],      # 성능 정확히 1
        [480, 30, 0.25, 1801, 1800],
        [600, 90, 1.5, 300, 0],           # 양품 0
        [1440, 0, 0.75, 1000, 997],
        [500, 125, 0.25, 1000, 999],
        [480, 47, 0.5, 700, 690],
        [450, 33, 2.0, 150, 149],
    ]
    while len(cases) < 28:
        planned = rng.choice([420, 450, 480, 500, 600, 720, 1440])
        down = rng.randint(0, planned // 3)
        ct = rng.choice([0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0])
        cap = int((planned - down) / ct)
        total = rng.randint(cap // 2, cap)
        good = rng.randint(int(total * 0.9), total)
        r = ref_oee(planned, down, ct, total, good)
        if isinstance(r, dict) and not any(_near_half(v) for v in (
                (planned - down) / planned, ct * total / (planned - down), good / total,
                (planned - down) / planned * (ct * total / (planned - down)) * (good / total))):
            cases.append([planned, down, ct, total, good])
    return cases


# ---------- semi 7. 랏 계보 역추적·순추적 ----------
def ref_genealogy(edges, node, mode):
    g = {}
    for p, c in edges:
        if mode == "back":
            g.setdefault(c, []).append(p)
        else:
            g.setdefault(p, []).append(c)
    seen, stack = set(), [node]
    while stack:
        for nx in g.get(stack.pop(), []):
            if nx not in seen:
                seen.add(nx)
                stack.append(nx)
    seen.discard(node)
    out = sorted(seen)
    if mode == "forward":
        out = [x for x in out if x.startswith("U-")]
    return out


_GEN_EX = [["W-01", "S-01"], ["W-01", "S-02"], ["W-02", "S-02"], ["EPX-7", "S-01"], ["EPX-7", "S-03"], ["W-03", "S-03"],
           ["S-01", "U-001"], ["S-01", "U-002"], ["S-02", "U-003"], ["S-03", "U-004"]]


def hidden_genealogy():
    rng = random.Random(9107)
    ex = _GEN_EX
    cases = [
        [ex, "U-999", "back"],                       # 없는 노드
        [ex, "U-999", "forward"],
        [[], "W-01", "forward"],                     # 간선 없음
        [ex, "W-01", "back"],                        # 웨이퍼는 조상이 없다
        [ex, "U-001", "forward"],                    # 유닛은 후손이 없다
        [ex, "S-02", "back"],                        # 여러 웨이퍼가 섞인 스트립
        [ex, "U-004", "back"],
        [ex, "W-01", "forward"],
        [ex, "S-03", "forward"],
        [ex + [["W-01", "S-01"], ["S-01", "U-001"]], "U-001", "back"],   # 같은 간선 중복
        [ex + [["W-01", "S-01"], ["S-01", "U-001"]], "W-01", "forward"],
        [[["W-01", "S-01"], ["S-01", "U-001"], ["U-001", "W-01"]], "U-001", "back"],      # 순환
        [[["W-01", "S-01"], ["S-01", "U-001"], ["U-001", "W-01"]], "W-01", "forward"],
        [[["W-01", "S-01"], ["W-01", "S-02"], ["S-01", "U-001"], ["S-02", "U-001"]], "W-01", "forward"],  # 다이아몬드
        [[["W-01", "S-01"], ["W-02", "S-01"], ["S-01", "U-001"], ["S-01", "U-002"], ["W-02", "U-005"]], "W-02", "forward"],  # 바로 아래 유닛
        [[["R-01", "W-01"], ["W-01", "S-01"], ["S-01", "U-001"], ["S-01", "X-001"], ["X-001", "U-009"]], "R-01", "forward"],  # 유닛 아닌 후손을 거쳐서
        [[["W-01", "S-01"], ["S-01", "U-001"], ["U-001", "U-002"]], "U-002", "back"],
    ]

    def rand_tree(nw, ns, nu, nm):
        wafers = ["W-%02d" % i for i in range(1, nw + 1)]
        mats = ["EPX-%d" % i for i in range(1, nm + 1)]
        strips = ["S-%03d" % i for i in range(1, ns + 1)]
        units = ["U-%04d" % i for i in range(1, nu + 1)]
        edges = []
        for s in strips:
            for w in rng.sample(wafers, rng.randint(1, min(3, nw))):
                edges.append([w, s])
            if mats and rng.random() < 0.5:
                edges.append([rng.choice(mats), s])
        for u in units:
            edges.append([rng.choice(strips), u])
        rng.shuffle(edges)
        return edges, wafers + mats + strips + units

    for _ in range(8):
        edges, nodes = rand_tree(rng.randint(1, 5), rng.randint(1, 8), rng.randint(1, 15), rng.randint(0, 3))
        cases.append([edges, rng.choice(nodes), rng.choice(["back", "forward"])])
    # 최대 크기: 깊은 사슬 + 넓은 트리
    chain = [["S-%04d" % i, "S-%04d" % (i + 1)] for i in range(2000)] + [["S-2000", "U-0001"]]
    cases.append([chain, "S-0000", "forward"])
    cases.append([chain, "U-0001", "back"])
    edges, nodes = rand_tree(25, 300, 2500, 5)
    cases.append([edges, "EPX-1", "forward"])
    return cases


# ---------- semi 8. HSMS 연결 상태와 T6·T7 ----------
def ref_hsms_sim(events, t6, t7):
    state, out = "NOT_CONNECTED", []
    connect_t = pending = None
    for t, name in events:
        if state == "NOT_SELECTED" and t >= connect_t + t7:
            state = "NOT_CONNECTED"
            out.append([connect_t + t7, state, "T7"])
        if state == "SELECTED" and pending is not None and t >= pending + t6:
            state = "NOT_CONNECTED"
            out.append([pending + t6, state, "T6"])
            pending = None
        if name == "connect" and state == "NOT_CONNECTED":
            state, connect_t, pending = "NOT_SELECTED", t, None
            out.append([t, state, "connect"])
        elif name == "select_rsp" and state == "NOT_SELECTED":
            state = "SELECTED"
            out.append([t, state, "select"])
        elif name == "linktest_sent" and state == "SELECTED" and pending is None:
            pending = t
        elif name == "linktest_rsp" and state == "SELECTED":
            pending = None
    return out


def hidden_hsms_sim():
    rng = random.Random(9108)
    cases = [
        [[], 5, 10],                                                                # 빈 입력
        [[[0, "tick"], [5, "select_rsp"], [9, "linktest_rsp"]], 5, 10],             # 연결 전 이벤트는 모두 무시
        [[[0, "connect"]], 5, 10],                                                  # 마지막 뒤의 기한은 보지 않는다
        [[[0, "connect"], [10, "select_rsp"]], 5, 10],                             # 기한과 같은 시각 → 이미 늦음
        [[[0, "connect"], [9, "select_rsp"]], 5, 10],                              # 기한 직전
        [[[0, "connect"], [15, "select_rsp"], [16, "tick"]], 5, 10],               # T7 뒤에 온 응답은 무시
        [[[0, "connect"], [1, "select_rsp"], [20, "linktest_sent"], [25, "linktest_rsp"]], 5, 10],  # 응답이 정확히 기한에
        [[[0, "connect"], [1, "select_rsp"], [20, "linktest_sent"], [24, "linktest_rsp"], [100, "tick"]], 5, 10],
        [[[0, "connect"], [1, "select_rsp"], [3, "linktest_rsp"], [50, "tick"]], 5, 10],          # 기다리는 링크테스트 없음
        [[[0, "connect"], [1, "select_rsp"], [10, "linktest_sent"], [13, "linktest_sent"], [16, "tick"]], 5, 10],  # 먼저 보낸 기한 유지
        [[[0, "connect"], [1, "select_rsp"], [10, "linktest_sent"], [13, "linktest_sent"], [14, "linktest_rsp"], [40, "tick"]], 5, 10],
        [[[0, "connect"], [1, "linktest_sent"], [3, "select_rsp"], [30, "tick"]], 5, 10],         # 선택 전에 보낸 링크테스트는 무시
        [[[0, "connect"], [2, "connect"], [11, "tick"]], 5, 10],                    # 연결 중 connect 무시 (기한은 처음 기준)
        [[[0, "connect"], [12, "connect"], [15, "select_rsp"], [40, "linktest_sent"], [60, "connect"]], 5, 10],  # 끊긴 뒤 다시 연결
        [[[0, "connect"], [1, "select_rsp"], [2, "select_rsp"], [3, "connect"]], 5, 10],
        [[[5, "connect"], [6, "select_rsp"], [7, "linktest_sent"], [7, "linktest_rsp"], [8, "linktest_sent"], [100, "connect"], [100, "select_rsp"]], 3, 4],
        [[[0, "connect"], [1, "select_rsp"], [2, "linktest_sent"], [1000, "tick"]], 45, 10],
        [[[0, "connect"], [0, "select_rsp"], [0, "linktest_sent"], [1, "tick"]], 1, 1],          # 기한 1
    ]
    names = ["connect", "select_rsp", "linktest_sent", "linktest_rsp", "tick"]
    for n in (8, 12, 20, 30, 40, 60):
        t, evs = 0, []
        for _ in range(n):
            t += rng.randint(0, 6)
            evs.append([t, rng.choices(names, [2, 2, 3, 2, 1])[0]])
        cases.append([evs, rng.randint(1, 6), rng.randint(3, 12)])
    t, evs = 0, []
    for _ in range(3000):
        t += rng.randint(0, 8)
        evs.append([t, rng.choices(names, [1, 2, 4, 3, 1])[0]])
    cases.append([evs, 5, 10])
    return cases


# ---------- semi 9. 스풀·재전송 이벤트 중복 제거 ----------
def ref_dedupe(received):
    seen, uniq, conflicts = {}, [], []
    dup = 0
    for r in received:
        k = (r["eqp"], r["ceid"], r["lot"], r["event_time"])
        if k in seen:
            if seen[k].get("qty") == r.get("qty"):
                dup += 1
            else:
                conflicts.append(r)
            continue
        seen[k] = r
        uniq.append(r)
    uniq.sort(key=lambda r: r["event_time"])
    qty = {}
    for r in uniq:
        if r["ceid"] == "PROCESS_END" and "qty" in r:
            qty[r["lot"]] = qty.get(r["lot"], 0) + r["qty"]
    return {"events": uniq, "duplicates": dup, "conflicts": conflicts, "qty_by_lot": qty}


def _rc(eqp, ceid, lot, ev, rv, qty=None, day="2026-12-01"):
    d = {"eqp": eqp, "ceid": "PROCESS_" + ceid, "lot": lot, "event_time": day + "T" + ev + ":00", "recv_time": day + "T" + rv + ":00"}
    if qty is not None:
        d["qty"] = qty
    return d


def hidden_dedupe():
    rng = random.Random(9109)
    R = _rc
    cases = [
        [[]],                                                                                   # 빈 입력
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 240)]],
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 240)] * 3],                               # 같은 것 세 번
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 240), R("WB-01", "END", "LOT-A", "09:42", "11:05", 238)]],  # qty가 다름
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 240), R("WB-01", "END", "LOT-A", "09:42", "11:05")]],       # qty가 빠짐
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42"), R("WB-01", "END", "LOT-A", "09:42", "11:05", 5)]],
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 240), R("WB-01", "END", "LOT-A", "09:42", "11:05", 238),
          R("WB-01", "END", "LOT-A", "09:42", "11:06", 240), R("WB-01", "END", "LOT-A", "09:42", "11:07", 238)]],  # 충돌 뒤 다시 같은 값
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 100), R("WB-01", "END", "LOT-A", "13:10", "13:10", 20)]],  # 재작업: 두 건
        [[R("WB-01", "END", "LOT-A", "09:42", "09:42", 100), R("WB-02", "END", "LOT-A", "09:42", "09:43", 100)]],  # 설비가 다르면 다른 건
        [[R("WB-01", "START", "LOT-A", "09:00", "09:00"), R("WB-01", "END", "LOT-A", "09:00", "09:00", 3)]],      # CEID가 다르면 다른 건
        [[R("WB-01", "END", "LOT-B", "10:30", "11:05", 238), R("WB-01", "END", "LOT-A", "09:42", "11:05", 240),
          R("WB-01", "START", "LOT-C", "08:00", "11:05")]],                                     # 수신 순서 ≠ 발생 순서
        [[R("WB-02", "END", "LOT-B", "10:00", "10:00", 1), R("WB-01", "END", "LOT-A", "10:00", "10:05", 2)]],     # 같은 발생 시각 → 받은 순서
        [[R("WB-01", "START", "LOT-A", "09:00", "09:00", 7), R("WB-01", "END", "LOT-A", "09:30", "09:30", 0)]],   # START의 qty는 합치지 않음
        [[R("WB-01", "END", "LOT-A", "23:58", "00:03", 5, "2026-12-01"), R("WB-01", "END", "LOT-B", "00:01", "00:02", 6, "2026-12-02")]],
    ]
    eqps, lots = ["WB-01", "WB-02", "DA-01"], ["LOT-%s" % c for c in "ABCDEF"]

    def rand_case(n):
        base = []
        for _ in range(max(1, n // 2)):
            m = rng.randint(480, 900)
            base.append(R(rng.choice(eqps), rng.choice(["START", "END", "END"]), rng.choice(lots), _fmt_hhmm(m),
                          _fmt_hhmm(m + rng.randint(0, 40)), rng.choice([None, rng.randint(1, 300)])))
        out = list(base)
        while len(out) < n:
            x = dict(rng.choice(base))
            x["recv_time"] = x["recv_time"][:11] + _fmt_hhmm(rng.randint(910, 1000)) + ":00"
            if rng.random() < 0.2:
                x["qty"] = rng.randint(1, 300)
            out.append(x)
        rng.shuffle(out)
        return out

    for n in (5, 8, 12, 20, 30, 50, 80):
        cases.append([rand_case(n)])
    cases.append([rand_case(800)])
    return cases


# ---------- semi 10. SPC 관리도 신호 ----------
def ref_spc(values, cl, sigma, run):
    if sigma <= 0:
        return "ERROR"
    out = []
    side = cnt = 0
    for i, v in enumerate(values):
        if abs(v - cl) > 3 * sigma:
            out.append({"index": i, "rule": "out"})
        s = (v > cl) - (v < cl)
        if s == 0:
            side = cnt = 0
        elif s == side:
            cnt += 1
        else:
            side, cnt = s, 1
        if s != 0 and cnt == run:
            out.append({"index": i, "rule": "run"})
    return out


def hidden_spc():
    rng = random.Random(9110)
    cases = [
        [[], 50, 2, 7],                                                     # 빈 입력
        [[50, 51], 50, 0, 7],                                               # sigma 0
        [[50, 51], 50, -1, 7],
        [[], 50, 0, 7],                                                     # 빈 입력이어도 sigma 검사
        [[56.0, 44.0, 56.25, 43.75], 50, 2, 7],                             # 정확히 한계는 신호 아님
        [[60, 61, 62, 63, 64, 65, 66], 50, 2, 7],                           # 한계 밖 점이 런도 만든다
        [[51] * 6, 50, 2, 7],                                               # 6개는 부족
        [[51] * 7, 50, 2, 7],
        [[51] * 20, 50, 2, 7],                                              # 런이 길어도 한 번만
        [[51] * 7 + [50] + [51] * 7, 50, 2, 7],                             # 중심선 값이 런을 끊는다
        [[51] * 7 + [49] + [51] * 7, 50, 2, 7],                             # 반대쪽 점이 끊는다
        [[49] * 3 + [51] * 3 + [49] * 3, 50, 2, 3],
        [[50] * 10, 50, 2, 2],                                              # 모두 중심선
        [[48.5, 48.75, 49, 49.25, 49.5, 49.75, 49.9, 50.1], 50, 0.5, 7],    # 아래쪽 런
        [[50.75, 51.5, 51.25, 52, 52.5], 50, 0.25, 2],                      # 작은 sigma
        [[-3, -4, -2.5, 10, -1], -1, 1.5, 3],                               # 음수 값과 중심선
        [[51, 52, 53], 50, 2, 1],                                           # run 1
        [[51, 49, 51, 49, 51], 50, 2, 1],
    ]
    while len(cases) < 28:
        n = rng.randint(5, 60)
        cl = rng.choice([0, 10, 50, 100.5])
        sigma = rng.choice([0.5, 1, 1.25, 2, 3])
        drift = rng.choice([0, 0, 0.5, -0.75])
        vals = [cl + drift * (i > n // 2) + rng.randint(-14, 14) * sigma / 4 for i in range(n)]
        vals = [round(v * 4) / 4 for v in vals]
        cases.append([vals, cl, sigma, rng.randint(3, 9)])
    vals = [round((50 + rng.gauss(0.3, 2)) * 4) / 4 for _ in range(10000)]
    cases.append([vals, 50, 2, 7])
    return cases


PROBLEMS += [
    {
        "id": "semi-hsms-header",
        "title": "패킷 캡처 속 HSMS 헤더",
        "type": "구현",
        "level": "Lv. 1",
        "params": ["message"],
        "template": "def solution(message):\n    answer = {}\n    return answer\n",
        "ref": ref_hsms_header,
        "examples": [
            ["0000000AFFFF0000000500000007"],
            ["0000000C0000810D00000000000101" + "00"],
            ["0000000AFFFF0000010500000007"],
        ],
        "hidden": hidden_hsms_header,
        "description": """
<h3>문제 설명</h3>
<p>새벽 3시, 와이어 본더 한 대가 상위 시스템과 자꾸 끊긴다는 연락을 받았습니다. 설비 엔지니어 민지는 네트워크 캡처를 떠 왔지만, 화면에 보이는 건 16진수 덩어리뿐입니다. 민지를 도와 메시지 하나를 사람이 읽을 수 있는 값으로 풀어 주세요.</p>
<p>설비와 상위 시스템은 TCP 위에서 <b>HSMS</b>라는 규칙으로 메시지를 주고받습니다. 메시지 하나는 다음처럼 생겼습니다. 여러 바이트로 된 정수는 모두 <b>빅엔디언</b>(앞 바이트가 높은 자리)입니다.</p>
<table>
  <tr><th>위치(바이트)</th><th>크기</th><th>이름</th><th>뜻</th></tr>
  <tr><td>0 ~ 3</td><td>4</td><td>길이</td><td>이 4바이트 <b>뒤에 오는</b> 바이트 수 (헤더 10 + 데이터)</td></tr>
  <tr><td>4 ~ 5</td><td>2</td><td>세션 ID</td><td>설비 번호. 연결 관리 메시지는 보통 0xFFFF</td></tr>
  <tr><td>6</td><td>1</td><td>W비트 + 스트림</td><td>맨 위 비트(0x80)가 W비트(응답을 기다림), 나머지 7비트가 스트림 번호</td></tr>
  <tr><td>7</td><td>1</td><td>펑션</td><td>펑션 번호</td></tr>
  <tr><td>8</td><td>1</td><td>PType</td><td>표현 방식. 이 문제에서는 0만 지원합니다.</td></tr>
  <tr><td>9</td><td>1</td><td>SType</td><td>메시지 종류 (아래 표)</td></tr>
  <tr><td>10 ~ 13</td><td>4</td><td>System Bytes</td><td>요청과 응답을 짝짓는 번호</td></tr>
  <tr><td>14 ~</td><td>-</td><td>데이터</td><td>본문. 없을 수도 있습니다.</td></tr>
</table>
<p>SType 번호와 이름은 다음과 같습니다. 표에 없는 번호는 <code>"Unknown"</code>입니다.</p>
<p><code>0</code> Data · <code>1</code> Select.req · <code>2</code> Select.rsp · <code>3</code> Deselect.req · <code>4</code> Deselect.rsp · <code>5</code> Linktest.req · <code>6</code> Linktest.rsp · <code>7</code> Reject.req · <code>9</code> Separate.req</p>
<p>메시지를 16진수로 적은 문자열 <code>message</code>가 주어집니다. 다음 키를 가진 딕셔너리를 return 하도록 solution 함수를 완성해주세요.</p>
<ul>
  <li><code>"length"</code>, <code>"session_id"</code>, <code>"stream"</code>, <code>"function"</code>, <code>"ptype"</code>, <code>"stype"</code>, <code>"system"</code>: 각 필드의 정수 값</li>
  <li><code>"w"</code>: W비트가 켜져 있으면 <code>True</code>, 아니면 <code>False</code></li>
  <li><code>"stype_name"</code>: SType 이름 문자열</li>
  <li><code>"data"</code>: 데이터 부분을 <b>대문자</b> 16진수 문자열로. 데이터가 없으면 <code>""</code></li>
</ul>
<p class="callout">캡처가 잘못되었을 수 있습니다. 다음 중 하나라도 해당하면 문자열 <code>"ERROR"</code>를 return 합니다.<br>① 전체가 14바이트보다 짧다 ② 길이 필드 값이 실제로 그 뒤에 남은 바이트 수와 다르다 ③ PType이 0이 아니다<br>SType이 표에 없는 것은 오류가 아닙니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>message</code>의 길이 ≤ 2,000</li>
  <li><code>message</code>는 숫자와 대문자 <code>A</code>~<code>F</code>로만 이루어져 있고 길이는 짝수입니다. (2글자가 1바이트)</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>길이 필드 <code>0000000A</code> = 10이고 그 뒤에 정확히 10바이트가 있습니다. 세션 ID <code>FFFF</code> = 65535, 스트림·펑션 0, SType 5(Linktest.req), System Bytes 7입니다. 연결이 살아 있는지 확인하는 링크테스트 요청입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>6번 바이트 <code>81</code>은 이진수 1000 0001입니다. 맨 위 비트가 켜져 있으니 W비트는 True, 나머지 7비트는 1이라 스트림 1입니다. 펑션 <code>0D</code> = 13이므로 "S1F13 W"(통신 수립 요청)이고, 데이터는 <code>0100</code>입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>8번 바이트(PType)가 1이라 지원하지 않는 메시지입니다.</p>
""",
    },
    {
        "id": "semi-secs-decode",
        "title": "SECS-II 아이템 풀어 읽기",
        "type": "재귀",
        "level": "Lv. 3",
        "params": ["message"],
        "template": "def solution(message):\n    answer = []\n    return answer\n",
        "ref": ref_secs_decode,
        "examples": [
            ["010241044C4F5431B10400000003"],
            ["A5020A14"],
            ["0100"],
            ["910440200000"],
            ["B10300000A"],
        ],
        "hidden": hidden_secs_decode,
        "description": """
<h3>문제 설명</h3>
<p>HSMS 헤더를 떼어 내자 본문이 남았습니다. 본문은 <b>SECS-II</b> 형식으로, 값 하나하나를 "아이템"이라는 상자에 담아 이어 붙인 것입니다. 상위 시스템 개발자 도윤이는 로그에 찍힌 본문을 읽으려고 디코더를 직접 만들기로 했습니다.</p>
<p>아이템 하나는 <b>형식 바이트 1개 + 길이 바이트 1~3개 + 값</b>으로 되어 있습니다.</p>
<ul>
  <li><b>형식 바이트</b>: 위 6비트가 형식 코드, 아래 2비트가 뒤따르는 길이 바이트의 개수(1~3)입니다. 예를 들어 <code>0x41</code> = 0100 0001 → 형식 코드 010000(8진수 20, ASCII), 길이 바이트 1개.</li>
  <li><b>길이 바이트</b>: 빅엔디언 정수. 리스트(<code>L</code>)는 <b>안에 든 아이템의 개수</b>, 나머지 형식은 <b>값의 바이트 수</b>입니다.</li>
  <li><b>값</b>: 리스트는 하위 아이템들이 차례로 이어지고, 나머지는 길이만큼의 바이트입니다.</li>
</ul>
<table>
  <tr><th>형식 코드(8진수)</th><th>이름</th><th>값으로 돌려줄 것</th></tr>
  <tr><td>00</td><td>L</td><td>하위 아이템 리스트</td></tr>
  <tr><td>10</td><td>B</td><td>바이트마다 0~255 정수 리스트</td></tr>
  <tr><td>11</td><td>BOOLEAN</td><td>바이트마다 0이 아니면 True인 리스트</td></tr>
  <tr><td>20</td><td>A</td><td>ASCII 문자열</td></tr>
  <tr><td>31 / 32 / 34 / 30</td><td>I1 / I2 / I4 / I8</td><td>1·2·4·8바이트 부호 있는 정수(2의 보수) 리스트</td></tr>
  <tr><td>51 / 52 / 54 / 50</td><td>U1 / U2 / U4 / U8</td><td>1·2·4·8바이트 부호 없는 정수 리스트</td></tr>
  <tr><td>44 / 40</td><td>F4 / F8</td><td>4·8바이트 IEEE 754 실수 리스트</td></tr>
</table>
<p>숫자 형식은 값이 하나뿐이어도 <b>리스트</b>로 돌려줍니다(배열 아이템이기 때문입니다). 모든 숫자는 빅엔디언입니다.</p>
<p>16진수 문자열 <code>message</code>의 맨 앞(0번 바이트)부터 아이템 <b>하나</b>를 읽어, <code>[아이템, 다음 위치]</code>를 return 하도록 solution 함수를 완성해주세요. 아이템은 <code>{"type": 이름, "value": 값}</code> 딕셔너리이고, 다음 위치는 그 아이템이 끝난 바로 뒤의 바이트 번호입니다. 아이템 뒤에 바이트가 더 남아 있어도 첫 아이템만 읽습니다.</p>
<p class="callout">다음 경우는 문자열 <code>"ERROR"</code>를 return 합니다. 리스트 안쪽 아이템에서 일어나도 마찬가지입니다.<br>① 읽을 바이트가 없다 ② 길이 바이트 개수가 0이다 ③ 표에 없는 형식 코드다 ④ 길이 바이트나 값이 선언보다 일찍 끊긴다 ⑤ 숫자 형식인데 바이트 수가 원소 크기의 배수가 아니다</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>message</code>의 길이 ≤ 12,000 (숫자와 대문자 <code>A</code>~<code>F</code>, 짝수 길이)</li>
  <li>리스트는 최대 10겹까지 중첩됩니다.</li>
  <li>ASCII 값은 공백부터 <code>~</code>까지의 글자만 들어 있습니다.</li>
  <li>8바이트 정수는 절댓값이 2<sup>53</sup> 미만인 값만 나옵니다.</li>
  <li>파이썬에서는 <code>int.from_bytes(b, "big", signed=True)</code>, <code>struct.unpack(">f", b)</code>를 쓸 수 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p><code>01 02</code>: 형식 코드 0(L), 길이 바이트 1개, 원소 2개. 첫 원소 <code>41 04 4C4F5431</code>은 4바이트 ASCII "LOT1", 둘째 원소 <code>B1 04 00000003</code>은 0xB1 = 1011 0001 → 형식 코드 8진수 54(U4), 4바이트 → [3]. 전체 14바이트를 읽었으니 다음 위치는 14입니다.</p>
<p><b>입출력 예 #2</b></p>
<p><code>A5</code> = 1010 0101 → 8진수 51(U1), 2바이트 → [10, 20]. 값이 두 개인 배열입니다.</p>
<p><b>입출력 예 #4</b></p>
<p><code>91</code> → 8진수 44(F4). <code>40200000</code>을 4바이트 실수로 읽으면 2.5입니다.</p>
<p><b>입출력 예 #5</b></p>
<p>U4인데 값이 3바이트라 4의 배수가 아닙니다.</p>
""",
    },
    {
        "id": "semi-lot-time",
        "title": "와이어 본더의 랏별 공정 시간",
        "type": "해시",
        "level": "Lv. 2",
        "params": ["events"],
        "template": "def solution(events):\n    answer = {\"done\": [], \"open\": [], \"anomalies\": []}\n    return answer\n",
        "ref": ref_lot_times,
        "examples": [
            [[_ev("09:00", "WB-01", "START", "LOT-A"), _ev("09:05", "WB-02", "START", "LOT-B"), _ev("09:42", "WB-01", "END", "LOT-A"),
              _ev("10:10", "WB-02", "END", "LOT-B"), _ev("10:15", "WB-01", "START", "LOT-C")]],
            [[_ev("09:30", "WB-01", "END", "LOT-A"), _ev("09:00", "WB-01", "START", "LOT-A"), _ev("09:00", "WB-01", "START", "LOT-A"),
              _ev("09:10", "WB-02", "END", "LOT-B"), _ev("09:40", "WB-01", "START", "LOT-D"), _ev("09:50", "WB-01", "START", "LOT-D"),
              _ev("10:20:30", "WB-01", "END", "LOT-D")]],
        ],
        "hidden": hidden_lot_times,
        "description": """
<h3>문제 설명</h3>
<p>후공정 라인의 와이어 본더들은 랏(같은 조건으로 함께 흘러가는 제품 묶음) 하나를 가공하기 시작할 때 <code>PROCESS_START</code>, 끝낼 때 <code>PROCESS_END</code> 이벤트를 상위 시스템에 보고합니다. 생산관리팀 서연이는 이 보고를 모아 랏마다 설비에서 몇 분이 걸렸는지 표로 만들려고 합니다. 그런데 보고는 네트워크 사정으로 순서가 뒤섞여 들어오고, 가끔 같은 보고가 두 번 오거나 빠지기도 합니다.</p>
<p>이벤트 목록 <code>events</code>의 각 원소는 <code>{"time": "YYYY-MM-DDTHH:MM:SS", "eqp": 설비, "event": "PROCESS_START" 또는 "PROCESS_END", "lot": 랏}</code>입니다. 다음 규칙으로 처리합니다.</p>
<ol>
  <li>이벤트를 <b>시각 순</b>으로 정렬해 앞에서부터 처리합니다. 시각이 같으면 입력에 있던 순서대로 처리합니다.</li>
  <li>공정은 <b>(랏, 설비)</b> 쌍마다 따로 셉니다. 같은 랏이 다른 설비를 거치면 각각 한 건입니다.</li>
  <li><code>PROCESS_START</code>: 그 쌍을 "진행 중"으로 표시하고 시작 시각을 기억합니다.
    <ul>
      <li>이미 진행 중인데 <b>같은 시각</b>의 START가 또 오면, 같은 보고가 두 번 온 것이므로 무시합니다.</li>
      <li>이미 진행 중인데 <b>다른 시각</b>의 START가 오면, 이상 기록 <code>"RESTART"</code>를 남기고 <b>나중 시각</b>을 시작 시각으로 씁니다.</li>
    </ul>
  </li>
  <li><code>PROCESS_END</code>: 그 쌍이 진행 중이면 공정 한 건을 완료로 기록하고 진행 중 표시를 지웁니다. 진행 중이 아니면 이상 기록 <code>"NO_START"</code>를 남기고 건너뜁니다.</li>
</ol>
<p>다음 딕셔너리를 return 하도록 solution 함수를 완성해주세요.</p>
<ul>
  <li><code>"done"</code>: 완료된 공정 <code>{"lot", "eqp", "start", "end", "minutes"}</code>의 리스트. <code>minutes</code>는 (끝 − 시작)의 초 ÷ 60을 소수 첫째 자리로 반올림한 값입니다. 시작 시각 순, 같으면 랏 이름 순, 그다음 설비 이름 순.</li>
  <li><code>"open"</code>: 끝까지 진행 중으로 남은 공정 <code>{"lot", "eqp", "start"}</code>의 리스트. 정렬은 <code>done</code>과 같습니다.</li>
  <li><code>"anomalies"</code>: 이상 기록 <code>{"time", "lot", "eqp", "type"}</code>의 리스트. 처리한 순서대로. <code>time</code>은 그 이상을 일으킨 이벤트의 시각입니다.</li>
</ul>
<p>시각 문자열은 입력에 있던 그대로 돌려줍니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>events</code>의 길이 ≤ 1,200</li>
  <li>모든 시각은 같은 형식(<code>YYYY-MM-DDTHH:MM:SS</code>)이라 문자열 비교로도 순서를 알 수 있습니다. 날짜가 바뀌는(자정을 넘기는) 공정도 있습니다.</li>
  <li>초는 6의 배수만 나옵니다.</li>
  <li>파이썬에서는 <code>datetime.fromisoformat</code>으로 시각을 읽을 수 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>LOT-A는 WB-01에서 09:00~09:42(42분), LOT-B는 WB-02에서 09:05~10:10(65분) 걸렸습니다. LOT-C는 10:15에 시작했지만 아직 끝나지 않았습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>정렬하면 09:00 START 두 번(같은 시각이라 하나만 씀) → 09:10 WB-02의 LOT-B END(시작 기록 없음 → NO_START) → 09:30 LOT-A END(30분) 순입니다. LOT-D는 09:40에 시작했는데 09:50에 다른 시각의 START가 또 와서 RESTART를 남기고 09:50부터 셉니다. 10:20:30에 끝났으니 30.5분입니다.</p>
""",
    },
    {
        "id": "semi-e10-summary",
        "title": "설비 상태 로그로 E10 시간 집계",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["log", "window_start", "window_end"],
        "template": "def solution(log, window_start, window_end):\n    answer = {}\n    return answer\n",
        "ref": ref_e10,
        "examples": [
            [[["07:30", "SBY"], ["08:30", "PRD"], ["10:00", "UDT"], ["10:45", "PRD"], ["11:30", "SDT"]], "08:00", "12:00"],
            [[["09:00", "PRD"], ["10:00", "NST"], ["11:00", "ENG"]], "08:00", "12:00"],
            [[["09:00", "PRD"], ["08:00", "SBY"]], "08:00", "12:00"],
        ],
        "hidden": hidden_e10,
        "description": """
<h3>문제 설명</h3>
<p>아침 회의에서 공장장이 물었습니다. "어제 오전에 몰딩기 2호기는 실제로 얼마나 일했어?" 설비 기술팀 하준이는 설비 상태 로그를 열어 봅니다. 로그에는 상태가 <b>바뀐 시각</b>만 적혀 있습니다.</p>
<p>공장은 설비 시간을 <b>SEMI E10</b>이라는 기준의 여섯 상태로 나눕니다.</p>
<table>
  <tr><th>코드</th><th>뜻</th></tr>
  <tr><td>PRD</td><td>생산 중</td></tr>
  <tr><td>SBY</td><td>대기 (일할 수 있지만 자재나 작업자가 없음)</td></tr>
  <tr><td>ENG</td><td>엔지니어링 (조건 실험, 개선 작업)</td></tr>
  <tr><td>SDT</td><td>계획 정지 (예방 정비 등)</td></tr>
  <tr><td>UDT</td><td>고장 정지</td></tr>
  <tr><td>NST</td><td>계획 없음 (가동 계획이 없는 시간)</td></tr>
</table>
<p><code>log</code>의 각 원소 <code>[시각, 상태]</code>는 "이 시각부터 이 상태"라는 뜻이고, 그 상태는 다음 원소의 시각까지(마지막 원소라면 집계 창 끝까지) 이어집니다. 집계 창은 <code>window_start</code>부터 <code>window_end</code>까지입니다.</p>
<ul>
  <li>창보다 앞에서 시작한 상태는 창 시작부터만 셉니다. 창 끝 뒤의 시간은 세지 않습니다.</li>
  <li>창 시작 시점에 어떤 상태인지 알 수 없으면(창 시작 이전 또는 그 시각의 원소가 없으면) 첫 원소까지의 시간은 <code>"UNKNOWN"</code>으로 셉니다.</li>
</ul>
<p>업타임 비율은 <b>(PRD + SBY + ENG) ÷ (창 길이 − NST)</b>입니다. 일할 계획이 있던 시간 중 설비가 일할 수 있는 상태였던 비율입니다. UNKNOWN은 분모에만 들어갑니다.</p>
<p>다음 딕셔너리를 return 하도록 solution 함수를 완성해주세요.</p>
<ul>
  <li><code>"minutes"</code>: <code>{상태: 분}</code>. 창 안에서 0분인 상태는 넣지 않습니다.</li>
  <li><code>"uptime_ratio"</code>: 업타임 비율을 소수 넷째 자리로 반올림한 값. 분모가 0이면(창 전체가 NST) <code>None</code></li>
</ul>
<p class="callout">로그에 여섯 상태 밖의 코드가 있거나, 시각이 앞 원소보다 이른 원소가 있으면 문자열 <code>"ERROR"</code>를 return 합니다. 창 밖에 있는 원소도 검사합니다. 같은 시각의 원소가 여러 개면 마지막 것만 실제로 이어집니다(앞의 것은 0분).</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>log</code>의 길이 ≤ 1,000</li>
  <li>모든 시각은 같은 날의 <code>"HH:MM"</code>(00:00 ~ 23:59)입니다.</li>
  <li><code>window_start</code> &lt; <code>window_end</code></li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>07:30부터 SBY였으니 창이 시작하는 08:00부터 08:30까지 SBY 30분, 08:30~10:00 PRD 90분, 10:00~10:45 UDT 45분, 10:45~11:30 PRD 45분, 11:30~12:00 SDT 30분입니다. PRD는 모두 135분. 업타임 비율은 (135 + 30) ÷ 240 = 0.6875입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>08:00~09:00은 상태를 알 수 없어 UNKNOWN 60분입니다. 분모는 240 − NST 60 = 180, 분자는 PRD 60 + ENG 60 = 120이라 0.6667입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>09:00 다음 원소가 08:00이라 시각이 거꾸로 갑니다.</p>
""",
    },
    {
        "id": "semi-alarm-burst",
        "title": "같은 알람이 자꾸 울린다",
        "type": "구현",
        "level": "Lv. 3",
        "params": ["alarms", "window_min", "threshold"],
        "template": "def solution(alarms, window_min, threshold):\n    answer = {\"bursts\": [], \"durations\": [], \"open\": [], \"anomalies\": []}\n    return answer\n",
        "ref": ref_alarm,
        "examples": [
            [[_al("09:00", "WB-01", 1001, "SET"), _al("09:02", "WB-01", 1001, "CLEAR"), _al("09:04", "WB-01", 1001, "SET"),
              _al("09:05", "WB-01", 1001, "CLEAR"), _al("09:08", "WB-01", 1001, "SET"), _al("09:15", "WB-01", 1001, "CLEAR"),
              _al("09:01", "WB-02", 2001, "SET")], 10, 3],
            [[_al("10:00", "DA-01", 7, "SET"), _al("10:03", "DA-01", 7, "SET"), _al("10:05", "DA-01", 7, "CLEAR"),
              _al("10:06", "DA-01", 7, "CLEAR"), _al("10:10", "DA-01", 7, "SET"), _al("10:12", "DA-01", 7, "CLEAR")], 10, 2],
        ],
        "hidden": hidden_alarm,
        "description": """
<h3>문제 설명</h3>
<p>야간 근무 중인 정우의 모니터에 같은 알람이 몇 분 간격으로 계속 떴다 사라집니다. 하나하나는 금방 해제되니 넘어가기 쉽지만, 같은 알람이 짧은 시간에 여러 번 울린다는 건 설비 어딘가가 나빠지고 있다는 신호일 수 있습니다. 정우는 알람 기록에서 이런 "알람 폭주"를 자동으로 찾아내려고 합니다.</p>
<p>설비는 알람이 생기면 <code>SET</code>, 원인이 없어지면 <code>CLEAR</code>를 보고합니다. 알람은 <b>(설비, 알람 번호)</b> 쌍으로 구별합니다. <code>alarms</code>의 각 원소는 <code>{"time": "HH:MM", "eqp": 설비, "alid": 알람 번호(정수), "code": "SET" 또는 "CLEAR"}</code>입니다.</p>
<ol>
  <li>원소를 <b>시각 순</b>으로 정렬해 처리합니다. 시각이 같으면 입력 순서대로 처리합니다.</li>
  <li><code>SET</code>: 그 알람이 꺼져 있으면 켜고 발생 시각을 기억합니다. 이미 켜져 있으면 같은 알람을 또 보고한 것이므로 <b>무시</b>합니다(횟수에도 세지 않습니다).</li>
  <li><code>CLEAR</code>: 그 알람이 켜져 있으면 끄고, 켜져 있던 시간(분)을 기록합니다. 꺼져 있으면 이상 기록 <code>"NO_SET"</code>을 남기고 무시합니다.</li>
  <li><b>폭주</b>: 한 알람에서 2번에서 받아들인 SET 시각들 중, 어떤 SET 시각 t에 대해 <code>t ≤ x &lt; t + window_min</code>인 SET 시각 x가 <code>threshold</code>개 이상이면 폭주입니다. 이런 t 중 <b>가장 이른 것 하나만</b> 그 개수와 함께 보고합니다. 정확히 t + window_min 시각의 SET은 그 창에 넣지 않습니다.</li>
</ol>
<p>다음 딕셔너리를 return 하도록 solution 함수를 완성해주세요. 알람이 여럿이면 각 리스트는 설비 이름 순, 같으면 알람 번호(숫자) 순입니다.</p>
<ul>
  <li><code>"bursts"</code>: <code>{"eqp", "alid", "window_start": t의 "HH:MM", "count"}</code> 리스트</li>
  <li><code>"durations"</code>: 한 번 이상 해제된 알람마다 <code>{"eqp", "alid", "minutes": [켜져 있던 분, 발생 순]}</code> 리스트</li>
  <li><code>"open"</code>: 끝까지 켜져 있는 알람 <code>{"eqp", "alid", "since": 발생 시각}</code> 리스트</li>
  <li><code>"anomalies"</code>: <code>{"time", "eqp", "alid", "type": "NO_SET"}</code> 리스트, 처리한 순서대로</li>
</ul>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>alarms</code>의 길이 ≤ 3,000</li>
  <li>모든 시각은 같은 날의 <code>"HH:MM"</code>입니다.</li>
  <li>1 ≤ <code>window_min</code> ≤ 60, 1 ≤ <code>threshold</code> ≤ 10</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>WB-01의 1001번은 09:00, 09:04, 09:08에 울렸고, 09:00부터 10분 창(09:00 이상 09:10 미만)에 세 번 모두 들어가 폭주입니다. 켜져 있던 시간은 2분, 1분, 7분입니다. WB-02의 2001번은 09:01에 울린 뒤 해제되지 않았습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>10:03의 SET은 알람이 이미 켜져 있을 때 와서 무시합니다. 10:06의 CLEAR는 10:05에 이미 꺼진 알람이라 NO_SET입니다. 받아들인 SET은 10:00과 10:10인데, 10:10은 10:00 + 10분과 같아 같은 창이 아닙니다. 10:10부터의 창에는 하나뿐이라 폭주가 아닙니다.</p>
""",
    },
    {
        "id": "semi-oee",
        "title": "OEE 계산기와 입력 검증",
        "type": "구현",
        "level": "Lv. 1",
        "params": ["planned_min", "downtime_min", "ideal_ct_min", "total_count", "good_count"],
        "template": "def solution(planned_min, downtime_min, ideal_ct_min, total_count, good_count):\n    answer = {}\n    return answer\n",
        "ref": ref_oee,
        "examples": [
            [500, 50, 0.5, 810, 729],
            [480, 0, 1.0, 400, 400],
            [480, 60, 0.5, 900, 850],
        ],
        "hidden": hidden_oee,
        "description": """
<h3>문제 설명</h3>
<p>신입 엔지니어 수아는 교대 근무가 끝날 때마다 설비의 <b>OEE</b>(설비 종합 효율)를 계산해 보고합니다. 손으로 계산하다 실수가 잦아 계산기를 만들기로 했습니다. 현장에서 입력하는 숫자가 틀리는 일도 많아서, 말이 안 되는 입력은 걸러내야 합니다.</p>
<p>OEE는 세 비율의 곱입니다.</p>
<ul>
  <li><b>가용성</b> = 실제 가동 시간 ÷ 계획 가동 시간. 실제 가동 시간 = <code>planned_min − downtime_min</code></li>
  <li><b>성능</b> = (<code>ideal_ct_min</code> × <code>total_count</code>) ÷ 실제 가동 시간. 이상적인 속도로 만들었다면 걸렸을 시간이 실제 가동 시간의 몇 배인지입니다. <code>ideal_ct_min</code>은 한 개를 만드는 이상적인 시간(분)입니다.</li>
  <li><b>품질</b> = <code>good_count</code> ÷ <code>total_count</code></li>
  <li><b>OEE</b> = 가용성 × 성능 × 품질</li>
</ul>
<p>네 값을 각각 소수 넷째 자리로 반올림해 <code>{"availability", "performance", "quality", "oee"}</code> 딕셔너리로 return 하도록 solution 함수를 완성해주세요. OEE는 <b>반올림하기 전</b>의 세 값을 곱한 뒤 반올림합니다.</p>
<ul>
  <li>실제 가동 시간이 0이면 성능은 계산하지 않고 0.0으로 둡니다.</li>
  <li><code>total_count</code>가 0이면 품질은 0.0입니다.</li>
</ul>
<p class="callout">다음 중 하나라도 해당하면 문자열 <code>"ERROR"</code>를 return 합니다.<br>① 음수인 입력이 있다 ② <code>planned_min</code>이 0이다 ③ <code>downtime_min</code> &gt; <code>planned_min</code> ④ <code>good_count</code> &gt; <code>total_count</code> ⑤ 성능이 1을 넘는다 (이상 사이클 타임이 잘못 입력된 것입니다. 정확히 1은 괜찮습니다.)</p>
<h3>제한사항</h3>
<ul>
  <li><code>planned_min</code>, <code>downtime_min</code>, <code>total_count</code>, <code>good_count</code>는 -10,000 이상 100,000 이하의 정수입니다.</li>
  <li><code>ideal_ct_min</code>은 0보다 크고 0.25의 배수인 실수입니다. (그래서 성능이 1과 같은지 정확히 비교할 수 있습니다.)</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>실제 가동 450분, 가용성 450/500 = 0.9. 성능 0.5 × 810 / 450 = 0.9. 품질 729/810 = 0.9. OEE = 0.729입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>정지가 없어 가용성 1.0, 성능 400/480 = 0.8333…, 품질 1.0입니다.</p>
<p><b>입출력 예 #3</b></p>
<p>실제 가동 420분인데 0.5분짜리를 900개 만들면 450분이 필요합니다. 성능이 1을 넘으니 입력이 잘못되었습니다.</p>
""",
    },
    {
        "id": "semi-genealogy",
        "title": "불량 유닛의 족보 추적",
        "type": "그래프",
        "level": "Lv. 2",
        "params": ["edges", "node", "mode"],
        "template": "def solution(edges, node, mode):\n    answer = []\n    return answer\n",
        "ref": ref_genealogy,
        "examples": [
            [_GEN_EX, "U-003", "back"],
            [_GEN_EX, "EPX-7", "forward"],
            [_GEN_EX, "S-01", "back"],
        ],
        "hidden": hidden_genealogy,
        "description": """
<h3>문제 설명</h3>
<p>고객사에서 불량 유닛 하나가 돌아왔습니다. 품질팀 예린이는 두 가지를 알아내야 합니다. 이 유닛이 <b>어디서 왔는지</b>(어느 웨이퍼, 어느 자재에서 왔는지), 그리고 원인 자재가 밝혀지면 그 자재가 <b>어떤 다른 유닛에까지 들어갔는지</b>입니다.</p>
<p>후공정에서는 웨이퍼(<code>W-</code>)에서 잘라 낸 칩을 스트립(<code>S-</code>, 칩 여러 개를 얹는 띠 모양 기판)에 붙이고, 스트립을 다시 잘라 유닛(<code>U-</code>, 완성품 하나)을 만듭니다. 칩을 붙일 때 쓴 접착제 같은 자재 랏(<code>EPX-</code> 등)도 함께 기록됩니다. 한 스트립에 여러 웨이퍼의 칩이 섞일 수 있습니다.</p>
<p>이 관계는 간선 목록 <code>edges</code>로 주어집니다. 각 원소 <code>[부모, 자식]</code>은 "부모가 자식에 투입되었다"는 뜻입니다.</p>
<ul>
  <li><code>mode</code>가 <code>"back"</code>이면 <b>역추적</b>: <code>node</code>의 모든 조상(부모, 부모의 부모, …)을 return 합니다.</li>
  <li><code>mode</code>가 <code>"forward"</code>이면 <b>순추적</b>: <code>node</code>의 모든 후손 중 이름이 <code>"U-"</code>로 시작하는 것만 return 합니다. 유닛이 아닌 후손을 거쳐서 닿는 유닛도 포함합니다.</li>
</ul>
<p>결과는 중복 없이 사전순으로 정렬한 리스트입니다. <code>node</code> 자신은 넣지 않습니다.</p>
<p class="callout">기록이 잘못 입력되어 같은 간선이 여러 번 있거나 관계가 돌고 도는(순환) 경우도 있습니다. 이때도 무한히 돌지 않고 끝나야 합니다. 목록에 없는 <code>node</code>라면 빈 리스트를 return 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>edges</code>의 길이 ≤ 5,000</li>
  <li>이름은 영문 대문자, 숫자, <code>-</code>로 이루어져 있습니다.</li>
  <li>조상·후손 관계의 깊이는 최대 2,001입니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>U-003의 부모는 S-02, S-02의 부모는 W-01과 W-02입니다. 두 웨이퍼의 칩이 한 스트립에 섞였으므로 두 웨이퍼를 모두 의심해야 합니다.</p>
<p><b>입출력 예 #2</b></p>
<p>접착제 랏 EPX-7은 S-01과 S-03에 쓰였습니다. 그 아래 유닛은 U-001, U-002(S-01), U-004(S-03)입니다. 스트립은 유닛이 아니라 결과에 넣지 않습니다.</p>
""",
    },
    {
        "id": "semi-hsms-timeout",
        "title": "HSMS 연결과 T6·T7 타임아웃",
        "type": "시뮬레이션",
        "level": "Lv. 2",
        "params": ["events", "t6", "t7"],
        "template": "def solution(events, t6, t7):\n    answer = []\n    return answer\n",
        "ref": ref_hsms_sim,
        "examples": [
            [[[0, "connect"], [2, "select_rsp"], [30, "linktest_sent"], [31, "linktest_rsp"], [60, "linktest_sent"], [66, "tick"]], 5, 10],
            [[[0, "connect"], [12, "tick"]], 5, 10],
            [[[0, "connect"], [3, "select_rsp"], [5, "linktest_rsp"], [9, "linktest_sent"], [11, "linktest_sent"], [14, "tick"], [20, "connect"]], 5, 10],
        ],
        "hidden": hidden_hsms_sim,
        "description": """
<h3>문제 설명</h3>
<p>통신 담당 태오는 "설비가 몇 시간에 한 번씩 연결이 끊겼다 붙는다"는 문의를 받았습니다. 원인을 찾으려면 로그의 이벤트를 따라가며 연결 상태가 언제, 왜 바뀌었는지 다시 만들어 봐야 합니다.</p>
<p>HSMS 연결은 세 상태를 오갑니다.</p>
<ul>
  <li><code>NOT_CONNECTED</code>: TCP 연결이 없음 (처음 상태)</li>
  <li><code>NOT_SELECTED</code>: TCP는 연결됐지만 아직 통신 상대로 선택(Select)되지 않음</li>
  <li><code>SELECTED</code>: 메시지를 주고받을 수 있음</li>
</ul>
<p>두 가지 타이머가 있습니다.</p>
<ul>
  <li><b>T7</b>: 연결한 뒤 <code>t7</code>초 안에 선택되지 않으면 연결을 끊습니다. 기한 = 연결 시각 + <code>t7</code></li>
  <li><b>T6</b>: 연결이 살아 있는지 확인하려고 링크테스트를 보낸 뒤 <code>t6</code>초 안에 응답이 없으면 연결을 끊습니다. 기한 = 보낸 시각 + <code>t6</code></li>
</ul>
<p><code>events</code>는 시각 순으로 정렬된 <code>[시각(초), 이벤트]</code> 리스트입니다. 이벤트마다 다음 순서로 처리합니다.</p>
<ol>
  <li><b>먼저 타임아웃을 검사합니다.</b> <code>NOT_SELECTED</code>이고 이벤트 시각 ≥ T7 기한이면 <code>NOT_CONNECTED</code>로 바뀝니다(이유 <code>"T7"</code>). <code>SELECTED</code>이고 응답을 기다리는 링크테스트가 있으며 이벤트 시각 ≥ T6 기한이면 <code>NOT_CONNECTED</code>로 바뀝니다(이유 <code>"T6"</code>). 이 변화의 시각은 이벤트 시각이 아니라 <b>기한 시각</b>으로 적습니다.</li>
  <li>그다음 이벤트를 처리합니다.
    <ul>
      <li><code>connect</code>: <code>NOT_CONNECTED</code>일 때만 <code>NOT_SELECTED</code>로 (이유 <code>"connect"</code>). 연결 시각을 기억합니다.</li>
      <li><code>select_rsp</code>: <code>NOT_SELECTED</code>일 때만 <code>SELECTED</code>로 (이유 <code>"select"</code>).</li>
      <li><code>linktest_sent</code>: <code>SELECTED</code>이고 응답을 기다리는 링크테스트가 없을 때만, 이 시각에 보낸 링크테스트를 기다리기 시작합니다. 이미 기다리는 중이면 무시합니다(먼저 보낸 것의 기한이 유지됩니다).</li>
      <li><code>linktest_rsp</code>: <code>SELECTED</code>이고 기다리는 링크테스트가 있으면 기다림을 끝냅니다. 아니면 무시합니다.</li>
      <li><code>tick</code>: 아무것도 하지 않습니다(시간이 흘렀다는 표시).</li>
    </ul>
  </li>
</ol>
<p>그 밖의 경우(예: 연결되지 않았는데 온 <code>select_rsp</code>)는 모두 무시합니다. 연결이 끊기면 기다리던 링크테스트도 사라집니다. 마지막 이벤트 뒤의 기한은 검사하지 않습니다.</p>
<p>상태가 바뀔 때마다 <code>[시각, 새 상태, 이유]</code>를 모아, 일어난 순서대로 return 하도록 solution 함수를 완성해주세요.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>events</code>의 길이 ≤ 3,000, 시각은 0 이상 정수이고 줄어들지 않습니다.</li>
  <li>1 ≤ <code>t6</code>, <code>t7</code> ≤ 100</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>0초에 연결, 2초에 선택됩니다. 30초 링크테스트는 31초에 응답이 왔습니다. 60초 링크테스트의 기한은 65초인데 66초 이벤트까지 응답이 없어, 65초에 T6으로 끊겼다고 적습니다.</p>
<p><b>입출력 예 #2</b></p>
<p>연결 후 선택되지 않은 채 12초가 되었습니다. T7 기한 10초에 끊겼습니다.</p>
<p><b>입출력 예 #3</b></p>
<p>5초의 응답은 기다리는 링크테스트가 없어 무시합니다. 9초에 보낸 링크테스트를 기다리는 중에 11초에 또 보냈으므로 기한은 그대로 14초입니다. 14초 이벤트에서 기한이 됐으니 T6으로 끊기고, 20초에 다시 연결됩니다.</p>
""",
    },
    {
        "id": "semi-spool-dedupe",
        "title": "스풀에서 쏟아진 이벤트 정리",
        "type": "해시",
        "level": "Lv. 2",
        "params": ["received"],
        "template": "def solution(received):\n    answer = {\"events\": [], \"duplicates\": 0, \"conflicts\": [], \"qty_by_lot\": {}}\n    return answer\n",
        "ref": ref_dedupe,
        "examples": [
            [[_rc("WB-01", "END", "LOT-A", "09:42", "09:42", 240), _rc("WB-01", "END", "LOT-B", "10:30", "11:05", 238),
              _rc("WB-01", "END", "LOT-A", "09:42", "11:05", 240), _rc("WB-01", "START", "LOT-C", "10:40", "11:05")]],
            [[_rc("DA-02", "END", "LOT-K", "13:00", "13:00", 100), _rc("DA-02", "END", "LOT-K", "13:00", "13:20", 98),
              _rc("DA-02", "END", "LOT-K", "15:30", "15:30", 12)]],
        ],
        "hidden": hidden_dedupe,
        "description": """
<h3>문제 설명</h3>
<p>상위 시스템 서버가 40분 동안 멈췄다가 살아났습니다. 그동안 설비들은 보내지 못한 이벤트를 안에 쌓아 두었다가(이것을 <b>스풀링</b>이라고 합니다) 연결되자마자 한꺼번에 보냈습니다. 게다가 일부 설비는 응답을 못 받은 이벤트를 다시 보내기도 해서, 같은 이벤트가 두 번 들어온 것도 있습니다. MES 개발자 지호는 이 이벤트를 깨끗하게 정리해야 합니다.</p>
<p><code>received</code>는 서버가 <b>받은 순서대로</b> 적은 이벤트 목록이고, 각 원소는 <code>{"eqp", "ceid", "lot", "event_time", "recv_time", "qty"}</code>입니다. <code>event_time</code>은 설비에서 실제로 일어난 시각, <code>recv_time</code>은 서버가 받은 시각입니다. <code>qty</code>(수량)는 없는 원소도 있습니다.</p>
<ul>
  <li><b>(eqp, ceid, lot, event_time)</b>이 같으면 같은 이벤트입니다. 받은 시각은 따지지 않습니다. 같은 랏의 같은 이벤트라도 <code>event_time</code>이 다르면(재작업 등) 서로 다른 이벤트입니다.</li>
  <li>같은 이벤트가 또 오면 <b>처음 받은 것</b>을 남깁니다. 나중 것의 <code>qty</code>가 처음 것과 같으면(둘 다 없는 경우 포함) <b>중복</b>으로 세고, 다르면(한쪽에만 있는 경우 포함) <b>충돌</b>로 기록합니다.</li>
</ul>
<p>다음 딕셔너리를 return 하도록 solution 함수를 완성해주세요.</p>
<ul>
  <li><code>"events"</code>: 남긴 이벤트(받은 원소 그대로)를 <code>event_time</code> 순으로. 같으면 받은 순서대로.</li>
  <li><code>"duplicates"</code>: 중복으로 센 개수</li>
  <li><code>"conflicts"</code>: 충돌로 기록한 원소(받은 원소 그대로)를 받은 순서대로</li>
  <li><code>"qty_by_lot"</code>: 남긴 이벤트 중 <code>ceid</code>가 <code>"PROCESS_END"</code>이고 <code>qty</code>가 있는 것의 랏별 수량 합 <code>{랏: 합}</code></li>
</ul>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>received</code>의 길이 ≤ 1,000</li>
  <li>시각은 모두 <code>"YYYY-MM-DDTHH:MM:SS"</code> 형식이라 문자열 비교로 순서를 알 수 있습니다.</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>세 번째 원소는 첫 번째와 키가 같고 수량도 같아 중복입니다. LOT-B의 종료는 10:30에 일어났지만 서버가 멈춰 있어 11:05에 받았습니다. 정리한 결과는 실제로 일어난 순서(09:42 → 10:30 → 10:40)로 놓습니다. 수량은 종료 이벤트만 더해 LOT-A 240, LOT-B 238입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>13:00 종료가 두 번 왔는데 수량이 100과 98로 다릅니다. 처음 것(100)을 남기고 98은 충돌로 기록합니다. 15:30 종료는 발생 시각이 달라 다른 이벤트이므로 LOT-K는 100 + 12 = 112입니다.</p>
""",
    },
    {
        "id": "semi-spc-signals",
        "title": "관리도에서 이상 신호 찾기",
        "type": "구현",
        "level": "Lv. 2",
        "params": ["values", "cl", "sigma", "run"],
        "template": "def solution(values, cl, sigma, run):\n    answer = []\n    return answer\n",
        "ref": ref_spc,
        "examples": [
            [[50, 51, 49, 52, 48, 50.5, 50.2, 50.8, 51.1, 50.9, 51.4, 51.7, 57, 50], 50, 2, 7],
            [[51, 52, 50, 51, 52, 53, 49, 56], 50, 2, 3],
            [[50, 51], 50, 0, 7],
        ],
        "hidden": hidden_spc,
        "description": """
<h3>문제 설명</h3>
<p>와이어 본딩 공정에서는 일정 간격으로 와이어를 당겨 끊어지는 힘(풀 강도)을 측정합니다. 공정 엔지니어 하은이는 측정값을 시간 순으로 찍은 <b>관리도</b>를 보며 공정이 평소와 달라졌는지 판단합니다. 매일 눈으로 보기는 힘들어서 신호를 자동으로 찾는 함수를 만들려고 합니다.</p>
<p>관리도에는 평소 평균인 <b>중심선</b> <code>cl</code>과, 평소 흩어짐의 크기인 표준편차 <code>sigma</code>가 있습니다. 관리 한계는 <code>cl ± 3 × sigma</code>입니다. (관리 한계는 공정이 평소와 같은지 보는 선으로, 제품 합격 기준인 규격 한계와는 다른 것입니다.) 다음 두 규칙으로 신호를 찾습니다.</p>
<ul>
  <li><b>규칙 <code>"out"</code></b>: <code>|값 − cl| &gt; 3 × sigma</code>인 점. 한계와 정확히 같은 값은 신호가 아닙니다.</li>
  <li><b>규칙 <code>"run"</code></b>: 중심선 <b>같은 쪽</b>에 연속으로 놓인 점이 <code>run</code>개가 되는 순간, 그 점의 인덱스에서 한 번 보고합니다. 그 뒤로 같은 쪽이 계속 이어져도 다시 보고하지 않습니다. 중심선과 같은 값이나 반대쪽 점이 나오면 연속이 끊기고, 끊긴 뒤 다시 <code>run</code>개가 되면 다시 보고합니다.</li>
</ul>
<p>신호를 <code>{"index": 인덱스, "rule": 규칙}</code>으로 모아 인덱스 순으로 return 하도록 solution 함수를 완성해주세요. 한 점에서 두 규칙이 모두 걸리면 <code>"out"</code>을 먼저 놓습니다. 한계 밖 점도 중심선의 한쪽에 있으므로 연속에 포함됩니다.</p>
<p class="callout"><code>sigma</code>가 0 이하이면 관리도를 그릴 수 없으므로 문자열 <code>"ERROR"</code>를 return 합니다. <code>values</code>가 비어 있어도 이 검사는 먼저 합니다.</p>
<h3>제한사항</h3>
<ul>
  <li>0 ≤ <code>values</code>의 길이 ≤ 10,000</li>
  <li><code>values</code>, <code>cl</code>, <code>sigma</code>는 정수이거나 소수 둘째 자리까지의 실수입니다. 숨은 테스트에서 한계와 정확히 같은 값은 0.25의 배수로만 나옵니다.</li>
  <li>1 ≤ <code>run</code> ≤ 15</li>
</ul>
<h3>입출력 예 설명</h3>
<p><b>입출력 예 #1</b></p>
<p>관리 한계는 44 ~ 56입니다. 인덱스 5부터 11까지 일곱 점이 모두 50보다 커서 인덱스 11에서 run 신호, 57은 한계를 넘어 인덱스 12에서 out 신호입니다.</p>
<p><b>입출력 예 #2</b></p>
<p>인덱스 0~1의 연속은 50(인덱스 2)에서 끊깁니다. 인덱스 3, 4, 5가 위쪽 세 개라 인덱스 5에서 run 신호. 56은 한계와 같아 신호가 아닙니다.</p>
""",
    },
]


# 같은 폴더의 problems_*.py 모듈(이름순)이 가진 PROBLEMS를 뒤에 붙인다.
# 모듈마다 자기 난수 생성기를 써서, 모듈이 늘어도 다른 문제의 숨은 테스트가 바뀌지 않는다.
import importlib.util as _ilu
for _path in sorted(Path(__file__).resolve().parent.glob("problems_*.py")):
    _spec = _ilu.spec_from_file_location(_path.stem, _path)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    PROBLEMS += _mod.PROBLEMS


def main():
    index = []
    seen = set()
    for p in PROBLEMS:
        if p["id"] in seen:
            raise ValueError(f"문제 ID 중복: {p['id']}")
        seen.add(p["id"])
        ref = p["ref"]
        examples = [{"args": a, "expected": ref(*json.loads(json.dumps(a)))} for a in p["examples"]]
        if "checks" in p and [e["expected"] for e in examples] != p["checks"]:
            raise ValueError(f"{p['id']}: 예제 정답이 직접 계산한 값과 다릅니다")
        hidden = [{"args": a, "expected": ref(*json.loads(json.dumps(a)))} for a in p["hidden"]()]
        data = {
            "id": p["id"], "title": p["title"], "type": p["type"], "level": p["level"],
            "params": p["params"], "template": p["template"],
            "description": p["description"].strip(),
            "examples": examples, "hidden": hidden,
        }
        (OUT / f"{p['id']}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        index.append({k: p[k] for k in ("id", "title", "type", "level")})
        print(f"{p['id']}: 예제 {len(examples)}개, 숨은 테스트 {len(hidden)}개, 예제 정답 {[e['expected'] for e in examples]}")
    # 코드 읽기 문제(kind 가 있는 항목)는 practice/tools/build_code.py 가 쓴다. 여기서는 그대로 둔다
    old = json.loads((OUT / "index.json").read_text(encoding="utf-8")) if (OUT / "index.json").exists() else []
    index += [x for x in old if x.get("kind")]
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
