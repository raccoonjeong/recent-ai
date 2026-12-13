# Java SE 22 and later (through December 2026): major JEPs and changes

> Research date: 2026-12-13. Primary sources: OpenJDK project pages (`https://openjdk.org/projects/jdk/NN/`) and JEP pages (`https://openjdk.org/jeps/NNN`), fetched directly. The JEP list for each release below comes from each release's official feature table. Code examples are short sketches based on the APIs and syntax described in the cited JEPs. They are illustrative and were not compiled.
>
> Notation: **P** = preview, **I** = incubator, **E** = experimental, **F** = final/standard.

## 1. Release status and headline features of each release (22 → 28)

### Takeaway
As of 2026-12-13, JDK 22 (2024-03-19), 23 (2024-09-17), 24 (2025-03-18), 25 LTS (2025-09-16), 26 (2026-03-17) and 27 (2026-09-15) have all reached GA. JDK 28 entered Rampdown Phase One on 2026-12-03 with its feature set frozen, and GA is scheduled for 2027-03-09. JDK 28 is notable because it includes the first Valhalla preview (JEP 401 Value Objects), final Structured Concurrency, AOT code compilation and an incubating JSON API.

### Cited Findings

**Release schedule / status (all from the official project pages)**
- JDK 22: JSR 397; GA 2024/03/19 — [JDK 22](https://openjdk.org/projects/jdk/22/)
- JDK 23: JSR 398; GA 2024/09/17 — [JDK 23](https://openjdk.org/projects/jdk/23/)
- JDK 24: JSR 399; GA 2025/03/18 — [JDK 24](https://openjdk.org/projects/jdk/24/)
- JDK 25: JSR 400; GA 2025/09/16. The page says it "will be a long-term support (LTS) release from most vendors" — [JDK 25](https://openjdk.org/projects/jdk/25/)
- JDK 26: JSR 401; GA 2026/03/17 — [JDK 26](https://openjdk.org/projects/jdk/26/)
- JDK 27: JSR 402; GA 2026/09/15 (last update 2026/9/15) — [JDK 27](https://openjdk.org/projects/jdk/27/)
- JDK 28 (**not yet released**): JSR 403. The page says it "is in Rampdown Phase One. The overall feature set is frozen. No further JEPs will be targeted to this release." The schedule is RDP1 2026/12/03, RDP2 2027/01/14, RC phase 2027/02/04, RC build 2027/02/16 and **GA 2027/03/09** — [JDK 28](https://openjdk.org/projects/jdk/28/)

---

### JDK 22 (GA 2024-03-19) — 12 JEPs — [source](https://openjdk.org/projects/jdk/22/)
| JEP | Title | Status |
|---|---|---|
| 423 | Region Pinning for G1 | F (JVM/GC) |
| 447 | Statements before super(...) | P1 |
| 454 | Foreign Function & Memory API | **F** |
| 456 | Unnamed Variables & Patterns | **F** |
| 457 | Class-File API | P1 |
| 458 | Launch Multi-File Source-Code Programs | **F** (tool) |
| 459 | String Templates | P2 (later withdrawn) |
| 460 | Vector API | I7 |
| 461 | Stream Gatherers | P1 |
| 462 | Structured Concurrency | P2 |
| 463 | Implicitly Declared Classes and Instance Main Methods | P2 |
| 464 | Scoped Values | P2 |

Examples (JDK 22 final features):
```java
// JEP 456: Unnamed variables & patterns (_)
try { Integer.parseInt(s); } catch (NumberFormatException _) { /* ignore */ }
for (var _ : list) count++;
if (obj instanceof Point(int x, _)) { ... }
switch (shape) { case Circle _, Square _ -> "round-or-square"; default -> "other"; }

// JEP 454: FFM API (java.lang.foreign) - calling C strlen without JNI
Linker linker = Linker.nativeLinker();
MethodHandle strlen = linker.downcallHandle(
    linker.defaultLookup().find("strlen").orElseThrow(),
    FunctionDescriptor.of(ValueLayout.JAVA_LONG, ValueLayout.ADDRESS));
try (Arena arena = Arena.ofConfined()) {
    MemorySegment str = arena.allocateFrom("Hello");
    long len = (long) strlen.invokeExact(str);   // 5
}
```
```bash
# JEP 458: run a program made of several source files without compiling first
java Prog.java      # other .java files Prog references are compiled on demand
```

### JDK 23 (GA 2024-09-17) — 12 JEPs — [source](https://openjdk.org/projects/jdk/23/)
| JEP | Title | Status |
|---|---|---|
| 455 | Primitive Types in Patterns, instanceof, and switch | P1 |
| 466 | Class-File API | P2 |
| 467 | Markdown Documentation Comments | **F** (javadoc `///`) |
| 469 | Vector API | I8 |
| 471 | Deprecate the Memory-Access Methods in sun.misc.Unsafe for Removal | F (deprecation) |
| 473 | Stream Gatherers | P2 |
| 474 | ZGC: Generational Mode by Default | F |
| 476 | Module Import Declarations | P1 |
| 477 | Implicitly Declared Classes and Instance Main Methods | P3 |
| 480 | Structured Concurrency | P3 |
| 481 | Scoped Values | P3 |
| 482 | Flexible Constructor Bodies (renamed from "Statements before super") | P2 |

- **String Templates were withdrawn.** JEP 465 (String Templates, third preview, proposed for finalization) is now titled "String Templates (Preview Removed)": "This feature was initially proposed to target JDK 23, but after further consideration we withdrew this feature and removed it from JDK 23." It had been a preview in JDK 21 (JEP 430) and JDK 22 (JEP 459) — [JEP 465](https://openjdk.org/jeps/465)

```java
/// JEP 467: Markdown in doc comments
/// Returns the **sum** of `a` and `b`.
/// - see [Math#addExact(int,int)]
int add(int a, int b) { return a + b; }
```

### JDK 24 (GA 2025-03-18) — 24 JEPs — [source](https://openjdk.org/projects/jdk/24/)
| JEP | Title | Status |
|---|---|---|
| 404 | Generational Shenandoah | E |
| 450 | Compact Object Headers | E |
| 472 | Prepare to Restrict the Use of JNI | F (warnings) |
| 475 | Late Barrier Expansion for G1 | F |
| 478 | Key Derivation Function API | P1 |
| 479 | Remove the Windows 32-bit x86 Port | removal |
| 483 | Ahead-of-Time Class Loading & Linking (Leyden) | **F** |
| 484 | Class-File API | **F** |
| 485 | Stream Gatherers | **F** |
| 486 | Permanently Disable the Security Manager | F |
| 487 | Scoped Values | P4 |
| 488 | Primitive Types in Patterns, instanceof, and switch | P2 |
| 489 | Vector API | I9 |
| 490 | ZGC: Remove the Non-Generational Mode | removal |
| 491 | Synchronize Virtual Threads without Pinning | **F** |
| 492 | Flexible Constructor Bodies | P3 |
| 493 | Linking Run-Time Images without JMODs | F |
| 494 | Module Import Declarations | P2 |
| 495 | Simple Source Files and Instance Main Methods | P4 |
| 496 | Quantum-Resistant Module-Lattice-Based Key Encapsulation Mechanism (ML-KEM) | **F** |
| 497 | Quantum-Resistant Module-Lattice-Based Digital Signature Algorithm (ML-DSA) | **F** |
| 498 | Warn upon Use of Memory-Access Methods in sun.misc.Unsafe | F (warnings) |
| 499 | Structured Concurrency | P4 |
| 501 | Deprecate the 32-bit x86 Port for Removal | deprecation |

- JEP 491: "arranging for virtual threads that block in [synchronized] constructs to release their underlying platform threads ... This will eliminate nearly all cases of virtual threads being pinned to platform threads" — [JEP 491](https://openjdk.org/jeps/491)
- JEP 483 is a three-step AOT cache workflow: `java -XX:AOTMode=record -XX:AOTConfiguration=app.aotconf -cp app.jar com.example.App`, then `java -XX:AOTMode=create -XX:AOTConfiguration=app.aotconf -XX:AOTCache=app.aot -cp app.jar`, then run with `-XX:AOTCache=app.aot` — [JEP 483](https://openjdk.org/jeps/483)

```java
// JEP 485: Stream Gatherers (java.util.stream.Gatherers)
List<List<Integer>> windows = Stream.of(1,2,3,4,5)
    .gather(Gatherers.windowFixed(2)).toList();      // [[1,2],[3,4],[5]]
// other built-ins: windowSliding, fold, scan, mapConcurrent

// JEP 484: Class-File API (java.lang.classfile) - replaces internal ASM copy
ClassModel cm = ClassFile.of().parse(bytes);
for (MethodModel m : cm.methods()) System.out.println(m.methodName());

// JEP 496: ML-KEM (FIPS 203)
KeyPairGenerator g = KeyPairGenerator.getInstance("ML-KEM");
KeyPair kp = g.generateKeyPair();
// JEP 497: ML-DSA (FIPS 204): Signature.getInstance("ML-DSA")
```

### JDK 25 LTS (GA 2025-09-16) — 18 JEPs — [source](https://openjdk.org/projects/jdk/25/)
| JEP | Title | Status |
|---|---|---|
| 470 | PEM Encodings of Cryptographic Objects | P1 |
| 502 | Stable Values | P1 |
| 503 | Remove the 32-bit x86 Port | removal |
| 505 | Structured Concurrency | P5 (API redesign) |
| 506 | Scoped Values | **F** |
| 507 | Primitive Types in Patterns, instanceof, and switch | P3 |
| 508 | Vector API | I10 |
| 509 | JFR CPU-Time Profiling | E |
| 510 | Key Derivation Function API | **F** |
| 511 | Module Import Declarations | **F** |
| 512 | Compact Source Files and Instance Main Methods | **F** |
| 513 | Flexible Constructor Bodies | **F** |
| 514 | Ahead-of-Time Command-Line Ergonomics | F |
| 515 | Ahead-of-Time Method Profiling | F |
| 518 | JFR Cooperative Sampling | F |
| 519 | Compact Object Headers | **F** (product, opt-in) |
| 520 | JFR Method Timing & Tracing | F |
| 521 | Generational Shenandoah | **F** (product) |

- JEP 512 adds the `java.lang.IO` class with `print(Object)`, `println(Object)`, `println()`, `readln(String)` and `readln()`. "A beginner can now write Hello, World! as: `void main() { IO.println("Hello, World!"); }`" — [JEP 512](https://openjdk.org/jeps/512)
- JEP 514 makes AOT cache creation a single step: `java -XX:AOTCacheOutput=app.aot -cp app.jar com.example.App` — [JEP 514](https://openjdk.org/jeps/514)
- JEP 505 replaced the public constructors of `StructuredTaskScope` with static factory methods, such as `StructuredTaskScope.open()` — [JEP 543 history](https://openjdk.org/jeps/543), [JEP 505](https://openjdk.org/jeps/505)

```java
// JEP 512 (compact source file, entire file):
void main() {
    String name = IO.readln("Name? ");
    IO.println("Hello, " + name);
}

// JEP 511: import every exported package of a module
import module java.base;      // List, Map, Stream, Path, ... all available

// JEP 513: statements before super(...)/this(...)
class PositiveInt extends Num {
    PositiveInt(long v) {
        if (v <= 0) throw new IllegalArgumentException("non-positive");  // before super
        super(v);
    }
}

// JEP 506: Scoped Values (final)
static final ScopedValue<User> USER = ScopedValue.newInstance();
ScopedValue.where(USER, currentUser).run(() -> handle());   // inside: USER.get()

// JEP 505 (preview in 25): Structured Concurrency
try (var scope = StructuredTaskScope.open()) {
    Subtask<String> user  = scope.fork(() -> findUser());
    Subtask<Integer> order = scope.fork(() -> fetchOrder());
    scope.join();                       // propagates failure, cancels siblings
    return new Response(user.get(), order.get());
}
```

### JDK 26 (GA 2026-03-17) — 10 JEPs — [source](https://openjdk.org/projects/jdk/26/)
| JEP | Title | Status |
|---|---|---|
| 500 | Prepare to Make Final Mean Final | F (warnings) |
| 504 | Remove the Applet API | removal |
| 516 | Ahead-of-Time Object Caching with Any GC | F |
| 517 | HTTP/3 for the HTTP Client API | **F** |
| 522 | G1 GC: Improve Throughput by Reducing Synchronization | F |
| 524 | PEM Encodings of Cryptographic Objects | P2 |
| 525 | Structured Concurrency | P6 |
| 526 | Lazy Constants (renamed from Stable Values) | P2 |
| 529 | Vector API | I11 |
| 530 | Primitive Types in Patterns, instanceof, and switch | P4 |

- JEP 517: the HTTP Client supports HTTP/3 as opt-in. It does "not change the default protocol version from HTTP/2 to HTTP/3", and it is not a goal to provide a QUIC API — [JEP 517](https://openjdk.org/jeps/517)
- JEP 516 makes the Leyden AOT cache work "with any garbage collector, including ... ZGC" by loading cached objects from a GC-neutral format — [JEP 516](https://openjdk.org/jeps/516)
- JEP 504 removes the Applet API, which was deprecated for removal in JDK 17 — [JEP 504](https://openjdk.org/jeps/504)
- JEP 526 renamed `StableValue` to `LazyConstant`. It removed `orElseSet`, `setOrThrow` and `trySet`, moved lazy list/map factories into `java.util.List`/`java.util.Map`, and disallows `null` as a computed value — [JEP 526](https://openjdk.org/jeps/526)

```java
// JEP 517: opt in to HTTP/3
HttpClient client = HttpClient.newBuilder().version(HttpClient.Version.HTTP_3).build();

// JEP 526 (preview): Lazy constant
private final LazyConstant<Logger> logger =
    LazyConstant.of(() -> Logger.create(OrderController.class));
void submitOrder() { logger.get().info("order started"); }
```

### JDK 27 (GA 2026-09-15) — 9 JEPs — [source](https://openjdk.org/projects/jdk/27/)
| JEP | Title | Status |
|---|---|---|
| 523 | Make G1 the Default Garbage Collector in All Environments | F |
| 527 | Post-Quantum Hybrid Key Exchange for TLS 1.3 | **F** |
| 531 | Lazy Constants | P3 |
| 532 | Primitive Types in Patterns, instanceof, and switch | P5 |
| 533 | Structured Concurrency | P7 |
| 534 | Compact Object Headers by Default | **F** |
| 536 | JFR In-Process Data Redaction | F |
| 537 | Vector API | I12 |
| 538 | PEM Encodings of Cryptographic Objects | P3 |

- JEP 523: "Make ... G1 ... the default collector in all environments, rather than just server environments." Before this, the JVM picked Serial GC on small machines — [JEP 523](https://openjdk.org/jeps/523)
- JEP 534: compact headers shrink object headers "from 96 bits down to 64 bits on 64-bit architectures". The path was E in 24 (JEP 450), then product in 25 (JEP 519), then default in 27. The old layout is not removed yet — [JEP 534](https://openjdk.org/jeps/534)
- JEP 527: hybrid PQ key exchange for TLS 1.3. "Applications that use the javax.net.ssl APIs will benefit ... by default, without change to existing code" — [JEP 527](https://openjdk.org/jeps/527)
- JEP 536: JFR redacts command-line arguments, environment variables and system properties before the data leaves the process — [JEP 536](https://openjdk.org/jeps/536)
- JEP 533 adds a third type parameter `R_X` to `StructuredTaskScope`/`Joiner` for the exception type that `join()` throws, plus a new static `open` method — [JEP 533](https://openjdk.org/jeps/533)
- JEP 538 makes `PEM` an ordinary class instead of a record and renames `DEREncodable` to `BinaryEncodable` — [JEP 538](https://openjdk.org/jeps/538)

### JDK 28 (planned GA 2027-03-09; RDP1, feature set frozen) — 12 JEPs — [source](https://openjdk.org/projects/jdk/28/)
| JEP | Title | Status |
|---|---|---|
| 401 | Value Objects (Valhalla) | **P1** |
| 535 | Shenandoah GC: Generational Mode by Default | F |
| 539 | Strict Field Initialization in the JVM | P1 (VM) |
| 540 | Simple JSON API | I1 (`jdk.incubator.json`) |
| 541 | Deprecate the macOS/x64 Port for Removal | deprecation |
| 542 | PEM Encodings of Cryptographic Objects | **F** |
| 543 | Structured Concurrency | **F** |
| 544 | Ahead-of-Time Code Compilation (Leyden) | F |
| 545 | Faster Startup and Warmup with ZGC | F |
| 546 | Adaptive Heap Sizing for ZGC | F |
| 547 | Lazy Constants | P4 |
| 548 | Vector API | I13 |

- JEP 401 introduces value classes with the `value` modifier. Their instances are immutable and have no identity, so `==` compares field values. Value classes only behave this way when preview features are enabled. JEP status: Integrated, Release 28 — [JEP 401](https://openjdk.org/jeps/401)
- JEP 543: "We here propose to finalize Structured Concurrency in JDK 28, without further change" from the JDK 27 shape — [JEP 543](https://openjdk.org/jeps/543)
- JEP 544 compiles application code to native code during a training run and stores it in the AOT cache. If the workload changes in production, the JIT regenerates code — [JEP 544](https://openjdk.org/jeps/544)
- JEP 540 adds `jdk.incubator.json` with a sealed `JsonValue` and six subtypes: `JsonString`, `JsonNumber`, `JsonBoolean`, `JsonNull`, `JsonObject`, `JsonArray`. Because the hierarchy is sealed, exhaustive `switch` needs no default. It supersedes JEP 198 — [JEP 540](https://openjdk.org/jeps/540)
- JEP 541 explains that Oracle engineers "will thus stop maintaining the macOS/x64 port as of JDK 27" — [JEP 541](https://openjdk.org/jeps/541)

```java
// JEP 401 (preview in 28; needs --enable-preview)
value record Point(int x, int y) {}
new Point(1, 2) == new Point(1, 2)   // true: compared by state, no identity

// JEP 540 (incubator; --add-modules jdk.incubator.json). Shape is approximate
JsonValue v = Json.parse(text);
switch (v) { case JsonObject o -> ...; case JsonArray a -> ...; /* ... */ }
```

### Inferences
- From 26 onward, releases have fewer JEPs (10, 9, 12). Most of them are performance/runtime work (Leyden AOT, GC defaults, headers) and long-running previews. Until 28, very little new language syntax was finalized after 25.
- JDK 28 is likely the most important non-LTS release since 25 for library authors, because it brings the Valhalla preview, final Structured Concurrency and the JSON incubator. It has not shipped yet. JEP statuses are "Integrated" or "Completed", and changes before GA are rare but possible.

### Gaps
- I did not fetch the Oracle JDK release notes, so this section has no non-JEP changes for 26/27 (for example individual API additions, CA certificate changes or removed flags).
- I did not verify the exact class and method names of the JEP 540 JSON API (`Json.parse` and similar). The example above is a sketch.

## 2. Preview → final path of each feature

### Takeaway
Most of the Amber/Loom features that were preview in 21–24 became final in 22, 24 or 25. Structured Concurrency took the longest: incubator in 19, then seven previews, and final in 28. Primitive patterns, lazy constants, the Vector API and PEM were still not final as of JDK 27.

### Cited Findings
| Feature | Path (JEP / JDK) | Final in |
|---|---|---|
| FFM API | ... → 454 (22 F) | **22** — [JDK22](https://openjdk.org/projects/jdk/22/) |
| Unnamed variables & patterns | 443 (21 P) → 456 (22 F) | **22** |
| Multi-file source launch | 458 (22 F) | **22** |
| String Templates | 430 (21 P) → 459 (22 P2) → 465 (23, **withdrawn**) | never — [JEP 465](https://openjdk.org/jeps/465) |
| Markdown doc comments | 467 (23 F) | **23** |
| Class-File API | 457 (22 P) → 466 (23 P2) → 484 (24 F) | **24** |
| Stream Gatherers | 461 (22 P) → 473 (23 P2) → 485 (24 F) | **24** |
| Virtual threads w/o pinning on `synchronized` | 491 (24) | **24** |
| ML-KEM / ML-DSA | 496 / 497 (24 F) | **24** |
| AOT class loading & linking | 483 (24) → 514/515 (25) → 516 (26) → 544 AOT code (28) | stepwise |
| Scoped Values | 429 (20 I) → 446 (21 P) → 464 (22) → 481 (23) → 487 (24) → 506 (25 F) | **25** — [JEP 506](https://openjdk.org/jeps/506) |
| Module import declarations | 476 (23 P) → 494 (24 P2) → 511 (25 F) | **25** — [JEP 511](https://openjdk.org/jeps/511) |
| Compact source files & instance main | 445 (21) → 463 (22) → 477 (23) → 495 (24) → 512 (25 F) | **25** — [JEP 512](https://openjdk.org/jeps/512) |
| Flexible constructor bodies | 447 (22 P) → 482 (23) → 492 (24) → 513 (25 F) | **25** — [JEP 513](https://openjdk.org/jeps/513) |
| Key Derivation Function API | 478 (24 P) → 510 (25 F) | **25** |
| Compact object headers | 450 (24 E) → 519 (25 product) → 534 (27 default) | **25 / default 27** — [JEP 534](https://openjdk.org/jeps/534) |
| Generational Shenandoah | 404 (24 E) → 521 (25 product) → 535 (28 default mode) | **25** |
| Generational ZGC | 439 (21) → 474 (23 default) → 490 (24 non-gen removed) | 21/23 |
| HTTP/3 client | 517 (26 F) | **26** |
| PEM encodings | 470 (25 P) → 524 (26 P2) → 538 (27 P3) → 542 (28 F) | **28 (planned)** — [JEP 538](https://openjdk.org/jeps/538) |
| Structured Concurrency | 428 (19 I) → 437 (20 I) → 453 (21 P) → 462 (22) → 480 (23) → 499 (24) → 505 (25) → 525 (26) → 533 (27) → 543 (28 F) | **28 (planned)** — [JEP 543](https://openjdk.org/jeps/543) |
| Primitive types in patterns | 455 (23) → 488 (24) → 507 (25) → 530 (26, changed) → 532 (27 P5, unchanged) | not final through 27 — [JEP 532](https://openjdk.org/jeps/532) |
| Stable Values → Lazy Constants | 502 (25 P) → 526 (26 P2, renamed) → 531 (27 P3) → 547 (28 P4) | not final — [JEP 531](https://openjdk.org/jeps/531) |
| Vector API | 338 (16) … 460/469/489/508/529/537 (I7–I12) → 548 (28 I13) | still incubating — [JEP 537](https://openjdk.org/jeps/537) |
| Valhalla value objects | 401 (28 P1) + 539 (28 VM P1) | preview only — [JEP 401](https://openjdk.org/jeps/401) |

- JEP 530 (JDK 26) changed primitive patterns in two ways: it enhanced the definition of "unconditional exactness" and applied tighter dominance checks in `switch`. JEP 532 (27) re-previewed "without change" — [JEP 532](https://openjdk.org/jeps/532)

### Inferences
- A JDK 25 LTS user has every language feature from 21–25 as final except primitive patterns. Structured Concurrency, lazy constants, PEM and the Vector API still require `--enable-preview` or `--add-modules jdk.incubator.vector` in 25.
- The Vector API has been held in incubation for a long time because it waits on Valhalla value types (that was the stated rationale in earlier JEPs; I did not re-read it in this session). Valhalla's first preview arriving in 28 is a prerequisite for the Vector API to move forward.

### Gaps
- I did not confirm from primary sources the exact rationale text for keeping the Vector API in incubation for 27/28 (the JEP 537 history only says "re-incubate ... with no change to the API").

## 3. Deprecations, removals and integrity-by-default restrictions (22–28)

### Takeaway
"Integrity by default" is the main migration theme. Restrictions are rolled out in stages: first warnings, then a default of deny. The current stages are: JNI/FFM native access warns (24), `sun.misc.Unsafe` memory access is deprecated (23) and warns (24), the Security Manager is permanently disabled (24), and deep-reflective mutation of final fields warns (26). There were also port and API removals: Windows x86-32 (24), all x86-32 (25), Applet API (26), and macOS/x64 deprecated (28).

### Cited Findings
- **JEP 471 (23)** deprecated the memory-access methods in `sun.misc.Unsafe` for removal. **JEP 498 (24)** issues a warning on first use. The replacements are `VarHandle` (JDK 9) and the FFM API `MemorySegment` (22) — [JDK 23](https://openjdk.org/projects/jdk/23/), [JDK 24](https://openjdk.org/projects/jdk/24/)
- **JEP 472 (24) Prepare to Restrict the Use of JNI**: the JVM warns when JNI code loads or FFM restricted methods are used, unless native access is enabled with `--enable-native-access=ALL-UNNAMED` or `=M1,M2`. A new `--illegal-native-access=allow|warn|deny` option is modeled on `--illegal-access` — [JEP 472](https://openjdk.org/jeps/472)
- **JEP 486 (24) Permanently Disable the Security Manager**: it was deprecated for removal in Java 17 (JEP 411). The spec is revised "so that developers cannot enable it" — [JEP 486](https://openjdk.org/jeps/486)
- **JEP 500 (26) Prepare to Make Final Mean Final**: issues "warnings about uses of deep reflection to mutate final fields". To opt in, use `--enable-final-field-mutation=ALL-UNNAMED` or `=M1,M2`. A new `--illegal-final-field-mutation=allow|warn|debug|deny` option exists, and `deny` "will become the default in" a future release (it makes `Field::set` throw `IllegalAccessException`) — [JEP 500](https://openjdk.org/jeps/500)
- Ports: **JEP 479 (24)** removed Windows 32-bit x86. **JEP 501 (24)** deprecated the 32-bit x86 port for removal. **JEP 503 (25)** removed the 32-bit x86 port. **JEP 541 (28)** deprecates macOS/x64 for removal — [JDK 24](https://openjdk.org/projects/jdk/24/), [JDK 25](https://openjdk.org/projects/jdk/25/), [JEP 541](https://openjdk.org/jeps/541)
- **JEP 490 (24)** removed ZGC's non-generational mode — [JDK 24](https://openjdk.org/projects/jdk/24/)
- **JEP 504 (26)** removed the Applet API (`java.applet`). It was deprecated in JDK 9 and deprecated for removal in JDK 17 — [JEP 504](https://openjdk.org/jeps/504)
- **JEP 465**: the String Templates preview was removed in JDK 23, so code that used `STR."..."` with `--enable-preview` on 21/22 no longer compiles — [JEP 465](https://openjdk.org/jeps/465)
- **JEP 523 (27)**: when no GC is specified, the JVM now always picks G1, including on small machines where it used to choose Serial — [JEP 523](https://openjdk.org/jeps/523)

### Inferences
- Libraries that use `sun.misc.Unsafe`, JNI (including JNA and similar wrappers) or reflection that writes to `final` fields (common in serialization, DI and mocking frameworks) will produce warnings on 24–27. They will likely fail in future releases once `deny` becomes the default. Users of these libraries should upgrade them.

### Gaps
- I found no primary source giving a specific release in which `deny` becomes the default for native access or for final-field mutation.

## 4. Migration concerns from 21 LTS to 25 LTS (and beyond)

### Takeaway
Moving from 21 to 25 is mostly additive at the language level. The real risks are runtime and security changes: the Security Manager is gone, there are new warnings for JNI, `Unsafe` and final-field reflection, 32-bit x86 is no longer supported, String Templates code must be rewritten, and GC and object-header defaults have changed. The JDK 25 project page links an official list of every JEP since 21.

### Cited Findings
- The JDK 25 page links a "complete list of the JEPs integrated since the previous LTS release, JDK 21" — [JDK 25](https://openjdk.org/projects/jdk/25/)
- Applications that call `System.setSecurityManager` or start with `-Djava.security.manager` can no longer enable it on 24+ — [JEP 486](https://openjdk.org/jeps/486)
- Native access warnings appear on 24+ (fix: `--enable-native-access=...`) — [JEP 472](https://openjdk.org/jeps/472). `Unsafe` memory-access warnings appear on 24+ — [JDK 24](https://openjdk.org/projects/jdk/24/)
- No 32-bit x86 builds exist in 25 — [JDK 25](https://openjdk.org/projects/jdk/25/)
- Code that used String Templates as a preview on 21 must be rewritten — [JEP 465](https://openjdk.org/jeps/465)
- Preview APIs changed shape between releases. Structured Concurrency moved to `StructuredTaskScope.open()` factories in 25, and `StableValue` was renamed to `LazyConstant` in 26. Code compiled with `--enable-preview` on one release needs to be reworked for the next — [JEP 543](https://openjdk.org/jeps/543), [JEP 526](https://openjdk.org/jeps/526)
- Gains available without code changes: virtual threads no longer pin on `synchronized` (JEP 491), the Leyden AOT cache (`-XX:AOTCacheOutput`, JEP 514), opt-in compact object headers in 25 (JEP 519), and generational ZGC by default (JEP 474) — [JEP 491](https://openjdk.org/jeps/491), [JEP 514](https://openjdk.org/jeps/514), [JDK 25](https://openjdk.org/projects/jdk/25/)
- Moving beyond 25: 26 adds final-field mutation warnings (JEP 500) and removes the Applet API (JEP 504). 27 makes G1 the default everywhere (JEP 523) and compact object headers the default (JEP 534) — [JEP 500](https://openjdk.org/jeps/500), [JEP 534](https://openjdk.org/jeps/534)

### Inferences
- A practical upgrade checklist from 21 to 25:
  1. Remove Security Manager usage.
  2. Run tests and look for `WARNING: ... restricted method` / `sun.misc.Unsafe` messages, then upgrade the libraries that cause them (for example Netty, older Lombok and serialization libraries).
  3. Rewrite any preview String Templates code.
  4. Optionally adopt compact source files, `import module`, flexible constructors, Scoped Values, Gatherers and the AOT cache.
- The compact object headers default in 27 can expose code that assumed a fixed object layout (for example memory estimates or JOL-based tests).

### Gaps
- I did not cover Oracle's migration guide or release notes for non-JEP behavior changes (for example locale data/CLDR updates, removed `Thread.suspend/resume`, or changes to the CA certificate store). They should be checked separately at docs.oracle.com.
