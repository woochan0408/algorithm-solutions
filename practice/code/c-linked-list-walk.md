# 연결 리스트의 연결 바꾸기

- id: c-linked-list-walk
- lang: c
- kind: trace
- level: 3
- topic: 연결 리스트

## 문제 설명

다음 C 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```c
#include <stdio.h>

struct Node {
    int val;
    struct Node *next;
};

int main(void) {
    struct Node d = {40, NULL};
    struct Node c = {30, &d};
    struct Node b = {20, &c};
    struct Node a = {10, &b};
    struct Node *head = &a, *p;
    int sum = 0;

    b.next = b.next->next;
    d.next = &c;
    c.next = NULL;
    head->next->val += 5;

    for (p = head; p != NULL; p = p->next) {
        sum += p->val;
        printf("%d ", p->val);
    }
    printf("%d\n", sum);
    return 0;
}
```

## 출력

```
10 25 40 30 105
```

## 해설

노드를 상자로, `next`를 화살표로 그려 놓고 문장마다 화살표 하나씩만 고친다.

| 문장 | 바뀐 화살표 | 리스트의 모양 |
|---|---|---|
| 처음 | | a(10) → b(20) → c(30) → d(40) → NULL |
| `b.next = b.next->next;` | b의 화살표가 c의 다음인 d로 간다 | a → b → d, 그리고 c → d |
| `d.next = &c;` | d의 화살표가 c로 간다 | a → b → d → c → d … (잠깐 고리가 생긴다) |
| `c.next = NULL;` | c가 끝이 된다 | a → b → d → c → NULL |
| `head->next->val += 5;` | 화살표는 그대로. `head->next`는 b | b의 값이 25 |

`head`에서 출발해 화살표를 따라가면 10, 25, 40, 30 순서로 찍히고, 합계는 10 + 25 + 40 + 30 = 105다. 반복문 안에서는 값 뒤에 빈칸 하나를, 마지막에는 합계와 줄바꿈을 찍으므로 한 줄에 다섯 수가 나온다.

- `b.next->next`의 오른쪽은 **바꾸기 전**의 값으로 읽는다. 그때 `b.next`는 c이고, c의 `next`는 d다.
- 변수를 선언한 순서(d, c, b, a)는 출력 순서와 관계없다. 순서는 화살표가 정한다.

**여기서 틀린다**: c와 d의 순서가 바뀐 것을 놓쳐 `10 25 30 40 105`로 쓰거나, c가 리스트에서 빠졌다고 보고 `10 25 40 75`로 쓴다. `d.next = &c;`가 c를 d 뒤에 다시 붙인다.
