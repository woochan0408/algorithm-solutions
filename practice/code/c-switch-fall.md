# break 없는 switch와 continue

- id: c-switch-fall
- lang: c
- kind: trace
- level: 1
- topic: switch · continue

## 문제 설명

다음 C 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```c
#include <stdio.h>

int main(void) {
    int score = 0;

    for (int i = 1; i <= 5; i++) {
        if (i % 2 == 0)
            continue;
        switch (i) {
        case 1:
            score += 1;
        case 3:
            score += 10;
            break;
        case 5:
            score += 100;
        default:
            score += 1000;
        }
        printf("%d\n", score);
    }
    return 0;
}
```

## 출력

```
11
21
1121
```

## 해설

`switch`는 맞는 `case`로 **들어간 뒤 `break`를 만날 때까지** 아래 `case`의 문장도 계속 실행한다. `continue`는 반복문의 남은 부분(여기서는 `switch`와 `printf`)을 건너뛰고 다음 `i`로 간다.

| `i` | `i % 2 == 0` | 들어간 곳 | 실행된 문장 | `score` | 출력 |
|---|---|---|---|---|---|
| 1 | 거짓 | `case 1` | `+1` → (break 없음) → `+10` → break | 11 | `11` |
| 2 | 참 | | continue. 출력도 하지 않는다 | 11 | |
| 3 | 거짓 | `case 3` | `+10` → break | 21 | `21` |
| 4 | 참 | | continue | 21 | |
| 5 | 거짓 | `case 5` | `+100` → (break 없음) → `default`의 `+1000` | 1121 | `1121` |

**여기서 틀린다**: `case 1`에서 1만 더하고 끝난다고 보고 첫 줄을 1로 쓴다. `case 5`가 `default`까지 흘러내려 가는 것을 놓쳐 마지막을 121로 쓰기도 한다. 짝수일 때는 `printf`도 건너뛰므로 출력은 세 줄이다.
