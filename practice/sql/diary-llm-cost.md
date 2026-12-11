## 📌 테이블 설명

**하루담**은 AI와 대화하며 일기를 쓰는 가상의 앱입니다. AI가 답할 때마다 언어 모델을 한 번 호출하고, 호출마다 쓴 토큰 수가 기록됩니다.

- **입력 토큰** 중 일부는 직전 호출과 내용이 같아 **캐시**에서 읽힙니다. 캐시에서 읽은 토큰은 입력 토큰에 포함되어 있고, 더 싼 값으로 계산됩니다.
- 로그 수집기가 잠깐 멈췄던 호출은 `CACHED_TOKENS`가 **NULL**로 남았습니다. 이런 호출은 캐시를 쓰지 않은 것(0)으로 봅니다.
- 가격은 **토큰 100만 개당 달러**입니다.

---

**LLM_CALL**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| CALL_ID | INT | 호출 ID (PK) |
| CALLED_AT | DATETIME | 호출 시각 |
| MODEL | VARCHAR(20) | 모델 이름 |
| INPUT_TOKENS | INT | 입력 토큰 수 (캐시에서 읽은 토큰 포함) |
| CACHED_TOKENS | INT | 입력 토큰 중 캐시에서 읽은 토큰 수 (기록 누락 시 NULL) |
| OUTPUT_TOKENS | INT | 출력 토큰 수 |

**MODEL_PRICE**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| MODEL | VARCHAR(20) | 모델 이름 (PK) |
| INPUT_PRICE | DECIMAL(6,2) | 캐시가 아닌 입력 토큰 100만 개당 가격 ($) |
| CACHED_PRICE | DECIMAL(6,2) | 캐시에서 읽은 입력 토큰 100만 개당 가격 ($) |
| OUTPUT_PRICE | DECIMAL(6,2) | 출력 토큰 100만 개당 가격 ($) |

---

## ❓ 문제

운영팀이 **월별·모델별** 호출 비용과 캐시 적중률을 보려 합니다.

호출 한 번의 비용은 다음과 같습니다.

```
비용 = (입력 토큰 − 캐시 토큰) × INPUT_PRICE
     + 캐시 토큰 × CACHED_PRICE
     + 출력 토큰 × OUTPUT_PRICE      … 를 모두 1,000,000 으로 나눈 값
```

캐시 적중률은 그 달·그 모델의 **캐시 토큰 합계 ÷ 입력 토큰 합계 × 100** 입니다. (호출마다 비율을 구해 평균 내지 않습니다.)

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| CALL_MONTH | 호출한 달 (`YYYY-MM`) |
| MODEL | 모델 이름 |
| CALLS | 호출 수 |
| CACHE_HIT_PCT | 캐시 적중률 (%, 소수점 첫째 자리까지 반올림) |
| COST_USD | 비용 합계 ($, 소수점 넷째 자리까지 반올림) |

### 조건

- 호출이 없는 달·모델 조합은 출력하지 않습니다.
- `CALL_MONTH` 오름차순, 같으면 `COST_USD` **내림차순**으로 정렬합니다.

---

## 📊 예시 테이블

**LLM_CALL**

| CALL_ID | CALLED_AT | MODEL | INPUT_TOKENS | CACHED_TOKENS | OUTPUT_TOKENS |
|---------|-----------|-------|--------------|---------------|---------------|
| 1 | 2026-10-31 23:59:59 | quill-mini | 2000 | 1500 | 300 |
| 2 | 2026-10-31 23:10:00 | quill-pro | 4000 | 0 | 500 |
| 3 | 2026-11-01 00:00:00 | quill-mini | 2400 | 1800 | 350 |
| 4 | 2026-11-01 08:30:00 | quill-mini | 1000 | NULL | 200 |
| 5 | 2026-11-03 21:00:00 | quill-mini | 6000 | 5400 | 400 |
| 6 | 2026-11-03 21:05:00 | quill-pro | 8000 | 6000 | 900 |
| 7 | 2026-11-15 22:40:00 | quill-pro | 3000 | NULL | 610 |
| 8 | 2026-11-30 23:59:59 | quill-pro | 5000 | 4500 | 700 |
| 9 | 2026-12-01 00:00:01 | quill-pro | 5000 | 4800 | 650 |
| 10 | 2026-12-01 09:00:00 | quill-mini | 1500 | 0 | 250 |
| 11 | 2026-12-02 20:15:00 | quill-mini | 3000 | 2700 | 300 |

**MODEL_PRICE**

| MODEL | INPUT_PRICE | CACHED_PRICE | OUTPUT_PRICE |
|-------|-------------|--------------|--------------|
| quill-mini | 0.4 | 0.1 | 1.6 |
| quill-pro | 3 | 0.3 | 15 |
| quill-max | 15 | 1.5 | 75 |

---

## ✅ 예시 결과

| CALL_MONTH | MODEL | CALLS | CACHE_HIT_PCT | COST_USD |
|------------|-------|-------|---------------|----------|
| 2026-10 | quill-pro | 1 | 0 | 0.0195 |
| 2026-10 | quill-mini | 1 | 75 | 0.0008 |
| 2026-11 | quill-pro | 3 | 65.6 | 0.0528 |
| 2026-11 | quill-mini | 3 | 76.6 | 0.0031 |
| 2026-12 | quill-pro | 1 | 96 | 0.0118 |
| 2026-12 | quill-mini | 2 | 60 | 0.0019 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE LLM_CALL (
    CALL_ID INT PRIMARY KEY,
    CALLED_AT DATETIME NOT NULL,
    MODEL VARCHAR(20) NOT NULL,
    INPUT_TOKENS INT NOT NULL,
    CACHED_TOKENS INT NULL,
    OUTPUT_TOKENS INT NOT NULL
);

CREATE TABLE MODEL_PRICE (
    MODEL VARCHAR(20) PRIMARY KEY,
    INPUT_PRICE DECIMAL(6,2) NOT NULL,
    CACHED_PRICE DECIMAL(6,2) NOT NULL,
    OUTPUT_PRICE DECIMAL(6,2) NOT NULL
);

INSERT INTO MODEL_PRICE (MODEL, INPUT_PRICE, CACHED_PRICE, OUTPUT_PRICE) VALUES
('quill-mini', 0.40, 0.10, 1.60),
('quill-pro', 3.00, 0.30, 15.00),
('quill-max', 15.00, 1.50, 75.00);

INSERT INTO LLM_CALL (CALL_ID, CALLED_AT, MODEL, INPUT_TOKENS, CACHED_TOKENS, OUTPUT_TOKENS) VALUES
(1, '2026-10-31 23:59:59', 'quill-mini', 2000, 1500, 300),
(2, '2026-10-31 23:10:00', 'quill-pro', 4000, 0, 500),
(3, '2026-11-01 00:00:00', 'quill-mini', 2400, 1800, 350),
(4, '2026-11-01 08:30:00', 'quill-mini', 1000, NULL, 200),
(5, '2026-11-03 21:00:00', 'quill-mini', 6000, 5400, 400),
(6, '2026-11-03 21:05:00', 'quill-pro', 8000, 6000, 900),
(7, '2026-11-15 22:40:00', 'quill-pro', 3000, NULL, 610),
(8, '2026-11-30 23:59:59', 'quill-pro', 5000, 4500, 700),
(9, '2026-12-01 00:00:01', 'quill-pro', 5000, 4800, 650),
(10, '2026-12-01 09:00:00', 'quill-mini', 1500, 0, 250),
(11, '2026-12-02 20:15:00', 'quill-mini', 3000, 2700, 300);
```
