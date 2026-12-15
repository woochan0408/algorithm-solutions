# 인자 타입으로 고르는 메서드

- id: java-overload-pick
- lang: java
- kind: trace
- level: 1
- topic: 오버로딩

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
class Calc {
    static String f(int a) { return "I"; }
    static String f(double a) { return "D"; }
    static String f(char a) { return "C"; }
    static String f(String a) { return "S"; }
}

public class Main {
    public static void main(String[] args) {
        System.out.println(Calc.f(7) + Calc.f(7.0) + Calc.f('7') + Calc.f("7"));
        System.out.println(Calc.f(7 / 2) + Calc.f(7 / 2.0) + Calc.f('a' + 1));
        System.out.println(Calc.f("a" + 1) + Calc.f((char) 65) + Calc.f((int) 'A'));
    }
}
```

## 출력

```
IDCS
IDI
SCI
```

## 해설

이름이 같은 메서드가 여럿이면 **넘긴 값의 타입**으로 하나를 고른다. 그래서 인자마다 "이 식의 타입이 무엇인가"만 정하면 된다.

| 인자 | 식의 타입 | 고른 메서드 | 돌려준 글자 |
|---|---|---|---|
| `7` | int | `f(int)` | `I` |
| `7.0` | double | `f(double)` | `D` |
| `'7'` | char (작은따옴표) | `f(char)` | `C` |
| `"7"` | String (큰따옴표) | `f(String)` | `S` |
| `7 / 2` | int ÷ int = int (값 3) | `f(int)` | `I` |
| `7 / 2.0` | int ÷ double = double (값 3.5) | `f(double)` | `D` |
| `'a' + 1` | char + int = **int** (값 98) | `f(int)` | `I` |
| `"a" + 1` | String + int = **String** (`"a1"`) | `f(String)` | `S` |
| `(char) 65` | char (`'A'`) | `f(char)` | `C` |
| `(int) 'A'` | int (값 65) | `f(int)` | `I` |

**여기서 틀린다**

- `'a' + 1`을 char로 본다. char에 int를 더하면 char가 int로 바뀌어 계산되므로 결과는 int다.
- `"a" + 1`을 int로 본다. 문자열에 무엇을 더하든 결과는 문자열이다.
