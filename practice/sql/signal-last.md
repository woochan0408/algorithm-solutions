## 📼 시그널 하우스

> “어젯밤까지는 지우한테 문자를 보냈잖아요. 오늘은 왜 다른 사람 앞에 섰을까요?”

예고편에 넣을 장면을 고르고 있습니다. 메시지를 보내지 않고 넘어간 밤도 있어서 마지막 날의 기록만 봐서는 누가 마음을 바꿨는지 알 수 없습니다.

## ❓ 문제

각 출연자가 **마지막으로 실제 전송한 문자**의 수신자와 최종 선택 상대가 다른 경우를 찾으세요.

출연자 번호, 마지막 전송 일차(`LAST_DAY`), 그 문자의 수신자(`LAST_PICK`), 최종 선택 상대(`FINAL_PICK`)를 출력하세요. 초안은 전송으로 보지 않습니다. 보낸 문자가 없거나 최종 선택을 포기한 사람은 제외합니다.

`LAST_DAY` 내림차순, 같으면 `PERSON_ID` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다.

### MESSAGE_LOG

`MSG_ID`는 업로드 순서로 부여한 번호입니다. `DAY_NO`는 촬영 일차, `PERSON_ID`는 작성자, `TO_ID`는 상대입니다. 상태는 전송 완료(`SENT`) 또는 초안(`DRAFT`)입니다. 하루에 한 사람의 전송 완료 문자는 최대 하나입니다.

| MSG_ID | PERSON_ID | DAY_NO | TO_ID | STATUS |
| --- | --- | --- | --- | --- |
| 1 | 1 | 4 | 5 | SENT |
| 2 | 1 | 2 | 3 | SENT |
| 3 | 1 | 5 | 3 | DRAFT |
| 4 | 2 | 1 | 4 | SENT |
| 5 | 2 | 5 | 6 | SENT |
| 6 | 3 | 4 | 1 | SENT |
| 7 | 4 | 5 | 2 | DRAFT |
| 8 | 5 | 3 | 2 | SENT |
| 9 | 5 | 2 | 6 | SENT |
| 10 | 6 | 4 | 2 | SENT |
| 11 | 5 | 3 | 4 | DRAFT |

### FINAL_CHOICE

`PERSON_ID`는 출연자 번호이고 `FINAL_PICK`은 최종 선택한 상대 번호입니다. `NULL`은 선택 포기입니다.

| PERSON_ID | FINAL_PICK |
| --- | --- |
| 1 | 3 |
| 2 | 6 |
| 3 | NULL |
| 4 | 5 |
| 5 | 6 |
| 6 | 4 |

## ✅ 예시 결과

| PERSON_ID | LAST_DAY | LAST_PICK | FINAL_PICK |
| --- | --- | --- | --- |
| 1 | 4 | 5 | 3 |
| 6 | 4 | 2 | 4 |
| 5 | 3 | 2 | 6 |

1번의 다섯째 날 문자는 초안입니다. 넷째 날 5번에게 보낸 문자가 마지막이므로 최종 선택한 3번과 다릅니다.

## 💻 실습 코드

```sql
CREATE TABLE MESSAGE_LOG (
    MSG_ID INT PRIMARY KEY,
    PERSON_ID INT NOT NULL,
    DAY_NO INT NOT NULL,
    TO_ID INT NOT NULL,
    STATUS VARCHAR(32) NOT NULL
);

INSERT INTO MESSAGE_LOG (MSG_ID, PERSON_ID, DAY_NO, TO_ID, STATUS) VALUES
(1, 1, 4, 5, 'SENT'),
(2, 1, 2, 3, 'SENT'),
(3, 1, 5, 3, 'DRAFT'),
(4, 2, 1, 4, 'SENT'),
(5, 2, 5, 6, 'SENT'),
(6, 3, 4, 1, 'SENT'),
(7, 4, 5, 2, 'DRAFT'),
(8, 5, 3, 2, 'SENT'),
(9, 5, 2, 6, 'SENT'),
(10, 6, 4, 2, 'SENT'),
(11, 5, 3, 4, 'DRAFT');

CREATE TABLE FINAL_CHOICE (
    PERSON_ID INT PRIMARY KEY,
    FINAL_PICK INT
);

INSERT INTO FINAL_CHOICE (PERSON_ID, FINAL_PICK) VALUES
(1, 3),
(2, 6),
(3, NULL),
(4, 5),
(5, 6),
(6, 4);
```
