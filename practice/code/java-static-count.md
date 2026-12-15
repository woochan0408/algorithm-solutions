# 함께 쓰는 번호표

- id: java-static-count
- lang: java
- kind: trace
- level: 1
- topic: static 필드

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
class Ticket {
    static int total = 0;
    int no;

    Ticket() {
        total++;
        no = total * 10;
    }
}

public class Main {
    public static void main(String[] args) {
        Ticket a = new Ticket();
        Ticket b = new Ticket();
        Ticket c = new Ticket();

        a.no += 5;
        b.total += 100;

        System.out.println(a.no + " " + b.no + " " + c.no);
        System.out.println(a.total + " " + Ticket.total);
    }
}
```

## 출력

```
15 20 30
103 103
```

## 해설

`static`이 붙은 `total`은 클래스에 **하나만** 있고 모든 객체가 함께 쓴다. `no`는 객체마다 따로 있다.

| 문장 | total (하나) | a.no | b.no | c.no |
|---|---|---|---|---|
| `new Ticket()` → a | 1 | 10 | | |
| `new Ticket()` → b | 2 | 10 | 20 | |
| `new Ticket()` → c | 3 | 10 | 20 | 30 |
| `a.no += 5;` | 3 | **15** | 20 | 30 |
| `b.total += 100;` | **103** | 15 | 20 | 30 |

- 첫째 줄: `a.no`, `b.no`, `c.no` → `15 20 30`
- 둘째 줄: `a.total`과 `Ticket.total`은 같은 변수다 → `103 103`

`b.total`처럼 객체 이름으로 써도 `Ticket.total`과 똑같은 하나의 변수를 가리킨다. `b`에만 100이 더해지는 것이 아니다.

**여기서 틀린다**

- `b.total += 100`을 b만의 값으로 보고 `a.total`을 3으로 쓴다. static 필드는 어느 객체로 고쳐도 모두에게 보인다.
- `a.no += 5`가 `b.no`, `c.no`에도 더해진다고 본다. 인스턴스 필드는 객체마다 따로다.
