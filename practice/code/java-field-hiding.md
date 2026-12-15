# 같은 이름의 필드

- id: java-field-hiding
- lang: java
- kind: trace
- level: 2
- topic: 필드 숨김

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
class Parent {
    int x = 10;
    int getX() { return x; }
    int base() { return x; }
}

class Child extends Parent {
    int x = 20;
    int getX() { return x + 1; }
}

public class Main {
    public static void main(String[] args) {
        Parent p = new Child();
        Child c = (Child) p;

        System.out.println(p.x);
        System.out.println(p.getX());
        System.out.println(c.x + ((Parent) c).x);
        System.out.println(c.base());
    }
}
```

## 출력

```
10
21
30
10
```

## 해설

객체는 하나(`Child`)이고 그 안에 `x`가 **두 개** 들어 있다. 부모의 `x`(10)와 자식의 `x`(20)다. 필드는 오버라이딩되지 않고 가려질 뿐이다.

- **필드**는 변수의 **선언 타입**을 따른다.
- **메서드**는 **실제 객체**를 따른다.

| 문장 | 무엇을 보나 | 고르는 것 | 값 |
|---|---|---|---|
| `p.x` | 필드 → 선언 타입 `Parent` | 부모의 `x` | `10` |
| `p.getX()` | 메서드 → 실제 객체 `Child` | `Child.getX()` → 자식의 `x` + 1 | `21` |
| `c.x` | 필드 → 선언 타입 `Child` | 자식의 `x` | 20 |
| `((Parent) c).x` | 필드 → 형 변환한 타입 `Parent` | 부모의 `x` | 10 |
| `c.x + ((Parent) c).x` | | | 20 + 10 = `30` |
| `c.base()` | 메서드 → `Child`에 없어 `Parent.base()` | 그 안의 `x`는 **부모의 `x`** | `10` |

마지막 줄이 함정이다. `base()`는 `Parent` 클래스 안에 적힌 코드이므로 그 안의 `x`는 `Parent`의 `x`다. 메서드와 달리 필드는 "실제 객체가 자식이니 자식 것"으로 바뀌지 않는다.

**여기서 틀린다**

- `p.x`를 20으로 쓴다. 메서드처럼 실제 객체를 따른다고 본 것이다. 필드는 선언 타입 `Parent`를 따른다.
- `c.base()`를 20으로 쓴다. 부모 클래스의 메서드 안에서 읽는 필드는 부모의 필드다.
