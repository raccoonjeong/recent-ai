# Java 9부터 28까지, 10년간 바뀐 것들

Java 8 이후의 변화는 세 축으로 정리된다. 첫째, **언어가 "데이터 중심" 문법으로 재편되었다.** `var`(10)에서 시작해 switch 식(14), text blocks(15), records와 `instanceof` 패턴(16), sealed classes(17), record patterns와 switch 패턴 매칭(21), unnamed variables(22), 그리고 compact source files·`import module`·flexible constructor bodies(25)까지 정식 기능이 되었다. 둘째, **런타임이 동시성·네이티브 연동·시작 성능 쪽으로 크게 바뀌었다.** 모듈 시스템(9), virtual threads(21), FFM API(22), Leyden AOT 캐시(24~28), generational ZGC·Shenandoah, compact object headers(27 기본값)가 여기에 해당한다. 셋째, **플랫폼이 "integrity by default" 방향으로 닫히고 있다.** 내부 API 강한 캡슐화(16/17), Security Manager 영구 비활성화(24), JNI·`sun.misc.Unsafe`·final 필드 리플렉션 경고(24/26)가 그 흐름이다. 이 모든 변화는 2018년부터 적용된 6개월 릴리스 주기 위에서 preview와 incubator를 여러 차례 거쳐 단계적으로 들어왔다. LTS는 8, 11, 17, 21, 25이고, 2026년 12월 13일 기준 최신 GA는 JDK 27(2026-09-15)이다. 다음 릴리스인 JDK 28은 기능이 동결된 상태로 2027-03-09 GA가 예정되어 있으며, Valhalla value objects의 첫 preview와 Structured Concurrency 정식화를 담는다. 다음 LTS는 JDK 29(2027-09 예정)다. 같은 기간 Oracle JDK 라이선스도 BCL에서 OTN, NFTC로 세 번 바뀌어서, 어떤 JDK 빌드를 쓰느냐가 기능 못지않게 중요한 결정이 되었다.

## 6개월 주기와 2년 LTS가 변화를 잘게 쪼갰다

Java 9까지는 기능 중심의 다년 주기로 릴리스가 나왔다. 2017년 Mark Reinhold는 이를 **6개월마다 기능 릴리스, 분기마다 업데이트, 3년마다 LTS**를 내는 시간 기반 모델로 바꾸자고 제안했다 ([Reinhold 2017](https://mreinhold.org/blog/forward-faster)). 이 모델의 첫 릴리스가 JDK 10(2018-03-20), 첫 LTS가 JDK 11(2018-09-25)이다. 버전 문자열도 JEP 223(9)과 JEP 322(10)를 거쳐 `$FEATURE.$INTERIM.$UPDATE.$PATCH` 형식으로 바뀌었다 ([Oracle JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)). JDK 17 GA 당일(2021-09-14)에는 "let's ship an LTS release every two years"라는 제안이 나왔다 ([Reinhold 2021](https://mreinhold.org/blog/forward-even-faster)). Oracle 로드맵은 현재 이 정책을 따라 **8, 11, 17, 21, 25를 LTS로, Java 29(2027-09)를 다음 LTS로** 명시한다 ([Oracle Java SE Support Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)).

이 주기 때문에 큰 기능은 거의 예외 없이 preview(언어) 또는 incubator(API)로 먼저 들어온 뒤, 피드백을 받아 바뀌고 정식화된다. 그러므로 "몇 버전에 추가되었나"보다 **"몇 버전에서 final이 되었나"**를 기준으로 보는 것이 실무적으로 맞다. 반대 사례도 있다. String Templates는 21과 22에서 preview였지만 JDK 23에서 **철회**되었다 ([JEP 465](https://openjdk.org/jeps/465)).

| 버전 | GA | 구분 | 한 줄 요약 |
|---|---|---|---|
| 9 | 2017-09 | | 모듈 시스템(JPMS), JShell, `List.of`, G1 기본 GC |
| 10 | 2018-03-20 | | `var`, 시간 기반 버전 체계 |
| 11 | 2018-09-25 | **LTS** | HTTP Client 표준화, `java Hello.java`, TLS 1.3, Java EE/CORBA 제거 |
| 12–16 | 2019-03 ~ 2021-03 | | switch 식(14), text blocks(15), records·`instanceof` 패턴(16), ZGC/Shenandoah 정식(15) |
| 17 | 2021-09-14 | **LTS** | sealed classes, 내부 API 강한 캡슐화 완료, RandomGenerator |
| 18–20 | 2022-03 ~ 2023-03 | | UTF-8 기본 charset(18), `jwebserver`, Loom/Amber preview |
| 21 | 2023-09-19 | **LTS** | virtual threads, switch 패턴 매칭, record patterns, Sequenced Collections |
| 22–24 | 2024-03 ~ 2025-03 | | FFM API(22), Stream Gatherers·Class-File API·ML-KEM(24), Security Manager 비활성 |
| 25 | 2025-09-16 | **LTS** | compact source files, `import module`, Scoped Values, flexible constructors |
| 26 | 2026-03-17 | | HTTP/3, Applet API 제거, final 필드 변경 경고 |
| 27 | 2026-09-15 | 최신 GA | G1 전 환경 기본, compact object headers 기본, PQ 하이브리드 TLS |
| 28 | 2027-03-09 예정 | 기능 동결 | Value Objects preview, Structured Concurrency 정식, AOT 코드 컴파일, JSON incubator |
| 29 | 2027-09 예정 | **다음 LTS** | — |

GA 날짜의 출처는 [OpenJDK JDK Project](https://openjdk.org/projects/jdk/)와 각 릴리스 페이지다. JDK 9 GA 날짜는 공식 출처로 확인하지 못해 월 단위로만 적었다. JDK 28은 2026-12-03에 Rampdown Phase One에 들어갔고, 프로젝트 페이지에 "The overall feature set is frozen"이라고 적혀 있다 ([JDK 28](https://openjdk.org/projects/jdk/28/)).

## 언어는 레코드와 패턴 매칭을 중심으로 재설계되었다

Java 8 이후 언어 변화의 대부분은 Project Amber에서 나왔다. 흐름은 분명하다. 보일러플레이트를 줄이는 문법(`var`, text blocks)으로 시작해, **records + sealed + 패턴 매칭**을 조합한 대수적 데이터 타입 스타일로 이어졌고, 최근에는 입문 장벽을 낮추는 문법(compact source files)으로 넓어졌다.

| 기능 | JEP (final) | final 버전 | preview 경로 |
|---|---|---|---|
| Milling Project Coin (private interface 메서드, try-with-resources 개선 등) | 213 | 9 | — |
| 지역 변수 타입 추론 `var` | 286 | 10 | — |
| 람다 파라미터 `var` | 323 | 11 | — |
| switch 식 (`->`, `yield`) | 361 | 14 | 325(12), 354(13) |
| text blocks `"""` | 378 | 15 | 355(13), 368(14) |
| records | 395 | 16 | 359(14), 384(15) |
| `instanceof` 패턴 매칭 | 394 | 16 | 305(14), 375(15) |
| sealed classes | 409 | 17 | 360(15), 397(16) |
| switch 패턴 매칭 (`case null`, `when`) | 441 | 21 | 406(17) → 433(20) |
| record patterns | 440 | 21 | 405(19), 432(20) |
| unnamed variables & patterns `_` | 456 | 22 | 443(21) |
| Markdown 문서 주석 `///` | 467 | 23 | — |
| module import declarations | 511 | 25 | 476(23), 494(24) |
| compact source files & instance main | 512 | 25 | 445(21) → 495(24) |
| flexible constructor bodies | 513 | 25 | 447(22) → 492(24) |
| primitive types in patterns | — | 미정 (27에서 P5) | 455(23) → 532(27) |
| Value Objects (Valhalla) | — | 미정 (28에서 P1) | 401(28) |

표의 출처는 각 JEP와 릴리스 페이지다 ([JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm), [JEP 361](https://openjdk.org/jeps/361), [JEP 378](https://openjdk.org/jeps/378), [JEP 395](https://openjdk.org/jeps/395), [JEP 394](https://openjdk.org/jeps/394), [JEP 409](https://openjdk.org/jeps/409), [JEP 441](https://openjdk.org/jeps/441), [JEP 440](https://openjdk.org/jeps/440), [JEP 456](https://openjdk.org/jeps/456), [JDK 23](https://openjdk.org/projects/jdk/23/), [JEP 511](https://openjdk.org/jeps/511), [JEP 512](https://openjdk.org/jeps/512), [JEP 513](https://openjdk.org/jeps/513), [JEP 532](https://openjdk.org/jeps/532), [JEP 401](https://openjdk.org/jeps/401)).

### 17과 21이 대수적 데이터 타입 스타일을 완성했다

sealed(17)와 records(16)만으로는 계층 구조를 정의할 수 있을 뿐이다. 21의 record patterns와 switch 패턴 매칭이 더해지면서 그 계층을 **분해하고, exhaustive하게 검사하는** 코드를 preview 플래그 없이 쓸 수 있게 되었다. sealed 계층을 switch로 다루면 컴파일러가 모든 하위 타입을 다뤘는지 검증하므로 `default`가 필요 없다. JEP 441은 마지막 preview 대비 parenthesized pattern을 제거하고 qualified enum 상수를 case 상수로 허용했다 ([JEP 441](https://openjdk.org/jeps/441)).

```java
sealed interface Shape permits Circle, Rect {}
record Circle(double r) implements Shape {}
record Rect(double w, double h) implements Shape {}

static double area(Shape s) {
    return switch (s) {
        case Circle(double r) -> Math.PI * r * r;
        case Rect(double w, double h) when w == h -> w * w;
        case Rect(double w, double h) -> w * h;
    };   // sealed이므로 default 불필요
}
```

### 25는 "작은 Java"를 정식화했다

JDK 25에서 정식화된 JEP 512로 단일 파일 프로그램은 클래스 선언 없이 `void main()`만으로 작성할 수 있다. 콘솔 입출력용 `java.lang.IO` 클래스(`println`, `readln`)도 함께 추가되었다 ([JEP 512](https://openjdk.org/jeps/512)). 같은 릴리스에서 `import module java.base;`로 모듈의 모든 export 패키지를 한 번에 가져오는 기능(JEP 511)과, `super(...)` 호출 전에 인자 검증 같은 문장을 둘 수 있는 기능(JEP 513)도 final이 되었다 ([JDK 25](https://openjdk.org/projects/jdk/25/)). 실행 도구도 같은 방향으로 바뀌어 왔다. 11의 단일 파일 소스 실행(JEP 330)에 이어 22에서는 여러 소스 파일로 된 프로그램도 컴파일 없이 `java Prog.java`로 실행할 수 있게 되었다(JEP 458) ([JDK 22](https://openjdk.org/projects/jdk/22/)).

```java
// JDK 25: 파일 전체
void main() {
    String name = IO.readln("Name? ");
    IO.println("Hello, " + name);
}
```

### 언어 실험에는 실패 사례도 있다

Raw String Literals(JEP 326)는 JDK 12를 목표로 했다가 철회되어 text blocks로 대체되었다 ([JEP 326](https://openjdk.org/jeps/326)). String Templates(`STR."..."`)는 21(JEP 430)과 22(JEP 459)에서 preview였다가 23에서 제거되었다 ([JEP 465](https://openjdk.org/jeps/465)). 그래서 21이나 22에서 `--enable-preview`로 이 문법을 쓴 코드는 지금은 컴파일되지 않는다. preview 기능을 프로덕션 코드에 쓰지 말아야 하는 가장 분명한 근거다.

## API와 런타임은 동시성, 네이티브, 시작 성능을 다시 짰다

### 9의 모듈 시스템이 이후 10년의 기반이 되었다

JDK 9의 Project Jigsaw(JEP 200, 220, 260, 261)는 JDK 자체를 모듈로 나누었다. 이와 함께 `jlink`(JEP 282)로 컴파일과 실행 사이에 link time이라는 단계가 생겼고, 내부 API 대부분이 캡슐화되었다 ([JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)). 같은 릴리스에서 들어온 것들은 다음과 같다. **JShell**(JEP 222), **불변 컬렉션 팩토리**(`List.of`/`Set.of`/`Map.of`, JEP 269), **Compact Strings**(JEP 254), **G1 기본 GC**(JEP 248), Multi-Release JAR(JEP 238), `javac --release`(JEP 247), `VarHandle`(JEP 193), `Flow` reactive 인터페이스(JEP 266), Stack-Walking API(JEP 259) ([JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)). 이 중 내부 API 캡슐화가 이후 16·17의 강한 캡슐화와 24·26의 integrity 경고로 이어지는 출발점이다.

### 코어 라이브러리는 꾸준히 편의 API를 늘렸다

라이브러리 쪽에서는 매 릴리스 작은 API가 추가되었다. 그중 정식 표준이 된 큰 API는 다음과 같다. 11의 **HTTP Client**(`java.net.http`, JEP 321)는 9와 10의 incubator를 거쳐 표준화되었고 HTTP/2를 기본으로 쓴다 ([Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/), [OpenJDK HTTP Client](https://openjdk.org/groups/net/httpclient)). 이 클라이언트는 26에서 opt-in 방식으로 **HTTP/3**을 지원하게 되었다(JEP 517). 기본 프로토콜은 여전히 HTTP/2다 ([JEP 517](https://openjdk.org/jeps/517)). 17의 **RandomGenerator**(JEP 356)와 `HexFormat`이 추가되었다 ([JEP 356](https://openjdk.org/jeps/356), [HexFormat](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/HexFormat.html)). 21의 **Sequenced Collections**(JEP 431)는 `List`, `Deque`, `LinkedHashMap` 등에 `getFirst`/`getLast`/`reversed` 같은 순서 기반 메서드를 표준화했다 ([JEP 431](https://openjdk.org/jeps/431)). 24에서는 **Stream Gatherers**(JEP 485)로 사용자 정의 중간 연산(`windowFixed`, `scan`, `mapConcurrent` 등)을 만들 수 있게 되었고, **Class-File API**(JEP 484)가 JDK 내부의 ASM 복사본을 대체하는 표준 바이트코드 API로 정식화되었다 ([JDK 24](https://openjdk.org/projects/jdk/24/)).

작은 API 중 공식 Javadoc의 `@since`로 확인한 것들은 다음과 같다. 12에는 `String.indent`/`transform`, `Collectors.teeing`, `Files.mismatch`가 들어왔다 ([String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html), [Collectors](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/stream/Collectors.html)). 15에는 `String.formatted`/`stripIndent`, 16에는 `Stream.toList()`(수정 불가 리스트 반환)와 `mapMulti`가 들어왔다 ([Stream](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/stream/Stream.html)). 19에는 `HashMap.newHashMap(int)`과 `Locale.of()`가 추가되었다 ([JDK 19 Release Notes](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html)). 21에는 `Math.clamp`, `StringBuilder.repeat`, `splitWithDelimiters`, `HttpClient`의 `AutoCloseable` 구현이 추가되었다 ([JDK 21 Release Notes](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)). 11의 `String.isBlank`/`strip`/`lines`/`repeat`, `Files.readString`, `Predicate.not`도 널리 쓰이지만, 이번 조사에서는 2차 출처로만 확인되었다 ([Baeldung](https://www.baeldung.com/java-11-new-features)).

### Loom: virtual threads가 21에서 정식이 되었고, 나머지는 28에야 완성된다

Project Loom은 Java 서버 프로그래밍 모델을 가장 크게 바꾼 프로젝트다. **Virtual threads**는 19와 20에서 preview를 거쳐 **21에서 final**(JEP 444)이 되었다 ([JEP 444](https://openjdk.org/jeps/444)). 다만 21에서는 `synchronized` 블록 안에서 블로킹이 일어나면 virtual thread가 carrier 스레드에 고정(pinning)되는 제약이 있었다. 이 제약은 **24의 JEP 491로 사실상 해소**되었다. JEP 491은 이 변경이 "nearly all cases" of pinning을 없앤다고 설명한다 ([JEP 491](https://openjdk.org/jeps/491)). 따라서 virtual threads를 본격적으로 쓰려면 21보다 25가 실질적인 출발점이다. **Scoped Values**는 20의 incubator부터 다섯 번의 preview를 거쳐 **25에서 final**(JEP 506)이 되었다 ([JEP 506](https://openjdk.org/jeps/506)). **Structured Concurrency**는 19의 incubator 이후 preview만 일곱 번 거쳤고, 그 과정에서 API가 여러 번 바뀌었다. 25에서는 생성자가 `StructuredTaskScope.open()` 팩토리로 대체되었고, 27에서는 예외 타입 파라미터가 추가되었다. 정식화는 **JDK 28에서 "without further change"**로 예정되어 있다 ([JEP 543](https://openjdk.org/jeps/543), [JEP 533](https://openjdk.org/jeps/533)).

```java
try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {   // 21 final
    IntStream.range(0, 10_000).forEach(i -> exec.submit(() -> { Thread.sleep(1000); return i; }));
}
```

### Panama: JNI의 대체재는 22에서 나왔고, Vector API는 아직 incubator다

**Foreign Function & Memory API**(`java.lang.foreign`)는 14부터 incubator와 preview를 거쳐 **22에서 final**(JEP 454)이 되었다. 이제 JNI 없이 C 함수를 호출하고, `Arena`로 수명을 관리하는 off-heap 메모리를 다룰 수 있다 ([JEP 454](https://openjdk.org/jeps/454)). 반면 **Vector API**는 JDK 16의 첫 incubator 이후 JDK 28에서 13번째 incubator(JEP 548)에 이르렀다 ([JDK 28](https://openjdk.org/projects/jdk/28/)). 이전 JEP들은 Valhalla의 value 타입을 기다린다는 이유를 들었는데, 이번 조사에서는 이 근거를 최신 JEP 원문으로 다시 확인하지 못했다.

### GC와 시작 성능: 기본값이 계속 바뀌었다

GC 기본값의 변화는 다음과 같다. 9에서 **G1이 기본 GC**가 되었고(Java 8은 Parallel), 27에서는 메모리가 작은 머신에서도 Serial 대신 **G1을 항상 기본으로 선택**한다(JEP 523) ([Oracle JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html), [JEP 523](https://openjdk.org/jeps/523)). 저지연 GC 중 ZGC는 11에서 experimental로 들어와 15에서 product가 되었다(JEP 377). 21에서 generational 모드가 추가되었고(JEP 439), 23에서 그것이 기본이 되었으며(JEP 474), 24에서 non-generational 모드가 제거되었다(JEP 490). Shenandoah도 15에서 product가 되었고(JEP 379), 25에서 generational 모드가 정식화되었으며(JEP 521), 28에서 그것이 기본 모드가 된다(JEP 535) ([JEP 377](https://openjdk.org/jeps/377), [JEP 439](https://openjdk.org/jeps/439), [JEP 474](https://openjdk.org/jeps/474), [JDK 28](https://openjdk.org/projects/jdk/28/)). **Compact Object Headers**는 객체 헤더를 64-bit 아키텍처에서 96비트에서 64비트로 줄인다. 24에서 experimental, 25에서 product를 거쳐 **27에서 기본값**이 되었다 ([JEP 534](https://openjdk.org/jeps/534)).

시작 시간과 warmup 개선은 **Project Leyden**이 담당한다. 24의 AOT Class Loading & Linking(JEP 483)이 첫 단계다. 25에서는 `-XX:AOTCacheOutput=app.aot` 한 번으로 캐시를 만드는 ergonomics(JEP 514)와 AOT method profiling(JEP 515)이 들어왔다. 26에서는 ZGC를 포함한 모든 GC에서 AOT 객체 캐싱이 가능해졌고(JEP 516), 28에서는 트레이닝 런 중 네이티브 코드를 캐시에 저장하는 **AOT Code Compilation**(JEP 544)이 들어온다 ([JEP 483](https://openjdk.org/jeps/483), [JEP 514](https://openjdk.org/jeps/514), [JEP 516](https://openjdk.org/jeps/516), [JEP 544](https://openjdk.org/jeps/544)). 이 기능들은 대부분 코드 수정 없이 JVM 옵션만으로 효과를 얻는다는 점이 특징이다. 9의 실험적 `jaotc` AOT는 17에서 제거되었는데(JEP 410) ([JEP 410](https://openjdk.org/jeps/410)), Leyden은 같은 목표를 HotSpot 안에서 다시 접근하는 방식이다.

### 보안: TLS 1.3에서 포스트 양자 암호까지

보안 쪽에서는 11의 **TLS 1.3**(JEP 332)과 ChaCha20 등 새 알고리즘이 출발점이었다 ([Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/)). 21에서는 **KEM API**(`javax.crypto.KEM`, JEP 452)가 추가되었다 ([JEP 452](https://openjdk.org/jeps/452)). 24에서는 FIPS 203/204 기반 **ML-KEM과 ML-DSA**(JEP 496/497)가 정식으로 들어왔고, 25에서는 Key Derivation Function API(JEP 510)가 정식화되었다 ([JDK 24](https://openjdk.org/projects/jdk/24/), [JDK 25](https://openjdk.org/projects/jdk/25/)). 27에서는 **TLS 1.3 포스트 양자 하이브리드 키 교환**(JEP 527)이 들어왔다. 이 기능은 기존 `javax.net.ssl` 코드에 "by default, without change"로 적용된다 ([JEP 527](https://openjdk.org/jeps/527)). PEM 인코딩 API는 25부터 세 번 preview를 거쳐 28에서 final(JEP 542)이 될 예정이다 ([JDK 28](https://openjdk.org/projects/jdk/28/)).

### JDK 28이 보여주는 다음 방향

아직 출시되지 않은 JDK 28은 기능이 동결되었고 12개 JEP를 담는다. 가장 상징적인 것은 Valhalla의 첫 결과물인 **JEP 401 Value Objects (Preview)**다. `value` 수식어가 붙은 클래스의 인스턴스는 identity가 없고, `==`가 필드 값을 비교한다 ([JEP 401](https://openjdk.org/jeps/401)). JSON을 다루는 **Simple JSON API**도 `jdk.incubator.json` 모듈로 들어온다. sealed `JsonValue` 계층을 쓰므로 패턴 매칭과 바로 조합할 수 있다 ([JEP 540](https://openjdk.org/jeps/540)). 그 밖에 macOS/x64 포트가 제거 예정으로 deprecate된다(JEP 541) ([JEP 541](https://openjdk.org/jeps/541)). JEP 상태가 "Integrated"이더라도 GA 전에 변경될 가능성은 남아 있다. JSON API의 정확한 메서드 이름은 이번 조사에서 확인하지 못했다.

## 제거와 "integrity by default"가 업그레이드 비용을 결정한다

새 기능은 선택해서 쓰면 되지만, 제거와 기본값 변경은 업그레이드할 때 반드시 마주친다. 이 비용은 LTS 구간별로 성격이 다르다.

**8 → 11**에서 가장 큰 충격은 JDK에서 빠진 것들이다. **Java EE와 CORBA 모듈**(JAXB `java.xml.bind`, JAX-WS `java.xml.ws`, `javax.annotation`, `java.activation` 등)이 제거되었고(JEP 320), **Applet, Web Start, JavaFX**가 JDK에서 빠졌다. 런타임 구조도 바뀌었다. `rt.jar`와 `lib/ext`가 사라졌고, 앱 클래스로더는 더 이상 `URLClassLoader`가 아니다. 기본 GC는 G1로, 기본 로케일 데이터는 CLDR로 바뀌었다 ([Oracle JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)). 다만 11에서는 `--illegal-access` 기본값이 permit이었기 때문에, 내부 API 접근은 경고만 내고 넘어갔다.

**11 → 17**에서는 그 유예가 끝났다. 16의 JEP 396이 기본값을 deny로 바꾸었고, 17의 JEP 403은 `--illegal-access` 옵션 자체를 무력화했다. 그래서 17에서는 JDK 내부를 리플렉션으로 접근하는 코드가 `InaccessibleObjectException`을 던진다. 이를 피하려면 `--add-opens`를 명시해야 한다 ([JEP 396](https://openjdk.org/jeps/396), [JEP 403](https://openjdk.org/jeps/403), [Oracle JDK 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)). 이 구간에서 제거된 것은 CMS GC와 Pack200(14), Nashorn(15), RMI Activation과 Graal 기반 실험적 AOT/JIT(17)이다 ([JDK 14](https://openjdk.org/projects/jdk/14/), [JEP 372](https://openjdk.org/jeps/372), [JEP 407](https://openjdk.org/jeps/407)).

**17 → 21**에서 한국 개발 환경에 가장 큰 영향을 주는 변화는 18의 **UTF-8 기본 charset**(JEP 400)이다. charset을 명시하지 않은 `FileReader` 같은 API가 OS 로케일(한국어 Windows는 MS949) 대신 UTF-8을 쓰게 되어, 한글이 깨질 수 있다. 임시 복원 옵션으로 `-Dfile.encoding=COMPAT`가 있다 ([JEP 400](https://openjdk.org/jeps/400)). 그 밖의 변화는 다음과 같다. finalization이 deprecated for removal이 되었다(JEP 421). `Thread.stop`/`suspend`/`resume`은 20부터 `UnsupportedOperationException`을 던진다 ([JDK 20 Release Notes](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html)). 21부터는 에이전트를 동적으로 로드하면 경고가 나온다(JEP 451). Mockito처럼 런타임 attach를 쓰는 도구가 영향을 받는다 ([JEP 451](https://openjdk.org/jeps/451)). Sequenced Collections가 추가한 `reversed()`/`getFirst()`는 같은 이름의 메서드를 가진 기존 구현과 충돌할 수 있다고 JEP 431이 직접 경고한다 ([JEP 431](https://openjdk.org/jeps/431)).

**21 → 25 이후**에는 "integrity by default"가 본격화되었다. 이 단계의 패턴은 **먼저 경고하고, 나중에 기본값을 deny로 바꾸는 것**이다. Security Manager는 17에서 deprecated for removal이 되었고, **24에서 영구 비활성화**되었다(JEP 486) ([JEP 486](https://openjdk.org/jeps/486)). JNI와 FFM restricted 메서드는 24부터 경고를 내며, `--enable-native-access`로 허용할 수 있다(JEP 472) ([JEP 472](https://openjdk.org/jeps/472)). `sun.misc.Unsafe`의 메모리 접근 메서드는 23에서 deprecated for removal(JEP 471)이 되었고, 24부터 경고를 낸다(JEP 498) ([JDK 24](https://openjdk.org/projects/jdk/24/)). 26부터는 deep reflection으로 `final` 필드를 바꾸는 코드도 경고를 받는다. JEP 500은 향후 `deny`가 기본값이 될 것이라고 명시한다 ([JEP 500](https://openjdk.org/jeps/500)). 같은 구간에서 32-bit x86 포트(25)와 Applet API(26)가 제거되었다 ([JDK 25](https://openjdk.org/projects/jdk/25/), [JEP 504](https://openjdk.org/jeps/504)). native access와 final 필드 변경이 구체적으로 어느 릴리스에서 deny 기본이 될지는 공식 출처에 아직 명시되어 있지 않다. 지금 이 경고를 내는 라이브러리(직렬화, DI, mocking, JNI 래퍼 등)는 "언젠가 깨질 의존성"으로 보고 미리 관리해야 한다.

## 라이선스와 지원 기간이 버전 선택을 좌우한다

기능만큼 중요한 변화는 배포 모델이다. Java 11부터 Oracle은 GPLv2+CPE 라이선스의 OpenJDK 빌드를 따로 제공했다. JFR, JMC, AppCDS, ZGC 같은 상용 기능도 OpenJDK에 기증하면서, 두 빌드가 "essentially identical"해졌다 ([inside.java](https://inside.java/2018/09/11/oraclejdkreleases/)). 반면 Oracle JDK 자체의 라이선스는 여러 번 바뀌었다. 2019-04-16 이후 릴리스(8u211 이상, 11 전체)는 OTN 라이선스로 개인·개발 용도만 무료다. JDK 17부터는 **NFTC**로 바뀌어 상용·프로덕션 사용도 무료가 되었지만, NFTC는 **다음 LTS가 나온 뒤 1년까지만** 적용된다. 그래서 Oracle JDK 17은 17.0.13 이후, Oracle JDK 21은 21.0.13 이후 업데이트가 다시 OTN으로 넘어갔다. JDK 25는 2028-09까지 NFTC다 ([Oracle Java SE Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)). 2023년에는 전체 직원 수로 과금하는 Java SE Universal Subscription이 기존 구독을 대체했다 ([InfoWorld](https://www.infoworld.com/article/3686611/oracle-per-employee-java-pricing-causes-concern.html)).

결과적으로 장기간 무료로 쓰는 경로는 Temurin, Corretto, Azul, Microsoft, Red Hat 같은 OpenJDK 벤더 빌드가 되었다. 2026년 12월 기준 각 LTS의 지원 기간은 다음과 같다.

| LTS | Oracle Premier 종료 | Oracle Extended 종료 | Temurin | Corretto EOL |
|---|---|---|---|---|
| 8 | 2022-03 | 2030-12 | 2032-12 이상 | 2030-12 |
| 11 | 2023-09 | 2032-01 | 2032-01 이상 | 2032-01 |
| 17 | 2026-09 | 2029-09 | 2029-01 이상 | 2029-10 |
| 21 | 2028-09 | 2031-09 | 2031-09 이상 | 2030-10 |
| 25 | 2030-09 | 2033-09 | 2033-09 이상 | 2032-10 |

출처는 [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html), [Adoptium](https://adoptium.net/support/), [Corretto FAQ](https://aws.amazon.com/corretto/faqs/)다. Oracle JDK 17의 Premier 지원은 2026-09에 이미 끝났다. 생태계도 최소 버전을 올렸다. Spring Framework 6/7, Spring Boot 3/4, Jakarta EE 11은 모두 **Java 17 이상**을 요구한다. Spring Framework 7은 프로덕션에 "JDK 25 or higher"를 권장한다 ([Spring Framework Versions](https://github.com/spring-projects/spring-framework/wiki/Spring-Framework-Versions), [Jakarta EE 11](https://jakarta.ee/specifications/platform/11/)). Java 8에 머무르는 애플리케이션은 javax 기반 Spring 5.3 생태계에 묶인다.

## Conclusion

10년의 변화를 놓고 보면, Java 8 이후 업그레이드는 더 이상 "새 문법을 얻는 일"이 아니다. **플랫폼이 허용하던 우회로를 하나씩 닫는 과정에 올라타는 일**이다. 9에서 시작된 캡슐화는 17에서 강제가 되었고, 24~26에서는 JNI, `Unsafe`, final 필드 변경까지 범위가 넓어졌다. 모두 "경고 → deny 기본"이라는 같은 패턴을 따른다. 따라서 업그레이드 비용은 자기 코드보다 **의존 라이브러리가 얼마나 최신인가**에 달려 있다. 지금 경고를 내는 의존성을 정리하는 일이 다음 LTS 이전 비용을 줄이는 가장 확실한 방법이다.

목표 버전도 분명해졌다. 8이나 11에서 이전한다면 17은 이미 Oracle Premier 지원이 끝났고 Spring 7이 25를 권장하므로, **21보다 25 LTS가 합리적인 목표**다. 25는 virtual threads의 pinning 문제가 해소된 상태(24)이고, Scoped Values와 compact source가 정식이며, Leyden AOT 캐시를 쓸 수 있다. 반대로 Structured Concurrency 정식화, Valhalla value objects, JSON API처럼 Java의 다음 10년을 정의할 기능은 2027년 28과 29에 몰려 있다. 따라서 25로 이전하는 팀은 **2027-09의 JDK 29 LTS를 다음 이정표로 잡고**, 그 사이에는 preview 기능을 프로덕션 코드에 쓰지 않는 것이 좋다. String Templates가 철회된 사례가 그 이유를 보여준다.
