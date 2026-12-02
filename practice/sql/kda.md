## 📌 테이블 설명

### `SUMMONERS` — 소환사 정보

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| SUMMONER_ID | INT | 소환사 고유 ID (PK) |
| SUMMONER_NAME | VARCHAR(50) | 소환사 닉네임 |
| TIER | VARCHAR(20) | 현재 티어 (Challenger, Diamond 등) |

### `MATCHES` — 경기 정보

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| MATCH_ID | INT | 경기 고유 ID (PK) |
| PLAYED_AT | DATETIME | 경기 시작 시각 |
| GAME_MODE | VARCHAR(20) | 게임 모드 (RANKED, NORMAL 등) |

### `MATCH_RECORDS` — 소환사별 경기 기록

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| RECORD_ID | INT | 기록 고유 ID (PK) |
| MATCH_ID | INT | 경기 ID (FK → MATCHES) |
| SUMMONER_ID | INT | 소환사 ID (FK → SUMMONERS) |
| CHAMPION | VARCHAR(30) | 사용 챔피언 |
| KILLS | INT | 킬 수 |
| DEATHS | INT | 데스 수 |
| ASSISTS | INT | 어시스트 수 |
| DUO_PARTNER_ID | INT | 듀오 파트너 소환사 ID (솔로 큐일 경우 **NULL**) |

---

## ❓ 문제

리그 오브 레전드 분석팀에서 소환사들의 **최근 경기 성적 리포트**를 만들려 합니다.

다음 조건에 따라 결과를 출력하세요.

1. **최근 5게임 필터링**: 각 소환사별로 `PLAYED_AT` 기준 가장 최근 5경기만 분석 대상으로 합니다.
2. **플레이 유형 분류**: `DUO_PARTNER_ID`가 NULL이면 플레이 유형을 **`'솔로'`**, 값이 있으면 **`'듀오'`**로 분류합니다.
3. **KDA 계산 규칙**: `KDA = (KILLS + ASSISTS) / DEATHS`. 단, `DEATHS`가 0인 경우 `KDA = KILLS + ASSISTS` 로 계산합니다.
4. **유형별 평균 KDA** (`TYPE_AVG_KDA`): 소환사별, 플레이 유형별로 해당 게임들의 KDA 평균을 구합니다.
5. **전체 평균 KDA** (`OVERALL_AVG_KDA`): 소환사별 최근 5게임 전체(솔로+듀오 합산)의 KDA 평균을 구합니다.
6. **KDA 랭킹** (`KDA_RANK`): `OVERALL_AVG_KDA`가 높은 소환사부터 1위로, `RANK`를 매깁니다.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| SUMMONER_NAME | 소환사 닉네임 |
| PLAY_TYPE | 플레이 유형 (`'솔로'` 또는 `'듀오'`) |
| TYPE_AVG_KDA | 유형별 평균 KDA (소수점 둘째 자리 반올림) |
| OVERALL_AVG_KDA | 전체 평균 KDA (소수점 둘째 자리 반올림) |
| KDA_RANK | 전체 평균 KDA 기준 순위 |

### 정렬 조건

`KDA_RANK` 오름차순 → `SUMMONER_NAME` 오름차순 → `PLAY_TYPE` 오름차순

---

## 📊 예시 테이블

**SUMMONERS**

| SUMMONER_ID | SUMMONER_NAME | TIER |
|-------------|---------------|------|
| 1 | Hide on Bush | Challenger |
| 2 | Faker Fan | Diamond |
| 3 | Jungle Diff | Master |
| 4 | Ahri Main | Platinum |

**MATCHES**

| MATCH_ID | PLAYED_AT | GAME_MODE |
|----------|-----------|-----------|
| 101 | 2025-03-01 14:00:00 | RANKED |
| 102 | 2025-03-01 16:00:00 | RANKED |
| 103 | 2025-03-02 10:00:00 | RANKED |
| 104 | 2025-03-02 13:00:00 | RANKED |
| 105 | 2025-03-03 11:00:00 | RANKED |
| 106 | 2025-03-03 15:00:00 | RANKED |
| 107 | 2025-03-04 09:00:00 | RANKED |
| 108 | 2025-03-04 14:00:00 | RANKED |

**MATCH_RECORDS**

| RECORD_ID | MATCH_ID | SUMMONER_ID | CHAMPION | KILLS | DEATHS | ASSISTS | DUO_PARTNER_ID |
|-----------|----------|-------------|----------|-------|--------|---------|----------------|
| 1 | 104 | 1 | Ahri | 8 | 2 | 6 | NULL |
| 2 | 105 | 1 | Zed | 12 | 3 | 4 | 2 |
| 3 | 106 | 1 | LeBlanc | 5 | 1 | 10 | NULL |
| 4 | 107 | 1 | Ahri | 3 | 4 | 7 | 2 |
| 5 | 108 | 1 | Syndra | 10 | 0 | 5 | NULL |
| 6 | 104 | 2 | Jinx | 6 | 5 | 8 | NULL |
| 7 | 105 | 2 | Caitlyn | 9 | 2 | 3 | 1 |
| 8 | 106 | 2 | Vayne | 2 | 7 | 1 | NULL |
| 9 | 107 | 2 | Jinx | 4 | 3 | 6 | 1 |
| 10 | 108 | 2 | Ezreal | 7 | 4 | 5 | NULL |
| 11 | 101 | 3 | Lee Sin | 4 | 6 | 12 | 4 |
| 12 | 102 | 3 | Elise | 7 | 3 | 5 | NULL |
| 13 | 103 | 3 | Graves | 3 | 5 | 2 | 4 |
| 14 | 104 | 3 | Lee Sin | 9 | 1 | 8 | NULL |
| 15 | 105 | 3 | Nidalee | 1 | 4 | 3 | NULL |
| 16 | 101 | 4 | Ahri | 5 | 3 | 7 | 3 |
| 17 | 102 | 4 | Ahri | 2 | 8 | 4 | NULL |
| 18 | 103 | 4 | Lux | 6 | 2 | 9 | 3 |
| 19 | 106 | 4 | Ahri | 11 | 1 | 3 | NULL |
| 20 | 107 | 4 | Ahri | 0 | 5 | 2 | NULL |

---

## ✅ 예시 결과

| SUMMONER_NAME | PLAY_TYPE | TYPE_AVG_KDA | OVERALL_AVG_KDA | KDA_RANK |
|---------------|-----------|--------------|-----------------|----------|
| Hide on Bush | 듀오 | 3.92 | 8.97 | 1 |
| Hide on Bush | 솔로 | 12.33 | 8.97 | 1 |
| Ahri Main | 듀오 | 5.75 | 5.33 | 2 |
| Ahri Main | 솔로 | 5.05 | 5.33 | 2 |
| Jungle Diff | 듀오 | 1.83 | 5.13 | 3 |
| Jungle Diff | 솔로 | 7.33 | 5.13 | 3 |
| Faker Fan | 듀오 | 4.67 | 3.11 | 4 |
| Faker Fan | 솔로 | 2.08 | 3.11 | 4 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입
-- MySQL 기준 · 복사해서 바로 실행 가능

CREATE TABLE SUMMONERS (
    SUMMONER_ID INT PRIMARY KEY,
    SUMMONER_NAME VARCHAR(50) NOT NULL,
    TIER VARCHAR(20) NOT NULL
);

CREATE TABLE MATCHES (
    MATCH_ID INT PRIMARY KEY,
    PLAYED_AT DATETIME NOT NULL,
    GAME_MODE VARCHAR(20) NOT NULL
);

CREATE TABLE MATCH_RECORDS (
    RECORD_ID INT PRIMARY KEY,
    MATCH_ID INT NOT NULL,
    SUMMONER_ID INT NOT NULL,
    CHAMPION VARCHAR(30) NOT NULL,
    KILLS INT NOT NULL,
    DEATHS INT NOT NULL,
    ASSISTS INT NOT NULL,
    DUO_PARTNER_ID INT NULL,
    FOREIGN KEY (MATCH_ID) REFERENCES MATCHES(MATCH_ID),
    FOREIGN KEY (SUMMONER_ID) REFERENCES SUMMONERS(SUMMONER_ID)
);

-- 소환사 데이터
INSERT INTO SUMMONERS (SUMMONER_ID, SUMMONER_NAME, TIER) VALUES
(1, 'Hide on Bush', 'Challenger'),
(2, 'Faker Fan', 'Diamond'),
(3, 'Jungle Diff', 'Master'),
(4, 'Ahri Main', 'Platinum');

-- 경기 데이터
INSERT INTO MATCHES (MATCH_ID, PLAYED_AT, GAME_MODE) VALUES
(101, '2025-03-01 14:00:00', 'RANKED'),
(102, '2025-03-01 16:00:00', 'RANKED'),
(103, '2025-03-02 10:00:00', 'RANKED'),
(104, '2025-03-02 13:00:00', 'RANKED'),
(105, '2025-03-03 11:00:00', 'RANKED'),
(106, '2025-03-03 15:00:00', 'RANKED'),
(107, '2025-03-04 09:00:00', 'RANKED'),
(108, '2025-03-04 14:00:00', 'RANKED');

-- 경기 기록 데이터
INSERT INTO MATCH_RECORDS (RECORD_ID, MATCH_ID, SUMMONER_ID, CHAMPION, KILLS, DEATHS, ASSISTS, DUO_PARTNER_ID) VALUES
(1,  104, 1, 'Ahri',    8,  2, 6,  NULL),
(2,  105, 1, 'Zed',     12, 3, 4,  2),
(3,  106, 1, 'LeBlanc', 5,  1, 10, NULL),
(4,  107, 1, 'Ahri',    3,  4, 7,  2),
(5,  108, 1, 'Syndra',  10, 0, 5,  NULL),
(6,  104, 2, 'Jinx',    6,  5, 8,  NULL),
(7,  105, 2, 'Caitlyn', 9,  2, 3,  1),
(8,  106, 2, 'Vayne',   2,  7, 1,  NULL),
(9,  107, 2, 'Jinx',    4,  3, 6,  1),
(10, 108, 2, 'Ezreal',  7,  4, 5,  NULL),
(11, 101, 3, 'Lee Sin', 4,  6, 12, 4),
(12, 102, 3, 'Elise',   7,  3, 5,  NULL),
(13, 103, 3, 'Graves',  3,  5, 2,  4),
(14, 104, 3, 'Lee Sin', 9,  1, 8,  NULL),
(15, 105, 3, 'Nidalee', 1,  4, 3,  NULL),
(16, 101, 4, 'Ahri',    5,  3, 7,  3),
(17, 102, 4, 'Ahri',    2,  8, 4,  NULL),
(18, 103, 4, 'Lux',     6,  2, 9,  3),
(19, 106, 4, 'Ahri',    11, 1, 3,  NULL),
(20, 107, 4, 'Ahri',    0,  5, 2,  NULL);
```