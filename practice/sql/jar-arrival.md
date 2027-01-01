## 🔔 유리병일기 운영팀에 도착한 건의

> “답장은 바로 확인하고 싶은데, 누군가의 일기가 도착했다는 알림만 끄고 싶어요.”

유리병일기에서는 전체 알림과 일기 도착 알림을 따로 설정할 수 있습니다. 운영팀이 언어별로 **일기 도착 알림을 받을 수 있는 회원 수**를 확인하려 합니다.

## ❓ 문제

회원의 언어별로 전체 회원 수(`MEMBERS`)와 일기 도착 알림을 허용한 회원 수(`ENABLED`)를 구하세요.

- 전체 알림과 일기 도착 알림이 **모두 켜져야** 허용됩니다.
- 설정을 한 번도 바꾸지 않아 설정 행이 없는 회원은 두 알림이 모두 켜져 있습니다.
- 허용한 사람이 0명인 언어도 포함합니다. 기기 상태와 실제 발송 성공 여부는 고려하지 않습니다.

`ENABLED` 내림차순, 같으면 `LANG_CODE` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다. 이 문제의 건의와 데이터는 연습용으로 만들었습니다.

### APP_MEMBER

`USER_ID`는 회원 번호, `LANG_CODE`는 앱에서 사용하는 언어 코드입니다.

| USER_ID | LANG_CODE |
| --- | --- |
| 1 | KO |
| 2 | KO |
| 3 | JA |
| 4 | EN |
| 5 | KO |
| 6 | JA |
| 7 | EN |
| 8 | FR |
| 9 | FR |

### PUSH_PREF

`ALL_ON`은 전체 알림, `ARRIVAL_ON`은 일기 도착 알림입니다. 1은 켜짐, 0은 꺼짐입니다.

| USER_ID | ALL_ON | ARRIVAL_ON |
| --- | --- | --- |
| 1 | 1 | 1 |
| 2 | 1 | 0 |
| 3 | 0 | 1 |
| 4 | 1 | 1 |
| 6 | 0 | 0 |
| 7 | 0 | 1 |
| 8 | 1 | 0 |

## ✅ 예시 결과

| LANG_CODE | MEMBERS | ENABLED |
| --- | --- | --- |
| KO | 3 | 2 |
| EN | 2 | 1 |
| FR | 2 | 1 |
| JA | 2 | 0 |

5번 회원은 설정 행이 없어 기본값이 적용됩니다. 3번 회원은 일기 도착 알림을 켰지만 전체 알림을 껐습니다.

## 💻 실습 코드

```sql
CREATE TABLE APP_MEMBER (
    USER_ID INT PRIMARY KEY,
    LANG_CODE VARCHAR(32) NOT NULL
);

INSERT INTO APP_MEMBER (USER_ID, LANG_CODE) VALUES
(1, 'KO'),
(2, 'KO'),
(3, 'JA'),
(4, 'EN'),
(5, 'KO'),
(6, 'JA'),
(7, 'EN'),
(8, 'FR'),
(9, 'FR');

CREATE TABLE PUSH_PREF (
    USER_ID INT PRIMARY KEY,
    ALL_ON INT NOT NULL,
    ARRIVAL_ON INT NOT NULL
);

INSERT INTO PUSH_PREF (USER_ID, ALL_ON, ARRIVAL_ON) VALUES
(1, 1, 1),
(2, 1, 0),
(3, 0, 1),
(4, 1, 1),
(6, 0, 0),
(7, 0, 1),
(8, 1, 0);
```
