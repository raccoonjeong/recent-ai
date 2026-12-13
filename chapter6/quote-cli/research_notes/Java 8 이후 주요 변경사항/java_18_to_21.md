# Java SE 18–21 주요 변경사항 (JEP, API, 폐기/제거, 17→21 마이그레이션)

> 수집 방법: openjdk.org 프로젝트 페이지(JDK 18/19/20/21 feature list), 개별 JEP 페이지, Oracle JDK 18–21 Release Notes를 2026-12-13에 직접 내려받아 확인함 (WebFetch가 403을 반환하여 curl로 원문을 받아 텍스트화). 별도 표기가 없으면 모두 1차(공식) 출처. 코드 예시는 JEP 본문 예시를 바탕으로 짧게 재구성한 것.

## 각 릴리스(18, 19, 20, 21)의 핵심 기능은 무엇이며, preview/incubator → final 경로는 어떻게 진행되었나?

### Takeaway
JDK 18(2022-03-22 GA)은 UTF-8 기본 charset·`jwebserver`·`@snippet`·finalization 폐기 예고가 핵심이고, JDK 19/20(2022-09-20, 2023-03-21 GA)은 Loom(virtual threads, structured concurrency, scoped values)과 Amber(record patterns, pattern matching for switch)의 preview/incubator 반복 릴리스이며, LTS인 JDK 21(2023-09-19 GA)에서 virtual threads, record patterns, pattern matching for switch, sequenced collections, generational ZGC, KEM API가 정식(final)화되었다. String Templates(21 preview)는 이후 철회(JDK 23)되었다.

### Cited Findings

#### 릴리스 일정 및 JEP 목록 (공식 feature list)
- JDK 18: GA 2022/03/22. JEP 400 UTF-8 by Default, 408 Simple Web Server, 413 Code Snippets in Java API Documentation, 416 Reimplement Core Reflection with Method Handles, 417 Vector API (Third Incubator), 418 Internet-Address Resolution SPI, 419 Foreign Function & Memory API (Second Incubator), 420 Pattern Matching for switch (Second Preview), 421 Deprecate Finalization for Removal — [openjdk.org/projects/jdk/18](https://openjdk.org/projects/jdk/18/)
- JDK 19: GA 2022/09/20. JEP 405 Record Patterns (Preview), 422 Linux/RISC-V Port, 424 Foreign Function & Memory API (Preview), 425 Virtual Threads (Preview), 426 Vector API (Fourth Incubator), 427 Pattern Matching for switch (Third Preview), 428 Structured Concurrency (Incubator) — [openjdk.org/projects/jdk/19](https://openjdk.org/projects/jdk/19/)
- JDK 20: GA 2023/03/21. JEP 429 Scoped Values (Incubator), 432 Record Patterns (Second Preview), 433 Pattern Matching for switch (Fourth Preview), 434 Foreign Function & Memory API (Second Preview), 436 Virtual Threads (Second Preview), 437 Structured Concurrency (Second Incubator), 438 Vector API (Fifth Incubator) — [openjdk.org/projects/jdk/20](https://openjdk.org/projects/jdk/20/)
- JDK 21 (LTS): GA 2023/09/19. JEP 430 String Templates (Preview), 431 Sequenced Collections, 439 Generational ZGC, 440 Record Patterns, 441 Pattern Matching for switch, 442 Foreign Function & Memory API (Third Preview), 443 Unnamed Patterns and Variables (Preview), 444 Virtual Threads, 445 Unnamed Classes and Instance Main Methods (Preview), 446 Scoped Values (Preview), 448 Vector API (Sixth Incubator), 449 Deprecate the Windows 32-bit x86 Port for Removal, 451 Prepare to Disallow the Dynamic Loading of Agents, 452 Key Encapsulation Mechanism API, 453 Structured Concurrency (Preview) — [openjdk.org/projects/jdk/21](https://openjdk.org/projects/jdk/21/)

#### Preview/Incubator → Final 추적표
| 기능 | 17 | 18 | 19 | 20 | 21 | 21 이후 |
|---|---|---|---|---|---|---|
| Pattern Matching for switch | 406 (1st preview) | 420 (2nd) | 427 (3rd) | 433 (4th) | **441 final** | — |
| Record Patterns | — | — | 405 (preview) | 432 (2nd) | **440 final** | — |
| Virtual Threads | — | — | 425 (preview) | 436 (2nd) | **444 final** | 491 pinning 해소(JDK 24) |
| Structured Concurrency | — | — | 428 (incubator) | 437 (2nd incubator) | 453 (preview) | JDK 25에서도 505 (5th preview) |
| Scoped Values | — | — | — | 429 (incubator) | 446 (preview) | 506 final (JDK 25) |
| Foreign Function & Memory API | 412 (incubator) | 419 (2nd incubator) | 424 (preview) | 434 (2nd preview) | 442 (3rd preview) | 454 final (JDK 22) |
| Vector API | 414 (2nd incubator) | 417 (3rd) | 426 (4th) | 438 (5th) | 448 (6th) | 계속 incubator |
| Unnamed Patterns & Variables | — | — | — | — | 443 (preview) | 456 final (JDK 22) |
| Unnamed Classes & Instance Main | — | — | — | — | 445 (preview) | 512 final "Compact Source Files and Instance Main Methods" (JDK 25) |
| String Templates | — | — | — | — | 430 (preview) | 459 (2nd preview, JDK 22) → 465 철회(JDK 23) |
| Generational ZGC | — | — | — | — | 439 (opt-in) | 474 기본값(JDK 23), 490 non-gen 제거 |

- 출처: Pattern Matching for switch 이력 "originally proposed by JEP 406 (JDK 17) and subsequently refined by JEPs 420 (JDK 18), 427 (JDK 19), and 433 (JDK 20)" — [JEP 441](https://openjdk.org/jeps/441)
- Record patterns "proposed as a preview feature by JEP 405 and delivered in JDK 19, and previewed a second time by JEP 432 … JDK 20" — [JEP 440](https://openjdk.org/jeps/440)
- Virtual threads "proposed as a preview feature by JEP 425 … JDK 19 … again by JEP 436 … JDK 20. This JEP proposes to finalize virtual threads in JDK 21" — [JEP 444](https://openjdk.org/jeps/444)
- Structured Concurrency "proposed by JEP 428 and delivered in JDK 19 as an incubating API. It was re-incubated by JEP 437 in JDK 20" → JDK 21에서 `java.util.concurrent`의 preview API — [JEP 453](https://openjdk.org/jeps/453)
- FFM "first previewed in JDK 19 via JEP 424, then previewed again in JDK 20 via JEP 434" → 21에서 3rd preview — [JEP 442](https://openjdk.org/jeps/442); JDK 22에서 final (Status: Closed/Delivered, Release 22) — [JEP 454](https://openjdk.org/jeps/454)
- Vector API: JEP 338 (JDK 16) → 414 (17) → 417 (18) → 426 (19) → 438 (20) → 448 (21) 계속 incubator — [JEP 448](https://openjdk.org/jeps/448)
- Unnamed Variables & Patterns final: Release 22 — [JEP 456](https://openjdk.org/jeps/456)
- Instance main methods 최종화: JEP 512 "Compact Source Files and Instance Main Methods", Release 25 — [JEP 512](https://openjdk.org/jeps/512)
- Scoped Values final: Release 25 — [JEP 506](https://openjdk.org/jeps/506); Structured Concurrency는 JDK 25에서도 5th preview — [JEP 505](https://openjdk.org/jeps/505)
- String Templates: "initially proposed to target JDK 23, but after further consideration we withdrew this feature and removed it from JDK 23" (Status: Closed / Withdrawn) — [JEP 465](https://openjdk.org/jeps/465)
- Generational ZGC 기본값화(JDK 23) — [JEP 474](https://openjdk.org/jeps/474)
- Virtual thread의 `synchronized` pinning 해소 — JEP 491 "Synchronize Virtual Threads without Pinning", Release 24 — [JEP 491](https://openjdk.org/jeps/491)

#### JDK 18 상세
- **JEP 400 UTF-8 by Default**: 표준 Java API의 기본 charset을 UTF-8로 지정(콘솔 I/O 제외). `-Dfile.encoding=COMPAT`로 JDK 17 이전 동작(OS/로케일 기반) 복원 가능; `-Dfile.encoding=UTF-8`은 no-op. 기존 플랫폼 인코딩은 `native.encoding` 시스템 프로퍼티(JDK 17 도입)로 확인 — [JEP 400](https://openjdk.org/jeps/400)
  ```java
  // JDK 18+: OS와 무관하게 UTF-8
  new FileReader("a.txt");                  // UTF-8
  System.getProperty("native.encoding");    // 예: Windows 한국어 → MS949
  ```
- **JEP 408 Simple Web Server**: 정적 파일만 제공하는 최소 HTTP 서버 CLI `jwebserver` + 작은 API(`com.sun.net.httpserver.SimpleFileServer`). 기본 loopback, 포트 8000; `-b 0.0.0.0`, `-p 9000` 옵션. 프로토타이핑/교육/테스트용, 프로덕션용 아님 — [JEP 408](https://openjdk.org/jeps/408)
  ```bash
  $ jwebserver -p 9000
  ```
- **JEP 413 Code Snippets in Java API Documentation**: JavaDoc Standard Doclet에 `@snippet` 태그 추가 — [JEP 413](https://openjdk.org/jeps/413)
  ```java
  /** {@snippet :
   *   var list = List.of(1, 2); // @highlight substring="List.of"
   * } */
  ```
- **JEP 416**: `java.lang.reflect.Method`, `Constructor`, `Field`를 method handle 위로 재구현(구현 변경, API 변경 없음) — [JEP 416](https://openjdk.org/jeps/416)
- **JEP 418 Internet-Address Resolution SPI**: `java.net.InetAddress`가 플랫폼 내장 리졸버 외 다른 리졸버를 쓸 수 있도록 SPI 정의 — [JEP 418](https://openjdk.org/jeps/418)
- **JEP 421 Deprecate Finalization for Removal**: 18에서는 기본 활성 유지; `--finalization=disabled`로 비활성 테스트 가능; JFR 이벤트 `jdk.FinalizerStatistics`로 finalizer 사용 클래스 탐지; `Runtime.runFinalization()`/`System.runFinalization()` terminally deprecate; 대안은 try-with-resources와 `Cleaner` — [JEP 421](https://openjdk.org/jeps/421)
- JDK 18 기타 API/런타임: `Charset.forName(String, Charset fallback)` 추가, `java.properties.date` 시스템 프로퍼티, `javax.security.auth.Subject::current`/`Subject::callAs` 추가(`Subject::doAs` 2개 deprecated for removal), `KeyStore::getAttributes`, cacerts가 password-less PKCS #12로 변경, Serial/Parallel/ZGC 문자열 중복제거(JEP 192) 지원, G1 최대 region 크기 32MB→512MB — [JDK 18 Release Notes](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)

#### JDK 19 상세
- **JEP 425 Virtual Threads (Preview)**, **JEP 428 Structured Concurrency (Incubator)**, **JEP 405 Record Patterns (Preview)**, **JEP 427 switch 3rd preview**, **JEP 424 FFM (Preview)**, **JEP 422 Linux/RISC-V Port** — [openjdk.org/projects/jdk/19](https://openjdk.org/projects/jdk/19/)
- 신규 API: 사전 크기 지정 팩토리 `HashMap.newHashMap(int)` 및 `LinkedHashMap`, `WeakHashMap`, `HashSet`, `LinkedHashSet`의 대응 메서드; `Locale.of()` 팩토리 추가 및 `Locale` 생성자 deprecated; Unicode 14.0; `System.out`/`System.err`용 신규 시스템 프로퍼티(`stdout.encoding`/`stderr.encoding`); 추가 Date-Time 포맷 — [JDK 19 Release Notes](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html)
  ```java
  Map<String,Integer> m = HashMap.newHashMap(100); // 100개까지 리사이즈 없음
  Locale ko = Locale.of("ko", "KR");               // new Locale(...) 대체
  ```
- 동작 변경: `java.lang.ThreadGroup` 기능 축소(degraded; 명시적 destroy 불가), "Source and Binary Incompatible Changes to java.lang.Thread", Regex `\b`가 기본적으로 ASCII만 매칭(유니코드는 `UNICODE_CHARACTER_CLASS`), `Double.toString`/`Float.toString` 결과 미세 변경, CLDR 41, macOS 기본 2D 파이프라인 Metal, CDS 아카이브 자동 생성 — [JDK 19 Release Notes](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html)

#### JDK 20 상세
- 신규 JEP는 모두 preview/incubator(429, 432, 433, 434, 436, 437, 438) — [openjdk.org/projects/jdk/20](https://openjdk.org/projects/jdk/20/)
- 비-JEP 변경: Unicode 15.0; `Thread.suspend/resume` 및 `Thread.stop`이 `UnsupportedOperationException` 던지도록 변경; javac `-source/-target/--release 7` 지원 제거; `java.net.URL` 생성자 deprecated(`URI` 사용 후 `URI::toURL()` 권장); 복합 대입 연산의 손실 형변환 javac 경고(lint); `HttpClient` 기본 keep-alive 30초; DTLS 1.0 및 TLS_ECDH 암호군 비활성; JMX Management Applets deprecated for removal; CLDR 42 — [JDK 20 Release Notes](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html)
  ```java
  URL url = URI.create("https://example.com/a").toURL(); // new URL(String) 대신
  ```

#### JDK 21 상세 (언어)
- **JEP 441 Pattern Matching for switch (final)**: case 레이블에 패턴, `case null`, guard(`when`), 패턴 switch의 exhaustiveness 요구. 2023년 마지막 preview 대비 변경: parenthesized pattern 제거, qualified enum 상수를 case 상수로 허용 — [JEP 441](https://openjdk.org/jeps/441)
- **JEP 440 Record Patterns (final)**: record 분해 + 중첩 패턴. 2nd preview 대비 enhanced for 헤더의 record pattern 지원 제거 — [JEP 440](https://openjdk.org/jeps/440)
  ```java
  sealed interface Shape permits Circle, Rect {}
  record Circle(double r) implements Shape {}
  record Rect(double w, double h) implements Shape {}

  static double area(Shape s) {
      return switch (s) {
          case Circle(double r) -> Math.PI * r * r;
          case Rect(double w, double h) when w == h -> w * w;
          case Rect(double w, double h) -> w * h;
      };   // sealed → default 불필요(exhaustive)
  }
  static String desc(Object o) {
      return switch (o) {
          case null -> "null";
          case String str -> "String " + str;
          default -> "other";
      };
  }
  ```
- **JEP 443 Unnamed Patterns and Variables (Preview)**: `_`로 쓰지 않는 패턴/변수 표시 — [JEP 443](https://openjdk.org/jeps/443)
  ```java
  if (obj instanceof Point(int x, _)) { ... }
  try { ... } catch (NumberFormatException _) { ... }
  ```
- **JEP 445 Unnamed Classes and Instance Main Methods (Preview)**: 학습자용 간소화 진입점 — [JEP 445](https://openjdk.org/jeps/445)
  ```java
  void main() { System.out.println("Hello"); }  // --enable-preview 필요(21)
  ```
- **JEP 430 String Templates (Preview)**: 템플릿 프로세서 `STR` 등 — [JEP 430](https://openjdk.org/jeps/430) (이후 JDK 23에서 철회 — [JEP 465](https://openjdk.org/jeps/465))
  ```java
  String info = STR."My name is \{name}";   // 21 preview 전용; 현재는 존재하지 않음
  ```

#### JDK 21 상세 (라이브러리/동시성)
- **JEP 444 Virtual Threads (final)**: 20 대비 변경—virtual thread는 항상 thread-local 지원(ThreadLocal 비허용 옵션 제거), `Thread.Builder`로 만든 virtual thread도 기본적으로 새 thread dump에서 관측 가능. `synchronized` 블록/메서드 안 또는 native 메서드 실행 중에는 carrier에 pinning; 빈번하고 긴 I/O를 감싸는 `synchronized`는 `ReentrantLock`으로 교체 권장, pinning 시 JFR 이벤트 발생 — [JEP 444](https://openjdk.org/jeps/444)
  ```java
  try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
      IntStream.range(0, 10_000).forEach(i -> exec.submit(() -> { Thread.sleep(1000); return i; }));
  }
  Thread.ofVirtual().start(() -> {...});
  Thread.startVirtualThread(() -> {...});
  ```
- **JEP 431 Sequenced Collections**: 새 인터페이스 `SequencedCollection`(`reversed()`, `addFirst/addLast/getFirst/getLast/removeFirst/removeLast`), `SequencedSet`, `SequencedMap`(`reversed()`, `sequencedKeySet()`, `sequencedValues()`, `sequencedEntrySet()`, `putFirst`, `putLast`, `firstEntry`, `lastEntry`, `pollFirstEntry`, `pollLastEntry`) — [JEP 431](https://openjdk.org/jeps/431)
  ```java
  List<Integer> list = new ArrayList<>(List.of(1, 2, 3));
  list.getFirst(); list.getLast(); list.reversed();   // 3,2,1 view
  LinkedHashMap<String,Integer> m = new LinkedHashMap<>();
  m.putFirst("a", 1); m.lastEntry();
  ```
- **JEP 453 Structured Concurrency (Preview)**: `java.util.concurrent.StructuredTaskScope`; 20 대비 `fork(...)`가 `Future` 대신 `Subtask` 반환 — [JEP 453](https://openjdk.org/jeps/453)
  ```java
  try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
      Supplier<String>  user  = scope.fork(() -> findUser());
      Supplier<Integer> order = scope.fork(() -> fetchOrder());
      scope.join().throwIfFailed();
      return new Response(user.get(), order.get());
  }
  ```
- **JEP 446 Scoped Values (Preview)**: thread-local보다 선호되는 불변 공유 값, 특히 virtual thread 다수 사용 시 — [JEP 446](https://openjdk.org/jeps/446)
  ```java
  static final ScopedValue<User> USER = ScopedValue.newInstance();
  ScopedValue.where(USER, u).run(() -> handle());   // 내부에서 USER.get()
  ```
- **JEP 442 FFM API (Third Preview)**: 네이티브 세그먼트 수명을 `Arena`로 일원화, 짧은 호출 최적화 linker 옵션, libffi 기반 fallback linker, `VaList` 제거 — [JEP 442](https://openjdk.org/jeps/442)
- **JEP 448 Vector API (Sixth Incubator)** — [JEP 448](https://openjdk.org/jeps/448)
- 기타 JDK 21 API: `Math.clamp()`/`StrictMath.clamp()`, `String.indexOf(int,int,int)`/`indexOf(String,int,int)`, `String`/`Pattern`의 `splitWithDelimiters()`, `StringBuilder`/`StringBuffer`의 `repeat`, Unicode Emoji 속성(`Character.isEmoji(int)`, `isEmojiPresentation(int)`, `isEmojiModifier(int)` 등), `java.net.http.HttpClient`가 `AutoCloseable`(`close()`), GB18030-2022 지원, `Runtime.exec`/`ProcessBuilder` 인자 로깅, `System.exit()`/`Runtime.exit()` 로깅 — [JDK 21 Release Notes](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)
  ```java
  int v = Math.clamp(150, 0, 100);          // 100
  new StringBuilder().repeat("ab", 3);      // "ababab"
  "a,b;c".splitWithDelimiters("[,;]", 0);   // [a, ",", b, ";", c]
  ```

#### JDK 21 상세 (JVM/GC, 보안, 도구)
- **JEP 439 Generational ZGC**: young/old 세대 분리로 할당 stall·힙 오버헤드·GC CPU 감소, 1ms 이하 pause 유지. 21에서는 opt-in: `java -XX:+UseZGC -XX:+ZGenerational`; `-XX:+UseZGC`만 쓰면 비세대 ZGC — [JEP 439](https://openjdk.org/jeps/439)
- **JEP 452 Key Encapsulation Mechanism API**: `javax.crypto.KEM`(`getInstance`, `newEncapsulator(PublicKey)` → `Encapsulator.encapsulate()` → `Encapsulated`; `newDecapsulator(PrivateKey)` → `decapsulate(byte[])` → `SecretKey`). RSA-KEM, ECIES, NIST PQC 후보 KEM 및 TLS/HPKE(RFC 9180) 활용 목표 — [JEP 452](https://openjdk.org/jeps/452)
  ```java
  KEM kem = KEM.getInstance("DHKEM");
  KEM.Encapsulated enc = kem.newEncapsulator(publicKey).encapsulate();
  SecretKey k1 = enc.key(); byte[] msg = enc.encapsulation();
  SecretKey k2 = kem.newDecapsulator(privateKey).decapsulate(msg);
  ```
- JDK 21 보안/도구 기타: HSS/LMS 서명 검증 지원, TLS 기본 DH 그룹 1024→2048-bit, 새 `jfr view` 명령, JShell에서 JDK 도구 접근, javac가 생성자에서 overridable 메서드 호출 경고(`this-escape` lint), CLDR 43 — [JDK 21 Release Notes](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)

### Inferences
- 17→21 사이 정식 언어 기능은 사실상 21의 record patterns + pattern matching for switch 두 개(18–20은 모두 preview)이므로, 21로 올리면 sealed(17) + records(16) + 패턴 매칭으로 대수적 데이터 타입 스타일 코드가 처음으로 preview 플래그 없이 가능해진다.
- 21에서 preview인 기능(string templates, unnamed classes, structured concurrency 등)은 이후 문법/API가 바뀌거나(445→512 이름 변경) 철회(430→465)되었으므로 21 기준으로 프로덕션 코드에 쓰면 안 된다.

### Gaps
- `jwebserver`의 `SimpleFileServer` API 세부 메서드와 `@snippet` 속성 전체 목록은 원문 확인하지 않음(위 `@highlight` 예시는 JEP 413 문법 기반이지만 정확한 속성 목록은 미검증).
- docs.oracle.com의 "Language Updates"/"Core Libraries" 가이드는 직접 확인하지 않음.

## 무엇이 폐기(deprecated)되거나 제거되었나?

### Takeaway
18에서 finalization이 deprecated for removal, `Thread.stop`이 terminally deprecated, Security Manager 기본 disallow가 되었고, 20에서 `Thread.stop/suspend/resume`이 실제로 `UnsupportedOperationException`을 던지게 되었으며, 21에서는 동적 에이전트 로딩 경고(JEP 451), Windows 32-bit x86 포트 폐기 예고(JEP 449), `java.lang.Compiler`·JAR Index 제거 등이 이뤄졌다.

### Cited Findings
- JDK 18 **Finalization deprecated for removal**(JEP 421): `Object.finalize()` 등 표준 API의 finalize 메서드 deprecated for removal; 향후 기본 비활성화 → 이후 제거 단계 계획 — [JEP 421](https://openjdk.org/jeps/421), [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- JDK 18 `Thread.stop` terminally deprecated ("deprecated since Java 1.2 (1998)") — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- JDK 18 `java.security.manager` 기본값 `disallow`: 커맨드라인에 `-Djava.security.manager=allow`가 없으면 `System.setSecurityManager(non-null)`이 `UnsupportedOperationException` — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- JDK 18 SHA-1로 서명된 JAR는 기본적으로 제한되어 unsigned로 취급 — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- JDK 18 제거: legacy `SocketImpl`/`DatagramSocketImpl` 구현, `impl.prefix` 시스템 프로퍼티, `UseBiasedLocking` 등 biased locking 관련 VM 옵션 obsolete, Kerberos 약한 DES/3DES/RC4 기본 목록에서 제거, JAR Index 비활성화; `Subject::doAs` 2개 deprecated for removal; `sun.misc.Unsafe` 오프셋 메서드 사용 경고 — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- JDK 19: `Locale` 생성자 deprecated(→ `Locale.of()`), `PSSParameterSpec(int)`·`PSSParameterSpec.DEFAULT`·`OAEPParameterSpec.DEFAULT` deprecated, `ThreadGroup` degraded, TLS 3DES 암호군 기본 비활성, HTTP Digest 인증에서 MD5/SHA-1 기본 비활성 — [JDK 19 RN](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html)
- JDK 20: `Thread.stop()`이 `UnsupportedOperationException`을 던지도록 변경("The ability to 'stop' a thread … has been removed"), `ThreadGroup`의 stop은 19에서 이미 변경; `Thread.suspend/resume`도 UOE; javac `--release 7` 제거; `java.net.URL` 생성자 deprecated; JMX Management Applets deprecated for removal; DTLS 1.0 비활성 — [JDK 20 RN](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html); 같은 사실이 "stop(), suspend(), and resume() — were changed in JDK 20 to throw UnsupportedOperationException for platform threads too" — [JEP 444](https://openjdk.org/jeps/444)
- JDK 21 **JEP 451 Prepare to Disallow the Dynamic Loading of Agents**: 실행 중 JVM에 에이전트를 동적 로드하면 `WARNING: A {Java,JVM TI} agent has been loaded dynamically …` 경고 출력; `-XX:+EnableDynamicAgentLoading`으로 경고 숨김; 시작 시 로드(`-javaagent`)는 경고 없음; 향후 기본 금지 예정 — [JEP 451](https://openjdk.org/jeps/451)
- JDK 21 **JEP 449**: Windows 32-bit x86 포트 deprecated for removal(빌드 구성 시 에러, 옵션으로 억제 가능); 다른 32-bit 포트는 대상 아님 — [JEP 449](https://openjdk.org/jeps/449)
- JDK 21 제거: `java.lang.Compiler` 클래스 및 `java.compiler` 시스템 프로퍼티, JAR Index 기능, `ThreadGroup.allowThreadSuspension`, `java.io.File` canonical path cache, `javax.management.remote.rmi.RMIIIOPServerImpl`, G1 Hot Card Cache, `-XX:+EnableWaitForParallelLoad`, ContentSigner API 및 jarsigner `-altsigner`/`-altsignerpath` — [JDK 21 RN](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)
- JDK 21 폐기/경고: GTK2 deprecated for removal, `com.sun.nio.file.SensitivityWatchEventModifier` deprecated, `java.locale.providers`에 `COMPAT`/`JRE` 지정 시 경고(JDK 8 레거시 로케일 데이터 향후 제거), JMX Subject Delegation 및 `JMXConnector.getMBeanServerConnection(Subject)` deprecated for removal, javac가 암묵적 annotation processing 사용 시 안내 메시지 출력(빠르면 JDK 22에서 기본 비활성 가능) — [JDK 21 RN](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)

### Inferences
- `Thread.stop`은 "1.2 deprecated → 18 terminally deprecated → 20 UOE"의 3단계를 밟았으며, 이는 finalization(18 deprecate) 및 동적 에이전트(21 경고)와 함께 "integrity by default" 방향의 일관된 흐름으로 보인다(JEP 451은 "integrity by default"를 명시).

### Gaps
- finalization이 실제로 기본 비활성화/제거된 릴리스는 18–21 범위 밖이며 확인하지 않음.
- Security Manager 영구 비활성화(JDK 24, JEP 486으로 알려짐)는 범위 밖이라 원문 검증하지 않음.

## JDK 17 → 21 마이그레이션 시 주요 고려사항은?

### Takeaway
가장 영향이 큰 것은 (1) 기본 charset UTF-8 전환(특히 Windows/한국어 MS949 환경), (2) `Thread.stop/suspend/resume`의 UOE, (3) 동적 에이전트 로딩 경고(Mockito/ByteBuddy 등), (4) Security Manager 기본 disallow, (5) javac 소스 호환성 변경(세미콜론, annotation processing, `--release 7` 제거), (6) virtual thread 도입 시 `synchronized` pinning과 ThreadLocal 사용 패턴, (7) Locale/CLDR·URL·`Double.toString` 같은 미세한 동작 변화이다.

### Cited Findings
- 기본 charset: JEP 400은 "widespread compatibility impact" 가능성을 인정하고 `-Dfile.encoding=COMPAT`로 이전 동작 복원 가능; 확인용 `java -XshowSettings:properties -version 2>&1 | grep file.encoding` — [JEP 400](https://openjdk.org/jeps/400). 18 RN에 "file.encoding System Property Has an Incorrect Value on Windows" known issue, 21 RN에 "Clarification of the Default Charset Initialization with file.encoding" — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html), [JDK 21 RN](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)
- `PrintStream`, `PrintWriter`, `OutputStreamWriter`의 charset 없는 `OutputStream` 생성자 동작 관련 변경 항목이 18 RN에 있음 — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- `Thread.stop()` 호출 코드는 20부터 UOE — [JDK 20 RN](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html)
- 동적 에이전트: 21부터 경고, `-XX:+EnableDynamicAgentLoading` 필요 — [JEP 451](https://openjdk.org/jeps/451)
- Security Manager: `-Djava.security.manager=allow` 필요 (18~) — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- javac: 21에서 import 사이 여분 세미콜론(`import java.util.Map;;`)이 에러("extraneous semicolon"), 암묵적 annotation processing 안내 메시지, `this-escape` 경고 — [JDK 21 RN](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html); 20에서 `--release 7` 제거 및 복합 대입 손실 변환 경고 — [JDK 20 RN](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html)
- 리플렉션: JEP 416 재구현으로 "highly implementation-specific and undocumented" 동작에 의존한 코드는 영향 가능 — [JDK 18 RN](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html)
- 동작 변화: Regex `\b` ASCII 기본, `Double.toString`/`Float.toString` 결과 미세 차이, `InetAddress`가 모호한 IPv4 리터럴 거부, CLDR 41(19)/42(20)/43(21) 업그레이드에 따른 로케일 포맷 변화, `IdentityHashMap` remove/replace가 identity 사용, `BigDecimal.movePointLeft/Right(0)` 동작 복원, `HttpClient` keep-alive 30초 — [JDK 19 RN](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html), [JDK 20 RN](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html), [JDK 21 RN](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html)
- 보안 기본값 강화: SHA-1 서명 JAR 제한(18), 3DES TLS 암호군 제거·기본 키 크기 확대(19), DTLS 1.0/TLS_ECDH 비활성(20), TLS DH 그룹 2048-bit(21) — 각 릴리스 RN ([18](https://www.oracle.com/java/technologies/javase/18-relnote-issues.html), [19](https://www.oracle.com/java/technologies/javase/19-relnote-issues.html), [20](https://www.oracle.com/java/technologies/javase/20-relnote-issues.html), [21](https://www.oracle.com/java/technologies/javase/21-relnote-issues.html))
- Virtual thread 도입 시: 긴 I/O를 감싸는 빈번한 `synchronized`는 `ReentrantLock`으로 교체 권장, pinning JFR 이벤트로 진단; 풀링하지 말고 태스크당 생성(`newVirtualThreadPerTaskExecutor`) — [JEP 444](https://openjdk.org/jeps/444). (JDK 24의 JEP 491로 `synchronized` pinning은 해소 — [JEP 491](https://openjdk.org/jeps/491))
- GC: Generational ZGC를 쓰려면 21에서는 `-XX:+ZGenerational` 명시 필요 — [JEP 439](https://openjdk.org/jeps/439)
- Sequenced Collections 도입으로 `List`, `Deque`, `LinkedHashSet`, `SortedSet`, `LinkedHashMap`, `SortedMap` 등에 새 기본 메서드(`getFirst`, `reversed` 등)가 추가되어, 같은 이름의 메서드를 정의한 기존 서브클래스/구현과 충돌 가능성이 있음 — JEP 431 "Risks and Assumptions": "Introducing new methods high in the inheritance hierarchy runs the risk of clashes over obvious method names such as reversed() and getFirst(). Of particular concern are the covariant overrides of the reversed() method on List and Deque. These are source and binary incompatible …" — [JEP 431](https://openjdk.org/jeps/431)

### Inferences
- 한국어 Windows 환경(기본 MS949)에서 charset을 명시하지 않고 파일/스트림을 읽던 코드는 17→21 업그레이드 시 한글 깨짐이 발생할 수 있으므로, 명시적 `StandardCharsets` 지정 또는 임시로 `-Dfile.encoding=COMPAT`가 필요하다(JEP 400 기반 추론).
- 테스트에서 Mockito inline mock maker 등 런타임 attach를 쓰는 도구는 21에서 경고를 보게 되므로 `-javaagent` 사전 로딩 또는 `-XX:+EnableDynamicAgentLoading` 설정이 필요하다(JEP 451 기반 추론, 특정 도구 동작은 미검증).

### Gaps
- Oracle 공식 "JDK Migration Guide"(docs.oracle.com/en/java/javase/21/migrate/)는 이번에 직접 열람하지 못함.
- 서드파티 프레임워크(Spring, Hibernate 등)의 21 지원 버전은 범위 밖으로 조사하지 않음.
