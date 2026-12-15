# 문자열이 같다는 것

- id: java-string-equals
- lang: java
- kind: trace
- level: 1
- topic: String 비교

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
public class Main {
    public static void main(String[] args) {
        String a = "java";
        String b = "java";
        String c = new String("java");

        System.out.println((a == b) + " " + (a == c));
        System.out.println(a.equals(c) + " " + c.equals(b));
        System.out.println(a.length() + " " + a.charAt(1) + " " + a.substring(1, 3));
    }
}
```

## 출력

```
true false
true true
4 a av
```

## 해설

- `==`는 두 변수가 **같은 객체**를 가리키는지 본다.
- `equals`는 **글자 내용**이 같은지 본다.

| 식 | 따지는 것 | 결과 |
|---|---|---|
| `a == b` | 같은 리터럴 `"java"`는 한 객체를 함께 쓴다 | `true` |
| `a == c` | `new String(…)`은 새 객체를 따로 만든다 | `false` |
| `a.equals(c)` | 내용이 둘 다 `java` | `true` |
| `c.equals(b)` | 내용이 둘 다 `java` | `true` |

셋째 줄은 문자열 메서드다. 위치는 0부터 센다.

| 위치 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 글자 | j | a | v | a |

| 식 | 뜻 | 결과 |
|---|---|---|
| `a.length()` | 글자 수 | `4` |
| `a.charAt(1)` | 1번 위치의 글자 | `a` |
| `a.substring(1, 3)` | 1번부터 **3번 앞까지**(1, 2번) | `av` |

**여기서 틀린다**

- 내용이 같으니 `a == c`도 true로 쓴다. `new`로 만든 문자열은 다른 객체다.
- `substring(1, 3)`을 1번부터 3번까지 세 글자(`ava`)로 쓴다. 끝 위치의 글자는 들어가지 않는다.
