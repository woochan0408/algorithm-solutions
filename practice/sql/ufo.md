

## 📌 테이블 설명

지구방위본부 산하 **UFO 목격 신고 센터**는 시민들의 미확인 비행물체 목격 신고를 접수받고 있습니다.

시민들은 **전화, 앱, 웹** 등 다양한 채널을 통해 신고할 수 있으며, 같은 UFO를 여러 번 신고하는 경우도 있습니다. 신고 시 목격 사진을 첨부할 수 있지만, 첨부하지 않는 경우도 많습니다.

---

**UFO**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| UFO_ID | VARCHAR(10) | UFO 식별 코드 (PK) |
| SHAPE | VARCHAR(20) | UFO 형태 (원반형, 삼각형, 구형 등) |
| SIGHTING_DATE | DATE | 최초 목격 날짜 |
| REGION | VARCHAR(20) | 목격 지역 |

**CITIZEN**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| CITIZEN_ID | VARCHAR(10) | 시민 식별 코드 (PK) |
| CITIZEN_NAME | VARCHAR(20) | 시민 이름 |
| DISTRICT | VARCHAR(20) | 거주 지역 |

**REPORT**

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| REPORT_ID | VARCHAR(10) | 신고 접수 번호 (PK) |
| UFO_ID | VARCHAR(10) | 목격한 UFO 코드 (FK) |
| CITIZEN_ID | VARCHAR(10) | 신고 시민 코드 (FK) |
| CHANNEL | VARCHAR(10) | 신고 채널 (전화, 앱, 웹) |
| PHOTO_URL | VARCHAR(100) | 목격 사진 URL (미첨부 시 NULL) |
| REPORT_TIME | DATETIME | 신고 접수 시각 |

## ❓ 문제

UFO 목격 신고 센터장이 각 UFO별 신고 현황을 파악하려 합니다.

각 UFO에 대해 해당 UFO를 **목격 신고한 시민 수**와 **사진이 첨부된 신고 건수**를 구하세요.

### 출력 컬럼

| 컬럼 | 설명 |
|------|------|
| UFO_ID | UFO 식별 코드 |
| SHAPE | UFO 형태 |
| CITIZEN_COUNT | 목격 신고한 시민 수 |
| PHOTO_COUNT | 사진이 첨부된 신고 건수 |

### 조건
- 같은 시민이 같은 UFO를 여러 채널로 신고해도 **시민 수는 1명**으로 셉니다.
- 사진이 첨부되지 않은 신고(PHOTO_URL이 NULL)는 **사진 첨부 건수에 포함하지 않습니다.**
- UFO_ID **오름차순** 정렬

## 📊 예시 테이블

**UFO**

| UFO_ID | SHAPE | SIGHTING_DATE | REGION |
|--------|-------|---------------|--------|
| UFO-001 | 원반형 | 2024-07-15 | 서울 |
| UFO-002 | 삼각형 | 2024-07-16 | 부산 |
| UFO-003 | 구형 | 2024-07-17 | 제주 |

**CITIZEN**

| CITIZEN_ID | CITIZEN_NAME | DISTRICT |
|------------|-------------|----------|
| C001 | 김서준 | 서울 |
| C002 | 이하은 | 서울 |
| C003 | 박지호 | 부산 |
| C004 | 최수아 | 제주 |

**REPORT**

| REPORT_ID | UFO_ID | CITIZEN_ID | CHANNEL | PHOTO_URL | REPORT_TIME |
|-----------|--------|------------|---------|-----------|-------------|
| R001 | UFO-001 | C001 | 전화 | NULL | 2024-07-15 20:00:00 |
| R002 | UFO-001 | C001 | 앱 | photo_001.jpg | 2024-07-15 20:05:00 |
| R003 | UFO-001 | C002 | 웹 | photo_002.jpg | 2024-07-15 20:10:00 |
| R004 | UFO-002 | C001 | 앱 | NULL | 2024-07-16 21:00:00 |
| R005 | UFO-002 | C003 | 전화 | NULL | 2024-07-16 21:05:00 |
| R006 | UFO-002 | C003 | 웹 | NULL | 2024-07-16 21:15:00 |
| R007 | UFO-003 | C002 | 앱 | photo_003.jpg | 2024-07-17 19:00:00 |
| R008 | UFO-003 | C003 | 전화 | NULL | 2024-07-17 19:10:00 |
| R009 | UFO-003 | C003 | 앱 | photo_004.jpg | 2024-07-17 19:20:00 |
| R010 | UFO-003 | C004 | 웹 | NULL | 2024-07-17 19:30:00 |

## ✅ 예시 결과

| UFO_ID | SHAPE | CITIZEN_COUNT | PHOTO_COUNT |
|--------|-------|---------------|-------------|
| UFO-001 | 원반형 | 2 | 2 |
| UFO-002 | 삼각형 | 2 | 0 |
| UFO-003 | 구형 | 3 | 2 |

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)

CREATE TABLE UFO (
    UFO_ID VARCHAR(10) PRIMARY KEY,
    SHAPE VARCHAR(20) NOT NULL,
    SIGHTING_DATE DATE NOT NULL,
    REGION VARCHAR(20) NOT NULL
);

CREATE TABLE CITIZEN (
    CITIZEN_ID VARCHAR(10) PRIMARY KEY,
    CITIZEN_NAME VARCHAR(20) NOT NULL,
    DISTRICT VARCHAR(20) NOT NULL
);

CREATE TABLE REPORT (
    REPORT_ID VARCHAR(10) PRIMARY KEY,
    UFO_ID VARCHAR(10) NOT NULL,
    CITIZEN_ID VARCHAR(10) NOT NULL,
    CHANNEL VARCHAR(10) NOT NULL,
    PHOTO_URL VARCHAR(100),
    REPORT_TIME DATETIME NOT NULL,
    FOREIGN KEY (UFO_ID) REFERENCES UFO(UFO_ID),
    FOREIGN KEY (CITIZEN_ID) REFERENCES CITIZEN(CITIZEN_ID)
);

INSERT INTO UFO (UFO_ID, SHAPE, SIGHTING_DATE, REGION) VALUES
('UFO-001', '원반형', '2024-07-15', '서울'),
('UFO-002', '삼각형', '2024-07-16', '부산'),
('UFO-003', '구형', '2024-07-17', '제주');

INSERT INTO CITIZEN (CITIZEN_ID, CITIZEN_NAME, DISTRICT) VALUES
('C001', '김서준', '서울'),
('C002', '이하은', '서울'),
('C003', '박지호', '부산'),
('C004', '최수아', '제주');

INSERT INTO REPORT (REPORT_ID, UFO_ID, CITIZEN_ID, CHANNEL, PHOTO_URL, REPORT_TIME) VALUES
('R001', 'UFO-001', 'C001', '전화', NULL, '2024-07-15 20:00:00'),
('R002', 'UFO-001', 'C001', '앱', 'photo_001.jpg', '2024-07-15 20:05:00'),
('R003', 'UFO-001', 'C002', '웹', 'photo_002.jpg', '2024-07-15 20:10:00'),
('R004', 'UFO-002', 'C001', '앱', NULL, '2024-07-16 21:00:00'),
('R005', 'UFO-002', 'C003', '전화', NULL, '2024-07-16 21:05:00'),
('R006', 'UFO-002', 'C003', '웹', NULL, '2024-07-16 21:15:00'),
('R007', 'UFO-003', 'C002', '앱', 'photo_003.jpg', '2024-07-17 19:00:00'),
('R008', 'UFO-003', 'C003', '전화', NULL, '2024-07-17 19:10:00'),
('R009', 'UFO-003', 'C003', '앱', 'photo_004.jpg', '2024-07-17 19:20:00'),
('R010', 'UFO-003', 'C004', '웹', NULL, '2024-07-17 19:30:00');
```
