## 💡 네온사인 수리차에 실을 상자

야시장의 간판이 줄줄이 꺼졌습니다. 수리공은 주문 장부에서 네온관으로 만든 달 모양 간판을 찾아, 간판마다 맞는 운반 상자를 챙기려 합니다.

## ❓ 문제

재료가 `NEON`이고 모델명 어디에든 영문자 `moon`이 연속해서 들어간 간판을 찾으세요. 영문 대소문자는 구분하지 않습니다.

간판 번호(`SIGN_ID`), 모델명 원문(`MODEL`), 상자 규격(`BOX_SIZE`)을 차례로 출력하세요. 폭이 40cm 이하면 `S`, 40cm 초과 90cm 이하면 `M`, 90cm 초과면 `L`입니다.

모델명을 모두 소문자로 바꿨을 때의 사전순으로 정렬하고, 같으면 간판 번호가 작은 것부터 출력하세요.

## 📊 예시 테이블

각 표의 첫 열은 기본 키입니다.

### SIGNBOARD

간판 번호, 재료, 영문 모델명, 폭(cm)입니다.

| SIGN_ID | MATERIAL | MODEL | WIDTH_CM |
| --- | --- | --- | --- |
| 1 | NEON | RedMoon | 40 |
| 2 | LED | Moonlight | 28 |
| 3 | NEON | moONrise | 90 |
| 4 | NEON | BlueMOONbar | 41 |
| 5 | NEON | Morn | 120 |
| 6 | NEON | MOON | 91 |
| 7 | NEON | redmoon | 99 |
| 8 | NEON | Moondrop | 20 |

## ✅ 예시 결과

| SIGN_ID | MODEL | BOX_SIZE |
| --- | --- | --- |
| 4 | BlueMOONbar | M |
| 6 | MOON | L |
| 8 | Moondrop | S |
| 3 | moONrise | M |
| 1 | RedMoon | S |
| 7 | redmoon | L |

4번은 모델명 가운데에 MOON이 있습니다. 2번도 이름은 조건에 맞지만 재료가 LED여서 싣지 않습니다. 폭이 정확히 90cm인 3번은 M 상자에 들어갑니다.

## 💻 실습 코드

```sql
CREATE TABLE SIGNBOARD (
    SIGN_ID INT PRIMARY KEY,
    MATERIAL VARCHAR(48) NOT NULL,
    MODEL VARCHAR(48) NOT NULL,
    WIDTH_CM INT NOT NULL
);

INSERT INTO SIGNBOARD (SIGN_ID, MATERIAL, MODEL, WIDTH_CM) VALUES
(1, 'NEON', 'RedMoon', 40),
(2, 'LED', 'Moonlight', 28),
(3, 'NEON', 'moONrise', 90),
(4, 'NEON', 'BlueMOONbar', 41),
(5, 'NEON', 'Morn', 120),
(6, 'NEON', 'MOON', 91),
(7, 'NEON', 'redmoon', 99),
(8, 'NEON', 'Moondrop', 20);
```
