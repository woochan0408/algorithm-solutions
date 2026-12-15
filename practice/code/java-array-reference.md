# 메서드에 넘긴 배열

- id: java-array-reference
- lang: java
- kind: trace
- level: 2
- topic: 참조와 배열

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
public class Main {
    static void change(int[] arr, int n) {
        arr[0] = 99;
        n = 99;
        arr = new int[] {7, 7, 7};
        arr[1] = 55;
    }

    public static void main(String[] args) {
        int[] a = {1, 2, 3};
        int[] b = a;
        int[] c = {1, 2, 3};
        int n = 5;

        b[2] = 30;
        change(a, n);

        System.out.println(a[0] + " " + a[1] + " " + a[2]);
        System.out.println(n);
        System.out.println((a == b) + " " + (a == c));
    }
}
```

## 출력

```
99 2 30
5
true false
```

## 해설

배열 변수에는 배열 자체가 아니라 **배열이 있는 곳(참조)**이 들어 있다. 배열을 X, Y, Z로 이름 붙여 따라간다.

| 문장 | 일어난 일 | 배열 X |
|---|---|---|
| `int[] a = {1, 2, 3};` | 배열 X를 만들고 a가 가리킨다 | 1, 2, 3 |
| `int[] b = a;` | 참조만 복사. b도 **X**를 가리킨다 | 1, 2, 3 |
| `int[] c = {1, 2, 3};` | 내용이 같은 **다른** 배열 Y | 1, 2, 3 |
| `b[2] = 30;` | b로 X를 고친다 | 1, 2, **30** |
| `change(a, n)` 시작 | `arr`에 X의 참조, 메서드의 `n`에 값 5가 복사된다 | |
| `arr[0] = 99;` | arr로 X를 고친다 | **99**, 2, 30 |
| `n = 99;` | 메서드 안의 복사본 n만 바뀐다 | |
| `arr = new int[] {7, 7, 7};` | arr이 새 배열 Z로 갈아탄다. **a는 그대로 X** | 99, 2, 30 |
| `arr[1] = 55;` | Z를 고친다. X와 관계없다 | 99, 2, 30 |

- 첫째 줄: a는 X → `99 2 30`
- 둘째 줄: main의 `n`은 건드린 적이 없다 → `5`
- 셋째 줄: `==`는 같은 배열을 가리키는지 본다. a와 b는 둘 다 X → `true`, c는 Y → `false`

**여기서 틀린다**

- `arr = new int[] {…}` 뒤의 `arr[1] = 55`가 a에도 반영된다고 본다. 새 배열을 대입한 순간 arr은 a와 다른 배열을 가리킨다.
- 내용이 같으니 `a == c`를 true로 쓴다. `==`는 내용이 아니라 같은 배열인지를 견준다.
