## 📌 테이블 설명

온라인 대전 게임 **아레나**에는 혼자 싸우는 `SOLO`, 둘이 한 팀인 `DUO`, 넷이 한 팀인 `SQUAD` 세 가지 모드가 있습니다. 한 판이 끝날 때마다 플레이어별로 결과가 한 줄씩 쌓입니다. 결과는 `WIN`(승), `LOSE`(패), `DRAW`(무승부) 중 하나입니다.

---

**BATTLE_LOG**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| LOG_ID | INT | 기록 ID (PK) |
| PLAYER_ID | INT | 플레이어 ID |
| MODE | VARCHAR(10) | 게임 모드 (`SOLO`, `DUO`, `SQUAD`) |
| RESULT | VARCHAR(10) | 결과 (`WIN`, `LOSE`, `DRAW`) |

---

## ❓ 문제

시즌 결산 화면에 플레이어별 **모드별 승리 수**를 한 줄로 펼쳐 보여 주려 합니다.

세로로 쌓인 기록을 플레이어마다 한 행으로 바꿔, 모드별 승리 수와 전체 판 수, 승률을 구하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| PLAYER_ID | 플레이어 ID |
| SOLO_WINS | `SOLO` 모드 승리 수 |
| DUO_WINS | `DUO` 모드 승리 수 |
| SQUAD_WINS | `SQUAD` 모드 승리 수 |
| TOTAL_GAMES | 모든 모드의 전체 판 수 (무승부 포함) |
| WIN_RATE | 승률 (%) = 전체 승리 수 ÷ 전체 판 수 × 100, 소수점 첫째 자리까지 반올림 |

### 조건

- 어떤 모드에서 한 번도 이기지 못했거나 그 모드를 하지 않았으면 승리 수는 **0**으로 출력합니다. (NULL이 아닙니다.)
- 무승부도 판 수에는 들어갑니다.
- `WIN_RATE` **내림차순**, 같으면 `TOTAL_GAMES` **내림차순**, 그래도 같으면 `PLAYER_ID` 오름차순으로 정렬합니다.

---

## 📊 예시 테이블

**BATTLE_LOG**

| LOG_ID | PLAYER_ID | MODE | RESULT |
|--------|-----------|------|--------|
| 1 | 11 | SOLO | WIN |
| 2 | 11 | SOLO | LOSE |
| 3 | 11 | DUO | WIN |
| 4 | 11 | SQUAD | DRAW |
| 5 | 12 | SOLO | WIN |
| 6 | 12 | SOLO | WIN |
| 7 | 12 | SQUAD | LOSE |
| 8 | 12 | SQUAD | DRAW |
| 9 | 13 | DUO | WIN |
| 10 | 13 | DUO | LOSE |
| 11 | 14 | SOLO | LOSE |
| 12 | 14 | DUO | DRAW |
| 13 | 14 | SQUAD | LOSE |
| 14 | 15 | SQUAD | WIN |
| 15 | 15 | SQUAD | WIN |
| 16 | 15 | DUO | LOSE |
| 17 | 15 | SOLO | WIN |
| 18 | 15 | SOLO | DRAW |
| 19 | 15 | SOLO | LOSE |
| 20 | 16 | SQUAD | WIN |
| 21 | 16 | SQUAD | LOSE |
| 22 | 13 | DUO | WIN |

---

## ✅ 예시 결과

| PLAYER_ID | SOLO_WINS | DUO_WINS | SQUAD_WINS | TOTAL_GAMES | WIN_RATE |
|-----------|-----------|----------|------------|-------------|----------|
| 13 | 0 | 2 | 0 | 3 | 66.7 |
| 15 | 1 | 0 | 2 | 6 | 50 |
| 11 | 1 | 1 | 0 | 4 | 50 |
| 12 | 2 | 0 | 0 | 4 | 50 |
| 16 | 0 | 0 | 1 | 2 | 50 |
| 14 | 0 | 0 | 0 | 3 | 0 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE BATTLE_LOG (
    LOG_ID INT PRIMARY KEY,
    PLAYER_ID INT NOT NULL,
    MODE VARCHAR(10) NOT NULL,
    RESULT VARCHAR(10) NOT NULL
);

INSERT INTO BATTLE_LOG (LOG_ID, PLAYER_ID, MODE, RESULT) VALUES
(1, 11, 'SOLO', 'WIN'),
(2, 11, 'SOLO', 'LOSE'),
(3, 11, 'DUO', 'WIN'),
(4, 11, 'SQUAD', 'DRAW'),
(5, 12, 'SOLO', 'WIN'),
(6, 12, 'SOLO', 'WIN'),
(7, 12, 'SQUAD', 'LOSE'),
(8, 12, 'SQUAD', 'DRAW'),
(9, 13, 'DUO', 'WIN'),
(10, 13, 'DUO', 'LOSE'),
(11, 14, 'SOLO', 'LOSE'),
(12, 14, 'DUO', 'DRAW'),
(13, 14, 'SQUAD', 'LOSE'),
(14, 15, 'SQUAD', 'WIN'),
(15, 15, 'SQUAD', 'WIN'),
(16, 15, 'DUO', 'LOSE'),
(17, 15, 'SOLO', 'WIN'),
(18, 15, 'SOLO', 'DRAW'),
(19, 15, 'SOLO', 'LOSE'),
(20, 16, 'SQUAD', 'WIN'),
(21, 16, 'SQUAD', 'LOSE'),
(22, 13, 'DUO', 'WIN');
```
