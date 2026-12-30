<!-- 이 파일은 scripts/build.py 가 data/ 에서 만듭니다. 직접 고치지 마세요. -->

# Algorithm Solutions

코딩테스트 문제 풀이 기록입니다. 알고리즘 **216**문제, SQL **46**문제 · 마지막 풀이 2026-12-30

<a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%ED%92%80%EC%9D%B4%20%EC%B0%BE%EC%95%84%EB%B3%B4%EA%B8%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%20%EC%97%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="풀이 찾아보기 페이지 열기"></a> <a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-216%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="전체 목록 216문제"></a> <a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL-46%EB%AC%B8%EC%A0%9C-24292F?style=for-the-badge" alt="SQL 46문제"></a> <a href="https://solved.ac/tesabel48"><img src="http://mazassumnida.wtf/api/mini/generate_badge?boj=tesabel48" height="28" alt="solved.ac"></a>

페이지에서 문제 이름·번호·풀이 본문 검색, 분류·난이도·출처 필터, 다시 풀 문제 모아 보기를 하고, 자작 문제는 그 자리에서 풀고 채점합니다.

## 최근 푼 문제

| 날&#8288;짜 | 난이도 | 문제 | 분류 | 풀&#8288;이 | 메모 |
|:--:|:--:|:--|:--:|:--:|:--|
| 2026&#8209;12&#8209;30 | Medium | [🍊 썩어 가는 오렌지](https://leetcode.com/problems/rotting-oranges/description/) | BFS/DFS | [풀&#8288;이](solutions/BFS_DFS/%EC%8D%A9%EC%96%B4%EA%B0%80%EB%8A%94%EC%98%A4%EB%A0%8C%EC%A7%80_994.md) | 처음부터 썩은 오렌지를 모두 큐에 넣고, BFS가 끝난 뒤 남은 싱싱한 오렌지 수를 확인한다. |
| 2026&#8209;12&#8209;30 | Medium | [📊 가장 자주 나오는 원소 k개](https://leetcode.com/problems/top-k-frequent-elements/description/) | 정렬 | [풀&#8288;이](solutions/Sorting/%EA%B0%80%EC%9E%A5%EC%9E%90%EC%A3%BC%EB%82%98%EC%98%A4%EB%8A%94%EC%9B%90%EC%86%8Ck%EA%B0%9C_347.md) | 같은 빈도의 원소를 묶고, 빈도가 높은 순서대로 원소 k개를 모은다. |
| 2026&#8209;12&#8209;28 | Medium | [💧 물을 가장 많이 담는 용기](https://leetcode.com/problems/container-with-most-water/description/) | 투포인터 | [풀&#8288;이](solutions/Two_Pointer/%EB%AC%BC%EC%9D%84%EA%B0%80%EC%9E%A5%EB%A7%8E%EC%9D%B4%EB%8B%B4%EB%8A%94%EC%9A%A9%EA%B8%B0_11.md) | 양끝에서 시작해 낮은 쪽을 옮기며 최대 넓이 갱신 |
| 2026&#8209;12&#8209;28 | Easy | [🔤 가장 긴 공통 접두사](https://leetcode.com/problems/longest-common-prefix/description/) | 문자열 | [풀&#8288;이](solutions/String/%EA%B0%80%EC%9E%A5%EA%B8%B4%EA%B3%B5%ED%86%B5%EC%A0%91%EB%91%90%EC%82%AC_14.md) | 첫 문자열을 기준으로 같은 위치의 문자를 비교하고, 하나라도 다르거나 끝나면 그 앞까지 반환한다. |
| 2026&#8209;12&#8209;27 | Medium | [🪞 가장 긴 팰린드롬 부분 문자열](https://leetcode.com/problems/longest-palindromic-substring/description/) | 투포인터 | [풀&#8288;이](solutions/Two_Pointer/%EA%B0%80%EC%9E%A5%EA%B8%B4%ED%8C%B0%EB%A6%B0%EB%93%9C%EB%A1%AC%EB%B6%80%EB%B6%84%EB%AC%B8%EC%9E%90%EC%97%B4_5.md) | 문자와 문자 사이를 각각 중심으로 삼아 양쪽으로 확장하기 |
| 2026&#8209;12&#8209;27 | Medium | [🏝️ 섬의 개수](https://leetcode.com/problems/number-of-islands/description/) | BFS/DFS | [풀&#8288;이](solutions/BFS_DFS/%EC%84%AC%EC%9D%98%EA%B0%9C%EC%88%98_200.md) | 땅을 큐에 넣을 때 물로 바꿔 중복 방문을 막고, BFS를 시작한 횟수로 섬을 센다. |
| 2026&#8209;12&#8209;26 | Medium | [🔤 애너그램끼리 묶기](https://leetcode.com/problems/group-anagrams/description/) | 정렬 | [풀&#8288;이](solutions/Sorting/%EC%95%A0%EB%84%88%EA%B7%B8%EB%9E%A8%EB%81%BC%EB%A6%AC%EB%AC%B6%EA%B8%B0_49.md) | 중복을 보존한 정렬 문자열을 키로 애너그램 묶기 |
| 2026&#8209;12&#8209;24 | Medium | [🪟 중복 문자 없는 가장 긴 부분 문자열](https://leetcode.com/problems/longest-substring-without-repeating-characters/description/) | 슬라이딩윈도우 | [풀&#8288;이](solutions/Sliding_Window/%EC%A4%91%EB%B3%B5%EB%AC%B8%EC%9E%90%EC%97%86%EB%8A%94%EA%B0%80%EC%9E%A5%EA%B8%B4%EB%B6%80%EB%B6%84%EB%AC%B8%EC%9E%90%EC%97%B4_3.md) | 오른쪽에 추가한 문자가 중복되면 그 문자가 하나만 남을 때까지 왼쪽을 줄인다. |
| 2026&#8209;12&#8209;23 | Medium | [🔗 두 수 더하기](https://leetcode.com/problems/add-two-numbers/description/) | 연결리스트 | [풀&#8288;이](solutions/Linked_List/%EB%91%90%EC%88%98%EB%8D%94%ED%95%98%EA%B8%B0_2.md) | 길이가 다른 연결 리스트의 자릿수 덧셈과 마지막 올림 처리 |
| 2026&#8209;12&#8209;22 | Medium | [🍌 바나나를 먹는 코코](https://leetcode.com/problems/koko-eating-bananas/description/) | 이분탐색 | [풀&#8288;이](solutions/Binary_Search/%EB%B0%94%EB%82%98%EB%82%98%EB%A5%BC%EB%A8%B9%EB%8A%94%EC%BD%94%EC%BD%94_875.md) | 가능한 최소 속도를 찾는 파라메트릭 서치 |

<a href="LIST.md"><img src="https://img.shields.io/badge/%EC%A0%84%EC%B2%B4%20%EB%AA%A9%EB%A1%9D-LIST.md-24292F?style=for-the-badge" alt="전체 목록 LIST.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/"><img src="https://img.shields.io/badge/%EA%B2%80%EC%83%89%20%C2%B7%20%ED%95%84%ED%84%B0-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="검색 · 필터 페이지에서 보기"></a>

## 분류

| 묶음 | 분류 (문제 수) |
|:--:|:--|
| 탐색 | <a href="solutions/BFS_DFS"><img src="https://img.shields.io/badge/BFS%2FDFS-37-00C853?style=flat-square" alt="BFS/DFS"></a> <a href="solutions/Binary_Search"><img src="https://img.shields.io/badge/%EC%9D%B4%EB%B6%84%ED%83%90%EC%83%89-11-00BCD4?style=flat-square" alt="이분탐색"></a> <a href="solutions/Brute_Force"><img src="https://img.shields.io/badge/%EB%B8%8C%EB%A3%A8%ED%8A%B8%ED%8F%AC%EC%8A%A4-7-E91E63?style=flat-square" alt="브루트포스"></a> |
| 그래프 | <a href="solutions/Graph"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%9E%98%ED%94%84-3-5C6BC0?style=flat-square" alt="그래프"></a> <a href="solutions/Shortest_Path"><img src="https://img.shields.io/badge/%EC%B5%9C%EB%8B%A8%EA%B2%BD%EB%A1%9C-6-2196F3?style=flat-square" alt="최단경로"></a> <a href="solutions/Topological_Sort"><img src="https://img.shields.io/badge/%EC%9C%84%EC%83%81%EC%A0%95%EB%A0%AC-0-4CAF50?style=flat-square" alt="위상정렬"></a> <a href="solutions/Union_Find"><img src="https://img.shields.io/badge/%EC%9C%A0%EB%8B%88%EC%98%A8%ED%8C%8C%EC%9D%B8%EB%93%9C-2-5C6BC0?style=flat-square" alt="유니온파인드"></a> |
| 자료구조 | <a href="solutions/Stack_Queue"><img src="https://img.shields.io/badge/%EC%8A%A4%ED%83%9D%2F%ED%81%90-9-3F51B5?style=flat-square" alt="스택/큐"></a> <a href="solutions/Linked_List"><img src="https://img.shields.io/badge/%EC%97%B0%EA%B2%B0%EB%A6%AC%EC%8A%A4%ED%8A%B8-2-6E7781?style=flat-square" alt="연결리스트"></a> <a href="solutions/Tree"><img src="https://img.shields.io/badge/%ED%8A%B8%EB%A6%AC-1-8BC34A?style=flat-square" alt="트리"></a> <a href="solutions/Segment_Tree"><img src="https://img.shields.io/badge/%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8%ED%8A%B8%EB%A6%AC-0-795548?style=flat-square" alt="세그먼트트리"></a> |
| 최적화 | <a href="solutions/DP"><img src="https://img.shields.io/badge/DP-31-FF5252?style=flat-square" alt="DP"></a> <a href="solutions/Greedy"><img src="https://img.shields.io/badge/%EA%B7%B8%EB%A6%AC%EB%94%94-21-FFA000?style=flat-square" alt="그리디"></a> <a href="solutions/Divide_Conquer"><img src="https://img.shields.io/badge/%EB%B6%84%ED%95%A0%EC%A0%95%EB%B3%B5-4-7C4DFF?style=flat-square" alt="분할정복"></a> |
| 기법 | <a href="solutions/Implementation"><img src="https://img.shields.io/badge/%EA%B5%AC%ED%98%84-42-FF69B4?style=flat-square" alt="구현"></a> <a href="solutions/Backtracking"><img src="https://img.shields.io/badge/%EB%B0%B1%ED%8A%B8%EB%9E%98%ED%82%B9-16-FF6F00?style=flat-square" alt="백트래킹"></a> <a href="solutions/Bitmask"><img src="https://img.shields.io/badge/%EB%B9%84%ED%8A%B8%EB%A7%88%EC%8A%A4%ED%82%B9-1-607D8B?style=flat-square" alt="비트마스킹"></a> <a href="solutions/Two_Pointer"><img src="https://img.shields.io/badge/%ED%88%AC%ED%8F%AC%EC%9D%B8%ED%84%B0-10-009688?style=flat-square" alt="투포인터"></a> <a href="solutions/Sliding_Window"><img src="https://img.shields.io/badge/%EC%8A%AC%EB%9D%BC%EC%9D%B4%EB%94%A9%EC%9C%88%EB%8F%84%EC%9A%B0-1-00ACC1?style=flat-square" alt="슬라이딩윈도우"></a> <a href="solutions/String"><img src="https://img.shields.io/badge/%EB%AC%B8%EC%9E%90%EC%97%B4-1-F44336?style=flat-square" alt="문자열"></a> <a href="solutions/Sorting"><img src="https://img.shields.io/badge/%EC%A0%95%EB%A0%AC-6-FFCA28?style=flat-square" alt="정렬"></a> <a href="solutions/Math"><img src="https://img.shields.io/badge/%EC%88%98%ED%95%99-1-673AB7?style=flat-square" alt="수학"></a> <a href="solutions/Prefix_Sum"><img src="https://img.shields.io/badge/%EB%88%84%EC%A0%81%ED%95%A9-2-9E9E9E?style=flat-square" alt="누적합"></a> <a href="solutions/Etc"><img src="https://img.shields.io/badge/%EA%B8%B0%ED%83%80-2-9E9E9E?style=flat-square" alt="기타"></a> |

## SQL

SQL 풀이 46문제

<a href="SQL/README.md"><img src="https://img.shields.io/badge/SQL%20%EB%AA%A9%EB%A1%9D-SQL%2FREADME.md-24292F?style=for-the-badge" alt="SQL 목록 SQL/README.md"></a> <a href="https://woochan0408.github.io/algorithm-solutions/#sql"><img src="https://img.shields.io/badge/SQL-%ED%8E%98%EC%9D%B4%EC%A7%80%EC%97%90%EC%84%9C%20%EB%B3%B4%EA%B8%B0-1F6FEB?style=for-the-badge" alt="SQL 페이지에서 보기"></a>

## 풀이 추가하기

풀이 파일을 `solutions/<분류>/`에 넣고 `python scripts/add.py`로 목록에 등록합니다. `main`에 올리면 GitHub Actions가 목록을 검사하고 이 README와 페이지를 다시 만듭니다.

<a href="CLAUDE.md"><img src="https://img.shields.io/badge/%EC%9E%90%EC%84%B8%ED%95%9C%20%EC%A0%88%EC%B0%A8-CLAUDE.md-24292F?style=for-the-badge" alt="자세한 절차 CLAUDE.md"></a>
