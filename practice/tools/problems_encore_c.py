"""재도전 연습. origin은 제작 대조용 순번, checks는 손으로 계산한 예제 결과."""
from collections import Counter, deque
from itertools import combinations
from random import Random

PROBLEMS = []


def add(origin, slug, title, category, level, ref, params, intro, limits, samples, cases):
    """문제마다 예제, 기대값과 설명을 같은 자리에 둔다."""
    args = params.split()
    notes = "".join(f"<p><b>입출력 예 #{i + 1}</b></p><p>{s[2]}</p>"
                    for i, s in enumerate(samples))
    items = "".join(f"<li>{x}</li>" for x in limits)
    PROBLEMS.append({
        "id": "encore-" + slug, "title": title, "type": category, "level": f"Lv. {level}",
        "origin": origin, "params": args, "ref": ref,
        "template": f"def solution({', '.join(args)}):\n    answer = {type(samples[0][1])()!r}\n    return answer\n",
        "examples": [s[0] for s in samples], "checks": [s[1] for s in samples],
        "hidden": lambda: cases(Random(73900 + origin[0])),
        "description": f"<h3>문제 설명</h3>\n{intro.strip()}\n<h3>제한사항</h3><ul>{items}</ul>\n"
                       f"<h3>입출력 예 설명</h3>{notes}",
    })


def tape(reel, k):
    target = "12345678"[:len(reel)]
    todo = deque([(reel, 0)])
    seen = {reel}
    while todo:
        cur, moves = todo.popleft()
        if cur == target:
            return moves
        for i in range(len(cur) - k + 1):
            nxt = cur[:i] + cur[i:i+k][::-1] + cur[i+k:]
            if nxt not in seen:
                seen.add(nxt)
                todo.append((nxt, moves + 1))
    return -1


def tape_cases(r):
    tests = [["21", 2], ["12", 2], ["321", 3], ["1324", 3], ["87654321", 2],
             ["27541836", 4], ["87654321", 8], ["12345687", 8]]
    for _ in range(24):
        n = r.randint(3, 7)
        tests.append(["".join(r.sample("1234567"[:n], n)), r.randint(2, n)])
    return tests


add([34], "rewind", "범인은 첫 장면에서 체포된다", "BFS/DFS", 3, tape, "reel k", """
<p>영화제 개막 5분 전, 추리 영화의 영사 기사가 도망쳤다. 스크린에서는 범인이 수갑부터 차고 한참 뒤에야 도둑질을 한다. 다행히 각 장면 구석에 감독이 매긴 순서가 남아 있다.</p>
<p>문자열 <code>reel</code>은 필름에 붙은 장면 번호를 왼쪽부터 읽은 것이다. 편집기는 한 번에 <b>연속한 정확히 k개</b>의 장면을 집어 순서를 뒤집는다. 예를 들어 <code>15234</code>에서 가운데 세 장면을 뒤집으면 <code>13254</code>가 된다. 장면 자체는 거꾸로 재생되지 않는다.</p>
<p>매번 원하는 위치에서 편집할 수 있고 같은 구간을 다시 써도 된다. 장면을 1부터 차례대로 상영하기 위한 최소 편집 횟수를 반환하라. 복구할 수 없으면 -1을 반환한다.</p>
""", ["2 ≤ 장면 수 n ≤ 8, 2 ≤ k ≤ n", "reel에는 숫자 1부터 n까지가 한 번씩 나온다."], [
    (["2413", 3], -1, "세 장면을 뒤집으면 양 끝만 교환된다. 첫 칸에 있는 2는 두 번째 칸에 올 수 없다."),
    (["3142", 2], 3, "3142 → 1342 → 1324 → 1234. 순서가 어긋난 세 쌍을 한 번에 한 쌍씩 바로잡는다."),
    (["12345", 4], 0, "이미 장면 순서가 맞다."),
], tape_cases)


def moon(phases):
    n = len(phases)
    turns = sum(min(v, 12 - v) for v in phases)
    stops = [0] + [i for i in range(1, n) if phases[i]] + [n]
    walk = n - 1
    for a, b in zip(stops, stops[1:]):
        walk = min(walk, a + n - b + min(a, n - b))
    return walk + turns


def moon_cases(r):
    tests = [[[0]], [[6]], [[11]], [[0, 0, 0]], [[0, 11]], [[6, 0, 6]],
             [[2, 1, 0, 0, 0, 1, 1]], [[0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0]]]
    for _ in range(28):
        tests.append([[r.choice([0, 0, 0, 0, r.randrange(12), 1, 11]) for _ in range(r.randint(2, 45))]])
    return tests + [[[0]*50000], [[0, 5, 11] + [0]*49995 + [3, 7]], [[6]*50000]]


add([35], "moon-dials", "오늘 밤 달은 열두 가지 맛", "그리디", 3, moon, "phases", """
<p>천문관의 인기 간식은 먹으면 입안에서 달이 뜨는 사탕이다. 손님들이 원형 홀의 진열대마다 원하는 달 모양을 적어 두었다. 개장 전에 한 사람이 전부 맞춰야 한다.</p>
<p>진열대는 시계 방향으로 0번부터 차례대로 놓여 있고 마지막과 0번도 이웃한다. 각 진열대의 손잡이에는 0부터 11까지 숫자가 원형으로 적혀 있다. 처음에는 모두 0을 가리킨다. 직원은 0번 진열대 앞에서 출발한다.</p>
<ul><li>1초에 옆 진열대로 한 칸 이동한다. 어느 방향이든 된다.</li><li>또는 1초에 현재 진열대의 손잡이를 한 눈금 돌린다. 0에서 뒤로 돌리면 11, 11에서 앞으로 돌리면 0이다.</li></ul>
<p>각 손잡이를 <code>phases</code>에 적힌 값으로 맞추는 최소 시간을 초 단위로 반환하라. 작업을 마친 자리에서 바로 퇴근한다.</p>
""", ["1 ≤ 진열대 수 ≤ 50,000", "phases의 각 원소는 0 이상 11 이하인 정수다."], [
    ([[0, 1, 0, 0, 0, 11, 2]], 8, "1번을 먼저 들른 뒤 0번을 거쳐 6번, 5번으로 간다. 이동 4초와 손잡이 조작 1 + 2 + 1초가 든다."),
    ([[11]], 1, "출발한 자리에서 뒤로 한 눈금 돌리면 끝이다."),
    ([[0, 0, 0]], 0, "주문이 모두 기본 모양이라 손댈 것이 없다."),
], moon_cases)


def shadows(n, lost, spare):
    need = set(lost) - set(spare)
    stock = set(spare) - set(lost)
    for i in sorted(need):
        for j in (i - 1, i + 1):
            if j in stock:
                stock.remove(j)
                need.remove(i)
                break
    return n - len(need)


def shadow_cases(r):
    tests = [[1, [], []], [1, [1], [1]], [1, [1], []], [4, [1, 4], [4]],
             [5, [4, 2], [3, 1]], [5, [3, 1], [2, 4]], [3, [1, 2], [2, 3]]]
    for n in list(range(2, 30)) + [25000]:
        tests.append([n, r.sample(range(1, n+1), r.randint(1, n)), r.sample(range(1, n+1), r.randint(1, n))])
    return tests


add([36], "shadow-cast", "주연 배우의 그림자가 파업했다", "그리디", 1, shadows, "n lost spare", """
<p>그림자극 개막 직전, 그림자 몇 명이 무대 밑으로 숨어 버렸다. 배우는 일렬로 늘어선 1번부터 n번까지의 조명 아래에 한 명씩 서 있다. 그림자가 하나라도 붙어 있어야 출연할 수 있다.</p>
<p>원래 모두 그림자가 하나씩 있다. <code>spare</code>에 있는 배우에게는 대역 그림자가 하나 더 있었고, <code>lost</code>에 있는 배우는 그림자를 하나씩 잃었다. 두 명단에 모두 있으면 지금 딱 하나만 남은 셈이다.</p>
<p>그림자가 두 개 남은 배우는 바로 왼쪽이나 오른쪽의 그림자 없는 배우 한 명에게 하나를 빌려줄 수 있다. 양 끝은 연결되지 않고, 빌린 그림자는 다시 빌려줄 수 없다. 가장 많은 배우가 무대에 설 때 출연 인원을 반환하라.</p>
""", ["1 ≤ n ≤ 25,000", "두 명단은 각각 중복 없는 1~n의 정수 배열이다. 비어 있거나 순서가 섞여 있을 수 있다."], [
    ([5, [4, 2], [3, 1]], 5, "1번이 2번에게, 3번이 4번에게 빌려주면 전원 출연한다. 3번이 2번을 먼저 도우면 4번이 남는다."),
    ([4, [1, 2], [2, 4]], 3, "2번은 자기 몫만 남았다. 4번은 1번에게 닿지 않는다."),
], shadow_cases)


def divers(length, vents, kits):
    points = [0] + sorted(vents) + [length]
    gaps = [b - a for a, b in zip(points, points[1:])]
    lo, hi = 1, max(gaps)
    while lo < hi:
        mid = (lo + hi) // 2
        if sum((gap - 1) // mid for gap in gaps) <= kits:
            hi = mid
        else:
            lo = mid + 1
    return lo


def diver_cases(r):
    tests = [[1, [], 0], [2, [], 1], [10, [], 4], [100, [99, 1], 0],
             [6, [5, 3, 1], 2], [20, [10], 2], [10**9, [], 10**9 - 1]]
    for _ in range(27):
        size = r.randint(2, 1000)
        v = r.sample(range(1, size), r.randrange(min(20, size)))
        tests.append([size, v, r.randrange(size-len(v))])
    return tests + [[10**9, r.sample(range(1, 10**9), 30000), 38570]]


add([37], "bubble-mail", "숨 한 번에 배달하는 편지", "이분탐색", 3, divers, "length vents kits", """
<p>해저 우체국에 육지에서 보낸 첫 답장이 도착했다. 수달 집배원은 길이 <code>length</code>미터인 물속 동굴을 0미터 지점부터 끝까지 헤엄친다. 편지가 젖지 않도록 입에 물고 가야 해서 중간에 멈춰 숨을 쉴 수 있는 곳이 정해져 있다.</p>
<p>양 끝과 <code>vents</code>에 적힌 위치에는 공기주머니가 있다. 우체국은 동굴 안의 빈 정수 좌표에 공기주머니를 최대 <code>kits</code>개 더 놓을 수 있다. 한곳에 하나만 설치한다.</p>
<p>모든 공기주머니에 들를 때, 한 번 숨을 쉬고 다음 숨을 쉴 때까지 가야 하는 거리 중 <b>가장 긴 거리</b>를 최소로 만들어 그 값을 미터 단위로 반환하라.</p>
""", ["1 ≤ length ≤ 1,000,000,000, 0 ≤ vents의 길이 ≤ 30,000", "vents는 0과 length 사이의 서로 다른 정수 좌표다. 양 끝은 제외한다.", "0 ≤ kits ≤ length − 1 − vents의 길이. 모든 입력값은 정수다."], [
    ([20, [14, 5], 2], 5, "10과 17에 놓으면 거리는 5, 5, 4, 3, 3이다. 모두 4 이하가 되려면 처음 5미터에 하나, 가운데 9미터에 둘, 끝 6미터에 하나가 필요하다."),
    ([12, [], 2], 4, "4와 8에 놓으면 세 구간의 길이가 정확히 4로 같다."),
], diver_cases)


def sparks(n, slots):
    start = n
    while n.bit_count() > slots:
        n += n & -n
    return n - start


def spark_cases(r):
    tests = [[1, 1], [16, 1], [31, 5], [31, 4], [999, 1], [2**45-1, 1],
             [10**14, 1], [2**46 + 1, 1], [7, 50]]
    return tests + [[r.randint(1, 10**14), r.randint(1, 48)] for _ in range(40)]


add([38], "firework", "한밤의 불꽃을 주머니에 넣는 법", "비트마스킹", 3, sparks, "n slots", """
<p>불꽃놀이가 끝난 뒤 청소부가 크기 1짜리 불씨를 n개 주웠다. 불씨를 그냥 버리면 내년 여름까지 딸꾹질이 멎지 않는다. 전부 들고 가야 한다.</p>
<p>크기가 <b>같은</b> 두 불씨를 붙이면 크기가 두 배인 불씨 하나가 된다. 몇 번이든 합칠 수 있지만 쪼갤 수는 없다. 가방에는 주머니가 <code>slots</code>개 있고, 크기와 관계없이 한 주머니에는 불씨 하나만 들어간다.</p>
<p>모닥불에서 크기 1짜리 불씨를 더 가져와도 된다. 모든 불씨를 가방에 넣기 위해 추가로 가져와야 하는 최소 개수를 반환하라. 빈 주머니가 남아도 된다.</p>
""", ["1 ≤ n ≤ 100,000,000,000,000", "1 ≤ slots ≤ 50. 두 입력은 정수다."], [
    ([13, 2], 3, "13은 8, 4, 1로 남는다. 14와 15도 두 불씨로 만들 수 없다. 3개를 보태 16개가 되면 하나로 합쳐진다."),
    ([10, 3], 0, "8과 2로 합치면 주머니 두 개면 충분하다."),
    ([21, 2], 3, "24개를 16과 8로 합친다. 21, 22, 23개일 때는 두 주머니에 다 넣을 수 없다."),
], spark_cases)


def echoes(sources, d):
    return sum(max(0, (c - 2) // (d - 1)) for c in Counter(sources).values())


def echo_cases(r):
    tests = [[[], 2], [[1], 2], [[2]*3, 3], [[7]*4, 3], [[3]*5, 3],
             [[9]*6, 3], [[1, 2, 1, 2, 1, 2], 2], [[1]*50000, 2]]
    for _ in range(32):
        k = r.randint(1, 12)
        tests.append([[r.randint(1, k) for _ in range(r.randint(1, 100))], r.randint(2, 9)])
    return tests


add([39], "whisper", "임금님 귀는 몇 갈래로 퍼질까", "그리디", 2, echoes, "sources d", """
<p>갈대밭에 소문을 속삭이면 예약한 손님들의 귀에만 그 소문이 도착한다. 소문마다 전용 갈대가 한 줄기씩 있다. <code>sources[i]</code>는 i번째 손님이 듣기로 한 소문 번호다.</p>
<p>갈대 한 줄기는 소리를 최대 d곳으로 보낼 수 있다. 한 곳은 손님 한 명의 귀 또는 새로 심은 갈대 한 줄기다. 새 갈대도 똑같이 최대 d곳에 전달한다. 새 갈대는 한 줄기에서만 소리를 받아서 다른 소문과 섞지 않는다. 손님은 소문을 전달하지 않는다.</p>
<p>모든 손님이 주문한 소문을 정확히 한 번 듣도록 새로 심을 갈대의 최소 개수를 반환하라. 처음부터 있는 소문별 전용 갈대는 세지 않는다.</p>
""", ["손님 수는 0 이상 50,000 이하, 소문 번호는 1 이상 1,000,000,000 이하의 정수다.", "2 ≤ d ≤ 50,000이고 d는 정수다."], [
    ([[7, 7, 7, 7, 7, 7], 3], 2, "전용 갈대가 새 갈대 두 줄기에 보내고, 각 줄기가 세 명에게 들려준다. 한 줄기만 추가하면 전용 갈대가 직접 맡을 두 명과 새 갈대가 맡을 세 명뿐이다."),
    ([[3, 8, 3, 8, 3], 2], 1, "3번 소문을 세 명에게 들려주려면 한 줄기를 더 심어야 한다. 8번은 그대로 충분하다."),
], echo_cases)


def radio(voices, scores):
    # 현재 끝점에서 허용되는 시작점들의 누적합 최솟값을 유지한다.
    counts = Counter()
    minima = deque([(0, 0)])
    left = prefix = 0
    best = scores[0]
    for i, voice in enumerate(voices):
        counts[voice] += 1
        while len(counts) > 2:
            v = voices[left]
            counts[v] -= 1
            if not counts[v]:
                del counts[v]
            left += 1
        while minima[0][0] < left:
            minima.popleft()
        prefix += scores[i]
        best = max(best, prefix - minima[0][1])
        while minima and minima[-1][1] >= prefix:
            minima.pop()
        minima.append((i + 1, prefix))
    return best


def radio_cases(r):
    tests = [[[1], [-7]], [[1, 1], [-8, -2]], [[1, 2, 3], [4, 0, 5]],
             [[2, 1, 2, 3, 2, 1], [1, -8, 6, -3, 12, 9]],
             [[1]*6, [7, -3, 4, -20, 1, 1]], [[1, 2, 3, 3, 4], [8, 5, 3, 1, 10]]]
    for _ in range(36):
        n = r.randint(1, 70)
        k = r.randint(1, 6)
        tests.append([[r.randint(1, k) for _ in range(n)], [r.randint(-15, 12) for _ in range(n)]])
    return tests + [[[1, 2]*15000, [1000000]*30000],
                    [[1, 2, 1, 3, 1, 2]*5000, [-3, 7, -1, 10, 1, -7]*5000]]


add([40, 41], "blooper", "방송 사고도 예고편이 된다", "투포인터", 3, radio, "voices scores", """
<p>라디오 공개 방송에서 진행자가 의자를 부쉈다. 청취율이 폭발하자 PD는 녹음에서 가장 재밌는 부분을 그대로 잘라 예고편으로 쓰기로 했다. 그런데 목소리 사용 동의서가 딱 두 장 남았다.</p>
<p>녹음의 각 구간에는 한 사람의 목소리만 들어 있다. <code>voices[i]</code>는 그 사람의 번호, <code>scores[i]</code>는 해당 구간의 재미 점수다. 썰렁한 농담에는 감점이 붙기도 한다.</p>
<p><b>연속한 한 구간 이상</b>을 골라라. 중간을 잘라 내거나 순서를 바꿀 수 없고, 등장하는 사람이 서로 다른 두 명 이하여야 한다. 같은 사람이 여러 번 등장해도 동의서는 한 장이면 된다. 예고편에 들어간 점수의 합이 가질 수 있는 최댓값을 반환하라.</p>
""", ["두 배열의 길이는 같고 1 이상 30,000 이하다.", "사람 번호는 1~100,000, 점수는 −1,000,000~1,000,000의 정수다."], [
    ([[1, 2, 1, 3, 3, 1], [4, -8, 6, -2, 5, 3]], 12, "세 번째부터 끝까지 1번과 3번의 목소리만 들어간다. 중간의 감점도 포함해 6 − 2 + 5 + 3 = 12점이다."),
    ([[1, 2, 3], [8, 9, 10]], 19, "세 명 모두의 허락을 받을 수는 없다. 뒤의 두 구간을 쓴다."),
    ([[7, 7, 7], [-6, -2, -5]], -2, "무음 예고편은 허용되지 않는다. 두 번째 구간 하나만 고른다."),
], radio_cases)


def debate(banter):
    n = len(banter)
    best = float("inf")
    for side in combinations(range(1, n), n//2 - 1):
        red = {0, *side}
        diff = 0
        for i in range(n):
            for j in range(i):
                pair = banter[i][j] + banter[j][i]
                if i in red and j in red:
                    diff += pair
                elif i not in red and j not in red:
                    diff -= pair
        best = min(best, abs(diff))
    return best


def debate_cases(r):
    tests = [[[[0, 40], [0, 0]]], [[[0]*4 for _ in range(4)]],
             [[[0 if i == j else (i+1)*3 + j for j in range(8)] for i in range(8)]]]
    for n in [4, 6, 8, 10]*6 + [12, 14, 16]:
        tests.append([[[0 if i == j else r.randint(0, 100) for j in range(n)] for i in range(n)]])
    return tests


add([42], "roast", "결혼식 양가 축사 대결", "백트래킹", 2, debate, "banter", """
<p>신랑과 신부는 같은 동아리 출신이다. 친구들이 서로의 흑역사를 폭로하는 축사를 준비했는데, 한쪽만 지나치게 웃기면 다른 쪽 하객들이 서운해한다. 친구를 정확히 반씩 나눠 두 축사를 맡기기로 했다.</p>
<p><code>banter[i][j]</code>는 i번 친구가 j번 친구의 이야기를 했을 때의 웃음 점수다. 둘이 같은 축사에 배정되면 i가 j를, j가 i를 한 번씩 언급한다. 두 점수는 다를 수 있다. 다른 축사에 배정된 친구의 이야기는 할 수 없다.</p>
<p>각 축사의 점수는 그 안의 모든 언급 점수의 합이다. 모든 친구를 한 번씩 배정했을 때 두 점수 차이의 절댓값이 가질 수 있는 최솟값을 반환하라.</p>
""", ["banter는 n × n 정수 배열이다. 2 ≤ n ≤ 16이고 n은 짝수다.", "친구 번호는 0부터 n−1까지다. 각 점수는 0 이상 100 이하, 대각선은 0이다."], [
    ([[[0, 3, 0, 4], [2, 0, 1, 3], [1, 1, 0, 4], [4, 0, 2, 0]]], 1, "0번과 1번이 3 + 2 = 5점, 2번과 3번이 4 + 2 = 6점이다. 다른 두 분할의 차이는 각각 2점, 6점이다."),
    ([[[0, 9], [1, 0]]], 0, "한 명씩 마이크를 잡으니 서로 언급할 수 없어 양쪽 모두 0점이다."),
], debate_cases)


def glaze(heights, widths):
    stack = []
    x = total = 0
    for height, width in zip(heights, widths):
        while stack and stack[-1][0] < height:
            bottom, _ = stack.pop()
            if stack:
                rim, right_edge = stack[-1]
                total += (min(rim, height) - bottom) * (x - right_edge)
        x += width
        stack.append((height, x))
    return total


def glaze_cases(r):
    tests = [[[0], [1]], [[7, 2], [1, 3]], [[8, 0, 8], [2, 8, 3]],
             [[0, 1, 2, 3], [2]*4], [[9, 0, 7, 1, 2, 6, 8, 1], [1, 2, 3, 4, 5, 6, 7, 8]]]
    for _ in range(28):
        n = r.randint(1, 80)
        tests.append([[r.randrange(20) for _ in range(n)], [r.randint(1, 20) for _ in range(n)]])
    return tests + [[[100000] + [0]*29998 + [100000], [10000]*30000],
                    [list(range(18000, 0, -1)), [1]*18000]]


add([43], "jelly", "스카이라인을 먹는 방법", "스택/큐", 2, glaze, "heights widths", """
<p>제과점의 신메뉴는 야경을 닮은 케이크다. 길쭉한 틀 바닥에 높이와 폭이 제각각인 직사각형 초콜릿 건물을 빈틈없이 한 줄로 세우고, 그 위에 형광 젤리액을 듬뿍 붓는다.</p>
<p>앞뒤에는 무한히 높은 투명 벽이 있지만 왼쪽과 오른쪽 끝은 열려 있다. 젤리액은 낮은 곳을 채우고 넘치면 옆으로 흐른다. 끝으로 흘러나간 액체는 돌아오지 않는다. 굳기 전에 충분히 오래 기다린다.</p>
<p><code>heights</code>와 <code>widths</code>는 왼쪽부터 각 건물의 높이와 폭(cm)이다. 틀의 앞뒤 깊이는 1cm로 일정하다. 틀 안에 남은 젤리액의 부피를 cm³ 단위로 반환하라.</p>
""", ["두 배열의 길이는 같고 1 이상 30,000 이하다.", "높이는 0~100,000, 폭은 1~10,000의 정수다. 높이가 0인 곳은 바닥이 드러나 있다."], [
    ([[4, 1, 3, 0, 2], [1, 2, 1, 3, 1]], 10, "두 번째 건물 위에는 높이 3까지, 네 번째 자리에는 높이 2까지 찬다. 남는 부피는 (3 − 1) × 2 + (2 − 0) × 3 = 10이다."),
    ([[1, 2, 2, 4], [3, 2, 1, 4]], 0, "왼쪽이 뚫려 있어 젤리액이 모두 흘러나간다."),
], glaze_cases)


def parade(order):
    a = list(order)
    i = len(a) - 2
    while i >= 0 and a[i] >= a[i + 1]:
        i -= 1
    if i < 0:
        return ""
    j = len(a) - 1
    while a[j] <= a[i]:
        j -= 1
    a[i], a[j] = a[j], a[i]
    return "".join(a[:i+1] + a[i+1:][::-1])


def parade_cases(r):
    tests = [["A"], ["ABA"], ["AACB"], ["CBBA"], ["Z"*50000],
             ["A" + "Z"*49998 + "A"], ["ABCDEFGHIJKLMNOP"]]
    for _ in range(30):
        tests.append(["".join(r.choices("ABCDEF", k=r.randint(1, 55)))])
    return tests


add([44], "pigeon", "비둘기 패션쇼의 다음 착장", "구현", 2, parade, "order", """
<p>광장 비둘기들이 나란히 앉아 모자 광고를 찍는다. 모자에는 브랜드를 뜻하는 영문 대문자가 하나씩 붙어 있다. 같은 글자의 모자끼리는 바꿔도 사진이 똑같다.</p>
<p>사진사는 모자를 전부 한 번씩 쓴 서로 다른 배치들을 사전순으로 촬영한다. 두 배치에서 왼쪽부터 처음으로 다른 글자를 찾았을 때 그 글자가 A에 더 가까운 배치가 앞선다.</p>
<p>방금 찍은 사진의 글자 배열 <code>order</code>가 주어진다. 같은 모자들을 다시 나눠 줘서 찍을 <b>바로 다음 사진</b>의 문자열을 반환하라. 촬영이 끝났다면 빈 문자열을 반환하라.</p>
""", ["1 ≤ order의 길이 ≤ 50,000", "order는 A부터 Z까지의 대문자로만 이루어진다. 같은 글자가 여러 번 나올 수 있다."], [
    (["ABCA"], "ACAB", "AB로 시작하는 배치 중 ABCA가 마지막이다. AC로 시작하는 첫 배치는 ACAB다."),
    (["BAAB"], "BABA", "앞의 BA가 그대로인 채 뒤 두 모자만 바뀐다."),
    (["CCBA"], "", "어떤 두 글자를 바꾸어도 더 뒤의 서로 다른 배치를 만들 수 없다."),
], parade_cases)


def dragon(street):
    h, w = len(street), len(street[0])
    ways = [[[0, 0, 0] for _ in row] for row in street]
    ways[0][1][0] = 1
    for y in range(h):
        for x in range(1, w):
            across, down, slant = ways[y][x]
            east = x+1 < w and street[y][x+1] == "."
            south = y+1 < h and street[y+1][x] == "."
            if east:
                ways[y][x+1][0] += across + slant
            if south:
                ways[y+1][x][1] += down + slant
            if east and south and street[y+1][x+1] == ".":
                ways[y+1][x+1][2] += across + down + slant
    return sum(ways[-1][-1])


def dragon_cases(r):
    tests = [[["..", ".."]], [["...", "..."]], [["...", "..#", "..."]],
             [["...", ".#.", "..."]], [["....", ".#..", "...."]],
             [["."*18]*18], [["."*18, "."*18]]]
    for _ in range(38):
        h, w = r.randint(2, 18), r.randint(2, 18)
        rows = ["".join(r.choices(".....#", k=w)) for _ in range(h)]
        rows[0] = ".." + rows[0][2:]
        rows[-1] = rows[-1][:-1] + "."
        tests.append([rows])
    return tests


add([45], "dragon-dance", "용춤 추다 포장마차를 치면 안 돼", "DP", 3, dragon, "street", """
<p>거리 축제의 마지막 순서는 두 사람이 추는 용춤이다. 뒤 사람이 꼬리를, 앞 사람이 머리를 쓴다. 처음에 꼬리는 맨 왼쪽 위 칸, 머리는 그 바로 오른쪽 칸에 있다. 용은 오른쪽을 보고 있다.</p>
<p>한 박자마다 머리가 한 칸 움직이고, 꼬리는 머리가 떠난 칸으로 간다. 용이 바라보는 방향은 꼬리에서 머리를 향하는 방향이다. 탈이 뻣뻣해서 한 박자에 45도까지만 돌 수 있다.</p>
<ul><li>오른쪽을 보면 → 또는 ↘, 아래를 보면 ↓ 또는 ↘로 갈 수 있다.</li><li>대각선을 보면 →, ↓, ↘ 중 어느 쪽으로든 갈 수 있다.</li></ul>
<p><code>street</code>에서 마침표는 빈칸, <code>#</code>은 포장마차다. 새 머리 자리는 반드시 거리 안의 빈칸이어야 한다. <b>↘로 갈 때는</b> 수염이 휘날리므로 이동 전 머리의 바로 오른쪽과 바로 아래도 둘 다 빈칸이어야 한다.</p>
<p>머리가 맨 오른쪽 아래 칸에 도착하는 안무는 몇 가지인가? 박자별 이동 방향의 나열이 다르면 다른 안무다. 도착할 수 없으면 0을 반환하라.</p>
""", ["street는 높이와 너비가 각각 2 이상 18 이하인 직사각형 문자열 배열이다.", "시작 두 칸과 도착 칸은 항상 빈칸이다."], [
    ([["....", "....", "...."]], 2, "→ ↘ ↓와 ↘ ↘ 두 가지다. ↘ ↓ 다음에 오른쪽으로 꺾으면 90도 회전이라 탈이 찢어진다."),
    ([["...", ".#.", "..."]], 0, "처음에 대각선으로 가면 아래쪽 수염이 포장마차를 친다. 오른쪽으로만 가면 벽 앞에서 아래로 꺾지 못한다."),
], dragon_cases)


def booth(bookings):
    used = 0
    free = 0
    for start, end in sorted(bookings, key=lambda a: (a[1], a[0])):
        if start >= free:
            used += 1
            free = end
    return used


def booth_cases(r):
    tests = [[[[0, 0]]], [[[9, 9], [9, 9], [2, 9], [9, 10]]],
             [[[0, 12], [1, 3], [4, 7], [9, 11]]], [[[0, 2], [1, 2], [0, 2]]]]
    for _ in range(26):
        tests.append([[sorted([r.randrange(22), r.randrange(22)]) for _ in range(r.randint(1, 65))]])
    return tests + [[[[i, i+1] for i in range(24999, -1, -1)]], [[[10**9, 10**9]]*5000]]


add([46], "photobomb", "유령 증명사진은 노출 시간 0초", "그리디", 2, booth, "bookings", """
<p>저승 입국 심사대 옆에 증명사진 부스가 딱 한 대 있다. 실체가 남아 있는 손님은 촬영에 몇 초가 걸리지만, 완전히 투명해진 손님은 셔터 소리만 듣고 간다.</p>
<p>각 예약 <code>[start, end]</code>는 정확히 start초에 시작해 end초에 끝난다. 예약 시각은 바꿀 수 없다. 한 손님이 끝난 시각에 바로 다음 손님을 받을 수 있다. 진행 중인 촬영 사이에는 0초 손님도 끼워 넣을 수 없다.</p>
<p class="callout">같은 시각에는 앞 촬영을 끝내고, 그 시각의 0초 손님들을 전부 받은 다음, 새 촬영을 시작할 수 있다. 시간이 똑같은 예약도 각각 다른 손님이다.</p>
<p>예약 배열 <code>bookings</code>에서 취소할 사람을 정해 받을 수 있는 최대 손님 수를 반환하라.</p>
""", ["1 ≤ 예약 수 ≤ 25,000", "0 ≤ start ≤ end ≤ 1,000,000,000. 시각은 정수이며 입력은 정렬되어 있지 않을 수 있다."], [
    ([[[4, 4], [4, 7], [1, 4], [4, 4], [2, 6]]], 4, "1~4초 손님을 촬영하고 4초에 투명 손님 두 명, 이어 4~7초 손님을 받는다."),
    ([[[0, 10], [3, 3], [6, 6]]], 2, "긴 촬영을 취소하면 3초와 6초 손님을 모두 받는다."),
], booth_cases)


def soundcheck(start, goal, limit):
    dist = [limit + 1] * (limit + 1)
    dist[start] = 0
    todo = deque([start])
    while todo:
        x = todo.popleft()
        t = dist[x]
        if 2*x <= limit and dist[2*x] > t:
            dist[2*x] = t
            todo.appendleft(2*x)
        for y in (x-1, x+1):
            if 0 <= y <= limit and dist[y] > t+1:
                dist[y] = t+1
                todo.append(y)
    return dist[goal]


def sound_cases(r):
    tests = [[0, 0, 1], [0, 1, 1], [1, 0, 1], [3, 96, 100], [5, 9, 9], [5, 9, 10],
             [0, 65536, 100000], [100000, 0, 100000], [739, 99013, 100000]]
    for _ in range(31):
        cap = r.randint(1, 900)
        tests.append([r.randint(0, cap), r.randint(0, cap), cap])
    return tests


add([47], "octave", "주전자가 독창을 맡은 날", "최단경로", 3, soundcheck, "start goal limit", """
<p>부엌 교향악단의 독창자는 휘파람 주전자다. 첫 소절을 앞두고 주전자 뚜껑에 달린 조율기가 고장 났다. 손잡이는 뻑뻑한데 옥타브 버튼 하나만 기가 막히게 잘 먹힌다.</p>
<p>조율기 화면에는 0부터 <code>limit</code>까지의 정수가 표시된다. 처음에는 <code>start</code>이고, 0은 무음이다.</p>
<ul><li>손잡이를 한 칸 돌려 수를 1 늘리거나 줄이면 1초가 걸린다.</li><li>옥타브 버튼을 누르면 현재 수가 즉시 두 배가 된다. 시간이 들지 않으며 연달아 눌러도 된다.</li></ul>
<p>조작 결과가 범위를 벗어나면 그 조작은 할 수 없다. 화면에 정확히 <code>goal</code>을 띄우는 데 필요한 최소 시간을 초 단위로 반환하라.</p>
""", ["1 ≤ limit ≤ 100,000", "0 ≤ start, goal ≤ limit. 세 값은 정수다."], [
    ([5, 9, 10], 1, "5 → 10은 즉시, 10 → 9는 1초다."),
    ([5, 9, 9], 2, "이번에는 10을 거칠 수 없다. 5 → 4 → 8 → 9로 조작하면 두 번만 손잡이를 돌린다."),
    ([0, 8, 12], 1, "먼저 1로 올린 뒤 세 번 연달아 두 배로 만든다."),
], sound_cases)


def bells(n, threads):
    adj = [[] for _ in range(n+1)]
    for u, v in threads:
        adj[u].append(v)
        adj[v].append(u)
    parent = [0]*(n+1)
    order = [1]
    for node in order:
        for v in adj[node]:
            if v != parent[node]:
                parent[v] = node
                order.append(v)
    on, off = [1]*(n+1), [0]*(n+1)
    for node in reversed(order[1:]):
        p = parent[node]
        off[p] += on[node]
        on[p] += min(on[node], off[node])
    return min(on[1], off[1])


def bell_cases(r):
    tests = [[1, []], [2, [[2, 1]]], [4, [[1, 3], [3, 2], [2, 4]]],
             [7, [[1, 2], [1, 3], [2, 4], [2, 5], [3, 6], [3, 7]]]]
    for n in range(3, 32):
        labels = r.sample(range(1, n+1), n)
        edges = [[labels[i], labels[r.randrange(i)]] for i in range(1, n)]
        r.shuffle(edges)
        tests.append([n, edges])
    return tests + [[20000, [[i, i-1] for i in range(2, 20001)]],
                    [15000, [[15000, i] for i in range(1, 15000)]]]


add([48], "web-bells", "거미가 잠든 사이에", "트리", 3, bells, "n threads", """
<p>밤새 거미줄을 타고 다니는 이슬 도둑 때문에 왕거미가 한숨도 못 잔다. 오늘은 몇몇 매듭에 방울을 달고 푹 자고 싶다.</p>
<p>매듭은 1번부터 n번까지 있다. <code>threads</code>의 각 원소 <code>[a, b]</code>는 두 매듭을 잇는 실 한 가닥이다. 어느 두 매듭 사이든 같은 매듭을 두 번 지나지 않고 이동하는 길이 정확히 하나다.</p>
<p>도둑이 실을 건드리면 그 실의 <b>양 끝에 달린 방울만</b> 울린다. 옆 실로는 진동이 전해지지 않는다. 매듭에 방울 하나를 달면 그 매듭에 닿은 모든 실을 감시할 수 있다.</p>
<p>어떤 실에 도둑이 올라서도 방울이 하나 이상 울리게 하려면 방울을 최소 몇 개 달아야 하는지 반환하라.</p>
""", ["1 ≤ n ≤ 20,000, 실은 정확히 n−1개다.", "각 a, b는 1 이상 n 이하의 서로 다른 정수다. 같은 실은 두 번 주어지지 않는다."], [
    ([6, [[1, 2], [2, 3], [2, 4], [4, 5], [4, 6]]], 2, "2번과 4번에 달면 다섯 가닥이 모두 감시된다. 1~2와 4~6은 공통 매듭이 없으므로 하나로는 부족하다."),
    ([4, [[3, 1], [3, 2], [4, 3]]], 1, "모든 실이 닿는 3번에만 달면 된다."),
    ([1, []], 0, "지킬 실이 없다."),
], bell_cases)
