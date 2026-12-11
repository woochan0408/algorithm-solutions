## 📌 테이블 설명

외계 행성 탐사대는 새로 발견한 행성을 목록으로 관리합니다. 외계 행성의 정식 이름은 **항성 이름 뒤에 공백 하나와 소문자 한 글자**를 붙여 짓습니다. 예를 들어 항성 `Kepler-22`의 두 번째 행성은 `Kepler-22 b`입니다.

`IN_HABITABLE_ZONE`은 행성이 액체 상태의 물이 있을 수 있는 거리(생명 가능 지대)에 있으면 1, 아니면 0입니다.

---

**PLANET**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| PLANET_ID | INT | 행성 ID (PK) |
| HOST_STAR | VARCHAR(30) | 항성 이름 |
| LETTER | CHAR(1) | 항성 안에서 붙인 행성 문자 (b, c, d …) |
| RADIUS_EARTH | DECIMAL(4,2) | 반지름 (지구 = 1.00) |
| IN_HABITABLE_ZONE | TINYINT | 생명 가능 지대 여부 (1 / 0) |

---

## ❓ 문제

탐사대가 다음 탐사 후보를 발표하려 합니다.

**생명 가능 지대에 있는** 행성의 정식 이름과 반지름을 조회하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| PLANET_NAME | 정식 이름 (`항성 이름` + 공백 한 칸 + `행성 문자`) |
| RADIUS_EARTH | 반지름 |

### 정렬 조건

`RADIUS_EARTH` **내림차순**, 같으면 `PLANET_ID` 오름차순

---

## 📊 예시 테이블

**PLANET**

| PLANET_ID | HOST_STAR | LETTER | RADIUS_EARTH | IN_HABITABLE_ZONE |
|-----------|-----------|--------|--------------|-------------------|
| 1 | Kepler-22 | b | 2.1 | 1 |
| 2 | Kepler-22 | c | 0.85 | 0 |
| 3 | Ross-128 | b | 1.1 | 1 |
| 4 | Gliese-667C | c | 1.54 | 1 |
| 5 | Gliese-667C | d | 1.54 | 0 |
| 6 | Wolf-1061 | c | 1.66 | 1 |
| 7 | Teegarden | b | 1.02 | 1 |
| 8 | Teegarden | c | 1.04 | 0 |
| 9 | Proxima | b | 1.1 | 1 |
| 10 | Luyten | b | 1.35 | 0 |

---

## ✅ 예시 결과

| PLANET_NAME | RADIUS_EARTH |
|-------------|--------------|
| Kepler-22 b | 2.1 |
| Wolf-1061 c | 1.66 |
| Gliese-667C c | 1.54 |
| Ross-128 b | 1.1 |
| Proxima b | 1.1 |
| Teegarden b | 1.02 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE PLANET (
    PLANET_ID INT PRIMARY KEY,
    HOST_STAR VARCHAR(30) NOT NULL,
    LETTER CHAR(1) NOT NULL,
    RADIUS_EARTH DECIMAL(4,2) NOT NULL,
    IN_HABITABLE_ZONE TINYINT NOT NULL
);

INSERT INTO PLANET (PLANET_ID, HOST_STAR, LETTER, RADIUS_EARTH, IN_HABITABLE_ZONE) VALUES
(1, 'Kepler-22', 'b', 2.10, 1),
(2, 'Kepler-22', 'c', 0.85, 0),
(3, 'Ross-128', 'b', 1.10, 1),
(4, 'Gliese-667C', 'c', 1.54, 1),
(5, 'Gliese-667C', 'd', 1.54, 0),
(6, 'Wolf-1061', 'c', 1.66, 1),
(7, 'Teegarden', 'b', 1.02, 1),
(8, 'Teegarden', 'c', 1.04, 0),
(9, 'Proxima', 'b', 1.10, 1),
(10, 'Luyten', 'b', 1.35, 0);
```
