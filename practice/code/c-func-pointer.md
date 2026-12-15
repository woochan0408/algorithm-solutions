# 함수 포인터 배열

- id: c-func-pointer
- lang: c
- kind: trace
- level: 2
- topic: 함수 포인터

## 문제 설명

다음 C 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```c
#include <stdio.h>

int add(int a, int b) { return a + b; }
int sub(int a, int b) { return a - b; }
int mul(int a, int b) { return a * b; }

int main(void) {
    int (*op[3])(int, int) = {add, sub, mul};
    int x = 6, y = 4, acc = 0;

    for (int i = 0; i < 3; i++) {
        acc = op[(i + 2) % 3](x, y) - acc;
        printf("%d ", acc);
    }
    printf("%d\n", op[acc % 3](acc, 2));
    return 0;
}
```

## 출력

```
24 -14 16 14
```

## 해설

`op`는 함수 포인터 세 개짜리 배열이다. `op[0]`은 `add`, `op[1]`은 `sub`, `op[2]`는 `mul`이고, `op[k](x, y)`는 그 함수를 부른다. 먼저 첨자 `(i + 2) % 3`을 계산해 어느 함수인지 정한다.

| `i` | `(i + 2) % 3` | 부르는 함수 | 함수의 결과 | `acc = 결과 - acc` | 출력 |
|---|---|---|---|---|---|
| 0 | 2 | `mul(6, 4)` | 24 | 24 - 0 = 24 | `24` |
| 1 | 0 | `add(6, 4)` | 10 | 10 - 24 = -14 | `-14` |
| 2 | 1 | `sub(6, 4)` | 2 | 2 - (-14) = 16 | `16` |

마지막 줄: `acc`는 16이므로 `acc % 3`은 1, `op[1]`은 `sub`다. `sub(16, 2)` = 14.

**여기서 틀린다**: 첨자를 `i`로 읽어 `add`, `sub`, `mul` 순서로 부른다(그러면 `10 -8 32 …`가 된다). `acc = 결과 - acc`에서 빼는 순서를 뒤집어 `acc - 결과`로 계산하는 것도 조심한다.
