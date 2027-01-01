## 📸 사건 기록

> “목걸이가 사라진 시간에 사진 부스가 번쩍였어요. 그런데 사진 나오는 소리는 못 들었어요.”

가면무도회장에는 사진 부스가 두 대 있습니다. 촬영을 마치면 인쇄를 여러 번 시도할 수 있습니다. 수사팀은 **촬영만 하고 사진을 가져가지 못한 손님**을 찾고 있습니다.

## ❓ 문제

21:00 이상 21:30 미만에 촬영한 건 중 **인쇄에 한 번도 성공하지 못한 촬영**의 번호, 부스, 촬영 시각을 조회하세요.

인쇄 시도 자체가 없는 경우도 포함합니다. 시간 제한은 촬영에만 적용합니다. 나중에라도 인쇄에 성공했다면 제외하세요.

`SHOT_AT` 오름차순, 같은 시각이면 `SHOT_ID` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다.

### PHOTO_SHOT

`SHOT_ID`는 촬영 번호, `BOOTH`는 부스 이름입니다. `SHOT_AT`은 사건 당일의 촬영 시각입니다.

| SHOT_ID | BOOTH | SHOT_AT |
| --- | --- | --- |
| 11 | 달 | 20:59 |
| 12 | 별 | 21:00 |
| 13 | 달 | 21:06 |
| 14 | 별 | 21:12 |
| 15 | 달 | 21:12 |
| 16 | 별 | 21:29 |
| 17 | 달 | 21:30 |
| 18 | 별 | 21:25 |

### PRINT_LOG

`PRINT_ID`는 시도 번호입니다. `STATUS`가 `OK`이면 인쇄 성공, `FAIL`이면 실패입니다.

| PRINT_ID | SHOT_ID | PRINT_AT | STATUS |
| --- | --- | --- | --- |
| 1 | 13 | 21:07 | FAIL |
| 2 | 13 | 21:09 | OK |
| 3 | 14 | 21:13 | FAIL |
| 4 | 14 | 21:14 | FAIL |
| 5 | 16 | 21:31 | OK |
| 6 | 18 | 21:26 | OK |

## ✅ 예시 결과

| SHOT_ID | BOOTH | SHOT_AT |
| --- | --- | --- |
| 12 | 별 | 21:00 |
| 14 | 별 | 21:12 |
| 15 | 달 | 21:12 |

13번은 재시도 끝에 사진이 나왔습니다. 14번은 두 번 모두 실패했으므로 한 줄만 출력합니다.

## 💻 실습 코드

```sql
CREATE TABLE PHOTO_SHOT (
    SHOT_ID INT PRIMARY KEY,
    BOOTH VARCHAR(32) NOT NULL,
    SHOT_AT VARCHAR(32) NOT NULL
);

INSERT INTO PHOTO_SHOT (SHOT_ID, BOOTH, SHOT_AT) VALUES
(11, '달', '20:59'),
(12, '별', '21:00'),
(13, '달', '21:06'),
(14, '별', '21:12'),
(15, '달', '21:12'),
(16, '별', '21:29'),
(17, '달', '21:30'),
(18, '별', '21:25');

CREATE TABLE PRINT_LOG (
    PRINT_ID INT PRIMARY KEY,
    SHOT_ID INT NOT NULL,
    PRINT_AT VARCHAR(32) NOT NULL,
    STATUS VARCHAR(32) NOT NULL
);

INSERT INTO PRINT_LOG (PRINT_ID, SHOT_ID, PRINT_AT, STATUS) VALUES
(1, 13, '21:07', 'FAIL'),
(2, 13, '21:09', 'OK'),
(3, 14, '21:13', 'FAIL'),
(4, 14, '21:14', 'FAIL'),
(5, 16, '21:31', 'OK'),
(6, 18, '21:26', 'OK');
```
