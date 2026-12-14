## 📌 테이블 설명

**CHAMPION** 표에는 게임에 있는 챔피언 목록이, **PICK** 표에는 이번 주 랭크 게임에서 소환사들이 고른 기록이 있습니다.

챔피언 선택 시간이 끝날 때까지 아무것도 고르지 못한 소환사는 기록은 남지만 `CHAMPION_ID`가 **NULL** 입니다.

---

**CHAMPION**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| CHAMPION_ID | INT | 챔피언 ID (PK) |
| NAME | VARCHAR(20) | 챔피언 이름 |
| ROLE | VARCHAR(10) | 역할군 (TANK, FIGHTER, MAGE, MARKSMAN, SUPPORT) |

**PICK**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| PICK_ID | INT | 기록 ID (PK) |
| MATCH_ID | INT | 경기 ID |
| CHAMPION_ID | INT | 고른 챔피언 ID (못 골랐으면 NULL) |

---

## ❓ 문제

밸런스 팀이 **이번 주에 아무도 고르지 않은 챔피언**을 찾아 상향을 검토하려 합니다.

PICK 기록에 한 번도 나오지 않은 챔피언의 역할군과 이름을 조회하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| ROLE | 역할군 |
| NAME | 챔피언 이름 |

### 조건

- `PICK`에 한 번도 나오지 않은 챔피언만 조회합니다.
- `ROLE` 오름차순, 같으면 `NAME` 오름차순으로 정렬합니다.

---

## 📊 예시 테이블

**CHAMPION**

| CHAMPION_ID | NAME | ROLE |
|-------------|------|------|
| 1 | 아리 | MAGE |
| 2 | 말파이트 | TANK |
| 3 | 징크스 | MARKSMAN |
| 4 | 쓰레쉬 | SUPPORT |
| 5 | 가렌 | FIGHTER |
| 6 | 애니비아 | MAGE |
| 7 | 사이온 | TANK |
| 8 | 리 신 | FIGHTER |
| 9 | 코그모 | MARKSMAN |
| 10 | 소나 | SUPPORT |

**PICK**

| PICK_ID | MATCH_ID | CHAMPION_ID |
|---------|----------|-------------|
| 1 | 4001 | 1 |
| 2 | 4001 | 3 |
| 3 | 4001 | 4 |
| 4 | 4002 | 8 |
| 5 | 4002 | 1 |
| 6 | 4002 | NULL |
| 7 | 4003 | 5 |
| 8 | 4003 | 3 |
| 9 | 4003 | 2 |
| 10 | 4004 | 8 |
| 11 | 4004 | 4 |

---

## ✅ 예시 결과

| ROLE | NAME |
|----|----|
| MAGE | 애니비아 |
| MARKSMAN | 코그모 |
| SUPPORT | 소나 |
| TANK | 사이온 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE CHAMPION (
    CHAMPION_ID INT PRIMARY KEY,
    NAME VARCHAR(20) NOT NULL,
    ROLE VARCHAR(10) NOT NULL
);

CREATE TABLE PICK (
    PICK_ID INT PRIMARY KEY,
    MATCH_ID INT NOT NULL,
    CHAMPION_ID INT NULL
);

INSERT INTO CHAMPION (CHAMPION_ID, NAME, ROLE) VALUES
(1, '아리', 'MAGE'),
(2, '말파이트', 'TANK'),
(3, '징크스', 'MARKSMAN'),
(4, '쓰레쉬', 'SUPPORT'),
(5, '가렌', 'FIGHTER'),
(6, '애니비아', 'MAGE'),
(7, '사이온', 'TANK'),
(8, '리 신', 'FIGHTER'),
(9, '코그모', 'MARKSMAN'),
(10, '소나', 'SUPPORT');

INSERT INTO PICK (PICK_ID, MATCH_ID, CHAMPION_ID) VALUES
(1, 4001, 1),
(2, 4001, 3),
(3, 4001, 4),
(4, 4002, 8),
(5, 4002, 1),
(6, 4002, NULL),
(7, 4003, 5),
(8, 4003, 3),
(9, 4003, 2),
(10, 4004, 8),
(11, 4004, 4);

```
