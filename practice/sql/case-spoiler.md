## 📻 사건 기록

> “라디오에서 마지막 힌트가 들리자마자 보냈어요.”

생방송 퀴즈의 당첨자들이 남긴 말입니다. 제작진은 방송 전에 마지막 힌트가 유출됐다는 제보를 받았습니다. 방송 녹음과 문자 수신 기록을 대조해 보기로 했습니다.

## ❓ 문제

각 퀴즈의 마지막 힌트보다 **먼저 도착한 정답 문자**만 조회하세요. 문자 번호, 청취자 별명, 퀴즈 번호, 힌트보다 몇 초 빨랐는지(`LEAD_SEC`)를 출력하세요.

힌트와 같은 초에 도착한 문자는 제외합니다. 정답은 숫자로 비교합니다.

`LEAD_SEC` 내림차순, 같으면 `SMS_ID` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다.

### QUIZ

`QUIZ_ID`는 퀴즈 번호, `HINT_SEC`는 방송 시작부터 마지막 힌트까지의 초, `ANSWER_NO`는 정답 번호입니다.

| QUIZ_ID | HINT_SEC | ANSWER_NO |
| --- | --- | --- |
| 1 | 180 | 2 |
| 2 | 420 | 4 |
| 3 | 780 | 2 |

### SMS

`SMS_ID`는 문자 번호, `NICK`은 별명, `ARRIVED_SEC`는 방송 시작부터 문자 도착까지의 초, `PICK_NO`는 선택한 답입니다.

| SMS_ID | NICK | QUIZ_ID | ARRIVED_SEC | PICK_NO |
| --- | --- | --- | --- | --- |
| 1 | 콩 | 1 | 179 | 2 |
| 2 | 달 | 1 | 160 | 4 |
| 3 | 별 | 2 | 420 | 4 |
| 4 | 솔 | 2 | 413 | 4 |
| 5 | 콩 | 3 | 773 | 2 |
| 6 | 별 | 3 | 781 | 2 |
| 7 | 솔 | 1 | 169 | 1 |

## ✅ 예시 결과

| SMS_ID | NICK | QUIZ_ID | LEAD_SEC |
| --- | --- | --- | --- |
| 4 | 솔 | 2 | 7 |
| 5 | 콩 | 3 | 7 |
| 1 | 콩 | 1 | 1 |

2번 문자는 20초 빨랐지만 오답입니다. 3번 문자는 정답이지만 힌트와 동시에 도착했습니다.

## 💻 실습 코드

```sql
CREATE TABLE QUIZ (
    QUIZ_ID INT PRIMARY KEY,
    HINT_SEC INT NOT NULL,
    ANSWER_NO INT NOT NULL
);

INSERT INTO QUIZ (QUIZ_ID, HINT_SEC, ANSWER_NO) VALUES
(1, 180, 2),
(2, 420, 4),
(3, 780, 2);

CREATE TABLE SMS (
    SMS_ID INT PRIMARY KEY,
    NICK VARCHAR(32) NOT NULL,
    QUIZ_ID INT NOT NULL,
    ARRIVED_SEC INT NOT NULL,
    PICK_NO INT NOT NULL
);

INSERT INTO SMS (SMS_ID, NICK, QUIZ_ID, ARRIVED_SEC, PICK_NO) VALUES
(1, '콩', 1, 179, 2),
(2, '달', 1, 160, 4),
(3, '별', 2, 420, 4),
(4, '솔', 2, 413, 4),
(5, '콩', 3, 773, 2),
(6, '별', 3, 781, 2),
(7, '솔', 1, 169, 1);
```
