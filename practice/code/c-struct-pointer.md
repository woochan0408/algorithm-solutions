# 구조체를 값으로, 주소로 넘기기

- id: c-struct-pointer
- lang: c
- kind: trace
- level: 2
- topic: 구조체와 포인터

## 문제 설명

다음 C 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```c
#include <stdio.h>

struct Item {
    char name;
    int qty;
};

void addByValue(struct Item it) {
    it.qty += 10;
}

void addByPointer(struct Item *it) {
    it->qty += 10;
}

int main(void) {
    struct Item box[3] = {{'A', 5}, {'B', 7}, {'C', 2}};
    struct Item *p = box;

    addByValue(box[0]);
    addByPointer(&box[1]);
    addByPointer(p + 2);
    p++;
    p->qty += box[0].qty;

    printf("%d %d %d\n", box[0].qty, box[1].qty, box[2].qty);
    printf("%c %d\n", p->name, (p + 1)->qty - (*p).qty);
    return 0;
}
```

## 출력

```
5 22 12
B -10
```

## 해설

함수에 구조체를 그대로 넘기면 **복사본**이 가고, 주소를 넘기면 **원본**을 고친다.

| 문장 | 일어난 일 | `box[0].qty` | `box[1].qty` | `box[2].qty` |
|---|---|---|---|---|
| 처음 | | 5 | 7 | 2 |
| `addByValue(box[0]);` | 복사본의 qty만 15가 되고 사라진다 | 5 | 7 | 2 |
| `addByPointer(&box[1]);` | 원본 `box[1]`에 10을 더한다 | 5 | 17 | 2 |
| `addByPointer(p + 2);` | `p + 2`는 `&box[2]` | 5 | 17 | 12 |
| `p++;` | `p`가 `box[1]`을 가리킨다 | 5 | 17 | 12 |
| `p->qty += box[0].qty;` | 17 + 5 | 5 | 22 | 12 |

- 첫 줄은 `5 22 12`.
- 둘째 줄: `p`는 `box[1]`이므로 `p->name`은 `B`. `(p + 1)->qty`는 `box[2].qty`인 12, `(*p).qty`는 22이므로 12 - 22 = -10.
- `p->qty`와 `(*p).qty`는 같은 뜻이다.

**여기서 틀린다**: `addByValue`도 원본을 바꾼다고 보고 `box[0].qty`를 15로 쓴다. 그러면 `box[1].qty`도 32로 틀린다.
