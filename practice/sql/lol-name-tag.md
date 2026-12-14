## 📌 테이블 설명

**소환사의 협곡** 랭크 게임에서는 소환사마다 **게임 이름**과 **태그**가 있습니다. 화면에는 두 값을 `#`으로 이어 `이름#태그` 꼴로 보여 줍니다.

티어는 아래에서 위로 `IRON` → … → `DIAMOND` → `MASTER` → `GRANDMASTER` → `CHALLENGER` 순서이고, **마스터 이상**을 최상위 티어라고 부릅니다.

---

**SUMMONER**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| SUMMONER_ID | INT | 소환사 ID (PK) |
| GAME_NAME | VARCHAR(20) | 게임 이름 |
| TAG_LINE | VARCHAR(10) | 태그 |
| TIER | VARCHAR(15) | 현재 티어 |
| LP | INT | 리그 포인트 |

---

## ❓ 문제

랭크 게임 공지에 올릴 **최상위 티어(마스터 이상) 명예의 전당**을 만들려고 합니다.

마스터·그랜드마스터·챌린저 소환사의 `이름#태그`, 티어, LP를 조회하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| FULL_NAME | `GAME_NAME`과 `TAG_LINE`을 `#`으로 이은 이름 (예: `협곡의왕#KR1`) |
| TIER | 티어 |
| LP | 리그 포인트 |

### 조건

- `TIER`가 `MASTER`, `GRANDMASTER`, `CHALLENGER` 인 소환사만 조회합니다.
- `LP` **내림차순**, 같으면 `SUMMONER_ID` 오름차순으로 정렬합니다.

---

## 📊 예시 테이블

**SUMMONER**

| SUMMONER_ID | GAME_NAME | TAG_LINE | TIER | LP |
|-------------|-----------|----------|------|----|
| 1 | 협곡의왕 | KR1 | CHALLENGER | 1520 |
| 2 | 와드박는사람 | KR2 | DIAMOND | 88 |
| 3 | 미드갱좀 | 0408 | GRANDMASTER | 742 |
| 4 | 정글차이 | KR1 | MASTER | 215 |
| 5 | 원딜은외로워 | ADC | PLATINUM | 64 |
| 6 | 탑솔장인 | KR3 | MASTER | 215 |
| 7 | 한타요정 | KR1 | GOLD | 33 |
| 8 | 바론스틸 | STL | GRANDMASTER | 801 |
| 9 | 미니언 | KR9 | IRON | 0 |

---

## ✅ 예시 결과

| FULL_NAME | TIER | LP |
|---------|----|---|
| 협곡의왕#KR1 | CHALLENGER | 1520 |
| 바론스틸#STL | GRANDMASTER | 801 |
| 미드갱좀#0408 | GRANDMASTER | 742 |
| 정글차이#KR1 | MASTER | 215 |
| 탑솔장인#KR3 | MASTER | 215 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE SUMMONER (
    SUMMONER_ID INT PRIMARY KEY,
    GAME_NAME VARCHAR(20) NOT NULL,
    TAG_LINE VARCHAR(10) NOT NULL,
    TIER VARCHAR(15) NOT NULL,
    LP INT NOT NULL
);

INSERT INTO SUMMONER (SUMMONER_ID, GAME_NAME, TAG_LINE, TIER, LP) VALUES
(1, '협곡의왕', 'KR1', 'CHALLENGER', 1520),
(2, '와드박는사람', 'KR2', 'DIAMOND', 88),
(3, '미드갱좀', '0408', 'GRANDMASTER', 742),
(4, '정글차이', 'KR1', 'MASTER', 215),
(5, '원딜은외로워', 'ADC', 'PLATINUM', 64),
(6, '탑솔장인', 'KR3', 'MASTER', 215),
(7, '한타요정', 'KR1', 'GOLD', 33),
(8, '바론스틸', 'STL', 'GRANDMASTER', 801),
(9, '미니언', 'KR9', 'IRON', 0);

```
