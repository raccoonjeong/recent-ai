# Java SE 12–17: Major Additions and Changes (JDK 17 = LTS)

Source note: the per-release JEP lists below come from the official OpenJDK project pages (openjdk.org/projects/jdk/NN/). These were read with curl because WebFetch got HTTP 403. JEP details come from openjdk.org/jeps/NNN, and API "since" versions come from the official JDK 17 Javadoc (docs.oracle.com). Code examples are illustrative snippets I wrote from the JEP descriptions; they are not copied from the sources.

## What were the headline features of each release (12–17)?

### Takeaway
JDK 12–16 were six-month non-LTS releases that previewed the "Project Amber" language features. These features became final in this order: switch expressions in 14, text blocks in 15, records and pattern matching for `instanceof` in 16, and sealed classes in 17. Over the same period ZGC and Shenandoah became production GCs (15), jpackage became final (16), and JDK 17 (GA 14 Sep 2021) added the RandomGenerator API, the macOS/AArch64 port and a Metal rendering pipeline.

### Cited Findings

#### Release dates (GA)
- JDK 12: 19 March 2019. JDK 13: 17 September 2019. JDK 14: 17 March 2020. JDK 15: 15 September 2020. JDK 16: 16 March 2021. JDK 17: 14 September 2021 (JSR 390). — [JDK 12](https://openjdk.org/projects/jdk/12/), [JDK 13](https://openjdk.org/projects/jdk/13/), [JDK 14](https://openjdk.org/projects/jdk/14/), [JDK 15](https://openjdk.org/projects/jdk/15/), [JDK 16](https://openjdk.org/projects/jdk/16/), [JDK 17](https://openjdk.org/projects/jdk/17/)

#### JDK 12 — JEP list (official)
- 189 Shenandoah: A Low-Pause-Time GC (Experimental); 230 Microbenchmark Suite (JMH-based); 325 Switch Expressions (Preview); 334 JVM Constants API (`java.lang.constant`); 340 One AArch64 Port, Not Two; 341 Default CDS Archives; 344 Abortable Mixed Collections for G1; 346 Promptly Return Unused Committed Memory from G1. — [openjdk.org/projects/jdk/12](https://openjdk.org/projects/jdk/12/)
- JEP 326 Raw String Literals (Preview) still appears on the JDK 12 page, but it "was withdrawn and did not appear in that release". Text Blocks (JEP 355) superseded it in JDK 13. — [JEP 326](https://openjdk.org/jeps/326)
- Other JDK 12 changes listed by Oracle: Unicode 11.0, the Japanese Reiwa era square character, and compact number formatting in `NumberFormat` (JDK-8177552). — [Oracle JDK 17 Migration Guide, Significant Changes](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)
- New core APIs with `@since 12` (from the JDK 17 Javadoc): `String.indent(int)`, `String.transform(Function)`, `String.describeConstable()`, `Collectors.teeing(...)`, `Files.mismatch(Path, Path)`, and class `java.text.CompactNumberFormat`. — [String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html), [Collectors](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/stream/Collectors.html), [Files](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/nio/file/Files.html), [CompactNumberFormat](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/text/CompactNumberFormat.html)

```java
// JDK 12 APIs (illustrative)
String s = "a\nb".indent(2);                       // "  a\n  b\n"
int n = "42".transform(Integer::parseInt);
double avg = Stream.of(1, 2, 3).collect(Collectors.teeing(
        Collectors.summingInt(i -> i), Collectors.counting(),
        (sum, cnt) -> (double) sum / cnt));        // 2.0
long pos = Files.mismatch(p1, p2);                 // -1L if the files are identical
NumberFormat.getCompactNumberInstance(Locale.US, NumberFormat.Style.SHORT).format(1_000); // "1K"
```

#### JDK 13 — JEP list (official)
- 350 Dynamic CDS Archives (archives application classes when the application exits); 351 ZGC: Uncommit Unused Memory; 353 Reimplement the Legacy Socket API (`java.net.Socket`/`ServerSocket`); 354 Switch Expressions (Second Preview); 355 Text Blocks (Preview). — [openjdk.org/projects/jdk/13](https://openjdk.org/projects/jdk/13/), [Oracle Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)
- JEP 354 made one change based on feedback: "the break with value statement is dropped in favor of a yield statement." — [JEP 354](https://openjdk.org/jeps/354)
- Oracle also lists Unicode 12.1 support for JDK 13. — [Oracle Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)

#### JDK 14 — JEP list (official)
- 305 Pattern Matching for instanceof (Preview); 343 Packaging Tool (Incubator); 345 NUMA-Aware Memory Allocation for G1; 349 JFR Event Streaming; 352 Non-Volatile Mapped Byte Buffers; 358 Helpful NullPointerExceptions; 359 Records (Preview); **361 Switch Expressions (Standard)**; 362 Deprecate the Solaris and SPARC Ports; 363 Remove the CMS GC; 364 ZGC on macOS; 365 ZGC on Windows; 366 Deprecate the ParallelScavenge + SerialOld GC Combination; 367 Remove the Pack200 Tools and API; 368 Text Blocks (Second Preview); 370 Foreign-Memory Access API (Incubator). — [openjdk.org/projects/jdk/14](https://openjdk.org/projects/jdk/14/)
- JEP 358 Helpful NPEs describe "precisely which variable was null". The option is `-XX:{+|-}ShowCodeDetailsInExceptionMessages`, and the JEP says it "will first have default 'false'... It is intended to enable code details in exception messages by default in a later release." — [JEP 358](https://openjdk.org/jeps/358)
- Other JDK 14 changes listed by Oracle: accounting currency formats (e.g. `($3.27)`) and a container-aware `com.sun.management.OperatingSystemMXBean` (JDK-8226575). — [Oracle Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)

```java
// Switch expression (standard in 14, JEP 361)
int len = switch (day) {
    case MONDAY, FRIDAY, SUNDAY -> 6;
    case TUESDAY -> 7;
    default -> {
        int k = day.toString().length();
        yield k;                          // 'yield' (JEP 354) replaced 12's 'break value'
    }
};
// Helpful NPE message example, e.g.:
// Cannot assign field "i" because "a" is null
```

#### JDK 15 — JEP list (official)
- 339 Edwards-Curve Digital Signature Algorithm (EdDSA); 360 Sealed Classes (Preview); 371 Hidden Classes; 372 Remove the Nashorn JavaScript Engine; 373 Reimplement the Legacy DatagramSocket API; 374 Disable and Deprecate Biased Locking; 375 Pattern Matching for instanceof (Second Preview); **377 ZGC (product)**; **378 Text Blocks (final)**; **379 Shenandoah (product)**; 381 Remove the Solaris and SPARC Ports; 383 Foreign-Memory Access API (Second Incubator); 384 Records (Second Preview); 385 Deprecate RMI Activation for Removal. — [openjdk.org/projects/jdk/15](https://openjdk.org/projects/jdk/15/)
- JEP 377 and JEP 379 change ZGC and Shenandoah "from an experimental feature into a product feature". Neither changes the default GC, which "remains G1". ZGC is enabled with `-XX:+UseZGC`. — [JEP 377](https://openjdk.org/jeps/377), [JEP 379](https://openjdk.org/jeps/379), [Oracle Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)
- JEP 371 Hidden Classes are for frameworks that generate classes at run time. The JEP also deprecates `sun.misc.Unsafe::defineAnonymousClass`. — [JEP 371](https://openjdk.org/jeps/371)
- New `String` methods with `@since 15`: `stripIndent()`, `translateEscapes()`, `formatted(Object...)`. — [String Javadoc](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html)

```java
// Text block (final in 15, JEP 378)
String json = """
    {
      "name": "duke",
      "age": 26
    }
    """;
String one = """
    Lorem ipsum \
    dolor sit amet""";                     // '\' (added in JEP 368) suppresses the newline; '\s' = single space
String msg = "Hello %s".formatted("Java"); // String.formatted, @since 15
```

#### JDK 16 — JEP list (official)
- 338 Vector API (Incubator); 347 Enable C++14 Language Features (in the JDK source); 357 Migrate from Mercurial to Git; 369 Migrate to GitHub; 376 ZGC: Concurrent Thread-Stack Processing; 380 Unix-Domain Socket Channels; 386 Alpine Linux Port; 387 Elastic Metaspace; 388 Windows/AArch64 Port; 389 Foreign Linker API (Incubator); 390 Warnings for Value-Based Classes; **392 Packaging Tool (jpackage final)**; 393 Foreign-Memory Access API (Third Incubator); **394 Pattern Matching for instanceof (final)**; **395 Records (final)**; **396 Strongly Encapsulate JDK Internals by Default**; 397 Sealed Classes (Second Preview). — [openjdk.org/projects/jdk/16](https://openjdk.org/projects/jdk/16/)
- JEP 392: jpackage was an incubating tool in 14 (JEP 343), "remained an incubating tool in JDK 15", and was promoted to a product tool in 16. — [JEP 392](https://openjdk.org/jeps/392)
- JEP 390 marks the primitive wrapper classes (e.g. `Integer`) as value-based and deprecates their constructors for removal. It also adds warnings about synchronizing on instances of value-based classes. — [JEP 390](https://openjdk.org/jeps/390)
- New Stream APIs with `@since 16`: `Stream.toList()` and `Stream.mapMulti` / `mapMultiToInt` / `mapMultiToLong` / `mapMultiToDouble`. The `toList()` Javadoc says: "The returned List is unmodifiable; calls to any mutator method will always cause UnsupportedOperationException to be thrown." — [Stream Javadoc](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/stream/Stream.html)

```java
// Records (final in 16, JEP 395)
record Point(int x, int y) {
    Point {                                  // compact canonical constructor
        if (x < 0) throw new IllegalArgumentException();
    }
}
// Pattern matching for instanceof (final in 16, JEP 394)
if (obj instanceof String s && !s.isEmpty()) {
    System.out.println(s.length());
}
// Stream.toList (16) — unmodifiable, unlike Collectors.toList()
List<String> names = people.stream().map(Person::name).toList();
```

#### JDK 17 (LTS) — JEP list (official)
- 306 Restore Always-Strict Floating-Point Semantics; 356 Enhanced Pseudo-Random Number Generators; 382 New macOS Rendering Pipeline (Metal); 391 macOS/AArch64 Port; 398 Deprecate the Applet API for Removal; 403 Strongly Encapsulate JDK Internals; 406 Pattern Matching for switch (Preview); 407 Remove RMI Activation; **409 Sealed Classes (final)**; 410 Remove the Experimental AOT and JIT Compiler; 411 Deprecate the Security Manager for Removal; 412 Foreign Function & Memory API (Incubator); 414 Vector API (Second Incubator); 415 Context-Specific Deserialization Filters. — [openjdk.org/projects/jdk/17](https://openjdk.org/projects/jdk/17/)
- JEP 356 adds new interface types and implementations for PRNGs, "including jumpable PRNGs and an additional class of splittable PRNG algorithms (LXM)". Implementations are found through `RandomGeneratorFactory`, which uses `ServiceLoader`. The goals include "Carefully preserve existing behavior of class java.util.Random". — [JEP 356](https://openjdk.org/jeps/356)
- JEP 382 is a Java 2D pipeline that uses Apple Metal instead of the deprecated OpenGL API. — [Oracle Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)
- JEP 306 makes floating-point operations "consistently strict". This restores the semantics in place before Java SE 1.2, so `strictfp` now has no effect. — [JEP 306](https://openjdk.org/jeps/306)
- JEP 415 lets applications use a JVM-wide filter factory to choose a deserialization filter for each deserialization operation. — [JEP 415](https://openjdk.org/jeps/415)
- `java.util.HexFormat` and `java.util.random.RandomGenerator` are both `@since 17`. — [HexFormat](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/HexFormat.html), [RandomGenerator](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/random/RandomGenerator.html)

```java
// Sealed classes (final in 17, JEP 409)
public sealed interface Shape permits Circle, Square, Rect {}
public final class Circle implements Shape { /*...*/ }
public record Square(double side) implements Shape {}   // records are implicitly final
public non-sealed class Rect implements Shape { /*...*/ }

// RandomGenerator (JEP 356)
RandomGenerator g = RandomGenerator.of("L64X128MixRandom");
int dice = g.nextInt(1, 7);

// HexFormat (17)
String hex = HexFormat.of().formatHex(new byte[]{1, 2, 127}); // "01027f"

// Pattern matching for switch — PREVIEW ONLY in 17 (JEP 406), needs --enable-preview
static String fmt(Object o) {
    return switch (o) {
        case Integer i -> "int " + i;
        case String s  -> "str " + s;
        default        -> o.toString();
    };
}
```

#### Preview → final tracking (all from the JEP "History" sections)
| Feature | Previews | Final |
|---|---|---|
| Switch expressions | 12 (JEP 325), 13 (JEP 354, `break` value → `yield`) | 14 (JEP 361) — [JEP 361](https://openjdk.org/jeps/361) |
| Raw string literals | JEP 326, targeted to 12 then **withdrawn** | never; replaced by text blocks — [JEP 326](https://openjdk.org/jeps/326) |
| Text blocks | 13 (JEP 355), 14 (JEP 368, added `\<newline>` and `\s` escapes) | 15 (JEP 378), "with no further changes" — [JEP 378](https://openjdk.org/jeps/378), [JEP 368](https://openjdk.org/jeps/368) |
| Records | 14 (JEP 359), 15 (JEP 384: canonical constructor access rules, `@Override` on accessors, no field assignment in compact constructors, local records/enums/interfaces) | 16 (JEP 395; inner classes may now declare static members, including records) — [JEP 395](https://openjdk.org/jeps/395) |
| Pattern matching for instanceof | 14 (JEP 305), 15 (JEP 375) | 16 (JEP 394; pattern variables no longer implicitly final; compile error when the test is always true, i.e. S is a subtype of T) — [JEP 394](https://openjdk.org/jeps/394) |
| Sealed classes | 15 (JEP 360), 16 (JEP 397: `sealed`, `non-sealed`, `permits` become contextual keywords) | 17 (JEP 409, "no changes from JDK 16") — [JEP 409](https://openjdk.org/jeps/409), [JEP 397](https://openjdk.org/jeps/397) |
| Pattern matching for switch | 17 (JEP 406, first preview) | not final in 12–17 — [JEP 406](https://openjdk.org/jeps/406) |
| jpackage | 14 (JEP 343 incubator), still incubating in 15 | 16 (JEP 392) — [JEP 392](https://openjdk.org/jeps/392) |
| ZGC | experimental since 11 (JEP 333); macOS/Windows in 14 (JEP 364/365) | product in 15 (JEP 377) — [JEP 377](https://openjdk.org/jeps/377) |
| Shenandoah | experimental in 12 (JEP 189) | product in 15 (JEP 379) — [JEP 379](https://openjdk.org/jeps/379) |
| Foreign memory / linker | incubators: 14 (370), 15 (383), 16 (389, 393), 17 (412 FFM API) | not final in 12–17 — project pages above |
| Vector API | incubators: 16 (338), 17 (414) | not final in 12–17 — project pages above |

### Inferences
- In JDK 17 the only new language preview is pattern matching for switch. Every other Amber feature from 12–16 is final in 17, so a codebase that targets 17 can use records, sealed types, text blocks, switch expressions and `instanceof` patterns without `--enable-preview`.
- `Stream.toList()` is not a drop-in replacement for `collect(Collectors.toList())`: it returns an unmodifiable list, and the Javadoc does not make a matching guarantee for `Collectors.toList()`.

### Gaps
- I could not confirm from an official page reachable in this session that helpful NPE messages became enabled by default in JDK 15 (JDK-8233014). bugs.openjdk.org returned 403/500, and JEP 358 only says this was "intended... in a later release". Secondary knowledge says the default flipped in JDK 15. Treat this as unverified.
- I could not fetch the jdk.java.net release-notes pages (404). The non-JEP API list above is therefore limited to methods I checked against Javadoc `@since` tags; it is not exhaustive.

## What was removed or deprecated in 12–17?

### Takeaway
The main removals were: CMS GC and Pack200 (14); Nashorn and the Solaris/SPARC ports (15); RMI Activation and the experimental Graal-based AOT/JIT compiler (17). Biased locking was disabled and deprecated in 15. In 17 the Security Manager and the Applet API were deprecated for removal. Strong encapsulation of JDK internals became the default in 16, and 17 removed the `--illegal-access` escape hatch.

### Cited Findings
- **JDK 14:** JEP 363 removes the CMS GC; JEP 367 removes the Pack200 tools and API; JEP 362 deprecates the Solaris and SPARC ports; JEP 366 deprecates the ParallelScavenge + SerialOld GC combination. — [JDK 14](https://openjdk.org/projects/jdk/14/)
- **JDK 15, Nashorn (JEP 372):** removes "the Nashorn JavaScript script engine and APIs, and the jjs tool". They had been deprecated for removal in JDK 11. — [JEP 372](https://openjdk.org/jeps/372)
- **JDK 15:** JEP 381 removes the Solaris and SPARC ports. JEP 374 disables biased locking by default and deprecates all related command-line options. JEP 385 deprecates RMI Activation for removal. — [JDK 15](https://openjdk.org/projects/jdk/15/), [JEP 374](https://openjdk.org/jeps/374)
- **JDK 16, JEP 396:** changes the default of `--illegal-access` from `permit` (the default in JDK 9–15) to `deny`. JDK 8 packages without critical internal APIs are no longer open by default, but users could still choose the relaxed mode. — [JEP 396](https://openjdk.org/jeps/396)
- **JDK 17, JEP 403:** makes `--illegal-access` obsolete. "Any use of this option, whether with permit, warn, debug, or deny, will have no effect other than to issue a warning message." `sun.misc` and `sun.reflect` remain exported and open through `jdk.unsupported`. `--add-opens` still works. — [JEP 403](https://openjdk.org/jeps/403)
- **JDK 17, JEP 407:** removes RMI Activation "while preserving the rest of RMI". It had been deprecated by JEP 385 in 15. — [JEP 407](https://openjdk.org/jeps/407)
- **JDK 17, JEP 410:** removes the experimental Java-based AOT (`jaotc`, added in JDK 9 by JEP 295) and JIT (Graal) compiler. JVMCI is kept so externally built compilers can still be used. — [JEP 410](https://openjdk.org/jeps/410)
- **JDK 17, JEP 411:** deprecates the Security Manager for removal, "in concert with the legacy Applet API (JEP 398)". — [JEP 411](https://openjdk.org/jeps/411)
- **JDK 17, JEP 398:** deprecates the Applet API for removal: `java.applet.Applet`, `AppletStub`, `AppletContext`, `AudioClip`, `javax.swing.JApplet`, `java.beans.AppletInitializer`. It had been deprecated (not for removal) in Java 9 by JEP 289. — [JEP 398](https://openjdk.org/jeps/398)
- **JDK 16, JEP 390:** deprecates the primitive wrapper constructors (e.g. `new Integer(int)`) for removal. — [JEP 390](https://openjdk.org/jeps/390)
- **JDK 15, JEP 371:** deprecates `sun.misc.Unsafe::defineAnonymousClass`. — [JEP 371](https://openjdk.org/jeps/371)

### Inferences
- Nashorn has no in-JDK replacement. Applications that used `ScriptEngineManager` with "nashorn"/"javascript" need an external engine (e.g. standalone Nashorn or GraalJS). This is inferred; none of the sources above names a replacement.

### Gaps
- I did not enumerate the per-release "APIs Removed in Java SE NN" lists; the migration guide only links to them.

## What licensing/support changes happened around 17?

### Takeaway
With JDK 17, Oracle introduced the Oracle No-Fee Terms and Conditions (NFTC) license, which allows free use of Oracle JDK, including in production. On JDK 17's GA day (14 Sep 2021), Oracle's Mark Reinhold proposed moving the LTS cadence from every three years to every two years. That made JDK 21 (Sep 2023) the next LTS.

### Cited Findings
- On 2021-09-14, Mark Reinhold (Chief Architect, Java Platform Group, Oracle) wrote that the 2017 model had an LTS "every three years" and proposed: "So, let's ship an LTS release every two years." He also wrote that Oracle "will continue to offer the usual minimum of eight years of paid support for each LTS release". — [Mark Reinhold, "Moving Java Forward Even Faster"](https://mreinhold.org/blog/forward-even-faster)
- Oracle's "Free Java License" blog post names the license "Oracle No-Fee Terms and Conditions" (NFTC). The license "permits free use for all users", including commercial and production use, and allows redistribution as long as it is not for a fee. It starts with Oracle JDK 17. Oracle will keep each LTS under NFTC "for at least one full year after the subsequent LTS". — [Oracle blog: Free Java License](https://blogs.oracle.com/java/post/free-java-license). I saw this content only in search-result summaries because the page returned 403 to direct fetch.
- Oracle's follow-up post says JDK 17 updates through September 2024 are under NFTC. Oracle JDK 17 updates released after September 2024 are under the Java SE OTN license, which is not free for production use. — [Oracle blog: JDK 17 approaches end of permissive license](https://blogs.oracle.com/java/post/jdk-17-approaches-endofpermissive-license) (search-result summary)
- Oracle's support roadmap describes the two-year LTS cadence as policy. It lists Java 17 Premier Support ending September 2026, with extended support continuing (search summary says until at least Sept 2029). — [Oracle Java SE Support Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html) (search-result summary; check the live page)

### Inferences
- If you need free, long-lived JDK 17 updates in production, choose an OpenJDK build (Oracle's jdk.java.net GPL builds, which only get six months of updates, or a vendor build) or a paid Oracle subscription. Oracle JDK 17 under NFTC no longer covers post-Sept-2024 updates.

### Gaps
- I could not read the NFTC license text or the Oracle blog pages directly (HTTP 403). The exact NFTC wording and dates come from search snippets and should be checked before relying on them.

## Key migration concerns from 11 to 17

### Takeaway
The biggest risk is strong encapsulation. In 17, code that reflects into JDK internals fails with `InaccessibleObjectException`, and `--illegal-access` no longer works. Libraries must be upgraded, or the code must be given explicit `--add-opens`/`--add-exports`. Other concerns: removed components (Nashorn, CMS, Pack200, RMI Activation, AOT/Graal JIT), deprecated GC/locking options, the Security Manager deprecation, and the Oracle JDK license change.

### Cited Findings
- Oracle's migration guide says that in JDK 17, code that accesses non-public fields and methods of `java.*` APIs throws `InaccessibleObjectException`. Only `sun.misc.Unsafe` and other critical internal APIs remain accessible. — [Oracle JDK 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html), [JEP 403](https://openjdk.org/jeps/403)
- The migration guide also lists components already gone since JDK 11, which still matter for 8→17 migrations: JRE/Server JRE downloads and Auto-Update, Java Web Start, Java Plugin and Control Panel, JavaFX (now separate at openjfx.io), and JAXB/JAX-WS (no longer bundled). — [Oracle JDK 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)
- JVM flags that changed or were removed between 11 and 17 include: CMS (`-XX:+UseConcMarkSweepGC`) removed in 14 (JEP 363); biased-locking options deprecated in 15 (JEP 374); `--illegal-access` obsolete in 17 (JEP 403); `jaotc` and the Graal JIT removed in 17 (JEP 410). — [JEP 363 via JDK 14 page](https://openjdk.org/projects/jdk/14/), [JEP 374](https://openjdk.org/jeps/374), [JEP 403](https://openjdk.org/jeps/403), [JEP 410](https://openjdk.org/jeps/410)
- Code that uses `System.setSecurityManager` or Security Manager policies should plan for its removal (JEP 411). — [JEP 411](https://openjdk.org/jeps/411)
- JDK 16 adds new compiler warnings for `new Integer(...)`-style constructors and for synchronizing on value-based class instances (JEP 390). — [JEP 390](https://openjdk.org/jeps/390)
- Oracle recommends reviewing the per-release "Security Updates" pages before upgrading. — [Oracle JDK 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/significant-changes-jdk-release.html)

### Inferences
- The usual first steps when moving 11→17 are: run `jdeps --jdk-internals` on the application and its dependencies; upgrade libraries that rely on deep reflection (older ORMs, serialization or bytecode libraries, Lombok, Mockito, etc.) to JDK-17-compatible versions; and replace `--illegal-access=permit` with targeted `--add-opens` only where unavoidable. This is a general practice inference, not quoted from the sources.
- Switching from CMS to G1 (the default) or ZGC/Shenandoah (production since 15) is mandatory for anyone still using CMS on 11.

### Gaps
- I found no official quantitative data, such as performance deltas between 11 and 17. Vendor benchmarks exist but were outside scope and not verified.
