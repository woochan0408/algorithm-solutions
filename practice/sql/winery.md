## 📌 테이블 설명

### `wineries` — 와이너리 정보

| 컬럼명         | 타입           | 설명              |
| ----------- | ------------ | --------------- |
| winery_id   | INT          | 와이너리 고유 ID (PK) |
| winery_name | VARCHAR(100) | 와이너리 이름         |
| region      | VARCHAR(50)  | 생산 지역           |

### `wines` — 와인(빈티지) 정보

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| wine_id | INT | 와인 고유 ID (PK) |
| winery_id | INT | 와이너리 ID (FK → wineries) |
| wine_name | VARCHAR(100) | 와인 이름 |
| vintage_year | INT | 빈티지 연도 |
| grape_variety | VARCHAR(50) | 포도 품종 |

### `auctions` — 경매 낙찰 기록

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| auction_id | INT | 경매 기록 ID (PK) |
| wine_id | INT | 와인 ID (FK → wines) |
| auction_date | DATE | 경매 일자 |
| hammer_price | DECIMAL(10,2) | 낙찰가 (USD) |
| auction_house | VARCHAR(50) | 경매소 이름 |

---

## ❓ 문제

당신은 프리미엄 와인 투자 컨설팅 회사의 데이터 분석가입니다.

고객에게 **투자 가치가 높은 와이너리 포트폴리오**를 추천하기 위해 다음 분석을 수행해야 합니다.

### 조건

1. 각 와인별로 **역대 최고 낙찰가(`all_time_high`)**와 **가장 최근 경매의 낙찰가(`latest_price`)**를 구합니다.
2. **가격 비율**을 계산합니다: `price_ratio = latest_price / all_time_high × 100` (소수점 둘째 자리 반올림)
3. 가격 비율에 따라 **투자 등급(`investment_grade`)**을 분류합니다:
   - **90% 이상** → `PRIME`
   - **70% 이상 90% 미만** → `STANDARD`
   - **70% 미만** → `UNDERVALUED`
4. **`PRIME` 등급 와인을 2개 이상 보유한 와이너리만** 결과에 포함합니다.
5. 해당 와이너리의 **모든 와인**(PRIME이 아닌 와인 포함)을 출력하되, 와이너리 내에서 최근 낙찰가 기준 내림차순으로 **순위(`price_rank`)**를 매깁니다.

### 출력 컬럼

| 출력 컬럼명 | 설명 |
|-------------|------|
| winery_name | 와이너리 이름 |
| wine_name | 와인 이름 |
| vintage_year | 빈티지 연도 |
| latest_price | 가장 최근 낙찰가 |
| all_time_high | 역대 최고 낙찰가 |
| price_ratio | 가격 비율 (%) |
| investment_grade | 투자 등급 |
| price_rank | 와이너리 내 최근 낙찰가 순위 |

### 정렬 조건

- 1차: `winery_name` 오름차순
- 2차: `price_rank` 오름차순

---

## 📊 예시 테이블

**wineries**

| winery_id | winery_name | region |
|-----------|-------------|--------|
| 1 | Château Lumière | Bordeaux |
| 2 | Domaine Étoile | Burgundy |
| 3 | Villa Sole | Tuscany |

**wines**

| wine_id | winery_id | wine_name | vintage_year | grape_variety |
|---------|-----------|-----------|--------------|---------------|
| 101 | 1 | Lumière Grand Cru | 2015 | Cabernet Sauvignon |
| 102 | 1 | Lumière Réserve | 2018 | Merlot |
| 103 | 1 | Lumière Blanc | 2020 | Sauvignon Blanc |
| 104 | 1 | Lumière Prestige | 2016 | Cabernet Franc |
| 105 | 2 | Étoile Pinot Noir | 2016 | Pinot Noir |
| 106 | 2 | Étoile Chardonnay | 2017 | Chardonnay |
| 107 | 2 | Étoile Cuvée | 2019 | Pinot Noir |
| 108 | 3 | Sole Chianti | 2018 | Sangiovese |
| 109 | 3 | Sole Brunello | 2015 | Sangiovese |

**auctions**

| auction_id | wine_id | auction_date | hammer_price | auction_house |
|------------|---------|--------------|--------------|---------------|
| 1 | 101 | 2023-03-15 | 1200.00 | Christie's |
| 2 | 101 | 2023-09-20 | 1800.00 | Sotheby's |
| 3 | 101 | 2024-06-10 | 1700.00 | Christie's |
| 4 | 102 | 2023-05-12 | 800.00 | Bonhams |
| 5 | 102 | 2024-01-18 | 620.00 | Sotheby's |
| 6 | 103 | 2023-07-01 | 350.00 | Bonhams |
| 7 | 103 | 2024-03-22 | 210.00 | Christie's |
| 8 | 104 | 2023-10-15 | 2000.00 | Sotheby's |
| 9 | 104 | 2024-09-01 | 1900.00 | Christie's |
| 10 | 105 | 2023-04-10 | 2200.00 | Christie's |
| 11 | 105 | 2023-11-25 | 2500.00 | Sotheby's |
| 12 | 105 | 2024-07-15 | 2350.00 | Bonhams |
| 13 | 106 | 2023-08-20 | 900.00 | Bonhams |
| 14 | 106 | 2024-02-14 | 680.00 | Christie's |
| 15 | 107 | 2023-11-05 | 1500.00 | Sotheby's |
| 16 | 107 | 2024-05-30 | 1420.00 | Bonhams |
| 17 | 108 | 2023-06-18 | 700.00 | Christie's |
| 18 | 108 | 2024-04-12 | 430.00 | Sotheby's |
| 19 | 109 | 2023-07-22 | 1100.00 | Bonhams |
| 20 | 109 | 2024-08-05 | 980.00 | Christie's |

---

## ✅ 예시 결과

| winery_name | wine_name | vintage_year | latest_price | all_time_high | price_ratio | investment_grade | price_rank |
|-------------|-----------|--------------|--------------|---------------|-------------|------------------|------------|
| Château Lumière | Lumière Prestige | 2016 | 1900.00 | 2000.00 | 95.00 | PRIME | 1 |
| Château Lumière | Lumière Grand Cru | 2015 | 1700.00 | 1800.00 | 94.44 | PRIME | 2 |
| Château Lumière | Lumière Réserve | 2018 | 620.00 | 800.00 | 77.50 | STANDARD | 3 |
| Château Lumière | Lumière Blanc | 2020 | 210.00 | 350.00 | 60.00 | UNDERVALUED | 4 |
| Domaine Étoile | Étoile Pinot Noir | 2016 | 2350.00 | 2500.00 | 94.00 | PRIME | 1 |
| Domaine Étoile | Étoile Cuvée | 2019 | 1420.00 | 1500.00 | 94.67 | PRIME | 2 |
| Domaine Étoile | Étoile Chardonnay | 2017 | 680.00 | 900.00 | 75.56 | STANDARD | 3 |

> **해설 없는 문제입니다.** Villa Sole는 PRIME 등급 와인이 2개 미만이므로 결과에서 제외됩니다.

---

## 💻 실습 코드

```sql
-- ============================================
-- 테이블 생성 및 데이터 삽입 (MySQL)
-- 복사해서 바로 실행 가능
-- ============================================

CREATE TABLE wineries (
    winery_id INT PRIMARY KEY,
    winery_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL
);

CREATE TABLE wines (
    wine_id INT PRIMARY KEY,
    winery_id INT NOT NULL,
    wine_name VARCHAR(100) NOT NULL,
    vintage_year INT NOT NULL,
    grape_variety VARCHAR(50) NOT NULL,
    FOREIGN KEY (winery_id) REFERENCES wineries(winery_id)
);

CREATE TABLE auctions (
    auction_id INT PRIMARY KEY,
    wine_id INT NOT NULL,
    auction_date DATE NOT NULL,
    hammer_price DECIMAL(10, 2) NOT NULL,
    auction_house VARCHAR(50) NOT NULL,
    FOREIGN KEY (wine_id) REFERENCES wines(wine_id)
);

-- 와이너리 데이터
INSERT INTO wineries (winery_id, winery_name, region) VALUES
(1, 'Château Lumière', 'Bordeaux'),
(2, 'Domaine Étoile', 'Burgundy'),
(3, 'Villa Sole', 'Tuscany');

-- 와인 데이터
INSERT INTO wines (wine_id, winery_id, wine_name, vintage_year, grape_variety) VALUES
(101, 1, 'Lumière Grand Cru', 2015, 'Cabernet Sauvignon'),
(102, 1, 'Lumière Réserve', 2018, 'Merlot'),
(103, 1, 'Lumière Blanc', 2020, 'Sauvignon Blanc'),
(104, 1, 'Lumière Prestige', 2016, 'Cabernet Franc'),
(105, 2, 'Étoile Pinot Noir', 2016, 'Pinot Noir'),
(106, 2, 'Étoile Chardonnay', 2017, 'Chardonnay'),
(107, 2, 'Étoile Cuvée', 2019, 'Pinot Noir'),
(108, 3, 'Sole Chianti', 2018, 'Sangiovese'),
(109, 3, 'Sole Brunello', 2015, 'Sangiovese');

-- 경매 데이터
INSERT INTO auctions (auction_id, wine_id, auction_date, hammer_price, auction_house) VALUES
(1,  101, '2023-03-15', 1200.00, 'Christie''s'),
(2,  101, '2023-09-20', 1800.00, 'Sotheby''s'),
(3,  101, '2024-06-10', 1700.00, 'Christie''s'),
(4,  102, '2023-05-12', 800.00,  'Bonhams'),
(5,  102, '2024-01-18', 620.00,  'Sotheby''s'),
(6,  103, '2023-07-01', 350.00,  'Bonhams'),
(7,  103, '2024-03-22', 210.00,  'Christie''s'),
(8,  104, '2023-10-15', 2000.00, 'Sotheby''s'),
(9,  104, '2024-09-01', 1900.00, 'Christie''s'),
(10, 105, '2023-04-10', 2200.00, 'Christie''s'),
(11, 105, '2023-11-25', 2500.00, 'Sotheby''s'),
(12, 105, '2024-07-15', 2350.00, 'Bonhams'),
(13, 106, '2023-08-20', 900.00,  'Bonhams'),
(14, 106, '2024-02-14', 680.00,  'Christie''s'),
(15, 107, '2023-11-05', 1500.00, 'Sotheby''s'),
(16, 107, '2024-05-30', 1420.00, 'Bonhams'),
(17, 108, '2023-06-18', 700.00,  'Christie''s'),
(18, 108, '2024-04-12', 430.00,  'Sotheby''s'),
(19, 109, '2023-07-22', 1100.00, 'Bonhams'),
(20, 109, '2024-08-05', 980.00,  'Christie''s');
```
