# Java SE 9 / 10 / 11 주요 변경사항 (Java 8 → 11 LTS)

> 출처 관련 참고: 이번 세션에서 openjdk.org (프로젝트/JEP 페이지), mail.openjdk.org, oracle.com 릴리스 노트, blogs.oracle.com 은 자동 fetch 시 HTTP 403 을 반환했다. 그래서 공식 출처는 docs.oracle.com (JDK 9 What's New, JDK 11 Migration Guide, JDK 11 Language Changes), cr.openjdk.org (Java SE 11 JSR 384 플랫폼 명세), inside.java (Oracle 팀 블로그)를 실제로 읽어 사용했다. openjdk.org/jeps/NNN URL 은 정식 참조 링크로 표기했지만, 아래 JEP 번호·제목은 fetch 한 Oracle/cr.openjdk.org 문서 기준이다. 2차 출처는 **[2차]** 로 표시했다.

## Q1. 릴리스별 핵심 기능 (언어 / 라이브러리 / JVM·GC / 도구 / 보안)

### Takeaway
- **Java 9**: 모듈 시스템(JPMS/Jigsaw)과 JDK 모듈화, JShell, 컬렉션 팩토리 메서드(`List.of` 등), Compact Strings, G1 기본 GC, jlink, Multi-Release JAR. HTTP/2 클라이언트는 incubator 로 들어왔다.
- **Java 10**: `var`(지역 변수 타입 추론, JEP 286)가 거의 유일한 언어 변경이다. 그 외에는 G1 Parallel Full GC, AppCDS, 실험적 Graal JIT, 시간 기반 버전 체계가 들어왔다.
- **Java 11 (LTS)**: HTTP Client 표준화(JEP 321), 람다 파라미터에 `var` 허용(JEP 323), 단일 파일 소스 실행(JEP 330), JFR 오픈소스화(JEP 328), ZGC·Epsilon(실험적), TLS 1.3, Java EE/CORBA 모듈 제거가 핵심이다.

### Cited Findings

#### Java SE 9

**플랫폼 / 모듈 (Project Jigsaw)**
- JEP 200 The Modular JDK, JEP 220 Modular Run-Time Images, JEP 260 Encapsulate Most Internal APIs, JEP 261 Module System — [Oracle JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- 모듈의 정의는 "a named, self-describing collection of code and data"이다. compile time 과 run time 사이에 선택적 단계인 link time(jlink)이 새로 생겼다. modular JAR 는 루트에 `module-info.class` 를 가진 JAR 이고, JMOD 포맷은 네이티브 코드와 설정 파일까지 담을 수 있다. 내부 API 대부분은 기본적으로 접근할 수 없으며 `jdeps -jdkinternals` 로 사용 여부를 점검한다. — [Oracle JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm), [JDK 11 Language Changes](https://docs.oracle.com/en/java/javase/11/language/java-language-changes.html)

**언어: JEP 213 Milling Project Coin** (5개 항목) — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm), [JDK 11 Language Changes](https://docs.oracle.com/en/java/javase/11/language/java-language-changes.html)
1. private 인스턴스 메서드에 `@SafeVarargs` 허용
2. effectively final 변수를 try-with-resources 리소스로 직접 사용
3. 추론 타입이 denotable 이면 익명 클래스에도 diamond `<>` 허용
4. `_` 를 식별자로 쓰면 컴파일 에러 (Java 8 에서는 경고)
5. private interface 메서드 지원

Oracle 문서의 try-with-resources 예제:
```java
final Resource resource1 = new Resource("resource1");
Resource resource2 = new Resource("resource2");   // effectively final
// Java SE 7/8
try (Resource r1 = resource1; Resource r2 = resource2) { ... }
// Java SE 9
try (resource1; resource2) { ... }
```

**코어 라이브러리** — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- JEP 102 Process API Updates
- JEP 193 Variable Handles: 많은 `sun.misc.Unsafe` 메서드를 대체한다 ([JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html))
- JEP 254 Compact Strings: String 이 "byte array plus an encoding-flag field"로 바뀌었다. 구현만 변경되었고 공개 API 는 그대로다.
- JEP 259 Stack-Walking API: `sun.reflect.Reflection.getCallerClass` 를 대체한다.
- JEP 264 Platform Logging API and Service
- JEP 266 More Concurrency Updates: "interoperable publish-subscribe framework"(즉 `java.util.concurrent.Flow`)와 CompletableFuture 개선
- JEP 268 XML Catalogs
- JEP 269 Convenience Factory Methods for Collections: List/Set/Map 에 불변 컬렉션 정적 팩토리가 추가되었다. 예: `Set<String> alphabet = Set.of("a", "b", "c");`
- JEP 274 Enhanced Method Handles
- JEP 277 Enhanced Deprecation (`@Deprecated(forRemoval, since)`)
- JEP 285 Spin-Wait Hints
- JEP 290 Filter Incoming Serialization Data
- JEP 255 Xerces 2.11.0 updates into JAXP
- 국제화: JEP 226 UTF-8 Properties Files, JEP 252 CLDR Locale Data Enabled by Default, JEP 267 Unicode 8.0
- 클라이언트: JEP 251 Multi-Resolution Images, JEP 262 TIFF Image I/O, JEP 263 HiDPI Graphics on Windows and Linux, JEP 272 Platform-Specific Desktop Features, JEP 283 Enable GTK 3 on Linux 등
- Nashorn: JEP 236 Parser API for Nashorn, JEP 292 일부 ECMAScript 6 기능

**HTTP/2 Client (Incubator)**
- JEP 110 HTTP/2 Client (Incubator)는 Java SE 에 속하지 않는 incubator 모듈로 제공되었다. Javadoc 의 패키지명은 `jdk.incubator.http`(모듈명 `jdk.incubator.httpclient`)이다. JDK 10 에서 갱신되었고 Java 11 의 JEP 321 로 표준화되면서 incubator API 는 제거되었다. — [JEP 110](https://openjdk.org/jeps/110), [JDK 9 Javadoc jdk.incubator.http](https://docs.oracle.com/javase%2F9%2Fdocs%2Fapi%2F%2F/jdk/incubator/http/package-summary.html), [OpenJDK HTTP Client intro](https://openjdk.org/groups/net/httpclient/intro-incubating.html) (모두 검색 결과 스니펫 기준이며 원문은 403)

**JVM / GC** — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- JEP 248 Make G1 the Default Garbage Collector (JDK 8 기본값은 Parallel GC — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html))
- JEP 158 Unified JVM Logging, JEP 271 Unified GC Logging (`-Xlog:gc`)
- JEP 165 Compiler Control, JEP 197 Segmented Code Cache, JEP 276 Dynamic Linking of Language-Defined Object Models

**도구** — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- JEP 222 jshell: The Java Shell (REPL)
- JEP 223 New Version-String Scheme
- JEP 228 Add More Diagnostic Commands
- JEP 238 Multi-Release JAR Files ("multiple, Java release-specific versions of class files to coexist in a single archive")
- JEP 245 Validate JVM Command-Line Flag Arguments
- JEP 247 Compile for Older Platform Versions (`javac --release N`)
- JEP 282 jlink: The Java Linker
- JEP 275 Modular Java Application Packaging
- Javadoc: JEP 221 Simplified Doclet API, JEP 224 HTML5 Javadoc, JEP 225 Javadoc Search

**보안** — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- JEP 219 DTLS
- JEP 229 Create PKCS12 Keystores by Default
- JEP 244 TLS ALPN Extension
- JEP 246 GHASH/RSA CPU intrinsics
- JEP 249 OCSP Stapling for TLS
- JEP 273 DRBG-Based SecureRandom
- JEP 287 SHA-3 Hash Algorithms
- JEP 288 Disable SHA-1 Certificates

#### Java SE 10 (GA 2018-03)

12개 JEP 전체 목록 — [JDK 10 GA announcement (검색 스니펫)](https://mail.openjdk.org/pipermail/announce/2018-March/000247.html), [OpenJDK JDK 10 project](https://openjdk.org/projects/jdk/10)
- **JEP 286 Local-Variable Type Inference** (`var`): 초기화 식이 있는 지역 변수 선언으로 타입 추론을 확장한다 ([JDK 11 Language Changes](https://docs.oracle.com/en/java/javase/11/language/java-language-changes.html)).
- JEP 296 Consolidate the JDK Forest into a Single Repository
- JEP 304 Garbage-Collector Interface
- JEP 307 Parallel Full GC for G1
- JEP 310 Application Class-Data Sharing (AppCDS)
- JEP 312 Thread-Local Handshakes
- JEP 313 Remove the Native-Header Generation Tool (javah): 대신 `javac -h` 를 쓴다.
- JEP 314 Additional Unicode Language-Tag Extensions
- JEP 316 Heap Allocation on Alternative Memory Devices (NV-DIMM 등)
- JEP 317 Experimental Java-Based JIT Compiler (Graal, Linux/x64, **실험적**)
- JEP 319 Root Certificates: OpenJDK `cacerts` 에 루트 CA 가 채워졌다.
- JEP 322 Time-Based Release Versioning: 버전 형식이 `$FEATURE.$INTERIM.$UPDATE.$PATCH` 가 되었다 ([Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)).

```java
var list = new ArrayList<String>();   // ArrayList<String> 으로 추론
for (var s : list) { ... }
// var x;            // 컴파일 에러: 초기화 식 필요
// var n = null;     // 컴파일 에러
```
(예제는 JEP 286 의 일반적인 용례를 직접 작성한 것으로, Oracle 문서에는 코드 예제가 없다.)

#### Java SE 11 (GA 2018-09-25, LTS)

GA 날짜와 LTS 여부 — [javaalmanac.io JDK 11](https://javaalmanac.io/jdk/11) **[2차]**

Java SE 11 플랫폼 명세(JSR 384, Final Release Spec 2018-08-30)에 포함된 기능 — [Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/)
- 언어: **JEP 323 Local-Variable Syntax for Lambda Parameters** (JDK 11 의 유일한 언어 기능)
- VM: JEP 181 Nest-Based Access Control, JEP 309 Dynamic Class-File Constants (`CONSTANT_Dynamic`)
- 라이브러리:
  - **JEP 321 HTTP Client (Standard)** → `java.net.http`
  - JEP 320 Remove the Java EE and CORBA Modules
  - JEP 327 Unicode 10
  - JEP 336 Deprecate the Pack200 API
- 보안:
  - JEP 324 Key Agreement with Curve25519 and Curve448
  - JEP 329 ChaCha20 and Poly1305 Cryptographic Algorithms
  - **JEP 332 TLS 1.3**

JDK(구현) 수준 JEP (SE 명세 밖) — [javaalmanac.io JDK 11](https://javaalmanac.io/jdk/11) **[2차]**
- JEP 318 Epsilon: A No-Op Garbage Collector (**Experimental**)
- JEP 333 ZGC: A Scalable Low-Latency Garbage Collector (**Experimental**) — "(Experimental)" 표기는 [검색 스니펫](https://www.slideshare.net/ilialapitan/jdk-11) **[2차]** 기준
- JEP 328 Flight Recorder
- JEP 330 Launch Single-File Source-Code Programs
- JEP 331 Low-Overhead Heap Profiling
- JEP 315 Improve Aarch64 Intrinsics
- JEP 335 Deprecate the Nashorn JavaScript Engine
- JEP 336 Deprecate Pack200 Tools and API
- Javadoc 의 frame 제거 (JDK-8196202, JEP 아님)

JEP 323 예제 (javaalmanac 기준):
```java
Function<String, String> hello = (var s) -> String.format("Hello %s!", s);
// 주 용도: 파라미터에 어노테이션을 붙이기 위함. 예: (@Nonnull var x, var y) -> ...
```

JEP 330 (단일 파일 실행), JEP 321 (HTTP Client) 예제는 직접 작성한 것으로, 표준 API 이름 기준이다:
```bash
java Hello.java        # javac 없이 메모리에서 컴파일 후 실행 (JEP 330)
```
```java
HttpClient client = HttpClient.newHttpClient();
HttpRequest req = HttpRequest.newBuilder(URI.create("https://example.com")).build();
HttpResponse<String> res = client.send(req, HttpResponse.BodyHandlers.ofString());
client.sendAsync(req, HttpResponse.BodyHandlers.ofString())
      .thenApply(HttpResponse::body).thenAccept(System.out::println);
```
- JDK HTTP Client 는 HTTP/1.1 과 HTTP/2 를 모두 지원한다. 기본값은 HTTP/2 이며, 서버가 지원하지 않으면 HTTP/1.1 로 다운그레이드한다. — [OpenJDK HTTP Client group](https://openjdk.org/groups/net/httpclient) (검색 스니펫)

JDK 11 신규 API (2차 출처):
- String 에 `repeat(int)`, `lines()`, `strip()`, `stripLeading()`, `stripTrailing()`, `isBlank()` 가 추가되었다. `isBlank()`/`strip()` 은 Unicode 공백을 인식하며 `trim()` 과 다르다. — [Baeldung Java 11](https://www.baeldung.com/java-11-new-features) **[2차]**, [DZone](https://dzone.com/articles/applying-new-jdk-11-string-methods) **[2차]**
- `Files.readString` / `Files.writeString`, `Optional.isEmpty()`, `Predicate.not` 이 추가되었다. — [nipafx Java 11 gems](https://nipafx.dev/java-11-gems) **[2차]**, [Baeldung](https://www.baeldung.com/java-11-new-features) **[2차]**
```java
" ".isBlank();                                   // true
"ab".repeat(3);                                  // "ababab"
"a\nb".lines().filter(Predicate.not(String::isBlank)).count();
String s = Files.readString(Path.of("a.txt"));
Optional.empty().isEmpty();                      // true
```

### Inferences
- 다음은 이번 세션에서 공식 Javadoc 으로 확인하지는 못한, 일반 지식 기반의 API 추가 목록이다. 작성자가 쓰기 전에 Javadoc(`docs.oracle.com/javase/9/docs/api`, `.../en/java/javase/11/docs/api`)으로 검증하기를 권한다.
  - **Java 9 Stream**: `takeWhile`, `dropWhile`, `Stream.ofNullable`, 3-인자 `Stream.iterate(seed, hasNext, next)`
  - **Java 9 Optional**: `ifPresentOrElse`, `or`, `stream()`
  - **Java 9 컬렉션**: `Map.ofEntries`/`Map.entry`. `List.of`/`Set.of`/`Map.of` 는 null 원소를 허용하지 않고 수정 시 `UnsupportedOperationException` 을 던진다.
  - **Java 9 기타**: `Collectors.filtering`/`flatMapping`, `ProcessHandle` (JEP 102), `InputStream.transferTo`
  - **Java 10**: `List.copyOf`/`Set.copyOf`/`Map.copyOf`, `Collectors.toUnmodifiableList/Set/Map`, 인자 없는 `Optional.orElseThrow()`. 이 중 JDK 10 에서 추가되었다는 사실과 javah 제거(→ `javac -h`)는 docs.oracle.com fetch 결과 요약에도 언급되었지만, 그 근거는 페이지 본문이 아니라 모델 응답이었다.
  - **Java 11**: `Collection.toArray(IntFunction)`, `Path.of`
  - **JDK 9 JEP (What's New 목록에 없음)**: JEP 280 Indify String Concatenation, JEP 295 Ahead-of-Time Compilation (jaotc, 실험적), JEP 243 JVMCI
- Java 9 의 incubator 모듈(`jdk.incubator.*`) 개념은 JEP 11 에서 정의되었다. Java 9~11 에는 "preview language feature"(JEP 12) 메커니즘이 아직 없었고, preview 는 Java 12(Switch Expressions)부터 시작되었다. 따라서 9~11 의 비최종 기능은 incubator(HTTP Client, 9/10) 아니면 experimental VM 기능(Graal JIT, AOT, ZGC, Epsilon)이다.

### Gaps
- openjdk.org 의 JDK 9/10/11 프로젝트 페이지와 개별 JEP 페이지가 403 이라 원문을 직접 확인하지 못했다. JDK 9 의 전체 91개 JEP 목록도 확보하지 못했다. JEP 110/280/295/243 은 What's New 에 없었다.
- oracle.com 의 10/11 릴리스 노트가 403 이었다. JDK 11 String/Files/Optional API 는 2차 출처로만 확인했다.
- JDK 9 GA 날짜(2017-09-21로 알려짐)와 JDK 10 GA 정확한 날짜(2018-03-20로 알려짐)는 공식 출처로 확인하지 못했다.

## Q2. 제거 / Deprecated 항목

### Takeaway
Java 9 에서 Java EE/CORBA 모듈, Applet, CMS 가 deprecated 되었고, Java 11 에서 Java EE/CORBA 모듈(JEP 320)과 배포 스택(Applet, Web Start)이 제거되었으며 JavaFX 는 JDK 에서 분리되었다. Nashorn(JEP 335)과 Pack200(JEP 336)은 Java 11 에서 deprecated 되었다.

### Cited Findings
- JDK 9 제거: JEP 214 (JDK 8 에서 deprecated 된 GC 조합 제거: DefNew+CMS, ParNew+SerialOld, Incremental CMS), JEP 231 (launch-time JRE version selection), JEP 240 (hprof agent), JEP 241 (jhat). JDK 9 deprecated: JEP 289 (Applet API), JEP 291 (CMS GC), Java Plug-in. — [JDK 9 What's New](https://docs.oracle.com/javase/9/whatsnew/toc.htm)
- JDK 10 제거: JEP 313 (javah). — [JDK 10 GA announcement (스니펫)](https://mail.openjdk.org/pipermail/announce/2018-March/000247.html)
- JDK 11 JEP 320 으로 제거된 모듈과 도구 — [JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html), [Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/)
  - 모듈:
    - `java.xml.ws` (JAX-WS, SAAJ)
    - `java.xml.bind` (JAXB)
    - `java.xml.ws.annotation`
    - `java.corba`
    - `java.transaction`
    - `java.activation`
    - `java.se.ee` (aggregator)
    - `jdk.xml.ws`, `jdk.xml.bind`
  - 도구:
    - CORBA: `idlj`, `orbd`, `servertool`, `tnamesrv` 제거, `rmic -idl/-iiop` 제거
    - 웹 서비스: `schemagen`, `wsgen`, `wsimport`, `xjc` 제거
  - 이 API 들은 9 에서 deprecated for removal 되었고 11 에서 제거되었다. JAXB/JAX-WS 는 Maven 에서 받아야 한다.
- JavaFX 는 더 이상 JDK 에 포함되지 않으며 openjfx.io 에서 별도로 받는다. — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)
- 배포 기술(Java plug-in, `appletviewer`, Java Control Panel, Java Web Start/`javaws`, `javapackager`)은 9 에서 deprecated, 11 에서 제거되었다. Oracle 은 JRE/Server JRE 다운로드, Auto-Update, 32-bit Windows 다운로드도 더 이상 제공하지 않는다. — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)
- JDK 11 에서 제거된 API — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html), [Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/)
  - `javax.security.auth.Policy`
  - `Runtime/System.runFinalizersOnExit(boolean)`
  - `SecurityManager.checkAwtEventQueueAccess/checkMemberAccess/checkSystemClipboardAccess/checkTopLevelWindow`
  - `Thread.destroy()`, `Thread.stop(Throwable)`
  - JVM SNMP MIB
- JDK 9/10 에서 제거된 항목 — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)
  - `sun.misc.BASE64Encoder/Decoder` (→ `java.util.Base64`)
  - `com.sun.image.codec.jpeg`
  - `native2ascii`, `jhat`, `jvisualvm`
  - JavaDB
  - `java.awt.peer` 관련
- Pack200 클래스와 인터페이스는 `forRemoval=true` 로 deprecated 되었다(JEP 336). — [Java SE 11 spec](https://cr.openjdk.org/~iris/se/11/latestSpec/)
- JEP 335 Nashorn deprecated — [javaalmanac.io](https://javaalmanac.io/jdk/11) **[2차]**. Migration Guide 에는 Nashorn 언급이 없다.
- JDK 11 GC 옵션: `-XX:+UseParNewGC` 는 deprecated 되어 효과가 없고, `-XX:+PrintGC/PrintGCDetails` 는 deprecated 되어 unified logging 으로 대체된다. `javac -source/-target 6` 은 경고를 낸다. — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)

### Inferences
- (일반 지식, 미검증) Nashorn 은 Java 15(JEP 372)에서, Pack200 은 Java 14(JEP 367)에서 실제로 제거되었다. 본 노트 범위(9~11) 밖이다.

### Gaps
- JEP 335 공식 페이지와 JDK 11 릴리스 노트를 직접 확인하지 못했다 (403).

## Q3. 릴리스 프로세스 (6개월 주기, LTS) 와 JDK 배포/라이선스

### Takeaway
2017년 9월 Mark Reinhold 가 기능 중심 릴리스를 6개월 시간 기반 릴리스로 바꾸자고 제안했고, Java 10(2018-03)부터 적용되었다. LTS 는 처음에 3년마다(6번째 릴리스마다)로 계획되어 Java 11 이 Java 8 이후 첫 LTS 가 되었다. Java 11 부터 Oracle 은 OpenJDK 빌드를 GPLv2+CPE 로 제공했고, Oracle JDK 는 상용 라이선스로 분리했다. 상용 기능(JFR, JMC, AppCDS, ZGC)은 OpenJDK 에 기증되어 두 빌드가 "essentially identical" 해졌다.

### Cited Findings
- Reinhold 의 블로그 글 "Moving Java Forward Faster" (2017-09-06)는 2년 주기가 너무 느리다고 지적했다. — [mreinhold.org](https://mreinhold.org/blog/forward-faster)
- OpenJDK discuss 메일링리스트의 제안 내용은 다음과 같다. — [OpenJDK discuss 2017-09](https://mail.openjdk.org/pipermail/discuss/2017-September/004281.html) (검색 스니펫 기준), [InfoQ](https://www.infoq.com/news/2017/09/Java6Month) **[2차]**
  - 6개월마다 feature release
  - 분기마다 update release
  - 3년마다 LTS (6번째 feature release 마다)
- 이후 2021년에 LTS 주기를 2년으로 단축하자는 제안이 나왔다 (범위 밖). — [mreinhold.org forward-even-faster](https://mreinhold.org/blog/forward-even-faster)
- JEP 322 Time-Based Release Versioning (JDK 10)과 JEP 223 (JDK 9)으로 버전 문자열 형식이 바뀌었다. 버전 파싱에는 `java.lang.Runtime.Version` 을 쓴다. — [Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)
- Oracle 팀 블로그 (2018-09-11) — [inside.java](https://inside.java/2018/09/11/oraclejdkreleases/)
  - "Starting with Java 11, Oracle will provide JDK releases under the open source GNU General Public License v2" (with the Classpath Exception). Oracle 제품/서비스 사용자를 위한 상용 라이선스도 함께 제공한다.
  - 상용 기능이던 Java Flight Recorder, Java Mission Control, Application Class-Data Sharing, ZGC 를 OpenJDK 에 기증했다.
  - "From Java 11 forward, therefore, Oracle JDK builds and OpenJDK builds will be essentially identical."
  - 남은 차이:
    - Oracle JDK 11 은 installer, branding, JRE packaging 을 유지한다. OpenJDK 빌드는 zip/tar.gz 로 배포된다.
    - `-XX:+UnlockCommercialFeatures` 는 Oracle JDK 11 에서는 경고, OpenJDK 에서는 에러를 낸다.
- 현재 Oracle 라이선스 FAQ 와 JDK 11 아카이브 페이지는 Oracle JDK 11 이 OTN License Agreement(개인·개발 용도 등) 하에 있다고 밝힌다. Oracle JDK License 는 2019-04-16 이후 릴리스부터 변경되었다. Oracle 의 OpenJDK 11 빌드는 GPLv2+CPE 를 유지한다. — [Oracle Java SE Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html), [JDK 11 archive](https://www.oracle.com/fr/java/technologies/javase/jdk11-archive-downloads.html) (모두 검색 스니펫 기준, 원문 403)

### Inferences
- 실무 관점에서 Java 11 부터는 "Oracle JDK = 기본 무료 런타임"이라는 공식이 깨졌다. 운영 환경에서는 Oracle 구독 계약을 맺거나, Adoptium(Temurin)·Amazon Corretto·Azul Zulu 등 OpenJDK 기반 배포판을 고르는 것이 일반적인 선택지가 되었다 (일반 지식, 미검증).
- (일반 지식, 미검증) 이후 Oracle 은 JDK 17 에서 NFTC(No-Fee Terms and Conditions)를 도입했지만, 이 역시 범위 밖이다.

### Gaps
- Oracle 원문 블로그(blogs.oracle.com)와 oracle.com 의 Java SE Support Roadmap 이 403 이어서, Java 11 Oracle Premier/Extended Support 종료 날짜를 확인하지 못했다.

## Q4. Java 8 → 11 마이그레이션 핵심 이슈

### Takeaway
가장 큰 이슈는 네 가지다. (1) 내부 API 강한 캡슐화(JEP 260)와 `--illegal-access` (2) 제거된 Java EE/CORBA 모듈 → 외부 의존성 추가 (3) 클래스로더·런타임 이미지 구조 변경(rt.jar 제거, AppClassLoader 가 더 이상 URLClassLoader 아님) (4) 기본 GC 변경(G1)과 GC 로깅 옵션 변경. 이 밖에 CLDR 로케일 기본값과 TLS 1.3 같은 동작 변화도 있다.

### Cited Findings
모든 항목의 출처는 [Oracle JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html) 다.

**강한 캡슐화**
- JDK 9+ 는 대부분의 내부 API 를 캡슐화한다 (JEP 260).
- JDK 11 의 `--illegal-access` 동작:
  - 기본값: illegal reflective access 를 허용하고, JVM 프로세스당 경고를 최대 1회 낸다.
  - `=warn`: 매번 경고
  - `=debug`: 스택 트레이스와 함께 경고
  - `=deny`: 차단. 문서는 이것이 "향후 릴리스의 기본값"이 될 것이라고 적고 있다.
- 우회 옵션:
  ```bash
  --add-exports java.management/sun.management=ALL-UNNAMED   # 컴파일/런타임 export
  --add-opens   java.base/java.io=ALL-UNNAMED                 # deep reflection 허용 (경고 없음)
  ```
  매니페스트 형태로는 `Add-Exports:` 를 쓸 수 있다.

**도구**
- `jdeps -jdkinternals` 로 내부 API 의존성을 찾고 대체 API 를 확인한다 (예: `sun.misc.BASE64Encoder` → `java.util.Base64`). 정적 분석이므로 리플렉션 접근은 탐지하지 못한다.
- `jdeprscan` 으로 deprecated API 사용을 점검한다.

**컴파일**
- `_` 식별자는 에러다.
- `-source/-target` 대신 `--release N` 을 쓴다 (11/10/9/8/7/6, 6 은 deprecated). 1.5 이하는 에러다.

**클래스로더 / 런타임 이미지**
- 애플리케이션 클래스로더는 더 이상 `URLClassLoader` 가 아니다.
- extension 클래스로더는 platform 클래스로더로 이름이 바뀌었다 (`ClassLoader.getPlatformClassLoader()`).
- `rt.jar`/`tools.jar` 가 없어졌고, `getSystemResource` 는 `jrt:` URL 을 반환한다.
- JDK 11 에는 별도의 JRE 이미지와 `jre/` 디렉터리가 없다.
- `lib/ext`, `java.ext.dirs`, `lib/endorsed`, `java.endorsed.dirs` 를 쓰면 JVM 이 종료된다.
- `-version:` 옵션은 에러를 낸다 (JEP 231).

**GC**
- G1 이 기본 GC 다 (8 에서는 Parallel).
- JEP 214 로 제거된 GC 조합을 쓰면 JVM 이 시작하지 않는다.
- `-XX:MaxPermSize`/`PermSize` 는 경고와 함께 무시된다.
- GC 로그는 `-Xlog:gc` 형식이라 로그 파서를 수정해야 할 수 있다.

**로케일 / 정규식**
- CLDR 이 기본 로케일 데이터라 날짜·통화 포맷 결과가 바뀔 수 있다. JDK 8 동작을 원하면 `-Djava.locale.providers=COMPAT,CLDR` 를 준다.
- 중첩 문자 클래스 부정 의미가 바뀌었다. `[^a-d&&c-f]` 는 JDK 9+ 에서 a,b,e,f 에 매치되고, JDK 8 에서는 e,f 에 매치된다.

**보안**
- TLS 1.3 이 기본 활성화되었다 (JEP 332).
- JCE unlimited policy 가 기본이다.
- PKCS12 가 기본 keystore 다.
- 일부 루트 인증서가 제거되었다.

**권장 순서**
1. JDK 11 에서 실행해 보며 경고를 확인한다.
2. 라이브러리·빌드 도구·IDE 를 업데이트한다.
3. 다시 컴파일한다.
4. `jdeps` 를 돌린다.
5. `jdeprscan` 을 돌린다.
6. `--illegal-access=warn/debug` 로 리플렉션 접근을 찾아 임시로 `--add-opens` 를 넣는다.

### Inferences
- 클래스패스(unnamed module) 기반 애플리케이션은 모듈화하지 않아도 Java 11 에서 대체로 동작한다. 실제로 깨지는 곳은 다음과 같다:
  - Java EE API 의존 (JAXB, JAX-WS, `javax.annotation`, `javax.activation`) → Maven 의존성 추가 필요
  - 내부 API 사용 라이브러리 (구버전 Lombok, Mockito/ByteBuddy, Spring, Hibernate 등) → 라이브러리 업그레이드 필요
  - 버전 문자열 파싱 코드 (`"1.8"` → `"11"`)
  - GC 옵션과 로그 파서
  - `URLClassLoader` 캐스팅 코드
- (일반 지식, 미검증) `--illegal-access` 기본값은 JDK 16(JEP 396)에서 deny 로 바뀌었고 JDK 17(JEP 403)에서 옵션 자체가 무력화되었다. 그래서 Java 11 에서 경고로 넘어가던 코드는 17 이전에 반드시 정리해야 한다.

### Gaps
- 주요 서드파티 라이브러리(Spring, Hibernate, Lombok 등)의 Java 11 지원 최소 버전은 이번 조사 범위에서 확인하지 않았다.
