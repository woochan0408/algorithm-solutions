# 예외가 지나간 자리

- id: java-try-finally
- lang: java
- kind: trace
- level: 2
- topic: 예외 처리

## 문제 설명

다음 Java 프로그램을 실행했을 때 화면에 출력되는 내용을 쓰시오.

## 코드

```java
public class Main {
    static int divide(int a, int b) {
        try {
            System.out.print("T");
            int r = a / b;
            System.out.print("R");
            return r;
        } catch (ArithmeticException e) {
            System.out.print("C");
            return -1;
        } finally {
            System.out.print("F");
        }
    }

    public static void main(String[] args) {
        System.out.println(" " + divide(8, 2));
        System.out.println(" " + divide(8, 0));

        int[] arr = new int[2];
        try {
            arr[2] = 1;
            System.out.print("X");
        } catch (ArithmeticException e) {
            System.out.print("A");
        } catch (ArrayIndexOutOfBoundsException e) {
            System.out.print("I");
        } finally {
            System.out.print("F");
        }
        System.out.println("E");
    }
}
```

## 출력

```
TRF 4
TCF -1
IFE
```

## 해설

규칙은 셋이다.

1. try 안에서 예외가 나면 **그 줄 아래의 try 문장은 건너뛴다.**
2. 예외의 종류와 맞는 catch **하나만** 실행한다.
3. finally는 예외가 나든 안 나든, `return`을 만나도 **반드시 실행**한다.

**`divide(8, 2)`** — 예외 없음

| 실행한 줄 | 출력 |
|---|---|
| `print("T")` | `T` |
| `r = 8 / 2` → 4 | |
| `print("R")` | `R` |
| `return r` → 돌아가기 전에 finally | `F` |
| main의 `println(" " + 4)` | ` 4` |

`divide`가 끝나야 `" " + divide(8, 2)`가 완성되므로 `TRF`가 먼저 찍히고 그 뒤에 ` 4`가 붙는다 → `TRF 4`

**`divide(8, 0)`** — 0으로 나눔

| 실행한 줄 | 출력 |
|---|---|
| `print("T")` | `T` |
| `r = 8 / 0` → ArithmeticException. `print("R")`와 `return r`은 건너뛴다 | |
| catch의 `print("C")` | `C` |
| `return -1` → 돌아가기 전에 finally | `F` |
| main의 `println(" " + -1)` | ` -1` |

→ `TCF -1`

**main의 try** — `arr`의 칸은 0, 1번뿐이다

| 실행한 줄 | 출력 |
|---|---|
| `arr[2] = 1` → ArrayIndexOutOfBoundsException. `print("X")`는 건너뛴다 | |
| 첫 catch(ArithmeticException)는 종류가 달라 지나친다 | |
| 둘째 catch의 `print("I")` | `I` |
| finally | `F` |
| try 문 다음 줄 `println("E")` | `E` |

→ `IFE`

**여기서 틀린다**

- `return`을 만났으니 finally를 건너뛴다고 본다. finally는 return 직전에 실행된다.
- 예외가 난 뒤에도 `R`이나 `X`를 찍는다. 예외가 난 줄 아래는 실행되지 않는다.
- 값(` 4`)을 `TRF`보다 먼저 쓴다. 메서드 안의 출력이 먼저다.
