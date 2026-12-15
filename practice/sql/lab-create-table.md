## 📌 테이블 설명

학사 시스템에는 `학생` 표와 `과목` 표가 이미 있습니다. 여기에 누가 어떤 과목을 듣는지 적을 `수강` 표를 새로 만들려고 합니다.

---

**학생** (이미 있음)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| 학번 | INT | 학번 (PK) |
| 이름 | VARCHAR(20) | 이름 |

**과목** (이미 있음)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| 과목코드 | CHAR(4) | 과목 코드 (PK) |
| 과목명 | VARCHAR(30) | 과목 이름 |

---

## ❓ 문제

아래 명세대로 `수강` 표를 만드는 SQL 문을 작성하세요.

### 만들 표

| 열 | 자료형 | 조건 |
|----|--------|------|
| 수강번호 | INT | 기본 키 |
| 학번 | INT | 반드시 값이 있어야 한다. `학생` 표의 `학번`을 참조하는 외래 키 |
| 과목코드 | CHAR(4) | 반드시 값이 있어야 한다. `과목` 표의 `과목코드`를 참조하는 외래 키 |
| 학점 | INT | 값을 주지 않으면 `3`이 들어간다 |
| 성적 | INT | `0` 이상 `100` 이하의 값만 넣을 수 있다 |

### 조건

- 열의 순서와 자료형은 명세에 적힌 그대로 씁니다.
- 다섯 가지 조건(기본 키, 필수 값, 외래 키, 기본값, 값의 범위)을 모두 표를 만드는 문장 안에 넣습니다.

---

## 📊 예시 테이블

**학생**

| 학번 | 이름 |
|---|---|
| 2601 | 김하늘 |
| 2602 | 이도현 |
| 2603 | 박소율 |

**과목**

| 과목코드 | 과목명 |
|---|---|
| C101 | 자료구조 |
| C102 | 데이터베이스 |
| C103 | 운영체제 |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 열 | 자료형 | 기본키 | 필수 | 기본값 | 참조표 | 범위검사 |
|---|---|---|---|---|---|---|
| 수강번호 | INT | YES | YES | - | - | - |
| 학번 | INT | NO | YES | - | 학생 | - |
| 과목코드 | CHAR(4) | NO | YES | - | 과목 | - |
| 학점 | INT | NO | NO | 3 | - | - |
| 성적 | INT | NO | NO | - | - | YES |

---

## 💻 실습 코드

```sql
CREATE TABLE 학생 (
    학번 INT PRIMARY KEY,
    이름 VARCHAR(20) NOT NULL
);

CREATE TABLE 과목 (
    과목코드 CHAR(4) PRIMARY KEY,
    과목명 VARCHAR(30) NOT NULL
);

INSERT INTO 학생 (학번, 이름) VALUES
(2601, '김하늘'),
(2602, '이도현'),
(2603, '박소율');

INSERT INTO 과목 (과목코드, 과목명) VALUES
('C101', '자료구조'),
('C102', '데이터베이스'),
('C103', '운영체제');
```

## 🔎 확인 쿼리

```sql
SELECT t.name AS 열,
       replace(upper(t.type), ' ', '') AS 자료형,
       CASE WHEN t.pk > 0 THEN 'YES' ELSE 'NO' END AS 기본키,
       CASE WHEN t."notnull" = 1 OR t.pk > 0 THEN 'YES' ELSE 'NO' END AS 필수,
       COALESCE(t.dflt_value, '-') AS 기본값,
       COALESCE(f."table", '-') AS 참조표,
       CASE WHEN t.name = '성적' AND (SELECT upper(sql) FROM sqlite_master WHERE name = '수강') LIKE '%CHECK%성적%' THEN 'YES' ELSE '-' END AS 범위검사
FROM pragma_table_info('수강') t
LEFT JOIN pragma_foreign_key_list('수강') f ON f."from" = t.name
ORDER BY t.cid;
```
