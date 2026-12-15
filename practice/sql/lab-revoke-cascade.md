## 📌 테이블 설명

인사 데이터베이스의 `급여` 표는 민감한 정보라 조회 권한을 조심해서 나눠 줍니다. 그런데 권한이 사람에서 사람으로 이어지며 퍼졌습니다.

---

| 표 | 내용 |
|----|------|
| 급여 | 사번, 기본급, 수당 |

**권한이 퍼진 순서**

1. 관리자 `ADMIN`이 `KIM`에게 `급여` 표의 조회 권한을 **다시 줄 수 있게** 주었다.
2. `KIM`이 `LEE`에게 같은 권한을 **다시 줄 수 있게** 주었다.
3. `LEE`가 `CHOI`에게 같은 권한을 주었다.
4. 이와 별도로 `ADMIN`이 `HAN`에게 조회 권한을 주었다.

---

## ❓ 문제

`KIM`이 부서를 옮기게 되어 `급여` 표의 조회 권한을 거두려고 합니다. SQL 문을 작성하세요.

### 조건

- `KIM`의 `급여` 표 조회 권한을 회수합니다.
- `KIM`에게서 **이어져 내려간 권한**(`LEE`, `CHOI`)도 함께 회수되어야 합니다.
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
| LEE | CHOI | SELECT | 급여 | NO |
| ADMIN | HAN | SELECT | 급여 | NO |
| ADMIN | KIM | SELECT | 급여 | YES |
| KIM | LEE | SELECT | 급여 | YES |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 부여자 | 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|---|
| ADMIN | HAN | SELECT | 급여 | NO |

---

## 💻 실습 코드

```sql
CREATE TABLE 급여 (
    사번 INT PRIMARY KEY,
    기본급 INT NOT NULL,
    수당 INT NOT NULL
);

GRANT SELECT ON 급여 TO KIM WITH GRANT OPTION;
GRANT SELECT ON 급여 TO HAN;
CONNECT KIM;
GRANT SELECT ON 급여 TO LEE WITH GRANT OPTION;
CONNECT LEE;
GRANT SELECT ON 급여 TO CHOI;
CONNECT ADMIN;
```

## 🔎 확인 쿼리

```sql
SELECT grantor AS 부여자, grantee AS 사용자, priv AS 권한, obj AS 대상, CASE opt WHEN 1 THEN 'YES' ELSE 'NO' END AS 재부여
FROM _grants
ORDER BY grantee, obj, priv, grantor;
```
