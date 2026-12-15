# 결제 수단마다 다른 수수료

- id: java-interface-poly
- lang: java
- kind: trace
- level: 2
- topic: 인터페이스와 추상 클래스

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
interface Pay {
    int fee(int price);
}

abstract class Card implements Pay {
    String name;
    Card(String name) { this.name = name; }
    abstract int rate();
    public int fee(int price) { return price * rate() / 100; }
    String show(int price) { return name + ":" + fee(price); }
}

class Credit extends Card {
    Credit() { super("C"); }
    int rate() { return 3; }
}

class Debit extends Card {
    Debit() { super("D"); }
    int rate() { return 1; }
    public int fee(int price) { return super.fee(price) + 10; }
}

class Cash implements Pay {
    public int fee(int price) { return 0; }
}

public class Main {
    public static void main(String[] args) {
        Pay[] list = { new Credit(), new Debit(), new Cash() };
        for (Pay p : list) {
            System.out.println(p.fee(1000));
        }
        Card c = new Debit();
        System.out.println(c.show(500));
    }
}
```

## 출력

```
30
20
0
D:15
```

## 해설

`Pay` 타입 배열에 서로 다른 객체 셋이 들어 있다. `p.fee(1000)`은 같은 문장이지만 **실제 객체의 `fee`**가 실행된다.

| 실제 객체 | 실행되는 `fee` | 그 안의 `rate()` | 계산 | 출력 |
|---|---|---|---|---|
| `Credit` | `Card.fee` (Credit에 없어서 부모 것) | `Credit.rate()` = 3 | 1000 × 3 / 100 | `30` |
| `Debit` | `Debit.fee` → `super.fee(1000)` + 10 | `Debit.rate()` = 1 | 1000 × 1 / 100 + 10 | `20` |
| `Cash` | `Cash.fee` | | 0 | `0` |

`Card.fee` 안의 `rate()`는 추상 메서드다. 몸통은 자식이 채웠으므로 객체가 `Credit`이면 3, `Debit`이면 1이 나온다.

마지막 줄 `c.show(500)`:

| 단계 | 실행 | 값 |
|---|---|---|
| `show`는 `Card`에만 있다 | `name + ":" + fee(500)` | |
| `name` | 생성자 `super("D")`가 넣은 값 | `D` |
| `fee(500)` | 객체가 `Debit`이므로 **`Debit.fee`** | |
| `super.fee(500)` | `Card.fee` → 500 × 1 / 100 | 5 |
| `+ 10` | | 15 |

→ `D:15`

**여기서 틀린다**

- `show` 안의 `fee(price)`를 같은 클래스 `Card`의 `fee`로만 계산해 `D:5`로 쓴다. 부모 메서드 안에서 불러도 오버라이딩된 자식의 `fee`가 실행된다.
- `Debit`의 수수료에서 `+ 10`만 보고 `super.fee`를 빠뜨리거나, 반대로 `+ 10`을 빠뜨린다.
