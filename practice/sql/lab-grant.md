## 📌 테이블 설명

학과 데이터베이스에는 `학생` 표와 `성적` 표가 있습니다. 새 학기에 조교 두 명이 들어와 학생 명단을 관리하게 되었습니다.

---

| 표 | 내용 |
|----|------|
| 학생 | 학번, 이름, 학과 |
| 성적 | 학번, 과목, 점수 |

---

## ❓ 문제

조교 `PARK`과 `CHOI`에게 권한을 주는 SQL 문을 작성하세요.

### 조건

- 두 사람 모두 `학생` 표를 **조회**하고 **새 행을 추가**할 수 있어야 합니다.
- 수정·삭제 권한과 `성적` 표에 대한 권한은 주지 않습니다.
- 두 사람은 받은 권한을 다른 사용자에게 다시 줄 수 없습니다.
- 문장 하나로 작성합니다.

### 참고

- 이 연습장은 권한을 실제 DBMS 대신 **권한 표**에 적어 흉내 냅니다. 사용자·권한 이름은 영문 **대문자**로 저장됩니다(`kim`으로 써도 `KIM`).
- 지금 접속한 사용자는 관리자 `ADMIN`입니다. 관리자는 어떤 권한이든 주고 거둘 수 있습니다.

---

## 📊 예시 테이블

**지금의 권한 상태**

| 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|
| LEE | SELECT | 성적 | NO |
| LEE | SELECT | 학생 | NO |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|
| CHOI | INSERT | 학생 | NO |
| CHOI | SELECT | 학생 | NO |
| LEE | SELECT | 성적 | NO |
| LEE | SELECT | 학생 | NO |
| PARK | INSERT | 학생 | NO |
| PARK | SELECT | 학생 | NO |

---

## 💻 실습 코드

```sql
CREATE TABLE 학생 (
    학번 INT PRIMARY KEY,
    이름 VARCHAR(20) NOT NULL,
    학과 VARCHAR(20) NOT NULL
);

CREATE TABLE 성적 (
    학번 INT NOT NULL,
    과목 VARCHAR(20) NOT NULL,
    점수 INT NOT NULL
);

GRANT SELECT ON 학생 TO LEE;
GRANT SELECT ON 성적 TO LEE;
```

## 🔎 확인 쿼리

```sql
SELECT grantee AS 사용자, priv AS 권한, obj AS 대상, CASE opt WHEN 1 THEN 'YES' ELSE 'NO' END AS 재부여
FROM _grants
ORDER BY grantee, obj, priv;
```
