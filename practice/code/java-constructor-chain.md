# 생성자가 불리는 순서

- id: java-constructor-chain
- lang: java
- kind: trace
- level: 2
- topic: 생성자 호출 순서

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
class Base {
    Base() {
        this(1);
        System.out.print("A");
    }

    Base(int n) {
        System.out.print("B" + n);
    }
}

class Derived extends Base {
    Derived() {
        this(5);
        System.out.print("C");
    }

    Derived(int n) {
        System.out.print("D" + n);
    }

    Derived(String s) {
        super(9);
        System.out.print(s);
    }
}

public class Main {
    public static void main(String[] args) {
        new Derived();
        System.out.println();
        new Derived("E");
        System.out.println();
    }
}
```

## 출력

```
B1AD5C
B9E
```

## 해설

규칙은 셋이다.

1. 생성자의 첫 줄이 `this(…)`면 같은 클래스의 다른 생성자를 먼저 실행한다.
2. 첫 줄이 `super(…)`면 부모의 그 생성자를 먼저 실행한다.
3. 첫 줄에 둘 다 없으면 컴파일러가 **`super()`를 넣는다**(부모의 기본 생성자).

어느 경우든 불린 생성자가 끝난 뒤에야 자기 몸통의 나머지를 실행한다.

**`new Derived()`**

| 순서 | 들어간 생성자 | 첫 줄 | 출력 |
|---|---|---|---|
| 1 | `Derived()` | `this(5)` → `Derived(int)`로 | |
| 2 | `Derived(int n)`, n = 5 | 적힌 것이 없다 → 숨은 `super()` → `Base()`로 | |
| 3 | `Base()` | `this(1)` → `Base(int)`로 | |
| 4 | `Base(int n)`, n = 1 | (부모가 `Object`라 출력 없음) | `B1` |
| 5 | `Base()`로 돌아옴 | | `A` |
| 6 | `Derived(int)`로 돌아옴 | | `D5` |
| 7 | `Derived()`로 돌아옴 | | `C` |

첫째 줄은 `B1AD5C`다.

**`new Derived("E")`**

| 순서 | 들어간 생성자 | 첫 줄 | 출력 |
|---|---|---|---|
| 1 | `Derived(String s)` | `super(9)` → `Base(int)`로 | |
| 2 | `Base(int n)`, n = 9 | | `B9` |
| 3 | `Derived(String)`로 돌아옴 | | `E` |

`super(9)`로 `Base(int)`를 직접 골랐으므로 `Base()`는 거치지 않는다. `A`가 찍히지 않는다.

**여기서 틀린다**

- `Derived(int n)`에 `super`가 안 보인다고 부모 생성자를 건너뛴다. 숨은 `super()`가 있어서 `Base()`가 먼저 돈다.
- 적힌 순서대로 `C`부터 쓴다. 출력문은 `this(…)`·`super(…)`가 모두 끝난 뒤에 실행된다.
