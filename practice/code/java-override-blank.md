# 부모 메서드 불러 쓰기

- id: java-override-blank
- lang: java
- kind: blank
- level: 1
- topic: 상속과 오버라이딩

## 문제 설명

`Dog`는 `Animal`을 상속하고 `sound()`를 다시 정의한다. 실행 결과가 아래와 같도록 빈칸 ①, ②에 들어갈 코드를 쓰시오.

## 코드

```java
class Animal {
    String sound() { return "..."; }
}

class Dog /*①*/extends/*①*/ Animal {
    String sound() { return /*②*/super.sound()/*②*/ + "멍"; }
}

public class Main {
    public static void main(String[] args) {
        Animal a = new Dog();
        System.out.println(a.sound());
    }
}
```

## 출력

```
...멍
```

## 빈칸

① extends
② super.sound()

## 오답

① implements
② this.sound() | sound() | Animal.sound()

## 해설

- ① 클래스가 클래스를 물려받을 때는 `extends`다. `implements`는 인터페이스를 구현할 때 쓴다.
- ② 부모의 메서드를 부르려면 `super.`를 붙인다. `sound()`나 `this.sound()`로 쓰면 자기 자신을 다시 부르는 재귀가 되어 끝나지 않는다.

`a`의 선언 타입은 `Animal`이지만 실제 객체는 `Dog`이므로 `Dog`의 `sound()`가 실행된다(동적 바인딩). 그 안에서 부모의 `"..."`을 받아 `"멍"`을 붙인다.
