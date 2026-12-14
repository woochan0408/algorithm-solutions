## 📌 테이블 설명

소환사의 협곡에서 **와드**는 맵에 시야를 밝혀 주는 아이템입니다. 와드를 많이 박고 상대 와드를 잘 지울수록 **시야 점수**가 올라갑니다. 보통 **서포터**가 시야를 가장 많이 책임집니다.

경기가 끝나면 소환사마다 한 줄씩 기록이 남습니다.

---

**MATCH_PLAYER**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| RECORD_ID | INT | 기록 ID (PK) |
| MATCH_ID | INT | 경기 ID |
| SUMMONER_NAME | VARCHAR(20) | 소환사 이름 |
| POSITION | VARCHAR(10) | 포지션 (TOP, JUNGLE, MID, ADC, SUPPORT) |
| CHAMPION | VARCHAR(20) | 플레이한 챔피언 |
| WARDS_PLACED | INT | 설치한 와드 수 |
| VISION_SCORE | INT | 시야 점수 |

---

## ❓ 문제

코치가 **시야 관리를 잘한 서포터 경기**를 골라 리플레이로 보려 합니다.

포지션이 서포터이고 와드를 20개 이상 설치한 기록의 경기 ID, 소환사 이름, 챔피언, 설치한 와드 수, 시야 점수를 조회하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| MATCH_ID | 경기 ID |
| SUMMONER_NAME | 소환사 이름 |
| CHAMPION | 챔피언 |
| WARDS_PLACED | 설치한 와드 수 |
| VISION_SCORE | 시야 점수 |

### 조건

- `POSITION`이 `SUPPORT` 이고 `WARDS_PLACED`가 **20 이상**인 기록만 조회합니다.
- `VISION_SCORE` **내림차순**, 같으면 `MATCH_ID` 오름차순으로 정렬합니다.

---

## 📊 예시 테이블

**MATCH_PLAYER**

| RECORD_ID | MATCH_ID | SUMMONER_NAME | POSITION | CHAMPION | WARDS_PLACED | VISION_SCORE |
|-----------|----------|---------------|----------|----------|--------------|--------------|
| 1 | 1001 | 와드박는사람 | SUPPORT | 쓰레쉬 | 31 | 88 |
| 2 | 1001 | 정글차이 | JUNGLE | 리 신 | 12 | 41 |
| 3 | 1001 | 한타요정 | SUPPORT | 룰루 | 18 | 52 |
| 4 | 1002 | 와드박는사람 | SUPPORT | 나미 | 27 | 74 |
| 5 | 1002 | 미드갱좀 | MID | 아리 | 9 | 25 |
| 6 | 1002 | 갈고리장인 | SUPPORT | 블리츠크랭크 | 20 | 61 |
| 7 | 1003 | 정글차이 | JUNGLE | 엘리스 | 22 | 70 |
| 8 | 1003 | 갈고리장인 | SUPPORT | 쓰레쉬 | 24 | 74 |
| 9 | 1003 | 원딜은외로워 | ADC | 징크스 | 6 | 19 |
| 10 | 1004 | 한타요정 | SUPPORT | 레오나 | 19 | 66 |

---

## ✅ 예시 결과

| MATCH_ID | SUMMONER_NAME | CHAMPION | WARDS_PLACED | VISION_SCORE |
|--------|-------------|--------|------------|------------|
| 1001 | 와드박는사람 | 쓰레쉬 | 31 | 88 |
| 1002 | 와드박는사람 | 나미 | 27 | 74 |
| 1003 | 갈고리장인 | 쓰레쉬 | 24 | 74 |
| 1002 | 갈고리장인 | 블리츠크랭크 | 20 | 61 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE MATCH_PLAYER (
    RECORD_ID INT PRIMARY KEY,
    MATCH_ID INT NOT NULL,
    SUMMONER_NAME VARCHAR(20) NOT NULL,
    POSITION VARCHAR(10) NOT NULL,
    CHAMPION VARCHAR(20) NOT NULL,
    WARDS_PLACED INT NOT NULL,
    VISION_SCORE INT NOT NULL
);

INSERT INTO MATCH_PLAYER (RECORD_ID, MATCH_ID, SUMMONER_NAME, POSITION, CHAMPION, WARDS_PLACED, VISION_SCORE) VALUES
(1, 1001, '와드박는사람', 'SUPPORT', '쓰레쉬', 31, 88),
(2, 1001, '정글차이', 'JUNGLE', '리 신', 12, 41),
(3, 1001, '한타요정', 'SUPPORT', '룰루', 18, 52),
(4, 1002, '와드박는사람', 'SUPPORT', '나미', 27, 74),
(5, 1002, '미드갱좀', 'MID', '아리', 9, 25),
(6, 1002, '갈고리장인', 'SUPPORT', '블리츠크랭크', 20, 61),
(7, 1003, '정글차이', 'JUNGLE', '엘리스', 22, 70),
(8, 1003, '갈고리장인', 'SUPPORT', '쓰레쉬', 24, 74),
(9, 1003, '원딜은외로워', 'ADC', '징크스', 6, 19),
(10, 1004, '한타요정', 'SUPPORT', '레오나', 19, 66);

```
