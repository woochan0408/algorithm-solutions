## 📌 테이블 설명

쇼핑몰은 회원을 `회원` 표에 보관합니다. 로그인할 때 이메일로 회원을 찾는데, 같은 이메일로 두 번 가입하는 일을 막고 검색도 빠르게 하려고 합니다.

---

**회원**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| 회원번호 | INT | 회원 번호 (PK) |
| 이름 | VARCHAR(20) | 이름 |
| 이메일 | VARCHAR(40) | 로그인에 쓰는 이메일 |
| 가입일 | DATE | 가입한 날 |

---

## ❓ 문제

`회원` 표에 인덱스를 만드는 SQL 문을 작성하세요.

### 조건

- 인덱스 이름은 `IDX_EMAIL`입니다.
- `이메일` 열에 만듭니다.
- 같은 이메일이 두 번 들어가지 못하게, **중복을 허용하지 않는** 인덱스로 만듭니다.

---

## 📊 예시 테이블

**회원**

| 회원번호 | 이름 | 이메일 | 가입일 |
|---|---|---|---|
| 1 | 김하늘 | sky@example.com | 2026-03-02 |
| 2 | 이도현 | dohyun@example.com | 2026-05-17 |
| 3 | 박소율 | soyul@example.com | 2026-08-30 |

---

## ✅ 실행 후 결과

제출한 문장을 실행한 뒤 아래 **확인 쿼리**를 돌리면 이 표가 나와야 합니다.

| 인덱스 | 열 | 중복금지 |
|---|---|---|
| IDX_EMAIL | 이메일 | YES |

---

## 💻 실습 코드

```sql
CREATE TABLE 회원 (
    회원번호 INT PRIMARY KEY,
    이름 VARCHAR(20) NOT NULL,
    이메일 VARCHAR(40) NOT NULL,
    가입일 DATE NOT NULL
);

INSERT INTO 회원 (회원번호, 이름, 이메일, 가입일) VALUES
(1, '김하늘', 'sky@example.com', '2026-03-02'),
(2, '이도현', 'dohyun@example.com', '2026-05-17'),
(3, '박소율', 'soyul@example.com', '2026-08-30');
```

## 🔎 확인 쿼리

```sql
SELECT upper(l.name) AS 인덱스,
       i.name AS 열,
       CASE l."unique" WHEN 1 THEN 'YES' ELSE 'NO' END AS 중복금지
FROM pragma_index_list('회원') l, pragma_index_info(l.name) i
WHERE l.origin = 'c'
ORDER BY l.name, i.seqno;
```
