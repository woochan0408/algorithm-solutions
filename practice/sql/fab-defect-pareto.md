## 📌 테이블 설명

웨이퍼 검사 장비는 웨이퍼 표면을 훑어 불량을 유형별로 셉니다. 대표적인 유형은 이물질이 붙은 `PARTICLE`, 긁힌 자국 `SCRATCH`, 배선이 붙어 버린 `BRIDGE`, 막 속의 빈 공간 `VOID` 등입니다.

품질팀은 **파레토 분석**을 즐겨 씁니다. 불량을 많은 유형부터 늘어놓고 누적 비율을 더해 가면, 보통 몇 안 되는 유형이 전체 불량의 80%를 만든다는 것을 알 수 있습니다. 그 유형부터 잡으면 효과가 큽니다.

---

**WAFER_INSPECTION**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| WAFER_ID | VARCHAR(10) | 웨이퍼 ID (PK) |
| LOT_ID | VARCHAR(10) | 랏 ID |
| INSPECTED_AT | DATETIME | 검사 시각 |

**DEFECT**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| DEFECT_ID | INT | 불량 기록 ID (PK) |
| WAFER_ID | VARCHAR(10) | 웨이퍼 ID (FK) |
| DEFECT_TYPE | VARCHAR(20) | 불량 유형 |
| QTY | INT | 그 웨이퍼에서 찾은 그 유형의 불량 개수 |

---

## ❓ 문제

**2026년 12월 7일(월)부터 12월 13일(일)까지** 검사한 웨이퍼의 불량으로 파레토 표를 만드세요.

1. 불량 유형별로 불량 개수 합계(`TOTAL_QTY`)를 구합니다.
2. `TOTAL_QTY`가 많은 순으로 순위(`PARETO_RANK`)를 1부터 매깁니다. 합계가 같으면 `DEFECT_TYPE` 오름차순으로 앞 순위를 줍니다. (순위가 겹치지 않습니다.)
3. 그 유형의 비율(`SHARE_PCT`)과, 1위부터 그 유형까지의 누적 비율(`CUM_PCT`)을 구합니다. 비율은 기간 전체 불량 개수 대비입니다.
4. **누적 비율이 처음으로 80% 이상이 되는 유형까지만** 출력합니다.

### 출력 컬럼

| 컬럼명 | 설명 |
|--------|------|
| PARETO_RANK | 순위 |
| DEFECT_TYPE | 불량 유형 |
| TOTAL_QTY | 불량 개수 합계 |
| SHARE_PCT | 비율 (%, 소수점 첫째 자리까지 반올림) |
| CUM_PCT | 누적 비율 (%, 소수점 첫째 자리까지 반올림) |

### 정렬 조건

`PARETO_RANK` 오름차순

---

## 📊 예시 테이블

**WAFER_INSPECTION**

| WAFER_ID | LOT_ID | INSPECTED_AT |
|----------|--------|--------------|
| W01 | LT3001 | 2026-12-07 00:00:00 |
| W02 | LT3001 | 2026-12-08 10:20:00 |
| W03 | LT3002 | 2026-12-09 14:05:00 |
| W04 | LT3002 | 2026-12-10 09:40:00 |
| W05 | LT3003 | 2026-12-11 16:30:00 |
| W06 | LT3003 | 2026-12-12 11:15:00 |
| W07 | LT2999 | 2026-12-06 23:59:59 |
| W08 | LT3004 | 2026-12-14 00:00:00 |
| W09 | LT3004 | 2026-12-13 23:59:59 |

**DEFECT**

| DEFECT_ID | WAFER_ID | DEFECT_TYPE | QTY |
|-----------|----------|-------------|-----|
| 1 | W01 | PARTICLE | 30 |
| 2 | W01 | SCRATCH | 18 |
| 3 | W02 | PARTICLE | 26 |
| 4 | W02 | BRIDGE | 10 |
| 5 | W03 | SCRATCH | 30 |
| 6 | W03 | RESIDUE | 7 |
| 7 | W04 | BRIDGE | 18 |
| 8 | W05 | VOID | 28 |
| 9 | W06 | RESIDUE | 5 |
| 10 | W06 | CRACK | 9 |
| 11 | W07 | CRACK | 40 |
| 12 | W07 | VOID | 5 |
| 13 | W08 | RESIDUE | 25 |
| 14 | W09 | PARTICLE | 20 |

---

## ✅ 예시 결과

| PARETO_RANK | DEFECT_TYPE | TOTAL_QTY | SHARE_PCT | CUM_PCT |
|-------------|-------------|-----------|-----------|---------|
| 1 | PARTICLE | 76 | 37.8 | 37.8 |
| 2 | SCRATCH | 48 | 23.9 | 61.7 |
| 3 | BRIDGE | 28 | 13.9 | 75.6 |
| 4 | VOID | 28 | 13.9 | 89.6 |

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE WAFER_INSPECTION (
    WAFER_ID VARCHAR(10) PRIMARY KEY,
    LOT_ID VARCHAR(10) NOT NULL,
    INSPECTED_AT DATETIME NOT NULL
);

CREATE TABLE DEFECT (
    DEFECT_ID INT PRIMARY KEY,
    WAFER_ID VARCHAR(10) NOT NULL,
    DEFECT_TYPE VARCHAR(20) NOT NULL,
    QTY INT NOT NULL,
    FOREIGN KEY (WAFER_ID) REFERENCES WAFER_INSPECTION(WAFER_ID)
);

INSERT INTO WAFER_INSPECTION (WAFER_ID, LOT_ID, INSPECTED_AT) VALUES
('W01', 'LT3001', '2026-12-07 00:00:00'),
('W02', 'LT3001', '2026-12-08 10:20:00'),
('W03', 'LT3002', '2026-12-09 14:05:00'),
('W04', 'LT3002', '2026-12-10 09:40:00'),
('W05', 'LT3003', '2026-12-11 16:30:00'),
('W06', 'LT3003', '2026-12-12 11:15:00'),
('W07', 'LT2999', '2026-12-06 23:59:59'),
('W08', 'LT3004', '2026-12-14 00:00:00'),
('W09', 'LT3004', '2026-12-13 23:59:59');

INSERT INTO DEFECT (DEFECT_ID, WAFER_ID, DEFECT_TYPE, QTY) VALUES
(1, 'W01', 'PARTICLE', 30),
(2, 'W01', 'SCRATCH', 18),
(3, 'W02', 'PARTICLE', 26),
(4, 'W02', 'BRIDGE', 10),
(5, 'W03', 'SCRATCH', 30),
(6, 'W03', 'RESIDUE', 7),
(7, 'W04', 'BRIDGE', 18),
(8, 'W05', 'VOID', 28),
(9, 'W06', 'RESIDUE', 5),
(10, 'W06', 'CRACK', 9),
(11, 'W07', 'CRACK', 40),
(12, 'W07', 'VOID', 5),
(13, 'W08', 'RESIDUE', 25),
(14, 'W09', 'PARTICLE', 20);
```
