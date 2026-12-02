## 📌 테이블 설명

### `ROASTERY` — 로스터리(커피 로스팅 업체) 정보

|컬럼명|타입|설명|
|---|---|---|
|ROASTERY_ID|INT|로스터리 고유 ID (PK)|
|NAME|VARCHAR(50)|로스터리 이름|
|REGION|VARCHAR(30)|로스터리 소재 지역|

### `BEAN` — 원두 정보

|컬럼명|타입|설명|
|---|---|---|
|BEAN_ID|INT|원두 고유 ID (PK)|
|ORIGIN|VARCHAR(30)|원산지 (예: 에티오피아, 콜롬비아)|
|VARIETY|VARCHAR(30)|품종 (예: 게이샤, 버번, 티피카)|
|PROCESS|VARCHAR(20)|가공 방식 (워시드, 내추럴, 허니)|

### `BLEND` — 블렌드(배합) 정보

|컬럼명|타입|설명|
|---|---|---|
|BLEND_ID|INT|블렌드 고유 ID (PK)|
|ROASTERY_ID|INT|로스터리 ID (FK → ROASTERY)|
|BLEND_NAME|VARCHAR(50)|블렌드 이름|
|BLEND_TYPE|VARCHAR(20)|블렌드 유형 (싱글오리진, 블렌드)|
|CREATED_DATE|DATE|블렌드 개발일|

### `BLEND_DETAIL` — 블렌드에 사용된 원두 상세

|컬럼명|타입|설명|
|---|---|---|
|DETAIL_ID|INT|상세 ID (PK)|
|BLEND_ID|INT|블렌드 ID (FK → BLEND)|
|BEAN_ID|INT|원두 ID (FK → BEAN)|
|RATIO|INT|배합 비율 (%, 합계 100)|

---

## ❓ 문제

여러 로스터리에서 다양한 원두를 조합해 블렌드를 개발하고 있다.

각 **로스터리별**로 아래 정보를 구하시오:

- `NAME`: 로스터리 이름
- `BLEND_COUNT`: 해당 로스터리가 개발한 블렌드 총 개수
- `UNIQUE_ORIGIN_COUNT`: 블렌딩에 사용한 **고유 원산지** 수 (중복 제거)
- `UNIQUE_VARIETY_COUNT`: 블렌딩에 사용한 **고유 품종** 수 (중복 제거)

**조건:**

- 블렌드를 **2개 이상** 개발한 로스터리만 출력한다.
- `UNIQUE_ORIGIN_COUNT` 기준 **내림차순** 정렬하고, 같으면 `NAME` 기준 **오름차순** 정렬한다.

---

## 📊 예시 테이블

**ROASTERY**

|ROASTERY_ID|NAME|REGION|
|---|---|---|
|1|모모스커피|부산|
|2|프릳츠|서울|
|3|펠트커피|서울|
|4|테라로사|강릉|

**BEAN**

|BEAN_ID|ORIGIN|VARIETY|PROCESS|
|---|---|---|---|
|101|에티오피아|게이샤|워시드|
|102|콜롬비아|버번|내추럴|
|103|과테말라|티피카|워시드|
|104|브라질|카투아이|내추럴|
|105|케냐|SL28|워시드|
|106|에티오피아|버번|허니|

**BLEND**

|BLEND_ID|ROASTERY_ID|BLEND_NAME|BLEND_TYPE|CREATED_DATE|
|---|---|---|---|---|
|1|1|서머 브리즈|블렌드|2024-03-01|
|2|1|모닝 글로리|블렌드|2024-05-15|
|3|2|헤리티지 NO.1|싱글오리진|2024-04-10|
|4|2|시그니처 다크|블렌드|2024-06-20|
|5|2|프릳츠 클래식|블렌드|2024-07-01|
|6|3|스프링 블룸|싱글오리진|2024-04-01|
|7|4|강릉 모닝|블렌드|2024-08-10|
|8|4|테라 시그니처|블렌드|2024-09-01|

**BLEND_DETAIL**

|DETAIL_ID|BLEND_ID|BEAN_ID|RATIO|
|---|---|---|---|
|1|1|101|60|
|2|1|102|40|
|3|2|101|30|
|4|2|103|40|
|5|2|104|30|
|6|3|105|100|
|7|4|104|50|
|8|4|106|50|
|9|5|101|40|
|10|5|102|30|
|11|5|105|30|
|12|6|103|100|
|13|7|102|50|
|14|7|104|50|
|15|8|101|30|
|16|8|103|30|
|17|8|105|40|

---

## ✅ 예시 결과

|NAME|BLEND_COUNT|UNIQUE_ORIGIN_COUNT|UNIQUE_VARIETY_COUNT|
|---|---|---|---|
|테라로사|2|5|5|
|모모스커피|2|4|4|
|프릳츠|3|4|4|

> **결과 해설 (참고용):**
> 
> - **테라로사**: 블렌드 2개, 원산지 = 콜롬비아·브라질·에티오피아·과테말라·케냐 → 5개, 품종 = 버번·카투아이·게이샤·티피카·SL28 → 5개
> - **모모스커피**: 블렌드 2개, 원산지 = 에티오피아·콜롬비아·과테말라·브라질 → 4개, 품종 = 게이샤·버번·티피카·카투아이 → 4개
> - **프릳츠**: 블렌드 3개, 원산지 = 케냐·브라질·에티오피아·콜롬비아 → 4개, 품종 = SL28·카투아이·버번·게이샤 → 4개
> - 펠트커피는 블렌드 1개이므로 제외

---

## 💻 실습 코드

```sql
-- 테이블 생성 및 데이터 삽입 (MySQL)
-- 복사해서 바로 실행 가능

CREATE TABLE ROASTERY (
    ROASTERY_ID INT PRIMARY KEY,
    NAME VARCHAR(50),
    REGION VARCHAR(30)
);

CREATE TABLE BEAN (
    BEAN_ID INT PRIMARY KEY,
    ORIGIN VARCHAR(30),
    VARIETY VARCHAR(30),
    PROCESS VARCHAR(20)
);

CREATE TABLE BLEND (
    BLEND_ID INT PRIMARY KEY,
    ROASTERY_ID INT,
    BLEND_NAME VARCHAR(50),
    BLEND_TYPE VARCHAR(20),
    CREATED_DATE DATE,
    FOREIGN KEY (ROASTERY_ID) REFERENCES ROASTERY(ROASTERY_ID)
);

CREATE TABLE BLEND_DETAIL (
    DETAIL_ID INT PRIMARY KEY,
    BLEND_ID INT,
    BEAN_ID INT,
    RATIO INT,
    FOREIGN KEY (BLEND_ID) REFERENCES BLEND(BLEND_ID),
    FOREIGN KEY (BEAN_ID) REFERENCES BEAN(BEAN_ID)
);

-- 로스터리 데이터
INSERT INTO ROASTERY VALUES (1, '모모스커피', '부산');
INSERT INTO ROASTERY VALUES (2, '프릳츠', '서울');
INSERT INTO ROASTERY VALUES (3, '펠트커피', '서울');
INSERT INTO ROASTERY VALUES (4, '테라로사', '강릉');

-- 원두 데이터
INSERT INTO BEAN VALUES (101, '에티오피아', '게이샤', '워시드');
INSERT INTO BEAN VALUES (102, '콜롬비아', '버번', '내추럴');
INSERT INTO BEAN VALUES (103, '과테말라', '티피카', '워시드');
INSERT INTO BEAN VALUES (104, '브라질', '카투아이', '내추럴');
INSERT INTO BEAN VALUES (105, '케냐', 'SL28', '워시드');
INSERT INTO BEAN VALUES (106, '에티오피아', '버번', '허니');

-- 블렌드 데이터
INSERT INTO BLEND VALUES (1, 1, '서머 브리즈', '블렌드', '2024-03-01');
INSERT INTO BLEND VALUES (2, 1, '모닝 글로리', '블렌드', '2024-05-15');
INSERT INTO BLEND VALUES (3, 2, '헤리티지 NO.1', '싱글오리진', '2024-04-10');
INSERT INTO BLEND VALUES (4, 2, '시그니처 다크', '블렌드', '2024-06-20');
INSERT INTO BLEND VALUES (5, 2, '프릳츠 클래식', '블렌드', '2024-07-01');
INSERT INTO BLEND VALUES (6, 3, '스프링 블룸', '싱글오리진', '2024-04-01');
INSERT INTO BLEND VALUES (7, 4, '강릉 모닝', '블렌드', '2024-08-10');
INSERT INTO BLEND VALUES (8, 4, '테라 시그니처', '블렌드', '2024-09-01');

-- 블렌드 상세 데이터
INSERT INTO BLEND_DETAIL VALUES (1, 1, 101, 60);
INSERT INTO BLEND_DETAIL VALUES (2, 1, 102, 40);
INSERT INTO BLEND_DETAIL VALUES (3, 2, 101, 30);
INSERT INTO BLEND_DETAIL VALUES (4, 2, 103, 40);
INSERT INTO BLEND_DETAIL VALUES (5, 2, 104, 30);
INSERT INTO BLEND_DETAIL VALUES (6, 3, 105, 100);
INSERT INTO BLEND_DETAIL VALUES (7, 4, 104, 50);
INSERT INTO BLEND_DETAIL VALUES (8, 4, 106, 50);
INSERT INTO BLEND_DETAIL VALUES (9, 5, 101, 40);
INSERT INTO BLEND_DETAIL VALUES (10, 5, 102, 30);
INSERT INTO BLEND_DETAIL VALUES (11, 5, 105, 30);
INSERT INTO BLEND_DETAIL VALUES (12, 6, 103, 100);
INSERT INTO BLEND_DETAIL VALUES (13, 7, 102, 50);
INSERT INTO BLEND_DETAIL VALUES (14, 7, 104, 50);
INSERT INTO BLEND_DETAIL VALUES (15, 8, 101, 30);
INSERT INTO BLEND_DETAIL VALUES (16, 8, 103, 30);
INSERT INTO BLEND_DETAIL VALUES (17, 8, 105, 40);
```