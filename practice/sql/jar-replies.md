## 💌 유리병일기 운영팀에 도착한 건의

> “내 일기 카드에는 답장이 세 개라고 떠요. 눌러 보면 하나뿐이에요.”

유리병일기 운영팀이 같은 시각에 수집한 카드 표시값과 실제로 작성자가 볼 수 있는 답장을 대조합니다. 받은 사람이 자기 보관함에서 해류병을 지워도 이미 보낸 답장은 작성자에게 남을 수 있습니다.

## ❓ 문제

카드의 숫자와 **일기 작성자에게 보이는 답장 수가 다른 일기만** 찾아 일기 번호, 카드 표시값, 실제 표시해야 할 답장 수(`VISIBLE_COUNT`)를 출력하세요.

- 블라인드된 답장과 작성자가 신고한 답장은 제외합니다.
- 일기 작성자와 답장 작성자 중 **어느 한쪽이라도 상대를 차단**했다면 그 답장은 제외합니다.
- 받은 사람의 보관함 숨김 여부는 무관합니다. 보이는 답장이 하나도 없으면 0입니다.

`DIARY_ID` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다. 이 문제의 건의와 데이터는 연습용으로 만들었습니다.

### DIARY_CARD

`DIARY_ID`는 일기 번호, `AUTHOR_ID`는 일기 작성자, `SHOWN`은 카드에 표시된 수입니다.

| DIARY_ID | AUTHOR_ID | SHOWN |
| --- | --- | --- |
| 10 | 1 | 3 |
| 11 | 1 | 1 |
| 12 | 2 | 1 |
| 13 | 3 | 0 |
| 14 | 4 | 1 |
| 15 | 2 | 0 |
| 16 | 3 | 1 |

### REPLY

보낸 답장만 담긴 표입니다. `SENDER_ID`는 답장을 쓴 사람입니다. `BLIND`는 블라인드, `REPORTED`는 일기 작성자의 신고, `HIDDEN`은 답장 작성자의 보관함 숨김 여부입니다. 1은 해당, 0은 미해당입니다.

| REPLY_ID | DIARY_ID | SENDER_ID | BLIND | REPORTED | HIDDEN |
| --- | --- | --- | --- | --- | --- |
| 1 | 10 | 7 | 0 | 0 | 1 |
| 2 | 10 | 8 | 0 | 0 | 0 |
| 3 | 10 | 9 | 0 | 1 | 0 |
| 4 | 11 | 6 | 0 | 0 | 0 |
| 5 | 12 | 8 | 0 | 0 | 0 |
| 6 | 13 | 7 | 0 | 0 | 0 |
| 7 | 15 | 5 | 1 | 0 | 0 |
| 8 | 16 | 9 | 1 | 0 | 0 |

### USER_BLOCK

`BLOCK_ID`는 차단 번호입니다. `BY_ID`가 `TARGET_ID`를 차단한 상태입니다.

| BLOCK_ID | BY_ID | TARGET_ID |
| --- | --- | --- |
| 1 | 1 | 8 |
| 2 | 6 | 1 |
| 3 | 7 | 5 |

## ✅ 예시 결과

| DIARY_ID | SHOWN | VISIBLE_COUNT |
| --- | --- | --- |
| 10 | 3 | 1 |
| 11 | 1 | 0 |
| 13 | 0 | 1 |
| 14 | 1 | 0 |
| 16 | 1 | 0 |

10번 일기에서는 7번 사용자가 보낸 답장만 보입니다. 14번은 답장이 한 번도 오지 않았지만 카드에 1이 표시되어 점검 대상입니다.

## 💻 실습 코드

```sql
CREATE TABLE DIARY_CARD (
    DIARY_ID INT PRIMARY KEY,
    AUTHOR_ID INT NOT NULL,
    SHOWN INT NOT NULL
);

INSERT INTO DIARY_CARD (DIARY_ID, AUTHOR_ID, SHOWN) VALUES
(10, 1, 3),
(11, 1, 1),
(12, 2, 1),
(13, 3, 0),
(14, 4, 1),
(15, 2, 0),
(16, 3, 1);

CREATE TABLE REPLY (
    REPLY_ID INT PRIMARY KEY,
    DIARY_ID INT NOT NULL,
    SENDER_ID INT NOT NULL,
    BLIND INT NOT NULL,
    REPORTED INT NOT NULL,
    HIDDEN INT NOT NULL
);

INSERT INTO REPLY (REPLY_ID, DIARY_ID, SENDER_ID, BLIND, REPORTED, HIDDEN) VALUES
(1, 10, 7, 0, 0, 1),
(2, 10, 8, 0, 0, 0),
(3, 10, 9, 0, 1, 0),
(4, 11, 6, 0, 0, 0),
(5, 12, 8, 0, 0, 0),
(6, 13, 7, 0, 0, 0),
(7, 15, 5, 1, 0, 0),
(8, 16, 9, 1, 0, 0);

CREATE TABLE USER_BLOCK (
    BLOCK_ID INT PRIMARY KEY,
    BY_ID INT NOT NULL,
    TARGET_ID INT NOT NULL
);

INSERT INTO USER_BLOCK (BLOCK_ID, BY_ID, TARGET_ID) VALUES
(1, 1, 8),
(2, 6, 1),
(3, 7, 5);
```
