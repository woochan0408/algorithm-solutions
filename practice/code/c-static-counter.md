# static 지역 변수

- id: c-static-counter
- lang: c
- kind: trace
- level: 1
- topic: static 변수

## 문제 설명

다음 C 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```c
#include <stdio.h>

void stamp(int n) {
    static int total = 0;
    int bonus = 1;

    bonus += n;
    total += bonus;
    printf("%d %d\n", bonus, total);
}

int main(void) {
    for (int i = 1; i <= 3; i++)
        stamp(i);
    return 0;
}
```

## 출력

```
2 2
3 5
4 9
```

## 해설

`bonus`는 일반 지역 변수라서 함수를 부를 때마다 1로 다시 만들어진다. `total`은 `static`이라서 **초기화는 처음 한 번만** 하고, 함수가 끝나도 값이 남는다.

| 호출 | 들어올 때 `bonus` | 들어올 때 `total` | `bonus += n` | `total += bonus` | 출력 |
|---|---|---|---|---|---|
| `stamp(1)` | 1 | 0 | 2 | 2 | `2 2` |
| `stamp(2)` | 1 | 2 | 3 | 5 | `3 5` |
| `stamp(3)` | 1 | 5 | 4 | 9 | `4 9` |

**여기서 틀린다**: `static int total = 0;`이 호출마다 실행된다고 보고 둘째 열을 2, 3, 4로 쓴다. 반대로 `bonus`까지 누적해 3, 6으로 쓰는 경우도 있다. 남는 것은 `static`이 붙은 변수뿐이다.
