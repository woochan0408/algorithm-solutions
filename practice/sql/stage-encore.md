## 🎫 라이브 클럽 배틀

> “결승 진출팀 발표 끝났습니다. 그런데 관객들이 탈락한 팀 이름을 외치고 있어요.”

제작진은 탈락팀 중 한 팀을 앙코르 무대에 세우기로 했습니다. 관객은 QR 코드를 여러 번 찍을 수 있어 같은 팀에 같은 표가 반복해서 들어옵니다.

## ❓ 문제

탈락팀(`OUT`) 중 **서로 다른 관객 3명 이상**의 앙코르 요청을 받은 팀과 그 관객 수(`FANS`)를 조회하세요. 한 사람이 서로 다른 팀에 보낸 요청은 각 팀에 한 표씩 인정합니다.

`FANS` 내림차순, 같으면 `BAND_ID` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다.

### ENCORE

`REQUEST_ID`는 요청 번호, `BAND_ID`는 팀 번호, `FAN_ID`는 관객 번호입니다. `RESULT`는 팀의 경연 결과로 탈락(`OUT`) 또는 진출(`PASS`)이며 한 팀의 결과는 항상 같습니다.

| REQUEST_ID | BAND_ID | FAN_ID | RESULT |
| --- | --- | --- | --- |
| 1 | 12 | 4 | OUT |
| 2 | 12 | 4 | OUT |
| 3 | 12 | 9 | OUT |
| 4 | 12 | 4 | OUT |
| 5 | 21 | 7 | OUT |
| 6 | 21 | 2 | OUT |
| 7 | 21 | 9 | OUT |
| 8 | 21 | 8 | OUT |
| 9 | 10 | 8 | PASS |
| 10 | 10 | 1 | PASS |
| 11 | 10 | 2 | PASS |
| 12 | 13 | 2 | OUT |
| 13 | 13 | 4 | OUT |
| 14 | 13 | 9 | OUT |
| 15 | 13 | 4 | OUT |

## ✅ 예시 결과

| BAND_ID | FANS |
| --- | --- |
| 21 | 4 |
| 13 | 3 |

12번 팀에는 요청이 네 번 왔지만 보낸 사람은 4번과 9번 두 명뿐입니다.

## 💻 실습 코드

```sql
CREATE TABLE ENCORE (
    REQUEST_ID INT PRIMARY KEY,
    BAND_ID INT NOT NULL,
    FAN_ID INT NOT NULL,
    RESULT VARCHAR(32) NOT NULL
);

INSERT INTO ENCORE (REQUEST_ID, BAND_ID, FAN_ID, RESULT) VALUES
(1, 12, 4, 'OUT'),
(2, 12, 4, 'OUT'),
(3, 12, 9, 'OUT'),
(4, 12, 4, 'OUT'),
(5, 21, 7, 'OUT'),
(6, 21, 2, 'OUT'),
(7, 21, 9, 'OUT'),
(8, 21, 8, 'OUT'),
(9, 10, 8, 'PASS'),
(10, 10, 1, 'PASS'),
(11, 10, 2, 'PASS'),
(12, 13, 2, 'OUT'),
(13, 13, 4, 'OUT'),
(14, 13, 9, 'OUT'),
(15, 13, 4, 'OUT');
```
