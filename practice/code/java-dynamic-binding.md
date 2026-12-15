# 부모 타입으로 부른 메서드

- id: java-dynamic-binding
- lang: java
- kind: trace
- level: 2
- topic: 동적 바인딩

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
class Shape {
    int size() { return 1; }
    int area() { return size() * 10; }
}

class Square extends Shape {
    int size() { return 4; }
    int half() { return size() / 2; }
}

public class Main {
    public static void main(String[] args) {
        Shape a = new Shape();
        Shape b = new Square();
        Square c = new Square();

        System.out.println(a.area());
        System.out.println(b.area());
        System.out.println(b.size() + c.half());
    }
}
```

## 출력

```
10
40
6
```

## 해설

어느 메서드가 실행되는지는 변수의 선언 타입이 아니라 **`new`로 만든 실제 객체**가 정한다.

| 문장 | 실제 객체 | 실행되는 메서드 | 값 |
|---|---|---|---|
| `a.area()` | `Shape` | `Shape.area()` → 그 안의 `size()`는 `Shape.size()` = 1 | 1 × 10 = `10` |
| `b.area()` | `Square` | `area()`는 `Square`에 없어 `Shape.area()` → 그 안의 `size()`는 **`Square.size()`** = 4 | 4 × 10 = `40` |
| `b.size()` | `Square` | `Square.size()` | 4 |
| `c.half()` | `Square` | `Square.half()` → `size()` = 4 | 4 / 2 = 2 |
| `b.size() + c.half()` | | | 4 + 2 = `6` |

둘째 줄이 핵심이다. `area()`의 코드는 부모 클래스에 적혀 있지만, 그 안에서 부른 `size()`는 `this.size()`이고 `this`는 `Square` 객체다. 그래서 자식이 다시 정의한 `size()`가 실행된다.

**여기서 틀린다**

- `b`의 선언 타입이 `Shape`라는 것만 보고 `b.area()`를 10으로 쓴다. 오버라이딩된 메서드는 부모의 메서드 안에서 불러도 자식 것이 실행된다.
- `b.half()`는 쓸 수 없다. 선언 타입 `Shape`에 `half()`가 없어 컴파일되지 않는다. 그래서 `half()`는 `Square` 타입 변수 `c`로 불렀다.
