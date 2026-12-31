## 💬 게임 종료 후 채팅

> **탑**　상대 정글이 우리 탑에 살던데 우리 정글은 어디에?
>
> **정글**　나도 갱 다섯 번 갔어. 리플레이 봐 봐.
>
> **미드**　둘 다 맞는 말 같은데?

리플레이에서 양 팀 정글러의 갱킹 기록을 뽑았습니다. 이번 경기에서 **상대 정글러가 우리 정글러보다 더 자주 찾아온 라인**부터 확인해 보세요.

## 📌 테이블 설명

`ALLY_GANK`에는 아군 정글러의 기록이, `ENEMY_GANK`에는 적군 정글러의 기록이 담겨 있습니다. 두 테이블의 열 구성은 같습니다.

| 컬럼명 | 타입 | 설명 |
|---|---|---|
| GANK_ID | INT | 각 테이블 안에서만 고유한 기록 번호 (PK) |
| GAME_TIME | CHAR(5) | 경기 시작 후 경과 시간 (분:초) |
| LANE | VARCHAR(3) | 갱킹한 라인 (`TOP`, `MID`, `BOT`) |
| KILLS | INT | 해당 갱킹에서 팀이 얻은 킬 수 |

## ❓ 문제

두 팀 중 **한 팀이라도 갱킹한 라인**마다 아래 네 열을 순서대로 출력하세요.

| 출력 열 | 의미 |
|---|---|
| LANE | 라인 이름 |
| ALLY_GANKS | 아군 정글러의 갱킹 횟수 |
| ENEMY_GANKS | 적군 정글러의 갱킹 횟수 |
| GANK_DIFF | 적군 갱킹 횟수 − 아군 갱킹 횟수 |

- 한 행은 갱킹 한 번입니다. 킬을 못 냈어도, 더블 킬을 냈어도 **한 번**으로 셉니다.
- 한 팀만 방문한 라인은 방문하지 않은 팀의 횟수를 **0**으로 표시합니다.
- `GANK_DIFF`가 큰 순서로 정렬하고, 차이가 같으면 `LANE`을 알파벳 오름차순으로 정렬합니다.

## 📊 예시 테이블

**ALLY_GANK**

| GANK_ID | GAME_TIME | LANE | KILLS |
|---|---|---|---|
| 1 | 03:12 | MID | 0 |
| 2 | 05:40 | BOT | 2 |
| 3 | 08:05 | MID | 1 |
| 4 | 10:30 | BOT | 0 |
| 5 | 13:14 | MID | 0 |

**ENEMY_GANK**

| GANK_ID | GAME_TIME | LANE | KILLS |
|---|---|---|---|
| 1 | 02:55 | TOP | 1 |
| 2 | 05:40 | BOT | 0 |
| 3 | 07:21 | TOP | 0 |
| 4 | 09:48 | TOP | 1 |
| 5 | 10:30 | BOT | 1 |
| 6 | 13:02 | TOP | 0 |

## ✅ 예시 결과

| LANE | ALLY_GANKS | ENEMY_GANKS | GANK_DIFF |
|---|---|---|---|
| TOP | 0 | 4 | 4 |
| BOT | 2 | 2 | 0 |
| MID | 3 | 0 | -3 |

아군 정글러는 미드에 세 번, 바텀에 두 번 갔습니다. 다섯 번 갔다는 말은 사실이지만 탑에는 한 번도 가지 않았습니다.

바텀에서는 양 팀 정글러가 같은 시각에 두 번 마주쳤습니다. 킬 수는 달라도 갱킹 횟수는 두 팀 모두 2회입니다.

## 💻 실습 코드

```sql
CREATE TABLE ALLY_GANK (
    GANK_ID INT PRIMARY KEY,
    GAME_TIME CHAR(5) NOT NULL,
    LANE VARCHAR(3) NOT NULL,
    KILLS INT NOT NULL
);

CREATE TABLE ENEMY_GANK (
    GANK_ID INT PRIMARY KEY,
    GAME_TIME CHAR(5) NOT NULL,
    LANE VARCHAR(3) NOT NULL,
    KILLS INT NOT NULL
);

INSERT INTO ALLY_GANK (GANK_ID, GAME_TIME, LANE, KILLS) VALUES
(1, '03:12', 'MID', 0),
(2, '05:40', 'BOT', 2),
(3, '08:05', 'MID', 1),
(4, '10:30', 'BOT', 0),
(5, '13:14', 'MID', 0);

INSERT INTO ENEMY_GANK (GANK_ID, GAME_TIME, LANE, KILLS) VALUES
(1, '02:55', 'TOP', 1),
(2, '05:40', 'BOT', 0),
(3, '07:21', 'TOP', 0),
(4, '09:48', 'TOP', 1),
(5, '10:30', 'BOT', 1),
(6, '13:02', 'TOP', 0);
```
