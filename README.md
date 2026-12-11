<!-- 이 파일은 scripts/build.py 가 data/ 에서 만듭니다. 직접 고치지 마세요. -->

# Algorithm Solutions

코딩테스트 문제 풀이 기록입니다. 알고리즘 **204**문제, SQL **39**문제 · 마지막 풀이 2026-12-11

<a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%ED%92%80%EC%9D%B4%20%EC%B0%BE%EC%95%84%EB%B3%B4%EA%B8%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%20%EC%97%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="풀이 찾아보기 페이지 열기"></a> <a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-204%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="전체 목록 204문제"></a> <a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL-39%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="SQL 39문제"></a> <a href="https://solved.ac/tesabel48"><img src="http://mazassumnida.wtf/api/mini/generate_badge?boj=tesabel48" height="28" alt="solved.ac"></a>

페이지에서 문제 이름·번호·풀이 본문 검색, 분류·난이도·출처 필터, 다시 풀 문제 모아 보기를 하고, 자작 문제는 그 자리에서 풀고 채점합니다.

## 최근 푼 문제

| 날&#8288;짜 | 난이도 | 문제 | 분류 | 풀&#8288;이 | 메모 |
|:--:|:--:|:--|:--:|:--:|:--|
| 2026&#8209;12&#8209;11 | Easy | [📈 주식을 사고팔기 가장 좋은 때](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/description/) | 그리디 | [풀&#8288;이](solutions/Greedy/%EC%A3%BC%EC%8B%9D%EC%9D%84%EC%82%AC%EA%B3%A0%ED%8C%94%EA%B8%B0%EA%B0%80%EC%9E%A5%EC%A2%8B%EC%9D%80%EB%95%8C_121.md) | 최저가를 갱신하며 한 번 순회 |
| 2026&#8209;12&#8209;09 | Easy | [➕ 두 수의 합](https://leetcode.com/problems/two-sum/description/) | 이분탐색 | [풀&#8288;이](solutions/Binary_Search/%EB%91%90%EC%88%98%EC%9D%98%ED%95%A9_1.md) | 정렬 + 이분 탐색, 원래 인덱스 복원 |
| 2026&#8209;12&#8209;05 | Medium | [🗂️ LRU 캐시](https://leetcode.com/problems/lru-cache/description/) | 연결리스트 | [풀&#8288;이](solutions/Linked_List/LRU%EC%BA%90%EC%8B%9C_146.md) | 해시맵 + 양방향 연결 리스트 |
| 2026&#8209;12&#8209;03 | <img src="assets/tier/lv3.svg" height="18" alt="Lv.3"> | [🚸 지각 직전의 횡단보도](https://woochan0408.github.io/algorithm-solutions/#solve/crosswalk) | BFS/DFS | [풀&#8288;이](solutions/BFS_DFS/%EC%A7%80%EA%B0%81%EC%A7%81%EC%A0%84%EC%9D%98%ED%9A%A1%EB%8B%A8%EB%B3%B4%EB%8F%84_%EC%9E%90%EC%9E%91.md) | C 위에선 대기 불가 |
| 2026&#8209;12&#8209;02 | <img src="assets/tier/lv2.svg" height="18" alt="Lv.2"> | [🪨 징검다리 건너기](https://woochan0408.github.io/algorithm-solutions/#solve/stepping-stones) | DP | [풀&#8288;이](solutions/DP/%EC%A7%95%EA%B2%80%EB%8B%A4%EB%A6%AC%EA%B1%B4%EB%84%88%EA%B8%B0_%EC%9E%90%EC%9E%91.md) | 불가능 상태는 -inf |
| 2026&#8209;12&#8209;01 | <img src="assets/tier/lv2.svg" height="18" alt="Lv.2"> | [🤖 눈 치우기 로봇](https://woochan0408.github.io/algorithm-solutions/#solve/snow-robot) | 구현 | [풀&#8288;이](solutions/Implementation/%EB%88%88%EC%B9%98%EC%9A%B0%EA%B8%B0%EB%A1%9C%EB%B4%87_%EC%9E%90%EC%9E%91.md) | nonlocal 주의 |
| 2026&#8209;08&#8209;07 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [🏕️ 공원](https://school.programmers.co.kr/learn/courses/30/lessons/340198?language=python3) | 구현 | [풀&#8288;이](solutions/Implementation/%EA%B3%B5%EC%9B%90_340198.md) |  |
| 2026&#8209;08&#8209;06 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [🧸 크레인 인형뽑기 게임](https://school.programmers.co.kr/learn/courses/30/lessons/64061) | 스택/큐 | [풀&#8288;이](solutions/Stack_Queue/%ED%81%AC%EB%A0%88%EC%9D%B8%EC%9D%B8%ED%98%95%EB%BD%91%EA%B8%B0%EA%B2%8C%EC%9E%84_64061.md) | board[row][column] 순서 주의 |
| 2026&#8209;08&#8209;05 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [📦 택배 상자 꺼내기](https://school.programmers.co.kr/learn/courses/30/lessons/389478?language=python3) | 구현 | [풀&#8288;이](solutions/Implementation/%ED%83%9D%EB%B0%B0%EC%83%81%EC%9E%90%EA%BA%BC%EB%82%B4%EA%B8%B0_389478.md) | 지그재그 배치를 실제 열 좌표로 변환 |
| 2026&#8209;07&#8209;28 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [⏰ 유연근무제](https://school.programmers.co.kr/learn/courses/30/lessons/388351) | 구현 | [풀&#8288;이](solutions/Implementation/%EC%9C%A0%EC%97%B0%EA%B7%BC%EB%AC%B4%EC%A0%9C_388351.md) |  |

<a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-LIST.md-24292F?style=for-the-badge" alt="전체 목록 LIST.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%EA%B2%80%EC%83%89%20%C2%B7%20%ED%95%84%ED%84%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="검색 · 필터 페이지에서 보기"></a>

## 분류

| 묶음 | 분류 (문제 수) |
|:--:|:--|
| 탐색 | <a href="solutions/BFS_DFS"><img src="https://img.shields.io/badge/BFS%2FDFS-35-00C853?style=flat-square" alt="BFS/DFS"></a> <a href="solutions/Binary_Search"><img src="https://img.shields.io/badge/%EC%9D%B4%EB%B6%84%ED%83%90%EC%83%89-10-00BCD4?style=flat-square" alt="이분탐색"></a> <a href="solutions/Brute_Force"><img src="https://img.shields.io/badge/%EB%B8%8C%EB%A3%A8%ED%8A%B8%ED%8F%AC%EC%8A%A4-7-E91E63?style=flat-square" alt="브루트포스"></a> |
| 그래프 | <a href="solutions/Graph"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%9E%98%ED%94%84-3-5C6BC0?style=flat-square" alt="그래프"></a> <a href="solutions/Shortest_Path"><img src="https://img.shields.io/badge/%EC%B5%9C%EB%8B%A8%EA%B2%BD%EB%A1%9C-6-2196F3?style=flat-square" alt="최단경로"></a> <a href="solutions/Topological_Sort"><img src="https://img.shields.io/badge/%EC%9C%84%EC%83%81%EC%A0%95%EB%A0%AC-0-4CAF50?style=flat-square" alt="위상정렬"></a> <a href="solutions/Union_Find"><img src="https://img.shields.io/badge/%EC%9C%A0%EB%8B%88%EC%98%A8%ED%8C%8C%EC%9D%B8%EB%93%9C-2-5C6BC0?style=flat-square" alt="유니온파인드"></a> |
| 자료구조 | <a href="solutions/Stack_Queue"><img src="https://img.shields.io/badge/%EC%8A%A4%ED%83%9D%2F%ED%81%90-8-3F51B5?style=flat-square" alt="스택/큐"></a> <a href="solutions/Linked_List"><img src="https://img.shields.io/badge/%EC%97%B0%EA%B2%B0%EB%A6%AC%EC%8A%A4%ED%8A%B8-1-6E7781?style=flat-square" alt="연결리스트"></a> <a href="solutions/Tree"><img src="https://img.shields.io/badge/%ED%8A%B8%EB%A6%AC-1-8BC34A?style=flat-square" alt="트리"></a> <a href="solutions/Segment_Tree"><img src="https://img.shields.io/badge/%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8%ED%8A%B8%EB%A6%AC-0-795548?style=flat-square" alt="세그먼트트리"></a> |
| 최적화 | <a href="solutions/DP"><img src="https://img.shields.io/badge/DP-31-FF5252?style=flat-square" alt="DP"></a> <a href="solutions/Greedy"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%A6%AC%EB%94%94-21-FFA000?style=flat-square" alt="그리디"></a> <a href="solutions/Divide_Conquer"><img src="https://img.shields.io/badge/%EB%B6%84%ED%95%A0%EC%A0%95%EB%B3%B5-4-7C4DFF?style=flat-square" alt="분할정복"></a> |
| 기법 | <a href="solutions/Implementation"><img src="https://img.shields.io/badge/%EA%B5%AC%ED%98%84-42-FF69B4?style=flat-square" alt="구현"></a> <a href="solutions/Backtracking"><img src="https://img.shields.io/badge/%EB%B0%B1%ED%8A%B8%EB%9E%98%ED%82%B9-16-FF6F00?style=flat-square" alt="백트래킹"></a> <a href="solutions/Bitmask"><img src="https://img.shields.io/badge/%EB%B9%84%ED%8A%B8%EB%A7%88%EC%8A%A4%ED%82%B9-1-607D8B?style=flat-square" alt="비트마스킹"></a> <a href="solutions/Two_Pointer"><img src="https://img.shields.io/badge/%ED%88%AC%ED%8F%AC%EC%9D%B8%ED%84%B0-7-009688?style=flat-square" alt="투포인터"></a> <a href="solutions/Sliding_Window"><img src="https://img.shields.io/badge/%EC%8A%AC%EB%9D%BC%EC%9D%B4%EB%94%A9%EC%9C%88%EB%8F%84%EC%9A%B0-0-00ACC1?style=flat-square" alt="슬라이딩윈도우"></a> <a href="solutions/String"><img src="https://img.shields.io/badge/%EB%AC%B8%EC%9E%90%EC%97%B4-0-F44336?style=flat-square" alt="문자열"></a> <a href="solutions/Sorting"><img src="https://img.shields.io/badge/%EC%A0%95%EB%A0%AC-4-FFCA28?style=flat-square" alt="정렬"></a> <a href="solutions/Math"><img src="https://img.shields.io/badge/%EC%88%98%ED%95%99-1-673AB7?style=flat-square" alt="수학"></a> <a href="solutions/Prefix_Sum"><img src="https://img.shields.io/badge/%EB%88%84%EC%A0%81%ED%95%A9-2-9E9E9E?style=flat-square" alt="누적합"></a> <a href="solutions/Etc"><img src="https://img.shields.io/badge/%EA%B8%B0%ED%83%80-2-9E9E9E?style=flat-square" alt="기타"></a> |

## SQL

SQL 풀이 39문제

<a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL%20%EB%AA%A9%EB%A1%9D-SQL%2FREADME.md-24292F?style=for-the-badge" alt="SQL 목록 SQL/README.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/#sql"><img src="https://img.shields.io/badge/SQL-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="SQL 페이지에서 보기"></a>

## 풀이 추가하기

풀이 파일을 `solutions/<분류>/`에 넣고 `python scripts/add.py`로 목록에 등록합니다. `main`에 올리면 GitHub Actions가 목록을 검사하고 이 README와 페이지를 다시 만듭니다.

<a href="CLAUDE.md"><img src="https://img.shields.io/badge/%EC%9E%90%EC%84%B8%ED%95%9C%20%EC%A0%88%EC%B0%A8-CLAUDE.md-24292F?style=for-the-badge" alt="자세한 절차 CLAUDE.md"></a>
