## 📌 테이블 설명

사내 게시판의 `게시글` 표는 운영자 `KIM`이 조회·추가 권한을 **다시 줄 수 있게** 받아 관리해 왔습니다. `KIM`은 그 권한으로 `LEE`에게 조회 권한을 주었습니다. 앞으로 권한은 관리자만 나눠 주기로 했습니다.

---

| 표 | 내용 |
|----|------|
| 게시글 | 글번호, 제목, 작성자, 작성일 |

---

## ❓ 문제

`KIM`이 더는 권한을 나눠 주지 못하게 하는 SQL 문을 작성하세요.

### 조건

- `KIM`이 `게시글` 표의 조회·추가 권한을 **다른 사용자에게 주는 능력만** 회수합니다.
- `KIM` 자신은 계속 `게시글` 표를 조회하고 추가할 수 있어야 합니다.
- `KIM`이 `LEE`에게 이미 준 권한은 함께 회수되어야 합니다.
- `ADMIN`이 따로 준 `HAN`의 권한은 남아야 합니다.
- 문장 하나로 작성합니다.

### 참고

- 이 연습장은 권한을 실제 DBMS 대신 **권한 표**에 적어 흉내 냅니다. 사용자·권한 이름은 영문 **대문자**로 저장됩니다(`kim`으로 써도 `KIM`).
- 지금 접속한 사용자는 관리자 `ADMIN`입니다. 관리자는 어떤 권한이든 주고 거둘 수 있습니다.
- 이 연습장에서는 회수하려는 사용자가 그 권한을 다른 사용자에게 **다시 준 적이 있으면**, 연쇄 회수 옵션을 붙여야만 회수됩니다. 붙이지 않으면 에러가 납니다.

---

## 📊 예시 테이블

**지금의 권한 상태**

| 부여자 | 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|---|
| ADMIN | HAN | SELECT | 게시글 | NO |
| ADMIN | KIM | INSERT | 게시글 | YES |
| ADMIN | KIM | SELECT | 게시글 | YES |
| KIM | LEE | SELECT | 게시글 | NO |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 부여자 | 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|---|
| ADMIN | HAN | SELECT | 게시글 | NO |
| ADMIN | KIM | INSERT | 게시글 | NO |
| ADMIN | KIM | SELECT | 게시글 | NO |

---

## 💻 실습 코드

```sql
CREATE TABLE 게시글 (
    글번호 INT PRIMARY KEY,
    제목 VARCHAR(50) NOT NULL,
    작성자 VARCHAR(20) NOT NULL,
    작성일 DATE NOT NULL
);

GRANT SELECT, INSERT ON 게시글 TO KIM WITH GRANT OPTION;
GRANT SELECT ON 게시글 TO HAN;
CONNECT KIM;
GRANT SELECT ON 게시글 TO LEE;
CONNECT ADMIN;
```

## 🔎 확인 쿼리

```sql
SELECT grantor AS 부여자, grantee AS 사용자, priv AS 권한, obj AS 대상, CASE opt WHEN 1 THEN 'YES' ELSE 'NO' END AS 재부여
FROM _grants
ORDER BY grantee, obj, priv, grantor;
```
