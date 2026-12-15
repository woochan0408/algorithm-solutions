# 하나뿐인 카운터

- id: java-singleton-blank
- lang: java
- kind: blank
- level: 2
- topic: 싱글톤

## 문제 설명

`Counter`는 프로그램 전체에서 객체를 **하나만** 만들어 함께 쓰도록 한 클래스다(싱글톤). `getInstance()`를 몇 번 불러도 같은 객체가 돌아와야 한다. 실행 결과가 아래와 같도록 빈칸 ①, ②에 들어갈 코드를 쓰시오.

## 코드

```java
class Counter {
    private /*①*/static/*①*/ Counter instance;
    private int count = 0;

    private Counter() { }

    static Counter getInstance() {
        if (/*②*/instance == null/*②*/) {
            instance = new Counter();
        }
        return instance;
    }

    int next() { return ++count; }
}

public class Main {
    public static void main(String[] args) {
        Counter a = Counter.getInstance();
        Counter b = Counter.getInstance();

        a.next();
        a.next();
        System.out.println(b.next());
        System.out.println(a == b);
    }
}
```

## 출력

```
3
true
```

## 빈칸

① static
② instance == null | null == instance | Counter.instance == null | null == Counter.instance

## 오답

① final | public
② instance != null | true | instance == this

## 해설

싱글톤의 뼈대는 셋이다.

| 부품 | 코드 | 하는 일 |
|---|---|---|
| 자기 자신을 담는 **static** 필드 | `private static Counter instance;` | 클래스에 하나만 있는 자리에 유일한 객체를 보관한다 |
| **private** 생성자 | `private Counter() { }` | 바깥에서 `new Counter()`를 못 하게 막는다 |
| **static** 메서드 | `static Counter getInstance()` | 아직 없으면 만들고, 있으면 그것을 돌려준다 |

- ① `getInstance()`가 static 메서드이므로 그 안에서 쓰는 `instance`도 **static**이어야 한다. static이 아니면 객체가 없는 상태에서 쓸 수 없어 컴파일되지 않는다.
- ② 처음 불렸을 때만 객체를 만들어야 하므로 조건은 "아직 없다", 곧 **`instance == null`**이다.

실행을 따라가면 이렇다.

| 문장 | instance | count | 비고 |
|---|---|---|---|
| `Counter a = Counter.getInstance();` | null → 새 객체 | 0 | 처음이라 만든다 |
| `Counter b = Counter.getInstance();` | 그대로 | 0 | null이 아니므로 같은 객체를 돌려준다 |
| `a.next();` `a.next();` | | 2 | |
| `b.next()` | | 3 | a와 b가 같은 객체라 이어서 센다 → `3` |
| `a == b` | | | 같은 객체 → `true` |

**여기서 틀린다**

- ②에 `instance != null`을 쓴다. 그러면 처음에 객체를 만들지 않고 null을 돌려주어 `a.next()`에서 멈춘다.
- ②를 항상 참으로 두면 부를 때마다 새 객체가 생겨 `b.next()`가 1, `a == b`가 false가 된다.
