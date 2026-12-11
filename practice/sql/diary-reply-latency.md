## 📌 테이블 설명

**하루담**은 AI와 대화하며 일기를 쓰는 가상의 앱입니다. 대화 세션 안에서 사용자(`user`)와 AI(`assistant`)가 주고받은 메시지가 한 줄씩 저장됩니다.

- 세션은 AI의 **인사 메시지**로 시작할 때가 많습니다.
- AI는 긴 답을 **두 개의 메시지로 나눠** 연달아 보내기도 합니다.
- AI 메시지에는 답을 만든 모델 이름이 남고, 사용자 메시지의 `MODEL`은 NULL입니다.

---

**CHAT_MESSAGE**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| MESSAGE_ID | INT | 메시지 ID (PK) |
| SESSION_ID | INT | 세션 ID |
| ROLE | VARCHAR(10) | 보낸 쪽 (`user` / `assistant`) |
| SENT_AT | DATETIME | 보낸 시각 |
| MODEL | VARCHAR(20) | 답을 만든 모델 (사용자 메시지는 NULL) |

---

## ❓ 문제

AI 팀이 모델별로 **사용자가 말을 건 뒤 AI가 답하기까지 걸린 시간**을 비교하려 합니다.

AI 메시지 중 **같은 세션에서 바로 앞 메시지가 사용자 메시지인 것**만 "답장"으로 봅니다. 답장의 대기 시간은 바로 앞 사용자 메시지부터 답장까지 지난 **초**입니다.

모델별 답장 수, 평균 대기 시간, 가장 긴 대기 시간을 구하세요.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| MODEL | 모델 이름 |
| REPLIES | 답장 수 |
| AVG_WAIT_SEC | 평균 대기 시간 (초, 소수점 첫째 자리까지 반올림) |
| MAX_WAIT_SEC | 가장 긴 대기 시간 (초) |

### 조건

- 메시지의 앞뒤는 세션 안에서 `SENT_AT` 순서로 정합니다. (한 세션 안에 시각이 같은 메시지는 없습니다.)
- 세션의 첫 메시지인 AI 인사, AI가 연달아 보낸 두 번째 메시지는 답장이 아닙니다.
- `AVG_WAIT_SEC` **오름차순**, 같으면 `MODEL` 오름차순으로 정렬합니다.

---

## 📊 예시 테이블

**CHAT_MESSAGE**

| MESSAGE_ID | SESSION_ID | ROLE | SENT_AT | MODEL |
|------------|------------|------|---------|-------|
| 1 | 501 | assistant | 2026-12-01 21:00:00 | quill-mini |
| 2 | 501 | user | 2026-12-01 21:00:40 | NULL |
| 3 | 501 | assistant | 2026-12-01 21:00:46 | quill-mini |
| 4 | 501 | user | 2026-12-01 21:02:10 | NULL |
| 5 | 501 | assistant | 2026-12-01 21:02:22 | quill-pro |
| 6 | 501 | assistant | 2026-12-01 21:02:31 | quill-pro |
| 7 | 501 | user | 2026-12-01 21:05:00 | NULL |
| 8 | 502 | assistant | 2026-12-01 21:05:09 | quill-mini |
| 9 | 502 | user | 2026-12-01 21:59:50 | NULL |
| 10 | 502 | assistant | 2026-12-01 22:00:05 | quill-pro |
| 11 | 502 | user | 2026-12-01 22:01:00 | NULL |
| 12 | 502 | assistant | 2026-12-01 22:01:04 | quill-mini |
| 13 | 503 | user | 2026-12-02 07:30:00 | NULL |
| 14 | 503 | assistant | 2026-12-02 07:30:08 | quill-mini |
| 15 | 503 | user | 2026-12-02 07:31:55 | NULL |
| 16 | 503 | assistant | 2026-12-02 07:32:20 | quill-pro |
| 17 | 503 | assistant | 2026-12-02 07:32:24 | quill-mini |

---

## ✅ 예시 결과

| MODEL | REPLIES | AVG_WAIT_SEC | MAX_WAIT_SEC |
|-------|---------|--------------|--------------|
| quill-mini | 3 | 6 | 8 |
| quill-pro | 3 | 17.3 | 25 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE CHAT_MESSAGE (
    MESSAGE_ID INT PRIMARY KEY,
    SESSION_ID INT NOT NULL,
    ROLE VARCHAR(10) NOT NULL,
    SENT_AT DATETIME NOT NULL,
    MODEL VARCHAR(20) NULL
);

INSERT INTO CHAT_MESSAGE (MESSAGE_ID, SESSION_ID, ROLE, SENT_AT, MODEL) VALUES
(1, 501, 'assistant', '2026-12-01 21:00:00', 'quill-mini'),
(2, 501, 'user', '2026-12-01 21:00:40', NULL),
(3, 501, 'assistant', '2026-12-01 21:00:46', 'quill-mini'),
(4, 501, 'user', '2026-12-01 21:02:10', NULL),
(5, 501, 'assistant', '2026-12-01 21:02:22', 'quill-pro'),
(6, 501, 'assistant', '2026-12-01 21:02:31', 'quill-pro'),
(7, 501, 'user', '2026-12-01 21:05:00', NULL),
(8, 502, 'assistant', '2026-12-01 21:05:09', 'quill-mini'),
(9, 502, 'user', '2026-12-01 21:59:50', NULL),
(10, 502, 'assistant', '2026-12-01 22:00:05', 'quill-pro'),
(11, 502, 'user', '2026-12-01 22:01:00', NULL),
(12, 502, 'assistant', '2026-12-01 22:01:04', 'quill-mini'),
(13, 503, 'user', '2026-12-02 07:30:00', NULL),
(14, 503, 'assistant', '2026-12-02 07:30:08', 'quill-mini'),
(15, 503, 'user', '2026-12-02 07:31:55', NULL),
(16, 503, 'assistant', '2026-12-02 07:32:20', 'quill-pro'),
(17, 503, 'assistant', '2026-12-02 07:32:24', 'quill-mini');
```
