"""자작 문제 모음. 예제의 기대값은 정답 함수와 별도로 작성한다."""
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import combinations
from math import isqrt
from random import Random

PROBLEMS = []


def _add(origin, slug, title, kind, level, params, ref, hidden, body, limits, samples):
    explanation = "".join(
        f"<p><b>입출력 예 #{i}</b></p>\n<p>{note}</p>\n"
        for i, (_, _, note) in enumerate(samples, 1)
    )
    init = "[]" if isinstance(samples[0][1], list) else "0"
    PROBLEMS.append({
        "origin": origin, "id": "encore-" + slug, "title": title,
        "type": kind, "level": f"Lv. {level}", "params": params,
        "template": f"def solution({', '.join(params)}):\n    answer = {init}\n    return answer\n",
        "ref": ref, "hidden": hidden,
        "examples": [args for args, _, _ in samples],
        "checks": [expected for _, expected, _ in samples],
        "description": f"""<h3>문제 설명</h3>
{body.strip()}
<h3>제한사항</h3>
<ul>{''.join(f'<li>{item}</li>' for item in limits)}</ul>
<h3>입출력 예 설명</h3>
{explanation}""",
    })


def ref_penguins(n):
    squares = {i * i for i in range(1, isqrt(n) + 1)}
    if n in squares:
        return 1
    pairs = {a + b for a in squares for b in squares if a + b <= n}
    if n in pairs:
        return 2
    if any(n - a in pairs for a in squares):
        return 3
    return 4  # 라그랑주의 네 제곱수 정리


def hidden_penguins():
    rng = Random(9001)
    values = [1, 2, 3, 4, 7, 8, 11, 15, 18, 22, 28, 31, 32, 48, 50, 63, 112, 127, 310, 998, 49729, 49999, 50000]
    return [[n] for n in values + rng.sample(range(500, 4000), 9)]


_add([1], "penguin-booth", "펭귄 졸업 앨범", "DP", 2, ["n"], ref_penguins, hidden_penguins, """
<p>남극 유치원 졸업식 날, 사진관에 펭귄 <code>n</code>마리가 찾아왔습니다. 사진사는 어제 단체 사진 맨 끝에 선 친구 둘이 잘리는 바람에 오늘은 카메라를 천장에 달았습니다.</p>
<p>바닥에는 발자국이 정사각형으로 찍혀 있습니다. 사진을 찍을 때마다 한 줄에 서는 펭귄 수와 줄 수를 <b>같은 양의 정수</b>로 정하고 빈자리 없이 채웁니다. 한 마리만 찍어도 되고, 여러 장을 같은 크기로 찍어도 됩니다.</p>
<p>모든 펭귄이 딱 한 장씩 나오도록 찍을 때 필요한 사진의 최소 장수를 반환하세요.</p>
""", ["1 ≤ <code>n</code> ≤ 50,000", "<code>n</code>은 정수입니다."], [
    ([12], 3, "2줄에 2마리씩 세워 세 번 찍으면 12마리가 모두 나옵니다. 먼저 3줄에 3마리를 세우면 남은 세 마리는 한 마리씩 찍어야 해서 총 네 장이 됩니다."),
    ([23], 4, "4 × 4로 한 장을 찍고 남은 7마리는 2 × 2, 1 × 1, 1 × 1, 1 × 1로 찍으면 다섯 장입니다. 대신 3 × 3 두 장과 2 × 2 한 장, 독사진 한 장으로 23마리를 담을 수 있습니다."),
    ([36], 1, "한 줄에 6마리씩 6줄을 세우면 한 장에 모두 들어옵니다."),
])


def ref_soup(kitchen, turn):
    rows, cols = len(kitchen), len(kitchen[0])
    queue = [(0, 0, 0, -1)]
    done = set()
    while queue:
        t, r, c, prev = heappop(queue)
        if (r, c) == (rows - 1, cols - 1):
            return t
        if (r, c, prev) in done:
            continue
        done.add((r, c, prev))
        for d, (dr, dc) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            y, x = r + dr, c + dc
            if 0 <= y < rows and 0 <= x < cols and kitchen[y][x] == ".":
                heappush(queue, (t + 1 + (turn if prev not in (-1, d) else 0), y, x, d))
    return -1


def hidden_soup():
    rng = Random(9002)
    cases = [[["."], 1], [[".."], 8], [[".", ".", "."], 5], [["..", ".."], 2],
             [[".#", "#."], 1], [["...", "##.", "...", ".##", "..."], 9],
             [["..#..", ".....", ".#.#.", "...#."], 7]]
    for i in range(20):
        m, n = rng.randint(4, 20), rng.randint(4, 20)
        grid = ["".join(rng.choices("...#", k=n)) for _ in range(m)]
        grid[0], grid[-1] = "." + grid[0][1:], grid[-1][:-1] + "."
        cases.append([grid, rng.choice([1, 3, 10, 100])])
    cases.append([["." * 80] * 80, 100])
    cases.append([["." * 80 if i % 2 == 0 else "#" * 79 + "." if i % 4 == 1 else "." + "#" * 79
                   for i in range(79)], 1])
    return cases


_add([2], "soup-skates", "롤러스케이트로 국 배달", "최단경로", 3, ["kitchen", "turn"], ref_soup, hidden_soup, """
<p>스케이트장 매점의 신메뉴는 뚝배기 미역국입니다. 첫 주문을 받아 든 아리는 코너를 돌다 미역 한 가닥을 천장에 붙였습니다. 이번엔 방향을 바꿀 때마다 멈춰서 국물이 잔잔해질 때까지 기다리기로 합니다.</p>
<p><code>kitchen</code>은 매점 바닥을 위에서 내려다본 문자열 배열입니다. 맨 왼쪽 위에서 출발해 맨 오른쪽 아래 손님에게 갑니다. <code>.</code>은 빈칸이고 <code>#</code>은 식탁입니다.</p>
<ul><li>상하좌우로 이웃한 빈칸으로 한 칸 가는 데 1초가 걸립니다. 바닥 밖으로 나갈 수 없습니다.</li>
<li>첫걸음은 어느 방향이든 바로 뗍니다. 그 뒤로는 직전과 다른 방향으로 가기 직전에 <code>turn</code>초를 더 기다립니다. 되돌아갈 때도 같습니다.</li></ul>
<p>손님에게 닿기까지 걸리는 최소 시간을 초 단위로 반환하세요. 갈 수 없다면 <code>-1</code>을 반환하세요.</p>
""", ["가로와 세로는 각각 1~80칸이며 모든 행의 길이는 같습니다.", "출발 칸과 도착 칸은 빈칸입니다.", "<code>turn</code>은 1~100의 정수입니다."], [
    ([["....", ".##.", "...."], 4], 9, "오른쪽으로 세 칸 가서 4초를 기다린 뒤 아래로 두 칸 내려갑니다. 총 3 + 4 + 2 = 9초입니다."),
    ([["...", "##.", "...", ".##", "..."], 2], 18, "오른쪽 → 아래 → 왼쪽 → 아래 → 오른쪽으로 두 칸씩 갑니다. 이동에 10초, 네 번 멈추는 데 8초가 걸립니다."),
    ([[".#", "#."], 3], -1, "두 식탁 사이로 대각선 이동을 할 수 없어 출발 칸을 떠날 수 없습니다."),
])


def ref_fireflies(refill, swarm, nights):
    m, n = len(refill), len(refill[0])
    fuel = [[6] * n for _ in range(m)]
    cells = [[Counter() for _ in row] for row in refill]
    for r, c, size in swarm:
        cells[r][c][size] += 1
    for _ in range(nights):
        after = [[Counter() for _ in row] for row in refill]
        for r in range(m):
            for c in range(n):
                left, residue, births = fuel[r][c], 0, 0
                for size, count in sorted(cells[r][c].items()):
                    alive = min(count, left // size)
                    left -= alive * size
                    residue += (count - alive) * (size // 2)
                    if alive:
                        after[r][c][size + 1] += alive
                        if (size + 1) % 4 == 0:
                            births += alive
                fuel[r][c] = left + residue + refill[r][c]
                if births:
                    for y in range(max(0, r - 1), min(m, r + 2)):
                        for x in range(max(0, c - 1), min(n, c + 2)):
                            if (r, c) != (y, x):
                                after[y][x][1] += births
        cells = after
    return sum(sum(cell.values()) for row in cells for cell in row)


def hidden_fireflies():
    rng = Random(9003)
    cases = [[[[0]], [], 100], [[[2]], [[0, 0, 7]], 1], [[[0]], [[0, 0, 4], [0, 0, 2]], 1],
             [[[0]], [[0, 0, 4], [0, 0, 3], [0, 0, 4]], 2],
             [[[0, 0]], [[0, 0, 3]] * 2, 1], [[[0] * 3 for _ in range(3)], [[1, 1, 3]], 2]]
    for i in range(19):
        m, n = rng.randint(1, 6), rng.randint(1, 6)
        refill = [[rng.randint(0, 16) for _ in range(n)] for _ in range(m)]
        swarm = [[rng.randrange(m), rng.randrange(n), rng.randint(1, 9)] for _ in range(m * n * 2)]
        cases.append([refill, swarm, rng.randint(1, 35)])
    cases.append([[[20] * 10 for _ in range(10)], [[r, c, 3] for r in range(10) for c in range(10)], 300])
    return cases


_add([3], "lantern-nursery", "도깨비불 야간 보육원", "구현", 3, ["refill", "swarm", "nights"],
     ref_fireflies, hidden_fireflies, """
<p>보육원 원장님은 사흘째 출근하자마자 출석부를 고치고 있습니다. 어제까지만 해도 빈방이었는데, 아침에 보니 꼬마 도깨비불들이 옹기종기 모여 있습니다. 창문을 닫아도 소용없습니다. 벽을 통과하거든요.</p>
<p>직사각형으로 붙어 있는 방마다 처음에 기름이 6방울씩 있습니다. <code>swarm</code>의 각 원소 <code>[r, c, s]</code>는 위에서 r행, 왼쪽에서 c열인 방에 크기 s인 불이 하나 있다는 뜻입니다. 행과 열은 0부터 셉니다.</p>
<p>매일 밤 다음 일을 순서대로 진행합니다.</p>
<ol><li>방마다 <b>작은 불부터</b> 자기 크기만큼 기름을 마시고 크기가 1 커집니다. 기름이 부족한 불은 한 방울도 마시지 못하고 꺼집니다. 크기가 같으면 어느 쪽이 먼저 마셔도 됩니다.</li>
<li>모두 식사를 마치면 꺼진 불마다 꺼질 때 크기를 2로 나눈 몫만큼 방에 기름을 남깁니다.</li>
<li>식사를 마친 뒤 크기가 4의 배수가 된 불은 저마다 상하좌우와 대각선으로 이웃한 모든 방에 크기 1인 불을 하나씩 보냅니다. 원래 불은 그대로 남고 새 불은 다음 밤부터 기름을 마십니다. 건물 밖으로는 보내지 않습니다.</li>
<li>각 방에 <code>refill[r][c]</code>방울씩 기름을 보충합니다. 남은 기름은 이월됩니다.</li></ol>
<p><code>nights</code>번의 밤이 지난 뒤 보육원 전체에 남은 불의 수를 반환하세요.</p>
""", ["<code>refill</code>의 행과 열은 각각 1~10개이며 각 원소는 0~20의 정수입니다.",
      "<code>swarm</code>의 길이는 0~200입니다. 좌표는 건물 안이며 같은 방에 여러 불이 있을 수 있습니다. 처음 크기는 1~10입니다.",
      "<code>nights</code>는 1~300입니다. 모든 입력값은 정수입니다."], [
    ([[[0, 0], [0, 0]], [[0, 0, 3]], 2], 3, "첫날 밤 불이 기름 3방울을 마시고 크기 4가 됩니다. 이웃 세 방에 불을 하나씩 보냅니다. 둘째 밤 원래 방에는 3방울뿐이라 큰 불은 꺼지고, 이웃 방의 세 불은 크기 2가 됩니다."),
    ([[[0]], [[0, 0, 5], [0, 0, 2], [0, 0, 3]], 1], 2, "크기 2와 3인 불이 차례로 마시면 1방울이 남습니다. 크기 5인 불은 꺼져서 2방울을 남깁니다. 크기 4가 된 불은 이웃 방이 없어 꼬마 불을 보내지 못합니다."),
])


def ref_clown(target, acts):
    best = [0]
    for need in range(1, target + 1):
        best.append(min(time + best[max(0, need - laughs)] for time, laughs in acts))
    return best[-1]


def hidden_clown():
    rng = Random(9004)
    cases = [[1, [[90, 1], [1, 100]]], [999, [[3, 2]]], [12, [[3, 4], [7, 10]]],
             [6, [[5, 6], [2, 4]]], [14, [[10, 8], [9, 8], [8, 6]]]]
    for i in range(18):
        acts = [[rng.randint(1, 100), rng.randint(1, 100)] for _ in range(rng.randint(1, 20))]
        cases.append([rng.randint(2, 400), acts])
    cases.append([5000, [[rng.randint(1, 100), i] for i in range(1, 31)]])
    return cases


_add([4], "clown-egg", "용의 알을 웃겨라", "DP", 2, ["target", "acts"], ref_clown, hidden_clown, """
<p>용의 알에 금이 갔습니다. 안에서 들리는 소리는 쩍쩍이 아니라 킥킥. 아기 용은 광대가 넘어질 때마다 웃다가 껍질을 조금씩 깨고 있습니다. 광대는 무릎이 더 아파지기 전에 공연을 끝내고 싶습니다.</p>
<p>지금부터 아기 용이 <code>target</code>번 이상 웃으면 알이 열립니다. <code>acts</code>의 각 원소는 <code>[공연 시간(초), 웃는 횟수]</code>입니다. 같은 재주를 몇 번이고 다시 보여 줘도 매번 똑같이 웃습니다.</p>
<p>광대는 한 번에 한 가지 재주만 부리며, 시작한 재주는 끝까지 합니다. 웃은 횟수는 재주가 끝날 때 한꺼번에 셉니다. 알이 열리기까지 필요한 최소 공연 시간을 초 단위로 반환하세요.</p>
""", ["1 ≤ <code>target</code> ≤ 5,000", "재주는 1~30가지입니다. 시간과 웃는 횟수는 각각 1~100입니다.", "모든 입력값은 정수입니다."], [
    ([10, [[3, 4], [8, 10], [2, 3]]], 7, "첫 재주 한 번에 4번, 세 번째 재주 두 번에 6번 웃습니다. 총 10번 웃는 데 3 + 2 + 2 = 7초가 걸립니다."),
    ([9, [[4, 6], [10, 9]]], 8, "첫 재주를 두 번 하면 8초 만에 12번 웃습니다. 딱 9번 웃기는 두 번째 재주보다 2초 빠릅니다."),
])


def ref_mirror(target):
    best = [(0, 0)]
    for x in range(1, target + 1):
        t, e = best[x - 1]
        score = (t + 1, e + 1)
        if x % 3 == 0:
            t, e = best[x // 3]
            score = min(score, (t + 1, e + 3))
        root = isqrt(x)
        if x > 1 and root * root == x:
            t, e = best[root]
            score = min(score, (t + 1, e + 5))
        best.append(score)
    return list(best[target])


def hidden_mirror():
    rng = Random(9005)
    targets = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 16, 18, 25, 27, 36, 81, 243, 255, 256, 257, 625,
               6561, 65536, 99999, 100000]
    return [[x] for x in targets + rng.sample(range(300, 5000), 12)]


_add([5], "mirror-ducks", "거울 속 오리 떼", "DP", 2, ["target"], ref_mirror, hidden_mirror, """
<p>마술사가 빈 거울을 무대에 올렸습니다. 객석에서 아이 하나가 “오리도 나와요?” 하고 묻자, 옆자리 친구가 냅다 주문을 넣습니다. “그럼 딱 <code>target</code>마리요!”</p>
<p>처음에 거울 속 오리는 0마리입니다. 마술사는 1초마다 아래 주문 하나를 골라 외칩니다. 현재 오리가 <code>x</code>마리일 때 주문이 끝나면 다음과 같이 바뀝니다.</p>
<ul><li>꽥! 깃털 1개를 써서 <b>x + 1</b>마리로 만듭니다.</li>
<li>메아리! 깃털 3개를 써서 <b>3 × x</b>마리로 만듭니다.</li>
<li>맞거울! 깃털 5개를 써서 <b>x × x</b>마리로 만듭니다.</li></ul>
<p>오리 수를 정확히 맞추는 데 걸리는 <b>최소 시간</b>을 구하세요. 그 시간 안에 끝나는 방법 중 깃털을 가장 적게 쓰는 방법을 골라 <code>[걸린 초, 쓴 깃털 수]</code>를 반환하세요. 깃털은 넉넉히 있습니다.</p>
""", ["<code>target</code>은 0 이상 100,000 이하의 정수입니다."], [
    ([4], [3, 5], "0 → 1 → 3 → 4는 3초에 깃털 5개가 듭니다. 0 → 1 → 2 → 4도 3초지만 맞거울을 써서 깃털이 7개 듭니다. 한 마리씩만 불러 4개를 쓰면 4초가 걸려 늦습니다."),
    ([16], [4, 10], "0 → 1 → 3 → 4 → 16으로 바꿉니다. 마지막에 맞거울을 써서 깃털이 모두 1 + 3 + 1 + 5 = 10개 듭니다."),
    ([0], [0, 0], "이미 주문받은 수와 같아서 마술사는 빈 거울을 보여 주고 인사합니다."),
])


def ref_rain(roof):
    m, n = len(roof), len(roof[0])
    tiles = [(h, r, c) for r, row in enumerate(roof) for c, h in enumerate(row) if h > 0]
    routes = [[0] * n for _ in roof]
    routes[0][0] = 1
    for h, r, c in sorted(tiles, reverse=True):
        for y, x in ((r + 1, c), (r - 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= y < m and 0 <= x < n and 0 < roof[y][x] < h:
                routes[y][x] = (routes[y][x] + routes[r][c]) % 1000000007
    return routes[-1][-1]


def hidden_rain():
    rng = Random(9006)
    cases = [[[[1]]], [[[3, 2, 1]]], [[[5], [4], [4], [1]]], [[[2, 0], [0, 1]]],
             [[[9, 8, 7], [0, 0, 6], [3, 4, 5], [2, 0, 0], [1, 0, 1]]],
             [[[9, 8, 7], [2, 3, 6], [1, 0, 5]]], [[[4, 3], [2, 10]]],
             [[[15, 6, 5, 4], [14, 7, 0, 3], [13, 8, 0, 2], [12, 11, 0, 1]]]]
    for i in range(18):
        m, n = rng.randint(4, 16), rng.randint(4, 16)
        grid = [[0 if rng.random() < 0.16 else (m+n-r-c)*5 + rng.randint(0, i%11)
                 for c in range(n)] for r in range(m)]
        grid[0][0], grid[-1][-1] = 999, 1
        cases.append([grid])
    cases.append([[[300 - r - c for c in range(120)] for r in range(120)]])
    cases.append([[[10000 - (r * 90 + (89 - c if r % 2 else c)) for c in range(90)] for r in range(91)]])
    return cases


_add([6, 10], "rain-recital", "빗방울 독주회", "DP", 3, ["roof"], ref_rain, hidden_rain, """
<p>양철 지붕을 두드리던 빗방울 하나가 지붕 끝 종을 발견했습니다. 마지막 음은 꼭 저 종으로 내고 싶습니다. 구멍만 잘 피하면 될 것 같은데, 옆으로 난 홈을 보니 한참 돌아가도 종까지 갈 수 있겠습니다.</p>
<p><code>roof</code>는 각 칸의 높이를 적은 직사각형 지도입니다. 0은 구멍이고 양수는 양철판의 높이입니다. 빗방울은 왼쪽 위 칸에서 시작합니다.</p>
<ul><li>매번 위, 아래, 왼쪽, 오른쪽으로 맞닿은 칸 중 <b>현재보다 높이가 낮은 양철판</b> 하나를 골라 굴러갑니다. 구멍에 들어가거나 칸을 뛰어넘을 수 없습니다.</li>
<li>오른쪽 아래 칸에 닿는 즉시 종이 울립니다. 그 전에 멈추면 연주에 실패합니다.</li></ul>
<p>종을 울릴 수 있는 경로가 몇 개인지 구해 <b>1,000,000,007로 나눈 나머지</b>를 반환하세요. 길이가 달라도 모두 세며, 지나간 칸의 순서가 다르면 다른 경로입니다.</p>
""", ["행과 열은 각각 1~120개입니다.", "각 값은 0~100,000의 정수입니다. 출발 칸과 종이 있는 칸은 양철판입니다.",
      "출발 칸에 종이 있으면 움직이지 않는 경로 하나를 셉니다."], [
    ([[[5, 4, 3], [4, 0, 2], [3, 2, 1]]], 2, "가운데가 뚫렸습니다. 위쪽 가장자리를 따라가다 내려오거나, 왼쪽 가장자리를 따라가다 오른쪽으로 움직이는 두 길이 남습니다."),
    ([[[13, 12, 11], [0, 0, 10], [7, 8, 9], [6, 0, 0], [5, 4, 3]]], 1, "13에서 오른쪽으로 출발해 11에서 아래로 꺾습니다. 9에서 왼쪽으로 두 칸 돌아 7에 닿으면 6 → 5 → 4 → 3으로 종까지 갈 수 있습니다. 이 길이 유일합니다."),
    ([[[9, 8, 7], [0, 0, 6], [3, 4, 5], [2, 0, 0], [1, 1, 1]]], 0, "5에서 왼쪽으로 꺾어 3까지 갑니다. 2에서 맨 아래 줄로 내려가도 높이가 같은 칸으로는 갈 수 없어 종이 울리지 않습니다."),
])


def ref_burrows(n, tunnels):
    parent = list(range(n + 1))
    sizes = [1] * (n + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    cost = 0
    remaining = n
    # 같은 비용에서는 입력 순서를 보존해야 독창자 후보도 결정된다.
    for a, b, fee in sorted(tunnels, key=lambda e: e[2]):
        if remaining == 2:
            break
        a, b = find(a), find(b)
        if a != b:
            if sizes[a] < sizes[b]:
                a, b = b, a
            parent[b] = a
            sizes[a] += sizes[b]
            cost += fee
            remaining -= 1
    k = sizes[find(1)]
    return [cost, k * (n - k)]


def _roads(rng, n, count, cap):
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    edges, taken = [], set()

    def add(a, b):
        pair = (min(a, b), max(a, b))
        if pair not in taken:
            edges.append([a, b, rng.randint(1, cap)])
            taken.add(pair)

    for i in range(1, n):
        add(labels[i], labels[rng.randrange(i)])
    while len(edges) < count:
        add(*rng.sample(labels, 2))
    rng.shuffle(edges)
    return edges


def hidden_burrows():
    rng = Random(9007)
    cases = [[2, [[1, 2, 5]]], [3, [[1, 2, 3], [2, 3, 2]]],
             [4, [[3, 4, 1], [1, 2, 1], [1, 3, 1]]],
             [4, [[3, 4, 1], [1, 3, 1], [1, 2, 1]]],
             [5, [[1, 2, 2], [3, 1, 1], [2, 3, 1], [3, 4, 4], [5, 4, 3]]]]
    for i in range(20):
        n = rng.randint(5, 75)
        cases.append([n, _roads(rng, n, 2*n, rng.choice([1, 3, 8, 200]))])
    cases.append([6000, _roads(rng, 6000, 15000, 1000000)])
    cases.append([5000, [[i, i+1, 1] for i in range(1, 5000)]])
    return cases


_add([7, 12], "mole-duet", "두더지 합창단의 방음 공사", "그래프", 3, ["n", "tunnels"],
     ref_burrows, hidden_burrows, """
<p>두더지 합창단은 높은 파트와 낮은 파트를 따로 연습하려 합니다. 지금은 1번 굴에서 헛기침만 해도 맨 끝 굴에서 “물 마셔!” 하는 소리가 들립니다. 연습할 때만 굴 사이의 방음문을 몇 개 골라 열기로 했습니다.</p>
<p>1번부터 <code>n</code>번까지 각 굴에 단원이 한 마리씩 삽니다. <code>tunnels</code>의 각 원소 <code>[a, b, w]</code>는 a번과 b번 사이의 문을 여는 데 w원이 든다는 뜻입니다. 문은 처음에 모두 닫혀 있고, 열린 문을 따라 양쪽으로 소리가 퍼집니다.</p>
<p>문을 열어 단원들을 <b>정확히 두 무리</b>로 나누세요. 같은 무리끼리는 몇 개의 문을 거치든 서로 소리가 들리고 다른 무리의 소리는 전혀 들리지 않아야 합니다. 혼자 연습하는 무리도 괜찮습니다.</p>
<ul><li>여는 데 든 총비용이 가장 작은 방안을 고릅니다.</li>
<li>동률이면 <code>tunnels</code>의 앞에서부터 두 방안을 비교해 처음으로 선택이 다른 문을 <b>여는 쪽</b>을 우선합니다.</li></ul>
<p>결정된 두 무리에서 한 명씩 독창자를 뽑습니다. <code>[총비용, 독창자 두 명을 뽑는 방법 수]</code>를 반환하세요. 같은 두 명을 순서만 바꿔 뽑는 것은 한 번만 셉니다.</p>
""", ["2 ≤ <code>n</code> ≤ 6,000, 문은 최대 15,000개입니다.",
      "모든 값은 정수입니다. 1 ≤ a, b ≤ n, a ≠ b, 1 ≤ w ≤ 1,000,000입니다.",
      "두 굴 사이에는 문이 최대 하나이고, 모두 열면 모든 단원이 서로의 소리를 들을 수 있습니다."], [
    ([5, [[1, 2, 2], [2, 3, 1], [1, 3, 4], [4, 5, 3], [3, 4, 7]]], [6, 6],
     "1번과 2번, 2번과 3번, 4번과 5번 사이의 문을 엽니다. 비용은 2 + 1 + 3 = 6원입니다. 세 명 중 한 명과 두 명 중 한 명을 뽑으니 6가지입니다."),
    ([4, [[1, 2, 3], [2, 3, 3], [3, 4, 3]]], [6, 3],
     "어떤 두 문을 열어도 6원입니다. 첫째와 둘째 문을 여는 방안이 우선이므로 4번이 혼자 남습니다. 4번과 함께 부를 독창자만 고르면 되어 3가지입니다."),
    ([2, [[2, 1, 1]]], [0, 1], "이미 두 무리라 문을 열 필요가 없습니다. 두 단원이 모두 독창자가 됩니다."),
])


def ref_masks(start, slips):
    rack = defaultdict(list)
    for a, b in sorted(slips, reverse=True):
        rack[a].append(b)
    order, path = [], [start]
    while path:
        out = rack[path[-1]]
        if out:
            path.append(out.pop())
        else:
            order.append(path.pop())
    return order[::-1]


def hidden_masks():
    rng = Random(9008)
    cases = [["A", [["A", "A"]]], ["B", [["B", "A"], ["B", "C"], ["C", "B"]]],
             ["X", [["X", "B"], ["B", "X"], ["X", "B"]]],
             ["Z", [["Z", "Z"], ["Z", "A"], ["A", "Z"]]]]
    for n in [*range(2, 19), 80, 350, 3000]:
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:rng.randint(2, 26)]
        path = rng.choices(letters, k=n + 1)
        slips = [[a, b] for a, b in zip(path, path[1:])]
        rng.shuffle(slips)
        cases.append([path[0], slips])
    cases.append(["A", [["A", "A"] for _ in range(3000)]])
    return cases


_add([8], "mask-bis", "탈바꿈 앙코르", "그래프", 3, ["start", "slips"], ref_masks, hidden_masks, """
<p>탈춤 공연이 끝나자 꼬마 관객들이 보고 싶은 변신을 쪽지에 적어 무대로 던졌습니다. 배우는 아직 <code>start</code> 탈을 쓰고 있습니다. 막이 내리기 전까지 쪽지를 한 장도 남기지 않겠다고 약속했습니다.</p>
<p><code>slips</code>의 쪽지 <code>[a, b]</code>를 쓰려면 현재 a 탈을 쓰고 있어야 합니다. 쪽지를 쓰면 b 탈로 바뀝니다. a와 b가 같으면 같은 탈로 한 바퀴 돕니다. 똑같은 쪽지가 여러 장이면 그만큼 공연해야 합니다. 쪽지 없이 탈을 바꿀 수는 없습니다.</p>
<p>쪽지를 원하는 순서로 한 번씩 모두 쓰세요. 처음 탈부터 쪽지를 쓸 때마다 보이는 탈까지 순서대로 담은 배열을 반환하세요. 가능한 배열이 여러 개라면 처음으로 다른 자리의 글자가 알파벳순으로 앞서는 배열을 고르세요.</p>
""", ["탈 이름은 각각 영문 대문자 한 글자입니다.", "쪽지는 1~3,000장이며 모두 쓸 수 있는 순서가 반드시 있습니다."], [
    (["B", [["B", "A"], ["B", "D"], ["D", "B"]]], ["B", "D", "B", "A"],
     "처음부터 A로 바꾸면 다음에 쓸 수 있는 쪽지가 없습니다. D로 바꿨다가 B로 돌아온 뒤 마지막에 A로 바꿉니다."),
    (["M", [["M", "Z"], ["M", "A"], ["A", "M"], ["Z", "M"], ["M", "A"], ["A", "M"]]],
     ["M", "A", "M", "A", "M", "Z", "M"], "M에서 A로 갔다 오는 공연을 두 번 할 수 있습니다. Z를 먼저 보여 주는 순서도 가능하지만 두 번째 자리에서 A가 앞섭니다. 세 번째 자리가 M으로 같을 때도 다음에 A가 오도록 합니다."),
])


def ref_signal(n, pipes):
    graph = [[] for _ in range(n + 1)]
    for a, b, w in pipes:
        graph[a].append((b, w))
        graph[b].append((a, w))
    best = [float("inf")] * (n + 1)
    best[1] = 0
    queue = [(0, 1)]
    while queue:
        t, a = heappop(queue)
        if t != best[a]:
            continue
        for b, w in graph[a]:
            if t + w < best[b]:
                best[b] = t + w
                heappush(queue, (best[b], b))
    return [min(a for a, w in graph[b] if best[a] + w == best[b]) for b in range(2, n + 1)]


def hidden_signal():
    rng = Random(9009)
    cases = [[1, []], [2, [[2, 1, 1000000]]],
             [4, [[1, 3, 1], [3, 4, 5], [2, 4, 1], [1, 2, 5]]],
             [5, [[1, 4, 1], [4, 2, 2], [2, 5, 3], [1, 3, 2], [3, 5, 4]]],
             [3, [[1, 2, 3], [2, 3, 4], [1, 3, 7]]]]
    for i in range(20):
        n = rng.randint(8, 90)
        cases.append([n, _roads(rng, n, n*3, rng.choice([1, 2, 7, 500]))])
    cases.append([4000, _roads(rng, 4000, 12000, 1000)])
    cases.append([4000, [[i, i+1, 1000000] for i in range(1, 4000)]])
    return cases


_add([9], "whale-whistle", "고래 호텔의 기상 나팔", "최단경로", 3, ["n", "pipes"], ref_signal, hidden_signal, """
<p>해저 호텔에서는 매일 아침 1번 방의 고래가 기상 나팔을 붑니다. 방마다 여러 관에서 같은 나팔 소리가 조금씩 늦게 들려오는 통에, 손님들은 첫 소리에 깼다가 두 번째 소리에 화를 냅니다.</p>
<p>방은 1번부터 <code>n</code>번까지입니다. <code>pipes</code>의 각 원소 <code>[a, b, t]</code>는 소리가 a번 방과 b번 방 사이의 관을 어느 쪽으로든 통과하는 데 t초가 걸린다는 뜻입니다. 방에 도착한 소리는 즉시 다른 관으로 퍼집니다.</p>
<p>각 방에서는 <b>모든 관이 열려 있을 때 처음 소리가 들리는 시각</b>을 그대로 유지하고 싶습니다. 그래서 1번을 제외한 각 방에서 그 시각에 소리가 들어오는 관 하나만 수신용으로 남깁니다. 동시에 여러 관에서 처음 소리가 들리면 <b>관의 반대쪽 방 번호가 가장 작은 것</b>을 고릅니다. 소리를 다른 방에 보내는 데는 제약이 없습니다.</p>
<p>2번 방부터 n번 방까지 차례로, 남긴 관의 반대쪽 방 번호를 배열에 담아 반환하세요.</p>
""", ["1 ≤ <code>n</code> ≤ 4,000, 관은 최대 12,000개입니다. 모든 값은 정수입니다.",
      "1 ≤ a, b ≤ n, a ≠ b, 1 ≤ t ≤ 1,000,000입니다.",
      "두 방 사이에는 관이 최대 하나입니다. 모든 방에 소리가 도달합니다."], [
    ([4, [[1, 2, 7], [1, 3, 2], [2, 3, 1], [2, 4, 2], [3, 4, 3]]], [3, 1, 2],
     "3번은 2초에, 2번은 3번을 거쳐 3초에 소리를 듣습니다. 4번에는 2번과 3번에서 모두 5초에 소리가 들어오므로 번호가 작은 2번을 고릅니다."),
    ([3, [[1, 3, 4], [3, 2, 3], [1, 2, 7]]], [1, 1],
     "2번에는 1번에서 바로 와도 3번을 거쳐도 7초가 걸립니다. 1번과 연결된 관을 남깁니다. 3번 역시 1번에서 온 소리를 먼저 듣습니다."),
])


def ref_ribbons(sky):
    height, width = len(sky), len(sky[0])
    busy = [[tile == "#" for tile in row] for row in sky]

    def fly(r, c):
        busy[r][c] = True
        if c == width - 1:
            return True
        for y in (r - 1, r, r + 1):
            if 0 <= y < height and not busy[y][c + 1] and fly(y, c + 1):
                return True
        return False

    return sum(fly(r, 0) for r in range(height) if sky[r][0] == ".")


def hidden_ribbons():
    rng = Random(9011)
    cases = [[[".."]], [[".#."]], [["..", ".."]], [[".#", "#."]], [["##", "##"]],
             [["..#.", ".#..", ".#.."]], [[".#.", "#.#", ".#."]], [["....", "####", "...."]]]
    for i in range(19):
        m, n = rng.randint(3, 32), rng.randint(3, 32)
        cases.append([["".join(rng.choices(".#", weights=(5, i%4+1), k=n)) for _ in range(m)]])
    cases.append([["." * 179 + "#"] * 600])
    cases.append([["".join(rng.choices("...#", k=180)) for _ in range(900)]])
    return cases


_add([11], "kite-tails", "꼬리가 긴 가오리연", "그리디", 3, ["sky"], ref_ribbons, hidden_ribbons, """
<p>마을 연날리기 대회에서는 가오리연을 왼쪽 언덕에서 띄워 오른쪽 언덕에 내려놓습니다. 문제는 올해 유행하는 꼬리입니다. 어찌나 긴지 연이 착륙하고도 꼬리 끝은 출발한 자리에 남습니다.</p>
<p>하늘을 칸으로 나눈 지도 <code>sky</code>가 문자열 배열로 주어집니다. <code>.</code>은 빈 하늘이고 <code>#</code>은 나뭇가지입니다.</p>
<ul><li>연마다 맨 왼쪽 열의 빈칸에서 출발해 맨 오른쪽 열의 빈칸에 도착해야 합니다.</li>
<li>한 번에 한 열씩 오른쪽으로 갑니다. 행은 그대로 두거나 한 칸 위 또는 아래로 옮길 수 있습니다. 지도 밖이나 나뭇가지로는 갈 수 없습니다.</li>
<li>출발과 도착을 포함해 지나간 모든 칸에 꼬리가 남습니다. 서로 다른 연이 <b>같은 칸</b>을 쓸 수 없습니다. 칸과 칸 사이에서 대각선으로 교차하는 것은 괜찮습니다.</li></ul>
<p>오른쪽 언덕까지 보낼 수 있는 연의 최대 개수를 반환하세요.</p>
""", ["행의 수는 1~900개, 열의 수는 2~180개입니다.", "행마다 길이가 같고 <code>.</code>과 <code>#</code>만 들어 있습니다."], [
    ([["..#.", ".#..", "...."]], 2, "행을 위부터 1, 2, 3이라 부르겠습니다. 첫 연은 1 → 1 → 2 → 2행으로 보내고 둘째 연은 계속 3행으로 보냅니다. 두 번째 열에 빈칸이 두 개뿐이라 세 번째 연은 보낼 수 없습니다."),
    ([[".#.", "#.#", ".#."]], 1, "위와 아래에서 각각 출발할 수 있지만 둘 다 한가운데 칸을 지나야 합니다. 하나만 골라 띄웁니다."),
    ([["..#.", "..#."]], 0, "세 번째 열 전체가 나뭇가지에 막혀 있습니다."),
])


def ref_haunt(crews, guests):
    groups = []
    for i in range(0, min(len(guests), 4 * sum(crews)), 4):
        batch = guests[i:i+4]
        groups.append((batch.count("D"), batch.count("V"), batch.count("G")))
    costs = ((1, 1, 1), (4, 1, 1), (16, 4, 1))
    # D 하나를 경력에 맡길 때 신입 대비 12초를 아낀다. V 네 명의 절약분도 최대 12초다.
    teams = (costs[k] for k, count in enumerate(crews) for _ in range(count))
    return sum(sum(n * t for n, t in zip(batch, team))
               for batch, team in zip(sorted(groups, reverse=True), teams))


def hidden_haunt():
    rng = Random(9013)
    cases = [[[1, 0, 0], "D"], [[0, 1, 0], "DVGVG"], [[0, 0, 1], "DDDDDD"],
             [[1, 1, 0], "GGGGD"], [[0, 1, 1], "VVVVD"], [[1, 1, 1], "VVVVGGGGDDDDDDDD"],
             [[1, 0, 1], "DVGGDD"], [[0, 0, 2], "GVD"]]
    for i in range(18):
        counts = [rng.randint(0, 8) for _ in range(3)]
        counts[i % 3] += 1
        cases.append([counts, "".join(rng.choices("DVG", k=rng.randint(1, 100)))])
    cases.append([[3000, 4000, 5000], "".join(rng.choices("DVGG", k=50000))])
    cases.append([[5000, 5000, 5000], "GGGGVVVVDDDD" * 4166])
    return cases


_add([13], "haunted-booth", "귀신의 집 역면접", "그리디", 2, ["crews", "guests"], ref_haunt, hidden_haunt, """
<p>귀신의 집 아르바이트 면접 날, 진짜 귀신들이 줄을 섰습니다. 지원자의 장기는 면접관 놀래키기. 면접관들은 심장이 진정될 때까지 기다렸다가 다음 지원자를 들여보냅니다.</p>
<p><code>crews</code>는 <code>[베테랑 팀 수, 경력 팀 수, 신입 팀 수]</code>입니다. 문자열 <code>guests</code>에는 지원자들이 줄을 선 순서대로 적혀 있습니다. 지원자 한 명을 만난 팀이 진정하는 데 걸리는 시간은 다음과 같습니다.</p>
<table><thead><tr><th>면접관</th><th>도깨비 D</th><th>뱀파이어 V</th><th>유령 G</th></tr></thead>
<tbody><tr><td>베테랑</td><td>1초</td><td>1초</td><td>1초</td></tr>
<tr><td>경력</td><td>4초</td><td>1초</td><td>1초</td></tr>
<tr><td>신입</td><td>16초</td><td>4초</td><td>1초</td></tr></tbody></table>
<p>면접실은 하나입니다. 아직 일하지 않은 팀을 골라 맨 앞부터 연속으로 네 명을 맡깁니다. 네 명보다 적게 남았다면 남은 지원자를 모두 맡깁니다. 중간에 팀을 바꾸거나 지원자를 건너뛸 수 없습니다. 일을 마친 팀은 바로 귀가합니다.</p>
<p>기다리는 지원자나 일할 팀이 없어질 때까지 진행합니다. 마지막 지원자를 만난 뒤 진정하는 시간까지 포함해 모든 팀이 진정하는 데 쓴 시간의 합이 최소 몇 초인지 반환하세요.</p>
""", ["<code>crews</code>의 각 원소는 0~5,000의 정수이고, 팀은 적어도 하나 있습니다.",
      "<code>guests</code>는 D, V, G로만 이루어진 길이 1~50,000의 문자열입니다."], [
    ([[1, 0, 1], "GGVGD"], 8, "신입이 앞의 네 명을 맡으면 1 + 1 + 4 + 1 = 7초입니다. 베테랑이 마지막 도깨비를 맡으면 1초만 더 듭니다. 반대로 배정하면 4 + 16 = 20초가 됩니다."),
    ([[0, 1, 1], "VVVVDDGGDDDD"], 26, "신입이 뱀파이어 네 명을 만나 16초, 경력이 도깨비 둘과 유령 둘을 만나 10초가 듭니다. 두 팀 모두 귀가하므로 뒤에 남은 도깨비 네 명은 면접을 보지 못합니다."),
])


def ref_clouds(sketches, sizes):
    winners = []
    for k in sizes:
        votes = Counter("".join(group) for row in sketches for group in combinations(sorted(row), k))
        most = max(votes.values(), default=0)
        if most >= 2:
            winners.extend(group for group, v in votes.items() if v == most)
    return sorted(winners)


def hidden_clouds():
    rng = Random(9014)
    cases = [[["A"], [1, 2]], [["BA", "AB"], [1, 2]], [["AB", "CD"], [2]],
             [["ABC", "BCA", "DAB", "DAB"], [3, 2, 1]], [["AB", "BC", "CD"], [1, 2]],
             [["Z", "Z", "Z"], [1]], [["AB", "AB"], [3, 5]]]
    for i in range(18):
        names = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:rng.randint(6, 26)]
        rows = ["".join(rng.sample(names, rng.randint(1, min(len(names), 10)))) for _ in range(rng.randint(3, 20))]
        cases.append([rows, rng.sample(range(1, 11), rng.randint(1, 6))])
    cases.append([["".join(rng.sample("ABCDEFGHIJKLMN", 10)) for _ in range(180)], list(range(1, 11))])
    return cases


_add([14], "cloud-beasts", "구름 동물 도감", "브루트포스", 2, ["sketches", "sizes"], ref_clouds, hidden_clouds, """
<p>여름방학 내내 하늘을 그린 소라는 토끼 귀와 고래 꼬리가 같은 구름에 자꾸 나타난다는 걸 알아챘습니다. 여러 날 목격한 특징을 모아 구름 동물 도감을 만들기로 했습니다.</p>
<p><code>sketches</code>의 각 문자열은 하루에 구름 하나를 보고 적은 특징들입니다. 특징은 영문 대문자 하나로 표시합니다. 같은 특징들이라도 발견한 순서가 다를 수 있습니다.</p>
<p><code>sizes</code>에 적힌 수마다 다음 규칙으로 도감에 실을 동물을 정합니다.</p>
<ul><li>그 수만큼 서로 다른 특징을 고릅니다. 그 특징이 <b>모두</b> 적힌 날을 목격일로 셉니다. 다른 특징이 더 적혀 있어도 됩니다.</li>
<li>목격일이 가장 많은 동물을 모두 싣습니다. 단, 적어도 이틀은 목격되어야 합니다.</li></ul>
<p>각 동물의 특징을 알파벳순으로 이어 붙인 문자열로 나타내세요. 도감에 실리는 모든 문자열을 하나의 배열에 담아 사전순으로 정렬해 반환하세요. 한 문자열이 다른 문자열의 앞부분과 같으면 짧은 쪽이 먼저입니다.</p>
""", ["<code>sketches</code>에는 1~180일의 기록이 있습니다. 하루 기록은 1~10글자이며 같은 글자가 반복되지 않습니다.",
      "<code>sizes</code>에는 1~10의 정수가 중복 없이 한 개 이상 들어 있습니다."], [
    ([["CBA", "AB", "AC", "ACB"], [2, 3]], ["AB", "ABC", "AC"], "AB는 첫째, 둘째, 넷째 날에 보였고 AC는 첫째, 셋째, 넷째 날에 보였습니다. BC는 이틀이라 빠집니다. 세 특징을 모두 갖춘 ABC는 이틀 보였으므로 따로 실립니다."),
    ([["AZ", "BZ", "CZ"], [2, 1]], ["Z"], "두 특징이 함께 나타난 기록은 모두 하루씩입니다. 특징 하나로 보면 Z가 사흘 모두 보여 도감에 실립니다."),
    ([["BA", "DC"], [2]], [], "AB와 CD는 한 번씩만 나타났습니다. 동률이어도 이틀을 채우지 못했습니다."),
])


def ref_winks(windows):
    last = -1
    count = 0
    for a, b in sorted(windows, key=lambda w: w[1]):
        if last < a:
            last = b
            count += 1
    return count


def hidden_winks():
    rng = Random(9015)
    cases = [[[[0, 0]]], [[[0, 1], [1, 2], [2, 3]]], [[[5, 5], [0, 5], [5, 10]]],
             [[[1, 20], [2, 3], [6, 8]]], [[[8, 8]] * 12], [[[0, 0], [1, 1], [2, 2]]],
             [[[0, 1000000000], [1000000000, 1000000000]]]]
    for i in range(18):
        items = []
        for _ in range(rng.randint(3, 90)):
            a = rng.randint(0, 500)
            items.append([a, a + rng.randint(0, i*10)])
        cases.append([items])
    cases.append([[[a, a + rng.randint(1, 100)] for a in rng.sample(range(900000), 18000)]])
    cases.append([[[2*i, 2*i+1] for i in range(5000)]])
    return cases


_add([15], "lighthouse-wink", "등대의 윙크", "그리디", 2, ["windows"], ref_winks, hidden_winks, """
<p>항구를 떠나는 배마다 선원들이 등대지기 할머니에게 손을 흔듭니다. 할머니는 등대 불빛을 한 번 깜빡여 답합니다. 전구 하나 갈 때마다 계단을 300개나 올라야 해서, 되도록 적게 깜빡이고 싶습니다.</p>
<p><code>windows</code>의 각 원소 <code>[a, b]</code>는 한 배에서 등대가 보이는 시간입니다. 출항 방송이 시작된 뒤 a초부터 b초까지 <b>두 끝 시각을 포함해</b> 불빛을 볼 수 있습니다. a와 b가 같으면 그 순간만 보입니다.</p>
<p>불빛은 원하는 정수 초에 순간적으로 깜빡일 수 있습니다. 그때 등대가 보이는 배들은 모두 답을 받은 것으로 칩니다. 모든 배가 한 번 이상 답을 받기 위한 최소 횟수를 반환하세요.</p>
""", ["배는 1~18,000척입니다.", "0 ≤ a ≤ b ≤ 1,000,000,000입니다. 시각은 모두 정수입니다."], [
    ([[[5, 8], [1, 4], [4, 6], [8, 9]]], 2, "4초에 두 번째와 세 번째 배가 불빛을 봅니다. 8초에 첫 번째와 네 번째 배가 봅니다. 두 번째와 네 번째 배가 동시에 보는 시각은 없으므로 한 번으로는 부족합니다."),
    ([[[2, 2], [2, 5], [0, 7]]], 1, "첫 배가 보는 단 한 순간인 2초에 깜빡이면 나머지 두 배에도 답이 닿습니다."),
])


def ref_hatch(n, notes):
    reach = [0] * n
    for a, b in notes:
        reach[a-1] |= 1 << (b-1)
    for k in range(n):
        mask = 1 << k
        for i in range(n):
            if reach[i] & mask:
                reach[i] |= reach[k]
    full = (1 << n) - 1
    fixed = []
    for i in range(n):
        known = reach[i] | (1 << i)
        for j in range(n):
            if reach[j] & (1 << i):
                known |= 1 << j
        if known == full:
            fixed.append(i + 1)
    return fixed


def hidden_hatch():
    rng = Random(9016)
    cases = [[1, []], [2, []], [2, [[2, 1]]], [3, [[2, 1], [2, 3]]],
             [5, [[3, 4], [1, 3], [2, 3], [3, 5]]], [4, [[2, 3], [1, 2]]],
             [4, [[2, 1], [3, 2], [3, 4], [4, 1]]]]
    for i in range(18):
        n = rng.randint(7, 55)
        order = rng.sample(range(1, n + 1), n)
        notes = [[a, b] for a, b in combinations(order, 2) if rng.random() < i/20]
        rng.shuffle(notes)
        cases.append([n, notes])
    order = rng.sample(range(1, 501), 500)
    cases.append([500, [[a, b] for a, b in zip(order, order[1:])]])
    cases.append([500, [list(e) for e in rng.sample(list(combinations(order, 2)), 16000)]])
    return cases


_add([16], "hatch-day", "모이통 앞자리 쟁탈전", "BFS/DFS", 3, ["n", "notes"], ref_hatch, hidden_hatch, """
<p>병아리들이 부화한 날 밤, 닭장에 붙여 둔 출생 명부가 바람에 날아갔습니다. 다들 자기가 맏이라면서 모이통 맨 앞에 섰습니다. 다행히 옆집 오리가 병아리 둘씩을 비교해 누가 먼저 알을 깼는지 쪽지에 적어 뒀습니다.</p>
<p>병아리는 1번부터 <code>n</code>번까지이며 부화 시각은 모두 다릅니다. <code>notes</code>의 각 쪽지 <code>[a, b]</code>는 a번이 b번보다 먼저 부화했다는 뜻입니다. 꼭 바로 앞이라는 뜻은 아닙니다.</p>
<p>쪽지와 모순되지 않게 병아리들을 부화한 순서대로 세웁니다. <b>어떻게 세워도 자기 자리가 같은 병아리</b>의 번호를 오름차순 배열로 반환하세요. 아무도 없다면 빈 배열을 반환하세요.</p>
""", ["1 ≤ <code>n</code> ≤ 500, 쪽지는 0~16,000장입니다.",
      "모든 값은 정수입니다. 1 ≤ a, b ≤ n이고 a ≠ b입니다.",
      "같은 쌍을 두 번 비교하지 않으며 모든 쪽지가 맞는 순서가 적어도 하나 있습니다."], [
    ([5, [[4, 2], [1, 2], [2, 5], [2, 3]]], [2], "1번과 4번이 먼저, 그다음이 2번, 마지막 둘은 3번과 5번입니다. 앞의 둘끼리도 뒤의 둘끼리도 자리를 바꿀 수 있지만 2번은 언제나 세 번째입니다."),
    ([3, [[3, 1], [1, 2]]], [1, 2, 3], "3번과 2번을 직접 비교한 쪽지는 없습니다. 그래도 3번 → 1번 → 2번 순서만 가능하므로 셋 모두 자리가 정해집니다. 반환할 때는 번호순으로 놓습니다."),
    ([3, [[2, 1]]], [], "3번을 맨 앞이나 맨 뒤에 세워도 됩니다. 그러면 2번과 1번의 자리도 한 칸씩 달라집니다."),
])


def ref_cats(n, start, end):
    moves = []

    def shift(k, a, b):
        if k:
            spare = 6 - a - b
            shift(k-1, a, spare)
            moves.append([a, b])
            shift(k-1, spare, b)

    shift(n, start, end)
    return moves


def hidden_cats():
    rng = Random(9017)
    cases = [[n, a, b] for n in range(1, 6) for a in (1, 2, 3) for b in (1, 2, 3) if a != b]
    cases.extend([[n, *rng.sample([1, 2, 3], 2)] for n in range(6, 15)])
    return cases


_add([17], "cats-on-cushions", "고양이 방석 이사", "분할정복", 2, ["n", "start", "end"], ref_cats, hidden_cats, """
<p>거실에는 1번, 2번, 3번 방석이 있습니다. 크기가 제각각인 고양이 <code>n</code>마리가 <code>start</code>번 방석 하나에 포개져 잠들었습니다. 맨 아래에는 가장 큰 고양이, 그 위로 갈수록 작은 고양이입니다. 어느새 햇볕이 <code>end</code>번 방석으로 옮겨 갔습니다.</p>
<p>고양이들은 전부 햇볕으로 이사하려 합니다. 잠결이라 한 번에 한 마리만 움직이고, 다음 규칙을 지킵니다.</p>
<ul><li>방석 맨 위의 고양이만 다른 방석으로 건너뜁니다. 세 방석 사이의 거리는 모두 같습니다.</li>
<li>빈 방석 위나 자신보다 큰 고양이 위에만 올라갈 수 있습니다. 바닥에 내려설 수 없습니다.</li></ul>
<p>모든 고양이가 <code>end</code>번 방석에 모일 때까지 <b>가장 적게 뛰는</b> 방법을 구하세요. 뛸 때마다 <code>[출발 방석 번호, 도착 방석 번호]</code>를 차례로 기록한 배열을 반환하세요. 최소 횟수로 옮기는 순서는 하나뿐입니다.</p>
""", ["<code>n</code>은 1~14의 정수입니다.", "<code>start</code>와 <code>end</code>는 1, 2, 3 중 서로 다른 두 수입니다."], [
    ([2, 3, 2], [[3, 1], [3, 2], [1, 2]], "작은 고양이가 3번에서 1번으로 비켜 줍니다. 큰 고양이가 3번에서 2번으로 건너가면 작은 고양이도 2번으로 가서 다시 포개집니다."),
    ([1, 2, 1], [[2, 1]], "혼자 자던 고양이가 2번에서 햇볕이 드는 1번으로 바로 건너갑니다."),
])
