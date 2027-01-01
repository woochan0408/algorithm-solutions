## 🫙 유리병일기 운영팀에 도착한 건의

> “공연 보러 갔다가 맛집에 들른 날은 음식 얘기가 더 길어져요. 그래도 취미·덕질 쪽에 제 일기가 뜨나요?”

유리병일기는 해류병으로 공유한 일기에 주제를 최대 두 개까지 붙입니다. 운영팀은 두 번째 주제까지 포함했을 때 각 주제에 일기가 얼마나 모이는지 궁금합니다.

## ❓ 문제

공유가 승인된 일기를 모은 표에서 주제별로 일기 수(`DIARY_COUNT`)와 서로 다른 작성자 수(`WRITERS`)를 구하세요.

첫 번째와 두 번째 주제의 비중은 같습니다. 주제가 두 개면 각 주제에 한 번씩 셉니다. 비어 있는 주제는 집계에서 제외합니다.

`DIARY_COUNT` 내림차순, 같으면 `TOPIC` 오름차순으로 정렬하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다. 이 문제의 건의와 데이터는 연습용으로 만들었습니다.

### BOTTLE

`DIARY_ID`는 일기 번호, `WRITER_ID`는 작성자 번호입니다. `TOPIC_1`과 `TOPIC_2`에 같은 주제가 중복되지는 않습니다. `FOOD`는 음식, `HOBBY`는 취미·덕질, `DAILY`는 일상, `OUTING`은 여행·나들이입니다.

| DIARY_ID | WRITER_ID | TOPIC_1 | TOPIC_2 |
| --- | --- | --- | --- |
| 1 | 10 | FOOD | HOBBY |
| 2 | 10 | HOBBY | NULL |
| 3 | 11 | DAILY | FOOD |
| 4 | 12 | HOBBY | OUTING |
| 5 | 11 | FOOD | HOBBY |
| 6 | 12 | OUTING | NULL |
| 7 | 13 | NULL | NULL |
| 8 | 10 | FOOD | NULL |

## ✅ 예시 결과

| TOPIC | DIARY_COUNT | WRITERS |
| --- | --- | --- |
| FOOD | 4 | 2 |
| HOBBY | 4 | 3 |
| OUTING | 2 | 1 |
| DAILY | 1 | 1 |

1번 일기는 음식과 취미·덕질 양쪽에 들어갑니다. 10번 작성자는 취미·덕질 일기를 두 편 썼지만 작성자 수에는 한 명으로 잡힙니다.

## 💻 실습 코드

```sql
CREATE TABLE BOTTLE (
    DIARY_ID INT PRIMARY KEY,
    WRITER_ID INT NOT NULL,
    TOPIC_1 VARCHAR(32),
    TOPIC_2 VARCHAR(32)
);

INSERT INTO BOTTLE (DIARY_ID, WRITER_ID, TOPIC_1, TOPIC_2) VALUES
(1, 10, 'FOOD', 'HOBBY'),
(2, 10, 'HOBBY', NULL),
(3, 11, 'DAILY', 'FOOD'),
(4, 12, 'HOBBY', 'OUTING'),
(5, 11, 'FOOD', 'HOBBY'),
(6, 12, 'OUTING', NULL),
(7, 13, NULL, NULL),
(8, 10, 'FOOD', NULL);
```
