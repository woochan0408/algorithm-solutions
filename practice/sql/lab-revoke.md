## 📌 테이블 설명

쇼핑몰의 `주문` 표는 운영 담당 `PARK`이 모든 권한을 가지고 다뤄 왔습니다. 담당 업무가 바뀌어, 이제 `PARK`은 주문을 보고 새로 넣기만 하면 됩니다.

---

| 표 | 내용 |
|----|------|
| 주문 | 주문번호, 고객, 금액, 상태 |

---

## ❓ 문제

`PARK`에게서 권한 일부를 거두는 SQL 문을 작성하세요.

### 조건

- `PARK`의 `주문` 표 **수정** 권한과 **삭제** 권한을 회수합니다.
- 조회와 추가 권한은 그대로 남깁니다.
- 다른 사용자의 권한은 건드리지 않습니다.
- 문장 하나로 작성합니다.

### 참고

- 이 연습장은 권한을 실제 DBMS 대신 **권한 표**에 적어 흉내 냅니다. 사용자·권한 이름은 영문 **대문자**로 저장됩니다(`kim`으로 써도 `KIM`).
- 지금 접속한 사용자는 관리자 `ADMIN`입니다. 관리자는 어떤 권한이든 주고 거둘 수 있습니다.

---

## 📊 예시 테이블

**지금의 권한 상태**

| 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|
| LEE | SELECT | 주문 | NO |
| PARK | DELETE | 주문 | NO |
| PARK | INSERT | 주문 | NO |
| PARK | SELECT | 주문 | NO |
| PARK | UPDATE | 주문 | NO |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 사용자 | 권한 | 대상 | 재부여 |
|---|---|---|---|
| LEE | SELECT | 주문 | NO |
| PARK | INSERT | 주문 | NO |
| PARK | SELECT | 주문 | NO |

---

## 💻 실습 코드

```sql
CREATE TABLE 주문 (
    주문번호 INT PRIMARY KEY,
    고객 VARCHAR(20) NOT NULL,
    금액 INT NOT NULL,
    상태 VARCHAR(10) NOT NULL
);

GRANT ALL ON 주문 TO PARK;
GRANT SELECT ON 주문 TO LEE;
```

## 🔎 확인 쿼리

```sql
SELECT grantee AS 사용자, priv AS 권한, obj AS 대상, CASE opt WHEN 1 THEN 'YES' ELSE 'NO' END AS 재부여
FROM _grants
ORDER BY grantee, obj, priv;
```
