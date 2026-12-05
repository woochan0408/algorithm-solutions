<!-- 이 파일은 scripts/build.py 가 data/ 에서 만듭니다. 직접 고치지 마세요. -->

# Algorithm Solutions

코딩테스트 문제 풀이 기록입니다. 알고리즘 **202**문제, SQL **39**문제 · 마지막 풀이 2026-12-05

<a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%ED%92%80%EC%9D%B4%20%EC%B0%BE%EC%95%84%EB%B3%B4%EA%B8%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%20%EC%97%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="풀이 찾아보기 페이지 열기"></a> <a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-202%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="전체 목록 202문제"></a> <a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL-39%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="SQL 39문제"></a> <a href="https://woochan0408.github.io/algorithm-solutions/#retry"><img src="https://img.shields.io/badge/%EB%8B%A4%EC%8B%9C%20%ED%92%80%20%EB%AC%B8%EC%A0%9C-72%EB%AC%B8%EC%A0%9C-C2410C?style=for-the-badge" alt="다시 풀 문제 72문제"></a> <a href="https://solved.ac/tesabel48"><img src="http://mazassumnida.wtf/api/mini/generate_badge?boj=tesabel48" height="28" alt="solved.ac"></a>

페이지에서 문제 이름·번호·풀이 본문 검색, 분류·난이도·출처 필터, 다시 풀 문제 모아 보기를 하고, 자작 문제는 그 자리에서 풀고 채점합니다.

## 최근 푼 문제

| 날&#8288;짜 | 난이도 | 문제 | 분류 | 풀&#8288;이 | 메모 |
|:--:|:--:|:--|:--:|:--:|:--|
| 2026&#8209;12&#8209;05 | Medium | [🗂️ LRU 캐시](https://leetcode.com/problems/lru-cache/description/) | 연결리스트 | [풀&#8288;이](solutions/Linked_List/LRU%EC%BA%90%EC%8B%9C_146.md) | 해시맵 + 양방향 연결 리스트 🔁 |
| 2026&#8209;12&#8209;03 | <img src="assets/tier/lv3.svg" height="18" alt="Lv.3"> | [🚸 지각 직전의 횡단보도](https://woochan0408.github.io/algorithm-solutions/#solve/crosswalk) | BFS/DFS | [풀&#8288;이](solutions/BFS_DFS/%EC%A7%80%EA%B0%81%EC%A7%81%EC%A0%84%EC%9D%98%ED%9A%A1%EB%8B%A8%EB%B3%B4%EB%8F%84_%EC%9E%90%EC%9E%91.md) | C 위에선 대기 불가 |
| 2026&#8209;12&#8209;02 | <img src="assets/tier/lv2.svg" height="18" alt="Lv.2"> | [🪨 징검다리 건너기](https://woochan0408.github.io/algorithm-solutions/#solve/stepping-stones) | DP | [풀&#8288;이](solutions/DP/%EC%A7%95%EA%B2%80%EB%8B%A4%EB%A6%AC%EA%B1%B4%EB%84%88%EA%B8%B0_%EC%9E%90%EC%9E%91.md) | 불가능 상태는 -inf |
| 2026&#8209;12&#8209;01 | <img src="assets/tier/lv2.svg" height="18" alt="Lv.2"> | [🤖 눈 치우기 로봇](https://woochan0408.github.io/algorithm-solutions/#solve/snow-robot) | 구현 | [풀&#8288;이](solutions/Implementation/%EB%88%88%EC%B9%98%EC%9A%B0%EA%B8%B0%EB%A1%9C%EB%B4%87_%EC%9E%90%EC%9E%91.md) | nonlocal 주의 |
| 2026&#8209;08&#8209;07 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [🏕️ 공원](https://school.programmers.co.kr/learn/courses/30/lessons/340198?language=python3) | 구현 | [풀&#8288;이](solutions/Implementation/%EA%B3%B5%EC%9B%90_340198.md) | 🔁 |
| 2026&#8209;08&#8209;06 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [🧸 크레인 인형뽑기 게임](https://school.programmers.co.kr/learn/courses/30/lessons/64061) | 스택/큐 | [풀&#8288;이](solutions/Stack_Queue/%ED%81%AC%EB%A0%88%EC%9D%B8%EC%9D%B8%ED%98%95%EB%BD%91%EA%B8%B0%EA%B2%8C%EC%9E%84_64061.md) | board[row][column] 순서 주의 |
| 2026&#8209;08&#8209;05 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [📦 택배 상자 꺼내기](https://school.programmers.co.kr/learn/courses/30/lessons/389478?language=python3) | 구현 | [풀&#8288;이](solutions/Implementation/%ED%83%9D%EB%B0%B0%EC%83%81%EC%9E%90%EA%BA%BC%EB%82%B4%EA%B8%B0_389478.md) | 지그재그 배치를 실제 열 좌표로 변환 🔁 |
| 2026&#8209;07&#8209;28 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [⏰ 유연근무제](https://school.programmers.co.kr/learn/courses/30/lessons/388351) | 구현 | [풀&#8288;이](solutions/Implementation/%EC%9C%A0%EC%97%B0%EA%B7%BC%EB%AC%B4%EC%A0%9C_388351.md) |  |
| 2026&#8209;07&#8209;23 | <img src="assets/tier/lv1.svg" height="18" alt="Lv.1"> | [🚦 노란불 신호등](https://school.programmers.co.kr/learn/courses/30/lessons/468371?language=python3) | 구현 | [풀&#8288;이](solutions/Implementation/%EB%85%B8%EB%9E%80%EB%B6%88%EC%8B%A0%ED%98%B8%EB%93%B1_468371.md) |  |
| 2026&#8209;04&#8209;02 | <img src="assets/tier/11.svg" height="18" alt="G5"> | [🍅 토마토](https://boj.kr/7569) | BFS/DFS | [풀&#8288;이](solutions/BFS_DFS/%ED%86%A0%EB%A7%88%ED%86%A0_7569.md) |  |

<a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-LIST.md-24292F?style=for-the-badge" alt="전체 목록 LIST.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%EA%B2%80%EC%83%89%20%C2%B7%20%ED%95%84%ED%84%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="검색 · 필터 페이지에서 보기"></a>

## 분류

| 묶음 | 분류 (문제 수) |
|:--:|:--|
| 탐색 | <a href="solutions/BFS_DFS"><img src="https://img.shields.io/badge/BFS%2FDFS-35-00C853?style=flat-square" alt="BFS/DFS"></a> <a href="solutions/Binary_Search"><img src="https://img.shields.io/badge/%EC%9D%B4%EB%B6%84%ED%83%90%EC%83%89-9-00BCD4?style=flat-square" alt="이분탐색"></a> <a href="solutions/Brute_Force"><img src="https://img.shields.io/badge/%EB%B8%8C%EB%A3%A8%ED%8A%B8%ED%8F%AC%EC%8A%A4-7-E91E63?style=flat-square" alt="브루트포스"></a> |
| 그래프 | <a href="solutions/Graph"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%9E%98%ED%94%84-3-5C6BC0?style=flat-square" alt="그래프"></a> <a href="solutions/Shortest_Path"><img src="https://img.shields.io/badge/%EC%B5%9C%EB%8B%A8%EA%B2%BD%EB%A1%9C-6-2196F3?style=flat-square" alt="최단경로"></a> <a href="solutions/Topological_Sort"><img src="https://img.shields.io/badge/%EC%9C%84%EC%83%81%EC%A0%95%EB%A0%AC-0-4CAF50?style=flat-square" alt="위상정렬"></a> <a href="solutions/Union_Find"><img src="https://img.shields.io/badge/%EC%9C%A0%EB%8B%88%EC%98%A8%ED%8C%8C%EC%9D%B8%EB%93%9C-2-5C6BC0?style=flat-square" alt="유니온파인드"></a> |
| 자료구조 | <a href="solutions/Stack_Queue"><img src="https://img.shields.io/badge/%EC%8A%A4%ED%83%9D%2F%ED%81%90-8-3F51B5?style=flat-square" alt="스택/큐"></a> <a href="solutions/Linked_List"><img src="https://img.shields.io/badge/%EC%97%B0%EA%B2%B0%EB%A6%AC%EC%8A%A4%ED%8A%B8-1-6E7781?style=flat-square" alt="연결리스트"></a> <a href="solutions/Tree"><img src="https://img.shields.io/badge/%ED%8A%B8%EB%A6%AC-1-8BC34A?style=flat-square" alt="트리"></a> <a href="solutions/Segment_Tree"><img src="https://img.shields.io/badge/%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8%ED%8A%B8%EB%A6%AC-0-795548?style=flat-square" alt="세그먼트트리"></a> |
| 최적화 | <a href="solutions/DP"><img src="https://img.shields.io/badge/DP-31-FF5252?style=flat-square" alt="DP"></a> <a href="solutions/Greedy"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%A6%AC%EB%94%94-20-FFA000?style=flat-square" alt="그리디"></a> <a href="solutions/Divide_Conquer"><img src="https://img.shields.io/badge/%EB%B6%84%ED%95%A0%EC%A0%95%EB%B3%B5-4-7C4DFF?style=flat-square" alt="분할정복"></a> |
| 기법 | <a href="solutions/Implementation"><img src="https://img.shields.io/badge/%EA%B5%AC%ED%98%84-42-FF69B4?style=flat-square" alt="구현"></a> <a href="solutions/Backtracking"><img src="https://img.shields.io/badge/%EB%B0%B1%ED%8A%B8%EB%9E%98%ED%82%B9-16-FF6F00?style=flat-square" alt="백트래킹"></a> <a href="solutions/Bitmask"><img src="https://img.shields.io/badge/%EB%B9%84%ED%8A%B8%EB%A7%88%EC%8A%A4%ED%82%B9-1-607D8B?style=flat-square" alt="비트마스킹"></a> <a href="solutions/Two_Pointer"><img src="https://img.shields.io/badge/%ED%88%AC%ED%8F%AC%EC%9D%B8%ED%84%B0-7-009688?style=flat-square" alt="투포인터"></a> <a href="solutions/Sliding_Window"><img src="https://img.shields.io/badge/%EC%8A%AC%EB%9D%BC%EC%9D%B4%EB%94%A9%EC%9C%88%EB%8F%84%EC%9A%B0-0-00ACC1?style=flat-square" alt="슬라이딩윈도우"></a> <a href="solutions/String"><img src="https://img.shields.io/badge/%EB%AC%B8%EC%9E%90%EC%97%B4-0-F44336?style=flat-square" alt="문자열"></a> <a href="solutions/Sorting"><img src="https://img.shields.io/badge/%EC%A0%95%EB%A0%AC-4-FFCA28?style=flat-square" alt="정렬"></a> <a href="solutions/Math"><img src="https://img.shields.io/badge/%EC%88%98%ED%95%99-1-673AB7?style=flat-square" alt="수학"></a> <a href="solutions/Prefix_Sum"><img src="https://img.shields.io/badge/%EB%88%84%EC%A0%81%ED%95%A9-2-9E9E9E?style=flat-square" alt="누적합"></a> <a href="solutions/Etc"><img src="https://img.shields.io/badge/%EA%B8%B0%ED%83%80-2-9E9E9E?style=flat-square" alt="기타"></a> |

## SQL

SQL 풀이 39문제

<a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL%20%EB%AA%A9%EB%A1%9D-SQL%2FREADME.md-24292F?style=for-the-badge" alt="SQL 목록 SQL/README.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/#sql"><img src="https://img.shields.io/badge/SQL-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="SQL 페이지에서 보기"></a>

## 다시 풀 문제

알고리즘 53문제, SQL 19문제

<a href="https://woochan0408.github.io/algorithm-solutions/#retry"><img src="https://img.shields.io/badge/%EB%8B%A4%EC%8B%9C%20%ED%92%80%20%EB%AC%B8%EC%A0%9C-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%AA%A8%EC%95%84%20%EB%B3%B4%EA%B8%B0-C2410C?style=for-the-badge" alt="다시 풀 문제 페이지에서 모아 보기"></a>

<details>
<summary>알고리즘 다시 풀 문제 목록 펼치기</summary>

- `2026-12-05` [🗂️ LRU 캐시](https://leetcode.com/problems/lru-cache/description/) · [풀&#8288;이](solutions/Linked_List/LRU%EC%BA%90%EC%8B%9C_146.md) · 연결리스트
- `2026-08-07` [🏕️ 공원](https://school.programmers.co.kr/learn/courses/30/lessons/340198?language=python3) · [풀&#8288;이](solutions/Implementation/%EA%B3%B5%EC%9B%90_340198.md) · 구현
- `2026-08-05` [📦 택배 상자 꺼내기](https://school.programmers.co.kr/learn/courses/30/lessons/389478?language=python3) · [풀&#8288;이](solutions/Implementation/%ED%83%9D%EB%B0%B0%EC%83%81%EC%9E%90%EA%BA%BC%EB%82%B4%EA%B8%B0_389478.md) · 구현
- `2026-04-01` [🔢 Four Squares](https://boj.kr/17626) · [풀&#8288;이](solutions/Math/FourSquares_17626.md) · 수학
- `2026-03-06` [🏎️ 경주로 건설](https://school.programmers.co.kr/learn/courses/30/lessons/67259) · [풀&#8288;이](solutions/Shortest_Path/%EA%B2%BD%EC%A3%BC%EB%A1%9C%EA%B1%B4%EC%84%A4_67259.md) · 최단경로
- `2026-03-06` [🌳 나무 재테크](https://boj.kr/16235) · [풀&#8288;이](solutions/Implementation/%EB%82%98%EB%AC%B4%EC%9E%AC%ED%85%8C%ED%81%AC_16235.md) · 구현
- `2026-03-04` [🏨 호텔](https://boj.kr/1106) · [풀&#8288;이](solutions/DP/%ED%98%B8%ED%85%94_1106.md) · DP
- `2026-03-04` [🌱 푸앙이와 콩나무](https://boj.kr/33677) · [풀&#8288;이](solutions/DP/%ED%91%B8%EC%95%99%EC%9D%B4%EC%99%80%EC%BD%A9%EB%82%98%EB%AC%B4_33677.md) · DP
- `2026-03-04` [⛰️ 내리막 길](https://boj.kr/1520) · [풀&#8288;이](solutions/DP/%EB%82%B4%EB%A6%AC%EB%A7%89%EA%B8%B8_1520.md) · DP
- `2026-03-03` [🤝 튜터-튜티 관계의 수](https://boj.kr/24542) · [풀&#8288;이](solutions/Union_Find/%ED%8A%9C%ED%84%B0-%ED%8A%9C%ED%8B%B0%EA%B4%80%EA%B3%84%EC%9D%98%EC%88%98_24542.md) · 유니온파인드
- `2026-03-03` [✈️ 여행경로](https://school.programmers.co.kr/learn/courses/30/lessons/43164) · [풀&#8288;이](solutions/Backtracking/%EC%97%AC%ED%96%89%EA%B2%BD%EB%A1%9C_43164.md) · 백트래킹
- `2026-03-02` [💻 네트워크 복구](https://boj.kr/2211) · [풀&#8288;이](solutions/Shortest_Path/%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%EB%B3%B5%EA%B5%AC_2211.md) · 최단경로
- `2026-03-02` [🌧️ 등굣길](https://school.programmers.co.kr/learn/courses/30/lessons/42898) · [풀&#8288;이](solutions/DP/%EB%93%B1%EA%B5%A3%EA%B8%B8_42898.md) · DP
- `2026-03-01` [🍞 빵집](https://boj.kr/3109) · [풀&#8288;이](solutions/Backtracking/%EB%B9%B5%EC%A7%91_3109.md) · 백트래킹
- `2026-03-01` [🏘️ 도시 분할 계획](https://boj.kr/1647) · [풀&#8288;이](solutions/Graph/%EB%8F%84%EC%8B%9C%EB%B6%84%ED%95%A0%EA%B3%84%ED%9A%8D_1647.md) · 그래프
- `2026-02-27` [⛏️ 광물 캐기](https://school.programmers.co.kr/learn/courses/30/lessons/172927) · [풀&#8288;이](solutions/Greedy/%EA%B4%91%EB%AC%BC%EC%BA%90%EA%B8%B0_172927.md) · 그리디
- `2026-02-26` [🍽️ 메뉴 리뉴얼](https://school.programmers.co.kr/learn/courses/30/lessons/72411) · [풀&#8288;이](solutions/Brute_Force/%EB%A9%94%EB%89%B4%EB%A6%AC%EB%89%B4%EC%96%BC_72411.md) · 브루트포스
- `2026-02-26` [📷 단속카메라](https://school.programmers.co.kr/learn/courses/30/lessons/42884) · [풀&#8288;이](solutions/Greedy/%EB%8B%A8%EC%86%8D%EC%B9%B4%EB%A9%94%EB%9D%BC_42884.md) · 그리디
- `2026-02-25` [📏 키 순서](https://boj.kr/2458) · [풀&#8288;이](solutions/BFS_DFS/%ED%82%A4%EC%88%9C%EC%84%9C_2458.md) · BFS/DFS
- `2026-02-25` [🗼 하노이의 탑](https://school.programmers.co.kr/learn/courses/30/lessons/12946) · [풀&#8288;이](solutions/Divide_Conquer/%ED%95%98%EB%85%B8%EC%9D%B4%EC%9D%98%ED%83%91_12946.md) · 분할정복
- `2026-02-24` [🔢 가장 큰 수](https://school.programmers.co.kr/learn/courses/30/lessons/42746) · [풀&#8288;이](solutions/Sorting/%EA%B0%80%EC%9E%A5%ED%81%B0%EC%88%98_42746.md) · 정렬
- `2026-02-24` [🏰 피로도](https://school.programmers.co.kr/learn/courses/30/lessons/87946) · [풀&#8288;이](solutions/Brute_Force/%ED%94%BC%EB%A1%9C%EB%8F%84_87946.md) · 브루트포스
- `2026-02-23` [🍀 행운의 문자열](https://boj.kr/1342) · [풀&#8288;이](solutions/Backtracking/%ED%96%89%EC%9A%B4%EC%9D%98%EB%AC%B8%EC%9E%90%EC%97%B4_1342.md) · 백트래킹
- `2026-02-23` [🔄 단어 변환](https://school.programmers.co.kr/learn/courses/30/lessons/43163) · [풀&#8288;이](solutions/BFS_DFS/%EB%8B%A8%EC%96%B4%EB%B3%80%ED%99%98_43163.md) · BFS/DFS
- `2026-02-23` [🚚 트럭](https://boj.kr/13335) · [풀&#8288;이](solutions/Stack_Queue/%ED%8A%B8%EB%9F%AD_13335.md) · 스택/큐
- `2026-02-23` [💼 퇴사 2](https://boj.kr/15486) · [풀&#8288;이](solutions/DP/%ED%87%B4%EC%82%AC2_15486.md) · DP
- `2026-02-22` [🏗️ 지게차와 크레인](https://school.programmers.co.kr/learn/courses/30/lessons/388353) · [풀&#8288;이](solutions/Implementation/%EC%A7%80%EA%B2%8C%EC%B0%A8%EC%99%80%ED%81%AC%EB%A0%88%EC%9D%B8_388353.md) · 구현
- `2026-02-22` [🪙 동전 1](https://boj.kr/2293) · [풀&#8288;이](solutions/DP/%EB%8F%99%EC%A0%841_2293.md) · DP
- `2026-02-21` [📏 크게 만들기](https://boj.kr/2812) · [풀&#8288;이](solutions/Stack_Queue/%ED%81%AC%EA%B2%8C%EB%A7%8C%EB%93%A4%EA%B8%B0_2812.md) · 스택/큐
- `2026-02-20` [🛂 입국심사](https://school.programmers.co.kr/learn/courses/30/lessons/43238) · [풀&#8288;이](solutions/Binary_Search/%EC%9E%85%EA%B5%AD%EC%8B%AC%EC%82%AC_43238.md) · 이분탐색
- `2026-02-20` [🚤 구명보트](https://school.programmers.co.kr/learn/courses/30/lessons/42885) · [풀&#8288;이](solutions/Greedy/%EA%B5%AC%EB%AA%85%EB%B3%B4%ED%8A%B8_42885.md) · 그리디
- `2026-02-20` [🔤 공통 부분 문자열](https://boj.kr/5582) · [풀&#8288;이](solutions/DP/%EA%B3%B5%ED%86%B5%EB%B6%80%EB%B6%84%EB%AC%B8%EC%9E%90%EC%97%B4_5582.md) · DP
- `2026-02-19` [🤝 친구 네트워크](https://boj.kr/4195) · [풀&#8288;이](solutions/Union_Find/%EC%B9%9C%EA%B5%AC%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC_4195.md) · 유니온파인드
- `2026-02-19` [🔢 N과 M (2)](https://boj.kr/15650) · [풀&#8288;이](solutions/Backtracking/N%EA%B3%BCM%282%29_15650_2.md) · 백트래킹
- `2026-02-18` [🕵️ 완전범죄](https://school.programmers.co.kr/learn/courses/30/lessons/389480) · [풀&#8288;이](solutions/DP/%EC%99%84%EC%A0%84%EB%B2%94%EC%A3%84_389480.md) · DP
- `2026-02-17` [🏠 컴백홈](https://boj.kr/1189) · [풀&#8288;이](solutions/Backtracking/%EC%BB%B4%EB%B0%B1%ED%99%88_1189.md) · 백트래킹
- `2026-02-16` [🎲 소트 게임](https://boj.kr/1327) · [풀&#8288;이](solutions/BFS_DFS/%EC%86%8C%ED%8A%B8%EA%B2%8C%EC%9E%84_1327.md) · BFS/DFS
- `2026-02-15` [🕹️ 조이스틱](https://school.programmers.co.kr/learn/courses/30/lessons/42860) · [풀&#8288;이](solutions/Greedy/%EC%A1%B0%EC%9D%B4%EC%8A%A4%ED%8B%B1_42860.md) · 그리디
- `2026-02-13` [👕 체육복](https://school.programmers.co.kr/learn/courses/30/lessons/42862) · [풀&#8288;이](solutions/Greedy/%EC%B2%B4%EC%9C%A1%EB%B3%B5_42862.md) · 그리디
- `2026-02-12` [🛣️ 휴게소 세우기](https://boj.kr/1477) · [풀&#8288;이](solutions/Binary_Search/%ED%9C%B4%EA%B2%8C%EC%86%8C%EC%84%B8%EC%9A%B0%EA%B8%B0_1477.md) · 이분탐색
- `2026-02-12` [🧴 물병](https://boj.kr/1052) · [풀&#8288;이](solutions/Bitmask/%EB%AC%BC%EB%B3%91_1052.md) · 비트마스킹
- `2026-02-08` [🧬 족보](https://boj.kr/3621) · [풀&#8288;이](solutions/Greedy/%EC%A1%B1%EB%B3%B4_3621.md) · 그리디
- `2026-02-07` [📊 연속합](https://boj.kr/1912) · [풀&#8288;이](solutions/DP/%EC%97%B0%EC%86%8D%ED%95%A9_1912.md) · DP
- `2026-02-03` [🍡 과일 탕후루](https://boj.kr/30804) · [풀&#8288;이](solutions/Two_Pointer/%EA%B3%BC%EC%9D%BC%ED%83%95%ED%9B%84%EB%A3%A8_30804.md) · 투포인터
- `2026-02-02` [⚽ 스타트와 링크](https://boj.kr/14889) · [풀&#8288;이](solutions/Backtracking/%EC%8A%A4%ED%83%80%ED%8A%B8%EC%99%80%EB%A7%81%ED%81%AC_14889.md) · 백트래킹
- `2026-02-02` [🌧️ 빗물](https://boj.kr/14719) · [풀&#8288;이](solutions/Stack_Queue/%EB%B9%97%EB%AC%BC_14719.md) · 스택/큐
- `2026-01-29` [🔢 다음 순열](https://boj.kr/10972) · [풀&#8288;이](solutions/Implementation/%EB%8B%A4%EC%9D%8C%EC%88%9C%EC%97%B4_10972.md) · 구현
- `2026-01-26` [🔧 파이프 옮기기 1](https://boj.kr/17070) · [풀&#8288;이](solutions/DP/%ED%8C%8C%EC%9D%B4%ED%94%84%EC%98%AE%EA%B8%B0%EA%B8%B01_17070.md) · DP
- `2026-01-26` [📅 회의실 배정](https://boj.kr/1931) · [풀&#8288;이](solutions/Greedy/%ED%9A%8C%EC%9D%98%EC%8B%A4%EB%B0%B0%EC%A0%95_1931.md) · 그리디
- `2026-01-24` [🏃 숨바꼭질 3](https://boj.kr/13549) · [풀&#8288;이](solutions/BFS_DFS/%EC%88%A8%EB%B0%94%EA%BC%AD%EC%A7%883_13549.md) · BFS/DFS
- `2026-01-23` [📱 사회망 서비스(SNS)](https://boj.kr/2533) · [풀&#8288;이](solutions/Tree/%EC%82%AC%ED%9A%8C%EB%A7%9D%EC%84%9C%EB%B9%84%EC%8A%A4SNS_2533.md) · 트리
- `2026-01-17` [🎒 평범한 배낭](https://boj.kr/12865) · [풀&#8288;이](solutions/DP/%ED%8F%89%EB%B2%94%ED%95%9C%EB%B0%B0%EB%82%AD_12865.md) · DP
- `2025-02-25` [🌱 푸앙이와 콩나무](https://boj.kr/33677) · [풀&#8288;이](solutions/BFS_DFS/%ED%91%B8%EC%95%99%EC%9D%B4%EC%99%80%EC%BD%A9%EB%82%98%EB%AC%B4_33677_2.md) · BFS/DFS

</details>

## 풀이 추가하기

풀이 파일을 `solutions/<분류>/`에 넣고 `python scripts/add.py`로 목록에 등록합니다. `main`에 올리면 GitHub Actions가 목록을 검사하고 이 README와 페이지를 다시 만듭니다.

<a href="CLAUDE.md"><img src="https://img.shields.io/badge/%EC%9E%90%EC%84%B8%ED%95%9C%20%EC%A0%88%EC%B0%A8-CLAUDE.md-24292F?style=for-the-badge" alt="자세한 절차 CLAUDE.md"></a>
