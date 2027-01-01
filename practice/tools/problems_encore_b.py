"""다시 풀어 볼 자작 문제. origin과 checks는 제작 단계에서만 쓴다."""
import random
from collections import Counter, deque
from functools import cmp_to_key, lru_cache
from itertools import product

PROBLEMS = []


def _add(origin, slug, title, topic, level, params, ref, hidden, examples, checks,
         story, limits, notes):
    assert len(examples) == len(checks) == len(notes)
    params = params.split()
    init = repr(type(checks[0])())
    PROBLEMS.append({
        "origin": origin, "id": "encore-" + slug, "title": title, "type": topic,
        "level": f"Lv. {level}", "params": params,
        "template": f"def solution({', '.join(params)}):\n    answer = {init}\n    return answer\n",
        "ref": ref, "examples": examples, "checks": checks, "hidden": hidden,
        "description": (
            "<h3>문제 설명</h3>\n" + story.strip()
            + "\n<h3>제한사항</h3>\n<ul>\n"
            + "".join(f"<li>{line}</li>\n" for line in limits)
            + "</ul>\n<h3>입출력 예 설명</h3>\n"
            + "".join(f"<p><b>입출력 예 #{i}</b></p>\n<p>{note}</p>\n"
                      for i, note in enumerate(notes, 1))
        ),
    })


def ref_auction(stamps):
    def compare(x, y):
        return (x + y < y + x) - (x + y > y + x)

    price = "".join(sorted(map(str, stamps), key=cmp_to_key(compare)))
    return price.lstrip("0") or "0"


def hidden_auction():
    rng = random.Random(6018)
    cases = [[[0]], [[10000]], [[0] * 9], [[11, 111, 1]], [[8, 89, 88]],
             [[12, 121, 1212]], [[67, 676, 6767, 6768]], [[919, 91, 9, 0]],
             [[0, 1, 0, 10, 100, 1000]], [[45, 454, 4545, 4546]]]
    for _ in range(16):
        cases.append([[rng.randint(0, 10 ** rng.randint(1, 4)) for _ in range(rng.randint(5, 200))]])
    cases.append([[rng.choice([0, 23, 2, 232, 2323, 2324, 2322, 10000]) for _ in range(40000)]])
    return cases


_add(
    [18], "moon-auction", "달토끼 경매장의 도장값", "정렬", 2, "stamps",
    ref_auction, hidden_auction,
    [[[47, 4, 40]], [[31, 313, 0]], [[0, 0, 0]]],
    ["47440", "313310", "0"],
    """
<p>달토끼가 지구에서 하나뿐인 보름달 빵을 경매에 내놨습니다. 손님들은 숫자 도장을 한 움큼씩 받아 입찰가를 찍습니다. 옆자리 거북이는 벌써 도장을 다 찍고 잉크까지 말렸습니다.</p>
<p><code>stamps</code>에 적힌 도장을 원하는 순서로 한 번씩 모두 찍으세요. 한 도장의 자릿수는 쪼개거나 뒤집을 수 없습니다. 도장 사이에 틈을 두지 않고 왼쪽부터 읽은 십진수가 입찰가입니다.</p>
<p>받은 도장으로 부를 수 있는 최고 입찰가를 <b>문자열</b>로 반환하세요. 맨 앞의 불필요한 0은 빼고, 금액이 0이면 <code>"0"</code>을 반환합니다.</p>
""",
    ["1 ≤ 도장 수 ≤ 40,000", "도장에 새긴 수는 0 이상 10,000 이하인 정수이며 앞에 불필요한 0이 없습니다."],
    ["47을 먼저 찍고, 4와 40을 차례로 찍으면 47440입니다. 뒤의 둘을 바꾸면 47404로 낮아집니다.",
     "313 뒤에 31을 찍으면 31331, 31 뒤에 313을 찍으면 31313입니다. 전자에 0을 이어 찍어 313310을 부릅니다.",
     "어떻게 찍어도 종이에는 000이 남습니다. 입찰가로 읽으면 0원입니다."],
)


def ref_festival(charge, acts):
    # 두 무대의 순서를 바꿔 보면, 최소 잔량(요구량 - 소모량)이 큰 쪽을
    # 먼저 공연할 때 두 공연을 마치는 데 필요한 시작 전력이 더 커지지 않는다.
    best = [-1] * (charge + 1)
    best[charge] = 0
    for need, cost, cheers in sorted(acts, key=lambda row: row[1] - row[0]):
        for left in range(need, charge + 1):
            if best[left] >= 0:
                best[left - cost] = max(best[left - cost], best[left] + cheers)
    return max(best)


def hidden_festival():
    rng = random.Random(6019)
    cases = [[1, [[1, 1, 1]]], [1, [[2, 1, 100]]], [8, [[6, 2, 3]]],
             [6, [[3, 3, 6], [6, 3, 5]]], [7, [[7, 7, 100], [6, 1, 5], [2, 1, 6]]],
             [10, [[10, 9, 9], [9, 1, 8], [7, 6, 6]]], [4, [[2, 2, 4]] * 4],
             [10, [[8, 8, 50], [7, 3, 30], [6, 3, 30], [4, 4, 30]]]]
    for _ in range(16):
        charge = rng.randint(5, 120)
        acts = []
        for _ in range(rng.randint(3, 12)):
            need = rng.randint(1, charge + 10)
            acts.append([need, rng.randint(1, need), rng.randint(1, 90)])
        cases.append([charge, acts])
    cases.append([5000, [[5000, 1, 100000]] + [[300, 300, 100000]] * 15])
    cases.append([5000, [[rng.randint(500, 5000), rng.randint(40, 490), i * 51] for i in range(1, 17)]])
    return cases


_add(
    [19, 49], "tin-festival", "깡통 밴드의 앙코르", "DP", 3, "charge acts",
    ref_festival, hidden_festival,
    [[8, [[5, 5, 9], [8, 3, 7], [3, 3, 4]]],
     [6, [[6, 6, 20], [5, 2, 6], [4, 2, 5], [2, 2, 7]]],
     [2, [[3, 1, 10]]]],
    [16, 20, 0],
    """
<p>한밤중에 정전이 났습니다. 깡통 밴드에게 남은 건 배터리 하나와 “한 곡만 더!”를 외치는 관객들. 드럼을 치는 로봇은 신이 났지만, 불꽃을 뿜는 기타는 전력이 조금만 모자라도 시동이 걸리지 않습니다.</p>
<p>남은 전력은 <code>charge</code>입니다. 후보 곡 목록 <code>acts</code>의 각 행은 <code>[시작에 필요한 최소 전력, 연주에 쓰는 전력, 환호 점수]</code>입니다.</p>
<ul>
<li>남은 전력이 최소 전력 이상이어야 곡을 시작할 수 있습니다. 한 곡을 마치면 연주에 쓴 전력만 빠지고 환호 점수를 얻습니다.</li>
<li>원하는 곡만 골라 순서를 자유롭게 정합니다. 한 곡은 한 번만 연주할 수 있습니다. 세 수가 같아도 서로 다른 행은 별개의 곡입니다.</li>
</ul>
<p>재충전 없이 얻을 수 있는 환호 점수 합의 최댓값을 반환하세요. 한 곡도 시작할 수 없다면 0을 반환하세요.</p>
""",
    ["1 ≤ <code>charge</code> ≤ 5,000, 1 ≤ 곡 수 ≤ 16",
     "1 ≤ 연주에 쓰는 전력 ≤ 시작에 필요한 최소 전력 ≤ 5,000", "1 ≤ 환호 점수 ≤ 100,000이며 모든 입력값은 정수입니다."],
    ["두 번째 곡으로 시작하면 전력이 8에서 5로 줄어듭니다. 첫 곡의 시작 조건을 딱 맞춰 두 곡으로 7 + 9 = 16점을 얻습니다. 첫 곡부터 연주하면 두 번째 곡을 시작할 수 없습니다.",
     "뒤의 세 곡을 순서대로 연주하면 18점입니다. 첫 곡에 전력을 다 쓰면 한 곡만으로 20점을 얻습니다.",
     "연주에는 전력 1만 들지만 시동을 걸 때 3이 필요합니다. 관객들에게 손을 흔들고 무대에서 내려옵니다."],
)


def ref_train(pups):
    counts = tuple(Counter(pups).values())

    @lru_cache(None)
    def visit(left, prev):
        if not any(left):
            return 1
        total = 0
        for i, n in enumerate(left):
            if n and i != prev:
                total += visit(left[:i] + (n - 1,) + left[i + 1:], i)
        return total

    return visit(counts, -1)


def hidden_train():
    rng = random.Random(6020)
    cases = [[s] for s in ("A", "AA", "AB", "AAAAAA", "AABB", "AAAABB", "AAAAABBBC",
                            "ABCDEFGHIJ", "AABBCCDDEE", "ABBAABBAABBA", "ABCDEFGHIJKL",
                            "AAABBBCCCDDD", "AAAAAABBCDEF", "AAABBBCCDDEE")]
    for _ in range(17):
        letters = "ABCDEF"[:rng.randint(2, 6)]
        cases.append(["".join(rng.choices(letters, k=rng.randint(5, 12)))])
    return cases


_add(
    [20], "pup-train", "꼬리를 물면 출발 못 해요", "백트래킹", 2, "pups",
    ref_train, hidden_train,
    [["AABC"], ["ABBA"], ["AAAB"]], [6, 2, 0],
    """
<p>강아지 유치원 소풍날입니다. 강아지들은 목줄 색이 같은 친구가 바로 앞에 보이면 꼬리를 물고 늘어집니다. 원장님은 전원이 얌전히 걸을 수 있게 한 줄로 세우고 단체 사진을 찍으려 합니다.</p>
<p>문자열 <code>pups</code>의 글자 하나가 강아지 한 마리의 목줄 색입니다. 모두를 한 번씩 줄에 세우되, 앞뒤로 붙어 선 두 마리의 색은 항상 달라야 합니다. 맨 앞과 맨 뒤는 서로 붙어 있지 않습니다.</p>
<p>맨 앞부터 찍힌 <b>색의 순서</b>가 서로 다른 사진이 몇 가지 나오는지 반환하세요. 같은 색끼리 자리를 맞바꾼 사진은 한 번만 셉니다.</p>
""",
    ["<code>pups</code>는 길이가 1 이상 12 이하인 영문 대문자 문자열입니다."],
    ["B가 C보다 앞에 서면 A를 떨어뜨려 놓은 사진은 ABAC, ABCA, BACA입니다. B와 C를 맞바꾼 사진도 세 장이어서 총 6가지입니다.",
     "A부터 세우면 ABAB, B부터 세우면 BABA만 가능합니다.",
     "B 한 마리가 A 세 마리 사이를 모두 떼어 놓을 수는 없습니다."],
)


def ref_marquee(start, target, signs):
    left = set(signs)
    left.discard(start)
    q = deque([(start, 0)])
    while q:
        cur, step = q.popleft()
        if cur == target:
            return step
        for i in range(len(cur)):
            for char in "ABCD":
                nxt = cur[:i] + char + cur[i+1:]
                if nxt in left:
                    left.remove(nxt)
                    q.append((nxt, step + 1))
    return -1


def hidden_marquee():
    rng = random.Random(6021)
    cases = [["A", "A", []], ["A", "D", []], ["C", "A", ["A"]],
             ["AB", "BC", ["AB", "BC"]], ["AA", "DD", ["AD", "DA", "DD"]],
             ["AA", "DD", ["AD", "DA"]], ["AAAA", "BBAA", ["AAAB", "BAAB", "BBAB", "BBAA"]],
             ["CAA", "CBA", ["BAA", "BBA", "CBA"]]]
    for _ in range(16):
        n = rng.randint(3, 5)
        pool = ["".join(p) for p in product("ABCD", repeat=n)]
        signs = rng.sample(pool, rng.randint(10, min(200, len(pool))))
        cases.append([rng.choice(pool), rng.choice(signs), signs])
    pool = ["".join(p) + "AA" for p in product("ABCD", repeat=6)]
    cases += [["A" * 8, "DDDDDDAA", pool], ["A" * 8, "D" * 8, pool[:-1] + ["D" * 8]]]
    return cases


_add(
    [21], "ghost-marquee", "유령 극장의 간판지기", "BFS", 2, "start target signs",
    ref_marquee, hidden_marquee,
    [["AAA", "BBA", ["AAC", "BAC", "BBC", "BBA"]],
     ["ABA", "ADD", ["ADA", "ABD", "ADD"]], ["AA", "CC", ["AC", "CA"]]],
    [4, 2, -1],
    """
<p>유령 극장의 간판지기는 손이 하나뿐이라 한 번에 간판 한 칸만 돌릴 수 있습니다. 더 큰 문제는 객석입니다. 간판을 한 번 돌릴 때마다 유령들이 그 제목의 연극을 당장 보여 달라고 아우성을 칩니다.</p>
<p>지금 간판은 <code>start</code>이고 다음 공연 제목은 <code>target</code>입니다. 한 번에 정확히 한 칸을 골라 다른 글자로 바꿉니다. 바꾼 직후의 제목은 매번 극단이 공연할 수 있는 목록 <code>signs</code>에 있어야 합니다. 마지막 제목도 마찬가지입니다. 처음 걸린 제목은 목록에 없어도 됩니다.</p>
<p>다음 공연 제목을 띄우는 데 필요한 최소 조작 횟수를 반환하세요. 이미 그 제목이면 0, 방법이 없다면 -1을 반환합니다.</p>
""",
    ["모든 제목은 A, B, C, D로만 이루어져 있으며 길이가 1 이상 8 이하로 서로 같습니다.",
     "0 ≤ <code>signs</code>의 길이 ≤ 4,096이며 중복된 제목은 없습니다."],
    ["AAA에서 처음 걸 수 있는 제목은 AAC뿐입니다. 이어서 BAC → BBC → BBA로 돌립니다. 마지막 칸을 원래대로 돌리는 조작까지 총 4번입니다.",
     "ABA → ADA → ADD로 두 번입니다. 처음과 끝에서 두 칸이 달라 한 번에 끝낼 수는 없습니다.",
     "AC나 CA까지는 갈 수 있지만 CC는 공연 목록에 없어 마지막에 걸 수 없습니다."],
)



def ref_rainbow(span, limit, colors):
    active = deque()
    now = total = 0
    for weight in colors:
        now += 1
        while active and (active[0][0] <= now or total + weight > limit):
            end, old = active.popleft()
            now = max(now, end)
            total -= old
        active.append((now + span, weight))
        total += weight
    return now + span


def hidden_rainbow():
    rng = random.Random(6022)
    cases = [[1, 1, [1]], [8, 4, [1]], [1, 5, [5] * 8], [2, 3, [2, 1, 1, 2]],
             [4, 10, [9, 2, 1, 8, 2]], [7, 10, [10] * 9], [3, 30, [1] * 15],
             [8, 8, [1, 2, 5, 3, 2, 3, 6, 1]], [100000, 1, [1, 1]]]
    for _ in range(18):
        limit = rng.randint(1, 100)
        cases.append([rng.randint(1, 30), limit, [rng.randint(1, limit) for _ in range(rng.randint(3, 190))]])
    cases += [[100000, 100000, [100000] * 30000], [99991, 99999, [2, 5, 1, 8, 3] * 6000]]
    return cases


_add(
    [22], "rainbow-slide", "무지개 미끄럼틀의 잉크 배달", "스택/큐", 2, "span limit colors",
    ref_rainbow, hidden_rainbow,
    [[3, 7, [4, 3, 5, 2]], [4, 6, [4, 4, 1]], [1, 5, [5, 5]]],
    [9, 10, 3],
    """
<p>비가 그치자 구름 위 물감 가게에 주문이 들어왔습니다. 무지개 끝에서 벽화를 그리던 꼬마가 잉크를 다 썼답니다. 가게 주인은 잉크통을 미끄럼틀에 굴려 보내기로 했습니다.</p>
<p><code>colors</code>에는 입구에 줄을 선 잉크통의 무게가 순서대로 담겨 있습니다. 아래 규칙에 따라 잉크통을 보냅니다.</p>
<ul>
<li>1초부터 매초 맨 앞의 한 통만 출발시킬 수 있습니다. <code>t</code>초에 들어간 통은 <code>t + span</code>초에 빠져나옵니다.</li>
<li>매초 도착한 통을 먼저 빼고, 새 통을 포함한 미끄럼틀 위의 무게가 <code>limit</code> 이하라면 즉시 그 통을 보냅니다. 무게를 넘으면 줄 전체가 기다립니다.</li>
</ul>
<p>마지막 잉크통이 미끄럼틀에서 빠져나오는 시각을 초 단위로 반환하세요.</p>
""",
    ["1 ≤ <code>span</code>, <code>limit</code> ≤ 100,000", "1 ≤ 잉크통 수 ≤ 30,000", "각 무게는 1 이상 <code>limit</code> 이하이며 모든 입력값은 정수입니다."],
    ["1초와 2초에 무게 4와 3인 통을 보냅니다. 4초에 첫 통이 빠져도 3 + 5는 7을 넘습니다. 5초와 6초에 나머지를 보내면 마지막 통이 9초에 도착합니다.",
     "첫 통이 빠지는 5초까지 두 번째 통이 입구를 막습니다. 가벼운 세 번째 통도 앞질러 갈 수 없어 6초에 출발하고 10초에 빠져나옵니다.",
     "2초에 첫 통을 빼면서 다음 통을 보낼 수 있습니다. 두 번째 통은 3초에 도착합니다."],
)


def ref_dreams(orders):
    n = len(orders)
    best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        days, stars = orders[i]
        best[i] = best[i + 1]
        if i + days <= n:
            best[i] = max(best[i], stars + best[i + days])
    return best[0]


def hidden_dreams():
    rng = random.Random(6023)
    cases = [[[[1, 1]]], [[[2, 1000000]]], [[[2, 5], [1, 5]]], [[[2, 1], [2, 9]]],
             [[[3, 10], [1, 6], [1, 6]]], [[[1, 5], [1, 2], [1, 9]]],
             [[[4, 100], [1, 1], [1, 2], [2, 1000]]], [[[5, 1]] * 4]]
    for _ in range(17):
        n = rng.randint(5, 150)
        cases.append([[[rng.randint(1, 12), rng.randint(1, 1000)] for _ in range(n)]])
    cases.append([[[1, 1000000]] * 25000])
    cases.append([[[100000, 1000], [2, 8], [3, 13], [1, 3], [1, 7]] * 2500])
    return cases


_add(
    [23], "dream-loom", "겨울잠 전용 꿈 이불", "DP", 2, "orders",
    ref_dreams, hidden_dreams,
    [[[[3, 8], [1, 5], [2, 7], [1, 4]]],
     [[[2, 6], [3, 8], [1, 4], [2, 50]]], [[[2, 9]]]],
    [12, 10, 0],
    """
<p>겨울잠을 앞둔 숲속 동물들이 꿈 이불을 주문했습니다. 오소리는 매일 아침 그날의 주문서를 한 장씩 펼칩니다. 베틀이 하나뿐이라 어제 짜던 이불이 남아 있으면 오늘 주문서는 난로에 넣어 버립니다.</p>
<p>첫날부터 첫눈이 내리기 전날까지의 주문서가 <code>orders</code>에 하루 한 장씩 들어 있습니다. 각 주문서는 <code>[짜는 데 걸리는 날수, 받는 별사탕 수]</code>입니다.</p>
<ul>
<li>베틀이 비어 있으면 그날 아침의 주문을 받거나 거절할 수 있습니다. 지나간 주문은 다시 받을 수 없습니다.</li>
<li>주문을 받으면 그날부터 필요한 날수만큼 쉬지 않고 작업합니다. 마지막 날 저녁에 별사탕을 받고 다음 날 아침부터 새 주문을 받을 수 있습니다.</li>
</ul>
<p>첫눈이 내리기 전날 저녁까지 끝낼 수 있는 주문만 받아서 모을 수 있는 별사탕의 최대 개수를 반환하세요.</p>
""",
    ["1 ≤ 주문서 수 ≤ 25,000", "짜는 데 걸리는 날수는 1 이상 100,000 이하, 별사탕 수는 1 이상 1,000,000 이하인 정수입니다."],
    ["첫날 주문을 받으면 3일째 저녁에 8개를 받고 4일째에 4개를 더 받습니다. 첫날을 쉬고 2일째와 3일째 주문을 받아도 5 + 7 = 12개입니다.",
     "첫날부터 이틀간 일하고 3일째 하루짜리 이불을 짜면 6 + 4 = 10개입니다. 마지막 날 주문은 첫눈이 내린 뒤에야 끝나므로 받지 못합니다.",
     "남은 하루 동안 이틀짜리 이불을 마칠 수 없어 별사탕은 0개입니다."],
)


def ref_sherbet(block, spells):
    h, w = len(block) + 2, len(block[0]) + 2
    cells = [list("." * w)] + [list("." + row + ".") for row in block] + [list("." * w)]
    for spell in spells:
        flavor = spell[-1]
        if spell.startswith("*"):
            for row in cells:
                for j in range(w):
                    if row[j] == flavor:
                        row[j] = "."
            continue
        seen = {(0, 0)}
        q = deque([(0, 0)])
        melt = set()
        while q:
            x, y = q.popleft()
            for a, b in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if not (0 <= a < h and 0 <= b < w):
                    continue
                if cells[a][b] == flavor:
                    melt.add((a, b))
                elif cells[a][b] == "." and (a, b) not in seen:
                    seen.add((a, b))
                    q.append((a, b))
        for x, y in melt:
            cells[x][y] = "."
    return sum(c != "." for row in cells for c in row)


def hidden_sherbet():
    rng = random.Random(6024)
    cases = [[["A"], ["B"]], [["A"], ["A"]], [["ABC"], ["*B", "B"]],
             [["A", "B", "A"], ["A"]], [["AAAA"] * 4, ["A"]], [["AAAA"] * 4, ["A", "A"]],
             [["BAA", "ACA", "AAA"], ["*B", "C"]],
             [["AAAAA", "ABCBA", "ABDBA", "ABBBA", "AAAAA"], ["*B", "D"]],
             [["AACAA", "ABBBA", "ABDBA", "ABBBA", "AAAAA"], ["*B", "C", "D"]],
             [["AAA", "ABA", "AAA"], ["B", "A", "B"]]]
    for _ in range(16):
        h, w = rng.randint(3, 16), rng.randint(3, 16)
        rows = ["".join(rng.choices("AABBC", k=w)) for _ in range(h)]
        cases.append([rows, [rng.choice(["A", "B", "C", "*B", "A", "D"]) for _ in range(rng.randint(2, 10))]])
    cases += [[["A"*60]*60, ["A"]*29 + ["Z"]*71],
              [["".join(rng.choices("AABCD", k=60)) for _ in range(60)], ["*B", "*C", "*D"] + ["Z"]*96 + ["A"]]]
    return cases


_add(
    [24], "sherbet-wind", "셔벗 성을 녹이는 바람", "구현", 2, "block spells",
    ref_sherbet, hidden_sherbet,
    [[["AAA", "AAA", "AAA"], ["A"]],
     [["AAAAA", "ABBBA", "ABCBA", "ABBBA", "AAAAA"], ["*B", "C"]],
     [["AAZAA", "ABBBA", "ABCBA", "ABBBA", "AAAAA"], ["*B", "Z", "C"]]],
    [1, 17, 15],
    """
<p>아이스크림 왕국의 공주는 생일 케이크 위에 셔벗으로 성을 쌓았습니다. 동생은 벌써 딸기 맛만 쏙 빼먹을 궁리를 합니다. 다행히 동생이 쓸 줄 아는 마법은 두 가지뿐입니다.</p>
<p>성의 단면 <code>block</code>은 각 칸에 셔벗 한 조각이 꽉 찬 직사각형입니다. 같은 글자는 같은 맛입니다. <code>spells</code>에 적힌 마법을 앞에서부터 하나씩 씁니다.</p>
<ul>
<li><code>"A"</code>처럼 글자 하나면 바람을 붑니다. <b>바람이 시작될 때</b> 바깥 공기와 한 변이라도 맞닿은 해당 맛의 조각만 한꺼번에 녹습니다. 그때 새로 드러난 조각은 이번 바람에 녹지 않습니다.</li>
<li><code>"*A"</code>처럼 별표가 붙으면 해당 맛의 조각을 위치에 관계없이 모두 녹입니다.</li>
</ul>
<p>녹은 자리는 빈칸이 됩니다. 바깥 공기는 직사각형의 네 가장자리 밖에서 빈칸을 따라 상하좌우로만 들어옵니다. 사방이 막힌 빈칸에는 들어오지 못합니다. 다른 조각은 움직이지 않습니다.</p>
<p>마법을 모두 쓴 뒤 남은 셔벗 조각 수를 반환하세요.</p>
""",
    ["<code>block</code>의 행과 열은 각각 1 이상 60 이하이며 각 행은 영문 대문자 문자열입니다.",
     "1 ≤ 마법 수 ≤ 100이며 각 마법은 영문 대문자 하나 또는 그 앞에 <code>*</code>를 붙인 문자열입니다."],
    ["테두리의 여덟 조각이 한꺼번에 녹습니다. 가운데 A는 바람이 시작될 때 공기에 닿지 않았으므로 한 조각이 남습니다.",
     "별표 마법이 B 여덟 조각을 녹여도 A가 사방을 막고 있습니다. C는 무사하므로 25 − 8 = 17조각이 남습니다.",
     "B 여덟 조각이 녹은 뒤 위쪽 Z 한 조각도 녹습니다. 이제 그 구멍으로 바람이 들어가 C까지 녹이므로 25 − 8 − 1 − 1 = 15조각이 남습니다."],
)


def ref_snore(beats, length):
    ways = [1] + [0] * length
    for b in beats:
        for t in range(b, length + 1):
            ways[t] += ways[t - b]
    return ways[-1]


def hidden_snore():
    rng = random.Random(6025)
    cases = [[[1], 1], [[2], 1], [[3], 6], [[2, 4], 9], [[6, 7, 8], 5],
             [[7, 2, 5], 7], [[4, 6], 12], [[4, 1, 3], 6], [[1, 2], 2000],
             [[6, 5, 4, 3, 2, 1], 2000], [[2000, 2001, 5000], 2000]]
    for _ in range(18):
        cases.append([rng.sample(range(1, 40), rng.randint(2, 6)), rng.randint(10, 450)])
    return cases


_add(
    [25], "snore-recital", "코골이 독주회", "DP", 2, "beats length",
    ref_snore, hidden_snore,
    [[[2, 3, 5], 8], [[6, 4], 7], [[4, 1], 4]], [3, 0, 2],
    """
<p>잠든 용의 콧구멍 앞에 마이크를 달았더니 근사한 소리가 녹음됐습니다. 음반사에서는 이 소리들을 잘라 독주회용 음반을 만들고, 뒷면에 각 소리를 몇 번씩 썼는지 적기로 했습니다.</p>
<p><code>beats</code>는 녹음된 소리마다 몇 박자나 이어지는지 나타냅니다. 한 소리를 통째로 몇 번이든 복사해 쓸 수 있습니다. 아예 쓰지 않는 소리가 있어도 됩니다. 소리가 겹치거나 중간에 쉬는 박자 없이 정확히 <code>length</code>박자를 채워야 합니다.</p>
<p>음반 뒷면에 적힐 수 있는 기록은 몇 가지인지 반환하세요. 소리가 나오는 순서가 달라도 각 소리의 사용 횟수가 모두 같으면 같은 기록입니다.</p>
""",
    ["1 ≤ 소리 종류 수 ≤ 6", "<code>beats</code>의 원소는 1 이상 5,000 이하의 서로 다른 정수입니다.",
     "<code>length</code>는 1 이상 2,000 이하의 정수입니다."],
    ["2박자 소리 네 번, 2박자 한 번과 3박자 두 번, 3박자와 5박자 각 한 번으로 채울 수 있습니다. 5박자를 먼저 틀어도 마지막 기록과 같습니다.",
     "6박자와 4박자 소리로는 짝수 박자만 채울 수 있어 7박자짜리 음반은 만들 수 없습니다.",
     "4박자 소리 한 번으로 끝내거나 1박자 소리를 네 번 이어 붙입니다. 기록은 두 가지입니다."],
)



def ref_parrot(tape, cuts):
    keep = len(tape) - cuts
    stack = []
    for c in tape:
        while cuts and stack and stack[-1] < c:
            stack.pop()
            cuts -= 1
        stack.append(c)
    return "".join(stack[:keep])


def hidden_parrot():
    rng = random.Random(6026)
    cases = [["A", 0], ["AA", 1], ["BA", 1], ["AB", 1], ["ABBBC", 2],
             ["ZXZ", 1], ["XXXY", 1], ["ABBAZ", 3], ["AAAZ", 2], ["ZYXWA", 2],
             ["CBCBCBCBDD", 7], ["ZZZZAY", 1], ["AAA", 0]]
    for _ in range(16):
        n = rng.randint(4, 300)
        cases.append(["".join(rng.choices("ABCDXYZ", k=n)), rng.randrange(n)])
    cases += [["A" * 99999 + "Z", 99999], ["XYZBA" * 20000, 48000], ["Z" * 45000 + "Y" * 55000, 13000]]
    return cases


_add(
    [26], "parrot-tape", "앵무새가 잘라 먹은 필름", "스택/큐", 2, "tape cuts",
    ref_parrot, hidden_parrot,
    [["MIMOSA", 3], ["AABZ", 1], ["ZOO", 2]], ["OSA", "ABZ", "Z"],
    """
<p>해적선의 앵무새는 영화가 끝나면 꼭 제목이 적힌 필름을 몇 칸씩 쪼아 먹습니다. 선장은 살아남은 글자를 이어 붙여 새 제목을 짓고, 알파벳순으로 맨 마지막에 오는 영화를 오늘 밤 상영합니다.</p>
<p>원래 제목은 문자열 <code>tape</code>입니다. 앵무새가 원하는 위치에서 글자를 <code>cuts</code>개만큼 정확히 없애고, 남은 글자를 원래 순서대로 붙입니다.</p>
<p>가능한 제목 중 <b>사전순으로 가장 뒤에 오는 문자열</b>을 반환하세요. 왼쪽부터 비교해 처음 다른 글자가 알파벳에서 더 뒤에 있는 제목이 뒤로 갑니다.</p>
""",
    ["<code>tape</code>는 길이가 1 이상 100,000 이하인 영문 대문자 문자열입니다.",
     "<code>cuts</code>는 0 이상 <code>tape</code>의 길이 미만인 정수입니다."],
    ["앞의 M, I, M을 없애면 OSA가 됩니다. S로 시작하고 싶어도 S부터 끝까지는 두 글자밖에 없어 세 글자를 남길 수 없습니다.",
     "A 한 글자를 먹으면 ABZ가 됩니다. B를 먹은 AAZ와 비교하면 두 번째 글자에서 B가 A보다 뒤에 옵니다.",
     "맨 앞 Z를 그대로 두고 O 두 글자를 모두 없앱니다."],
)


def ref_arks(weights, capacity, teams, docks):
    crew = sorted(weights)
    first, last, trips = 0, len(crew) - 1, 0
    while first <= last:
        if first < last and crew[first] + crew[last] <= capacity:
            first += 1
        last -= 1
        trips += 1
    boats = trips * teams
    lo, hi = 0, boats * min(docks)
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(mid // duration for duration in docks) >= boats:
            hi = mid
        else:
            lo = mid + 1
    return lo


def hidden_arks():
    rng = random.Random(6027)
    cases = [[[1], 1, 1, [1]], [[2], 2, 5, [4, 2, 9]], [[3, 3, 3], 6, 2, [7]],
             [[1, 2, 8, 9], 10, 1, [2]], [[3, 3, 3, 3, 9], 9, 3, [8, 4, 4]],
             [[1, 1, 1, 1, 1], 100, 1, [3, 3, 3, 3]], [[4, 4, 4], 7, 1, [2, 2]],
             [[3, 7, 5, 5], 10, 500000, [99991, 100000]], [[6, 6, 6], 10, 1, [1, 100000]]]
    for _ in range(19):
        capacity = rng.randint(5, 200)
        weights = [rng.randint(1, capacity) for _ in range(rng.randint(2, 180))]
        docks = [rng.randint(1, 5000) for _ in range(rng.randint(1, 80))]
        cases.append([weights, capacity, rng.randint(1, 500000), docks])
    cases += [[[100000]*30000, 100000, 500000, [100000]],
              [[rng.randint(1, 100000) for _ in range(20000)], 100000, 499999,
               [rng.randint(50000, 100000) for _ in range(10000)]]]
    return cases


_add(
    [27, 28], "star-arks", "토성 고리 원정대", "이분탐색", 3, "weights capacity teams docks",
    ref_arks, hidden_arks,
    [[[4, 6, 3, 7, 5], 10, 1, [4, 6]], [[3, 3, 3], 6, 2, [3, 3]],
     [[8, 8, 8], 10, 1, [3, 20]]],
    [8, 6, 9],
    """
<p>토성의 얼음 고리에 첫 발자국을 찍으려고 은하계 곳곳에서 복제 로봇들이 모였습니다. 모든 원정대는 같은 설계도로 만든 로봇을 똑같이 한 세트씩 데려왔습니다. 소속이 다른 로봇을 한 배에 태우면 둘 다 자기가 선장이라고 우기니 주의하세요.</p>
<p>원정대는 총 <code>teams</code>팀이며, <code>weights</code>는 <b>한 팀</b>에 속한 로봇들의 무게 목록입니다. 모든 팀은 0초에 출발 준비를 마쳤습니다.</p>
<ul>
<li>한 배에는 같은 팀 로봇을 한 대 또는 두 대 태웁니다. 무게 합은 <code>capacity</code> 이하여야 합니다. 각 로봇은 한 번씩만 출발하고 배는 충분합니다.</li>
<li>진수대마다 배 한 척을 띄우는 데 걸리는 시간이 초 단위로 <code>docks</code>에 들어 있습니다. 탑승 인원과 무게에 따라 시간이 달라지지 않습니다.</li>
<li>각 진수대는 0초부터 독립적으로 한 척씩 작업합니다. 한 척을 띄운 즉시 다음 작업을 시작할 수 있고, 어느 팀의 배든 원하는 진수대로 보낼 수 있습니다.</li>
</ul>
<p>모든 로봇을 출발시키려면 마지막 배가 빨라도 몇 초에 뜨는지 반환하세요.</p>
""",
    ["1 ≤ 한 팀의 로봇 수 ≤ 30,000, 1 ≤ <code>teams</code> ≤ 500,000",
     "1 ≤ 로봇 무게 ≤ <code>capacity</code> ≤ 100,000",
     "1 ≤ 진수대 수 ≤ 10,000이며 한 척에 1초 이상 100,000초 이하가 걸립니다. 모든 입력값은 정수입니다."],
    ["4와 6, 3과 7을 짝지어 태우고 5는 혼자 보냅니다. 두 진수대에서 4초와 6초에 한 척씩 띄운 뒤 첫 진수대가 8초에 세 번째 배를 띄웁니다.",
     "각 팀에서 두 대가 함께 타고 한 대는 혼자 탑니다. 남은 한 대씩을 합칠 수 없어 총 네 척입니다. 3초와 6초에 두 척씩 띄웁니다.",
     "두 대만 태워도 무게가 초과됩니다. 빠른 진수대 하나에서 3초, 6초, 9초에 한 척씩 띄우면 됩니다."],
)


def ref_echo(first, second):
    last = [0] * (len(second) + 1)
    best = 0
    for a in first:
        for j in range(len(second), 0, -1):
            last[j] = last[j - 1] + 1 if a == second[j - 1] else 0
        best = max(best, max(last))
    return best


def hidden_echo():
    rng = random.Random(6029)
    cases = [[a, b] for a, b in [("A", "A"), ("A", "B"), ("ABB", "AAA"), ("ABC", "AC"),
             ("ABCD", "ABCD"), ("CDAA", "BCDA"), ("AXBYC", "ABC"), ("BBB", "ABBBBB"),
             ("ABCABCAB", "CABCABC"), ("XYXY", "YXYX"), ("MAXAB", "MABAX")]]
    for _ in range(16):
        cases.append(["".join(rng.choices("ABCDEF", k=rng.randint(2, 130))) for _ in range(2)])
    cases += [["A"*1400, "A"*699 + "C" + "A"*700], ["ABCD"*350, "CBAD"*350]]
    return cases


_add(
    [29], "whale-echo", "두 바다에서 들려온 휘파람", "DP", 2, "first second",
    ref_echo, hidden_echo,
    [["HUMMING", "SWIMMIN"], ["ABXC", "ABC"], ["SEA", "FOG"]], [4, 2, 0],
    """
<p>고래 연구소에 북쪽 바다와 남쪽 바다에서 각각 한 통씩 편지가 왔습니다. 두 편지 모두 “지난봄에 헤어진 쌍둥이가 여기 있어요!”로 시작합니다. 연구원은 두 고래가 어릴 때 함께 연습한 휘파람을 찾아보려 합니다.</p>
<p>두 편지에 적힌 휘파람은 문자열 <code>first</code>와 <code>second</code>입니다. 한 글자가 소리 한 번을 나타냅니다. 각 기록에서 시작 위치를 따로 골라, 두 고래가 같은 순서로 똑같은 소리를 몇 번까지 <b>끊김 없이</b> 냈는지 비교합니다. 중간의 소리를 건너뛰거나 순서를 뒤집을 수 없습니다.</p>
<p>두 기록에 모두 등장하는 가장 긴 연속 구간의 길이를 반환하세요. 한 소리도 겹치지 않으면 0을 반환하세요.</p>
""",
    ["두 문자열은 각각 길이가 1 이상 1,400 이하이며 영문 대문자로만 이루어져 있습니다."],
    ["첫 기록의 세 번째 글자와 두 번째 기록의 네 번째 글자에서 시작하면 M, M, I, N이 차례로 들립니다. 그다음에는 두 번째 기록이 끝나므로 4번입니다.",
     "두 고래 모두 A 다음에 B를 냈습니다. 첫 고래는 C 전에 X를 내서 세 소리가 연달아 같지는 않습니다.",
     "첫 기록의 S, E, A는 두 번째 기록에 하나도 나오지 않습니다."],
)


def ref_mushrooms(links):
    parent, size = {}, {}

    def root(name):
        if name not in parent:
            parent[name], size[name] = name, 1
        while name != parent[name]:
            parent[name] = parent[parent[name]]
            name = parent[name]
        return name

    result = []
    for u, v in links:
        a, b = root(u), root(v)
        if a != b:
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
        result.append(size[a])
    return result


def hidden_mushrooms():
    rng = random.Random(6030)
    cases = [[[["a", "b"]]], [[["a", "b"], ["b", "a"], ["a", "b"]]],
             [[["red", "RED"], ["Red", "red"]]], [[["a", "b"], ["b", "c"], ["c", "a"]]],
             [[["a", "b"], ["c", "d"], ["a", "d"], ["c", "b"]]],
             [[["a", "b"], ["c", "d"], ["e", "f"], ["d", "e"], ["b", "f"], ["g", "h"]]]]

    def name(i):
        return chr(65 + i // 676) + chr(65 + i // 26 % 26) + chr(65 + i % 26)

    for _ in range(17):
        names = [name(k) for k in range(rng.randint(3, 80))]
        cases.append([[rng.sample(names, 2) for _ in range(rng.randint(5, 150))]])
    cases.append([[[name(i+1), name(i)] for i in range(15000)] + [[name(0), name(15000)]]*3000])
    cases.append([[["a"*20, "b"*20], ["a"*20, "B"*20]]])
    return cases


_add(
    [30], "mushroom-radio", "버섯 숲의 지하 방송국", "그래프", 3, "links",
    ref_mushrooms, hidden_mushrooms,
    [[[["Bo", "Mo"], ["Pi", "Su"], ["Mo", "Su"], ["Pi", "Bo"]]],
     [[["Cap", "cap"], ["cap", "Cap"], ["Bee", "Ant"], ["cap", "Bee"]]]],
    [[2, 2, 4, 4], [2, 2, 2, 4]],
    """
<p>밤이 되면 버섯들이 땅속으로 가느다란 실을 뻗습니다. 두 버섯이 실을 잇는 순간 첫 번째 버섯이 “들리면 갓을 흔들어 주세요!” 하고 외칩니다. 방송을 시작한 버섯도 신이 나서 갓을 흔듭니다.</p>
<p><code>links</code>의 각 행 <code>[a, b]</code>는 이름이 a, b인 버섯 사이에 실을 한 가닥 잇는다는 뜻입니다. 처음에는 실이 없고 한번 이은 실은 그대로 남습니다. 같은 두 버섯이 실을 여러 번 이을 수도 있습니다.</p>
<p>방송은 모든 실을 따라 양쪽으로 퍼지고 다른 버섯을 몇 번이든 거쳐 갑니다. <b>실을 하나 이을 때마다</b> 그 직후 a의 방송에 갓을 흔드는 버섯 수를 순서대로 배열에 담아 반환하세요. 같은 버섯이 여러 경로로 들어도 한 번만 셉니다.</p>
""",
    ["1 ≤ <code>links</code>의 길이 ≤ 18,000",
     "이름은 길이가 1 이상 20 이하인 영문자 문자열입니다. 대문자와 소문자를 구별합니다.",
     "한 행에 적힌 두 이름은 서로 다릅니다."],
    ["첫 두 방송에는 각각 Bo와 Mo, Pi와 Su만 참여합니다. 세 번째 실로 네 버섯이 모두 이어집니다. 마지막 실이 하나 더 생겨도 흔드는 갓은 네 개입니다.",
     "Cap과 cap은 다른 버섯입니다. 둘째 실을 거꾸로 이어도 두 갓만 흔들립니다. 셋째 방송에는 Bee와 Ant만, 넷째 방송에는 네 버섯이 모두 참여합니다."],
)



def ref_lanterns(n, k):
    out, path = [], []

    def choose(first):
        if len(path) == k:
            out.append(path.copy())
            return
        for num in range(first, n - (k - len(path)) + 2):
            path.append(num)
            choose(num + 1)
            path.pop()

    choose(1)
    return out


def hidden_lanterns():
    rng = random.Random(6031)
    cases = [[1, 1], [2, 1], [2, 2], [10, 1], [10, 10], [10, 5], [10, 9],
             [10, 2], [9, 4], [8, 5], [6, 4]]
    others = [[n, k] for n in range(3, 11) for k in range(1, n+1) if [n, k] not in cases]
    return cases + rng.sample(others, 17)


_add(
    [31], "lantern-post", "등불 우체국의 야간 편지", "백트래킹", 1, "n k",
    ref_lanterns, hidden_lanterns,
    [[4, 2], [3, 3], [3, 1]],
    [[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]], [[1, 2, 3]], [[1], [2], [3]]],
    """
<p>절벽 끝 우체국에서는 밤마다 등불을 켜서 건너편 섬에 편지를 보냅니다. 등불은 왼쪽부터 1번에서 <code>n</code>번까지 한 줄로 걸려 있습니다. 섬에서는 어느 등에 불이 들어왔는지만 보입니다. 불을 켠 순서는 보이지 않습니다.</p>
<p>우체부는 매일 정확히 <code>k</code>개의 서로 다른 등을 켭니다. 보낼 수 있는 모든 신호를 빠짐없이 한 번씩 적은 신호표를 이차원 배열로 반환하세요.</p>
<ul>
<li>한 행에는 불이 들어온 등 번호를 왼쪽부터 작은 번호 순으로 적습니다.</li>
<li>두 행을 앞에서부터 비교해 처음으로 번호가 다른 자리에서 <b>수가 작은 행</b>을 먼저 적습니다. 번호는 정수로 비교합니다.</li>
</ul>
""",
    ["<code>n</code>과 <code>k</code>는 1 ≤ <code>k</code> ≤ <code>n</code> ≤ 10인 정수입니다."],
    ["첫 번호가 1이면 뒷번호로 2, 3, 4가 가능합니다. 첫 번호가 2이면 3, 4가 남고, 첫 번호가 3이면 4만 남습니다. [2, 1]은 [1, 2]와 같은 신호입니다.",
     "세 등 모두 켜야 하므로 신호표에 [1, 2, 3] 한 행만 적습니다.",
     "한 등만 켜므로 1번, 2번, 3번을 각각 한 행에 담습니다."],
)


def ref_nursery(toys, fox, owl):
    # 부엉이 쪽에 쌓인 소리가 같으면 여우 쪽 소리가 적을수록 유리하다.
    best = {0: 0}
    for a, b in toys:
        nxt = {}
        for y, x in best.items():
            if x + a < fox:
                nxt[y] = min(nxt.get(y, fox), x + a)
            if y + b < owl:
                nxt[y + b] = min(nxt.get(y + b, fox), x)
        best = nxt
    return min(best.values(), default=-1)


def hidden_nursery():
    rng = random.Random(6032)
    cases = [[[[1, 1]], 1, 1], [[[1, 1]], 1, 2], [[[1, 1]], 2, 1],
             [[[2, 2]], 2, 2], [[[3, 1], [1, 3]], 2, 2], [[[1, 1]] * 5, 3, 4],
             [[[1, 1]] * 5, 3, 3], [[[2, 1], [3, 2], [1, 1]], 5, 3],
             [[[1, 3], [3, 1], [1, 3]], 3, 2], [[[1, 1], [2, 1], [3, 1]], 7, 3]]
    for _ in range(17):
        n = rng.randint(3, 70)
        toys = [[rng.randint(1, 5), rng.randint(1, 5)] for _ in range(n)]
        cases.append([toys, rng.randint(n, 3*n), rng.randint(n, 3*n)])
    cases += [[[[1, 1]]*120, 60, 62], [[[5, 5]]*120, 300, 300],
              [[[rng.randint(1, 5), rng.randint(1, 5)] for _ in range(120)], 300, 270]]
    return cases


_add(
    [32], "sleeping-nursery", "낮잠 시간의 장난감 수거 작전", "DP", 3, "toys fox owl",
    ref_nursery, hidden_nursery,
    [[[[1, 3], [4, 2], [2, 2]], 5, 4], [[[2, 2], [2, 2]], 2, 4],
     [[[3, 1], [1, 2]], 2, 4]],
    [3, -1, 0],
    """
<p>아기 여우와 아기 부엉이가 겨우 잠들었습니다. 청소 요정이 장난감을 정리하려는데 하필 바구니 두 개가 아기들 머리맡에 하나씩 놓여 있습니다. 여우가 깨면 한 시간 동안 술래잡기를 해야 합니다.</p>
<p><code>toys</code>의 각 행 <code>[a, b]</code>는 장난감 하나를 여우 쪽 바구니에 넣으면 여우에게 소리가 a만큼, 부엉이 쪽에 넣으면 부엉이에게 b만큼 쌓인다는 뜻입니다. 선택한 쪽에만 소리가 쌓입니다. 모든 장난감을 빠짐없이 각각 한 바구니에 넣어야 합니다.</p>
<p>처음에는 양쪽 모두 0입니다. 쌓인 소리가 여우는 <code>fox</code> 이상, 부엉이는 <code>owl</code> 이상이 되면 바로 깹니다. 소리는 줄어들지 않습니다.</p>
<p>둘 다 깨우지 않고 정리를 마쳤을 때 <b>여우 쪽에 쌓인 소리의 최솟값</b>을 반환하세요. 불가능하면 -1을 반환하세요.</p>
""",
    ["1 ≤ 장난감 수 ≤ 120", "1 ≤ a, b ≤ 5, 1 ≤ <code>fox</code>, <code>owl</code> ≤ 300이며 모든 입력값은 정수입니다."],
    ["부엉이 쪽에 두 개를 넣으면 소리가 최소 4여서 곧바로 깹니다. 두 번째 장난감만 부엉이 쪽에 넣으면 그쪽은 2, 여우 쪽은 1 + 2 = 3이 됩니다.",
     "여우 쪽에는 하나만 넣어도 2가 되어 깹니다. 둘 다 부엉이 쪽에 넣으면 정확히 4가 되어 부엉이가 깹니다.",
     "부엉이 쪽에 두 장난감을 모두 넣어도 1 + 2 = 3이라서 깨지 않습니다. 여우 쪽은 조용합니다."],
)


def ref_paint(floor, prints):
    h, w = len(floor), len(floor[0])
    used = [[c == "#" for c in line] for line in floor]

    def walk(r, c, left):
        d = r + w - 1 - c
        if d == 0:
            return int(left == 0)
        if d > left or (left - d) % 2:
            return 0
        used[r][c] = True
        ways = 0
        for x, y in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            if 0 <= x < h and 0 <= y < w and not used[x][y]:
                ways += walk(x, y, left - 1)
        used[r][c] = False
        return ways

    return walk(h - 1, 0, prints - 1)


def hidden_paint():
    rng = random.Random(6033)
    cases = [[["."], 1], [["...."], 4], [[".", "#", "."], 3],
             [["..", ".."], 2], [["..", ".."], 4], [["..", ".."], 3],
             [["#.", ".#"], 3], [["...", "...", "..."], 9],
             [["....."]*5, 25], [["....."]*5, 19], [["....."]*5, 9],
             [["..#.", "..#.", "..#."], 12], [[".##.", "....", "..##"], 7]]
    for _ in range(21):
        h, w = rng.randint(2, 5), rng.randint(2, 5)
        board = [rng.choices("....#", k=w) for _ in range(h)]
        board[0][-1] = board[-1][0] = "."
        cases.append([["".join(row) for row in board], rng.randrange(h+w-1, h*w+1, 2)])
    return cases


_add(
    [33], "paint-paws", "물감 발바닥과 알리바이", "백트래킹", 2, "floor prints",
    ref_paint, hidden_paint,
    [[["...", "..."], 4], [["...", ".#.", "..."], 7], [["..", "..", ".."], 6]],
    [3, 0, 1],
    """
<p>미술관 바닥에 파란 발자국이 남았습니다. 경비견 두부는 “난 페인트 통에서 간식 냄새가 나는 문까지 곧장 갔어!”라며 억울해합니다. 청소 로봇이 바닥을 닦아 버리는 바람에 발자국 개수만 남았습니다.</p>
<p>문자열 배열 <code>floor</code>는 위에서 아래로 본 미술관의 각 행입니다. <code>.</code>은 밟을 수 있는 타일, <code>#</code>은 조각상이 있는 타일입니다. 두부는 <b>왼쪽 아래</b>에서 출발해 <b>오른쪽 위</b>에 도착하자마자 멈췄습니다.</p>
<ul>
<li>한 번에 상하좌우로 이웃한 타일 한 칸을 밟습니다. 조각상을 지나거나 바닥 밖으로 나갈 수 없습니다.</li>
<li>두부는 이미 발자국을 남긴 타일은 다시 밟지 않았습니다. 출발 칸부터 도착 칸까지 밟은 타일마다 발자국 하나가 남습니다.</li>
</ul>
<p>발자국이 정확히 <code>prints</code>개가 되는 경로의 수를 반환하세요. 밟은 순서가 다르면 다른 경로입니다.</p>
""",
    ["행과 열은 각각 1 이상 5 이하입니다. 모든 행의 길이는 같고 출발 칸과 도착 칸은 <code>.</code>입니다.",
     "출발 칸과 도착 칸이 같다면 그 자리에서 멈추고 발자국은 하나입니다.",
     "<code>prints</code>는 1 이상 전체 타일 수 이하인 정수입니다."],
    ["출발 칸에 이미 발자국이 하나 있습니다. 세 번 더 움직여야 하므로 ↑→→, →↑→, →→↑ 세 경로가 가능합니다.",
     "가운데 조각상을 피해 테두리를 따라가면 어느 쪽이든 다섯 번째 발자국에서 문에 도착합니다. 일곱 개를 채울 수 없습니다.",
     "여섯 칸을 모두 밟아야 합니다. 오른쪽, 위, 왼쪽, 위, 오른쪽 순서로 움직이는 경로 하나만 남습니다."],
)
