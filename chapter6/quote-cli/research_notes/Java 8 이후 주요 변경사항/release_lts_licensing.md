# Java 8 이후 릴리스 주기, LTS 정책, 지원 로드맵, 라이선스/배포판 변화

조사 기준일: 2026-12-13. 아래 날짜는 각 출처의 최신 갱신일 기준입니다(Oracle 로드맵·FAQ는 2026-10-20 갱신, Microsoft는 2026-08-04 갱신, openjdk.org JDK 페이지는 2026-12-03 갱신). 벤더 날짜는 바뀔 수 있으니 확정하기 전에 다시 확인하세요.

## 1. 6개월 릴리스 주기와 LTS 간격 (3년에서 2년으로)

### Takeaway
2017년 9월 Mark Reinhold가 Java 9 이후 시간 기반 모델을 제안했습니다. 6개월마다 기능 릴리스, 분기마다 업데이트, 3년마다 LTS를 내는 방식입니다. 첫 6개월 릴리스는 JDK 10(2018-03-20), 첫 LTS는 JDK 11(2018-09-25)입니다. 2021년 9월(JDK 17 GA 당일)에 LTS 간격을 2년으로 줄이자는 제안이 나왔고 채택되었습니다. 그래서 LTS는 8, 11, 17, 21, 25이고 다음은 29(2027-09 예정)입니다.

### Cited Findings
- 2017년 제안 내용: "after Java 9 we adopt a strict, time-based model with a new feature release every six months, update releases every quarter, and a long-term support release every three years." 기능 릴리스는 매년 3월과 9월에 나오며 2018년 3월부터 시작합니다. 업데이트는 1/4/7/10월에 나옵니다. 각 기능 릴리스는 다음 릴리스 전까지 업데이트 2개를 받습니다. LTS는 "Every three years, starting in September of 2018"입니다. — [Mark Reinhold, "Moving Java Forward Faster" (2017)](https://mreinhold.org/blog/forward-faster)
- 2021-09-14 제안: "So, let's ship an LTS release every two years." Oracle은 각 LTS에 대해 "the usual minimum of eight years of paid support"를 계속 제공하며, 다른 벤더는 다른 기간을 줄 수 있다고 했습니다. — [Mark Reinhold, "Moving Java Forward Even Faster" (2021-09-14)](https://mreinhold.org/blog/forward-even-faster)
- Oracle 로드맵 원문: "Java SE 8, 11, 17, 21, and 25 are LTS releases. Oracle intends to make future LTS releases every two years meaning the next planned LTS release is Java 29 in September 2027." — [Oracle Java SE Support Roadmap (updated 2026-10-20)](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- Oracle FAQ는 JDK 29 다음 LTS로 "Java 33 in September 2029"를 언급합니다. — [Oracle Java SE Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)
- Adoptium 원문: "every two years since 2021 one feature release will be designated as a Long Term Supported (LTS) release". OpenJDK 업데이트는 보통 1/4/7/10월 셋째 화요일에 나옵니다. 긴급 보안 업데이트인 CSPU는 네 자리 버전(예: 25.0.5.1)을 씁니다. — [Adoptium Temurin Support](https://adoptium.net/support/)
- JDK GA 날짜(openjdk.org 기준):

  | 릴리스 | GA 날짜 |
  |---|---|
  | 10 | 2018/03/20 |
  | 11 | 2018/09/25 |
  | 12 | 2019/03/19 |
  | 13 | 2019/09/17 |
  | 14 | 2020/03/17 |
  | 15 | 2020/09/15 |
  | 16 | 2021/03/16 |
  | 17 | 2021/09/14 |
  | 18 | 2022/03/22 |
  | 19 | 2022/09/20 |
  | 20 | 2023/03/21 |
  | 21 | 2023/09/19 |
  | 22 | 2024/03/19 |
  | 23 | 2024/09/17 |
  | 24 | 2025/03/18 |
  | 25 | 2025/09/16 |
  | 26 | 2026/03/17 |
  | 27 | 2026/09/15 |

  28과 29는 개발 중입니다. — [OpenJDK JDK Project](https://openjdk.org/projects/jdk/)
- JDK 28: 2026-12-03에 Rampdown Phase One에 들어갔고 GA는 2027-03-09 예정입니다. — [JDK 28](https://openjdk.org/projects/jdk/28/)
- JDK 25 원문: "JDK 25 will be a long-term support (LTS) release from most vendors". — [JDK 25](https://openjdk.org/projects/jdk/25/)
- 2025년 이후 JDK 프로젝트 페이지는 기능을 "JEP Process, as amended by the JEP 2.0 proposal"로 추적합니다. — [JDK 26](https://openjdk.org/projects/jdk/26/), [JDK 27](https://openjdk.org/projects/jdk/27/)

### Inferences
- LTS는 OpenJDK 자체의 개념이 아닙니다. 벤더가 붙이는 지정이며, 모든 주요 벤더가 Oracle과 같은 버전(8/11/17/21/25)을 LTS로 따릅니다.
- 3년 간격의 LTS는 11 → 17로 한 번만 적용되었습니다. 2년 간격은 17 → 21부터입니다.
- non-LTS 릴리스는 사실상 6개월 수명입니다. 다음 기능 릴리스가 나오면 대체됩니다.

### Gaps
- "JEP 2.0 proposal"의 구체적인 내용은 확인하지 못했습니다. 이 출처들은 이름만 언급합니다.

## 2. Oracle Java SE Support Roadmap (Premier/Extended)과 Java 8 공개 업데이트 종료

### Takeaway
Oracle 상용 지원은 LTS 기준으로 대략 Premier 5년, Extended 8년 이상(8과 11은 더 길게)입니다. 2026-12 현재 Java 17의 Premier 지원은 2026-09에 끝났습니다. Java 8의 무료 상용 업데이트는 2019-01까지였고, 2019-04-16 CPU(8u211)부터 OTN 라이선스로 바뀌었습니다.

### Cited Findings
- Oracle Java SE Support Roadmap (2026-10-20 갱신):

  | 릴리스 | GA | Premier 종료 | Extended 종료 | Sustaining |
  |---|---|---|---|---|
  | 8 (LTS) | 2014-03 | 2022-03 | 2030-12 | 무기한 |
  | 11 (LTS) | 2018-09 | 2023-09 | 2032-01 | 무기한 |
  | 17 (LTS) | 2021-09 | 2026-09 | 2029-09 | 무기한 |
  | 21 (LTS) | 2023-09 | 2028-09 | 2031-09 | 무기한 |
  | 25 (LTS) | 2025-09 | 2030-09 | 2033-09 | 무기한 |
  | 26 | 2026-03 | 2026-09 | 없음 | |
  | 27 | 2026-09 | 2027-03 | 없음 | |
  | 28 | 2027-03 | 2027-09 | 없음 | |
  | 29 (LTS, 계획) | 2027-09 | 2032-09 | 2035-09 | |

  17, 21, 25, 29의 날짜에는 "or later"가 붙어 있습니다. 27, 28, 29의 LTS/non-LTS 지정과 날짜는 "subject to change"입니다. — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- Extended Support 수수료 면제 구간:
  - Java 8: 2022-03 ~ 2030-12 (uplift fee 면제)
  - Java 11: 2023-10 ~ 2032-01 (uplift fee 면제)
  - Java 17: 2026-10 ~ 2029-09 (Extended Support fee 면제, 새로 추가됨)

  — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- non-LTS 릴리스는 "considered a cumulative set of implementation enhancements of the most recent LTS release"로 취급됩니다. 다음 기능 릴리스가 나오면 대체(superseded)됩니다. — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- Java 8 "End of Permissive Licensing":
  - 2019년 4월에 해당 절차를 거쳤습니다.
  - 2019-04-16 CPU부터 상용 사용자는 My Oracle Support를 통해 업데이트를 받아야 합니다.
  - 개인·개발 용도로는 java.com에서 무료 공개 업데이트를 "indefinitely" 제공합니다. 중단할 경우 최소 18개월 전에 공지합니다.
  - Oracle은 데스크톱을 auto update로 Java 8 이후 버전으로 옮길 계획이 없습니다.

  — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- "Oracle JDK 8u211, April 2019 and later"는 MOS(고객) 또는 OTN 라이선스 대상입니다. BCL은 2019-04-16 이전 릴리스에만 적용됩니다. — [Oracle Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)
- Azul 표의 "Oracle End of Free Commercial Use": Java 8은 2019-01, Java 11은 2019-03, 17은 2024-09, 21은 2026-09, 25는 2028-09입니다. — [Azul Support Roadmap](https://www.azul.com/products/azul-support-roadmap/)
- Web Deployment(Java Plugin, Web Start)는 Java 11부터 제외되었습니다. Java 8이 마지막 릴리스이며 Java 8 Extended Support 종료 때까지 지원됩니다. Applet API는 JDK 26에서 제거되었습니다(JEP 504). — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html), [JDK 26](https://openjdk.org/projects/jdk/26/)
- 기타 변경:
  - GraalVM for JDK 24가 Oracle Java SE 제품에 포함된 마지막 GraalVM입니다.
  - Oracle은 "Oracle Java Verified Portfolio"를 새로 만들고 JavaFX 상용 지원을 다시 도입했습니다. Jipher는 이 Portfolio로 이관되었습니다.

  — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)

### Inferences
- 2026-12 기준으로 Oracle Premier 지원을 받는 LTS는 21과 25뿐입니다. 17은 Extended 단계(수수료 면제)로 넘어갔습니다.
- 흔히 인용되는 "8u202가 마지막 BCL 무료 공개 빌드(2019-01)"라는 설명은 위 출처의 BCL/8u211 경계와 맞습니다. 다만 8u202라는 번호 자체는 이번에 1차 출처로 직접 확인하지 않았습니다.

### Gaps
- Oracle 로드맵 페이지 본문이 서로 다르게 적혀 있습니다. 한 곳은 "Java SE 21 ... public updates through September 2025 were under a permissive license"라고 하고, 같은 페이지와 FAQ의 다른 곳은 "Oracle JDK 21, releases through September 2026 (21.0.12 and earlier)"가 NFTC라고 합니다. FAQ 표와 Azul 표(2026-09)가 일치하므로 "2025"는 오기일 가능성이 높습니다.

## 3. Oracle JDK 라이선스 변화 (BCL → OTN → NFTC → Universal Subscription)

### Takeaway
라이선스 변화의 순서는 다음과 같습니다.
- 2019-04-16 이전: BCL. 상용 사용도 무료였습니다.
- 2019-04-16 이후(8u211+, Oracle JDK 11 전체): OTN 라이선스. 개인·개발 용도만 무료입니다.
- 2021-09-14부터(JDK 17): NFTC. 상용·프로덕션도 무료지만, 다음 LTS가 나온 뒤 1년까지만 적용되고 그 이후 업데이트는 OTN으로 넘어갑니다.
- 2023-01-23: per-employee 방식의 Java SE Universal Subscription이 기존 구독을 대체했습니다.

Oracle의 OpenJDK 빌드(jdk.java.net)는 계속 GPLv2+CPE지만, 각 버전당 약 6개월만 업데이트됩니다.

### Cited Findings
- 버전별 라이선스(FAQ 표):

  | 버전 | 릴리스 범위 | 라이선스 |
  |---|---|---|
  | Java 25 | Oracle JDK, 2028-09까지 | NFTC |
  | Java 25 | Oracle OpenJDK, 2026-01까지 | GPLv2+CPE |
  | non-LTS 18–20, 22–24, 26–28 | Oracle JDK 전체 | NFTC |
  | Java 21 | 2026-09까지(21.0.12 이하) | NFTC |
  | Java 21 | 21.0.13 이후 | MOS/OTN |
  | Java 21 | Oracle OpenJDK, 2024-01까지 | GPLv2+CPE |
  | Java 17 | 2024-09까지(17.0.12 이하) | NFTC |
  | Java 17 | 17.0.13 이후 | OTN |
  | Java 17 | OpenJDK, 17.0.2(2022-01)까지 | GPLv2+CPE |
  | Java 11 | Oracle JDK 전체 | OTN |
  | Java 11 | OpenJDK, 11.0.2(2019-01)까지 | GPLv2+CPE |
  | Java 8 | 8u211(2019-04) 이후 | OTN |

  — [Oracle Licensing FAQ (updated 2026-10-20)](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)
- NFTC는 "in use since September 2021"이며 "permits free use for all users – even commercial and production use"입니다. 재배포는 "not for a fee"인 경우 허용됩니다. JDK 25 업데이트는 2028-09까지 NFTC이고(JDK 29 출시 1년 뒤), 그 이후는 OTN입니다. JDK 29는 2030-09까지 NFTC가 계획되어 있습니다. — [Oracle Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)
- OTN 무료 범위:
  - 개인 데스크톱 사용
  - 개발·테스트·프로토타이핑·데모
  - Schedule A/B 승인 제품과 함께 사용
  - 일부 OCI 제품

  업무용 사용은 "personal use"가 아닙니다. 그 밖의 용도에는 Java SE Universal Subscription이 필요합니다. — [Oracle Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)
- 로드맵 원문: "Users wanting to continue with permissively licensed versions of Java should move to Oracle JDK 25 or later." Oracle OpenJDK(GPL) 빌드는 2017년 9월부터 제공됩니다. — [Oracle Roadmap](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)
- Universal Subscription 출시(2차 출처 InfoWorld):
  - 가격표 공개일은 2023-01-23입니다.
  - 999명 이하는 직원당 월 $15에서 시작해, 40,000–49,999명 구간에서 직원당 월 $5.25까지 내려갑니다.
  - 수량은 "total number of employees, not the number of employees using the programs"로 정합니다.
  - 기존 Java SE Subscription과 Desktop Subscription을 대체했습니다.

  — [InfoWorld (secondary)](https://www.infoworld.com/article/3686611/oracle-per-employee-java-pricing-causes-concern.html), [The Register (secondary)](https://www.theregister.com/2023/01/27/oracle_java_licensing_change/)
- 현행 가격표(2026-10-08자, 미국 달러):
  - SMB 연간 정액: 직원 10명 이하 $100, 100명 이하 $1,000, 500명 이하 $10,000. 501–2,999명은 500명을 넘는 직원 1인당 연 $147.20를 추가합니다.
  - Enterprise 월 단가(직원당): 3,000–9,999명 $10.50, 10,000–19,999명 $8.25, 20,000–29,999명 $6.75, 30,000–39,999명 $5.70, 40,000–49,999명 $5.25. 50,000명 이상은 별도 문의입니다.
  - "Employee"에는 정규직·파트타임·임시직과, 사내 업무를 지원하는 계약자·외주·컨설턴트의 직원이 모두 포함됩니다.
  - 직원 수에 따라 프로세서 상한(1,000~50,000)이 있습니다.

  — [Oracle Java SE Universal Subscription Global Price List (PDF, 2026-10-08)](https://www.oracle.com/a/ocom/docs/corporate/pricing/java-se-subscription-pricelist-5028356.pdf), [Oracle blog: lower SMB pricing](https://blogs.oracle.com/java/new-lower-smb-pricing-and-easier-online-purchasing-of-java-se-universal-subscription)

### Inferences
- 3,000명 미만 조직의 가격은 2023년 출시 때($15/직원/월부터)보다 낮아진 것으로 보입니다. 예를 들어 Oracle 가격표의 예시대로면 2,000명은 연 $230,800입니다. 반면 3,000명 이상 구간의 월 단가 $10.50은 2023년 보도에는 없던 구간 구성입니다.
- 실무적으로는 두 가지 선택지가 있습니다. Oracle JDK를 무료로 프로덕션에 쓰려면 NFTC 기간 안의 최신 LTS(현재는 25, 2028-09까지)를 계속 따라가야 합니다. 그렇지 않으면 GPL OpenJDK 기반 벤더 빌드를 써야 합니다.

### Gaps
- SMB 저가 정책이 언제 도입되었는지는 확인하지 못했습니다. 해당 블로그 게시일을 확인하지 못했습니다.
- 2023년 원가격표 PDF 원문은 직접 확인하지 못했습니다. 2차 보도에 의존했습니다.

## 4. OpenJDK와 벤더 빌드, 그리고 LTS 지원 기간

### Takeaway
모든 주요 배포판은 같은 OpenJDK(GPLv2+CPE) 소스로 빌드합니다. Oracle은 자체 OpenJDK 빌드를 버전당 약 6개월만 업데이트합니다. 이후 LTS 업데이트는 벤더들이 OpenJDK 업데이트 프로젝트에서 이어갑니다. 무료 벤더 빌드는 대체로 LTS 하나당 8년 정도, 8과 11은 그보다 길게(2030–2032) 지원합니다.

### Cited Findings
- LTS별 벤더 지원 종료일 비교. Temurin과 Microsoft는 "at least"/"earliest" 기준, Corretto는 EOL 기준, Red Hat은 Full Support / ELS-1 종료 기준, Azul은 Production Support 종료 기준입니다.

  | LTS | Temurin | Corretto (EOL) | Microsoft | Red Hat (RHEL) | Azul Core |
  |---|---|---|---|---|---|
  | 8 | 2032-12 이상 | 2030-12 | Temurin 사용 | Full 2026-11-30 / ELS 2032-12-31 | 2030-12 |
  | 11 | 2032-01 이상 | 2032-01 | 2027-09 이상 | Full 2024-10-31 / ELS 2032-01-31 | 2032-01 |
  | 17 | 2029-01 이상 | 2029-10 | 2027-09 이상 | Full 2027-12-31 / ELS 2029-01-31 | 2029-09 |
  | 21 | 2031-09 이상 | 2030-10 | 2028-09 이상 | Full 2029-12-31 / ELS 2031-09-30 | 2031-09 |
  | 25 | 2033-09 이상 | 2032-10 | 2030-09 이상 | Full 2030-12-31 / ELS 2033-09-30 | 2033-09 |

  출처: [Adoptium](https://adoptium.net/support/), [Corretto FAQ](https://aws.amazon.com/corretto/faqs/), [Microsoft](https://learn.microsoft.com/en-us/java/openjdk/support), [Red Hat](https://access.redhat.com/articles/1299013), [Azul](https://www.azul.com/products/azul-support-roadmap/)
- Eclipse Temurin (Adoptium):
  - 커뮤니티 지원을 제공하며 LTS를 "for at least four years" 지원합니다.
  - 철학: "continue to build binaries for LTS releases as long as the corresponding upstream source is actively maintained"
  - 상용 지원은 제3자가 제공합니다.

  — [Adoptium Temurin Support](https://adoptium.net/support/)
- Amazon Corretto:
  - GPLv2+CPE이며 무료이고 TCK 인증을 받았습니다.
  - 지원 일정: 8(GA 2019-01-31), 11(GA 2019-03-15), 17은 마지막 업데이트 2029-07, 21은 마지막 업데이트 2030-07, 25는 마지막 업데이트 2032-07, 26 EOL 2026-10, 27 EOL 2027-04.
  - Corretto 8의 JavaFX는 2026-03-31에 제외되었습니다.

  — [Corretto FAQ](https://aws.amazon.com/corretto/faqs/)
- Microsoft Build of OpenJDK:
  - LTS를 TCK로 검증합니다.
  - 상용 지원은 Azure 지원 플랜이 있는 Azure 워크로드에만 적용됩니다.
  - Java 8은 Temurin 빌드에 의존합니다.

  — [Microsoft Learn (updated 2026-08-04)](https://learn.microsoft.com/en-us/java/openjdk/support)
- Red Hat build of OpenJDK:
  - 연 4회 업데이트합니다.
  - 11은 유료 ELS-1으로만 연장됩니다.
  - OpenJDK 8의 RHEL 6 마지막 업데이트는 1.8.0_275였습니다.

  — [Red Hat OpenJDK Life Cycle](https://access.redhat.com/articles/1299013)
- Azul Zulu/Core:
  - LTS는 "at least 8 years" Production Support에 Extended Support 2년이 추가됩니다. STS는 6개월 이상입니다.
  - 27(STS)은 2027-03까지, 29(LTS)는 2035-09까지입니다.
  - Java 6/7은 Legacy Production Support로 2029-12까지 지원합니다.

  — [Azul Support Roadmap](https://www.azul.com/products/azul-support-roadmap/)
- Oracle OpenJDK 빌드: JDK 25 GPL 빌드는 2026-01까지, 21은 2024-01까지만 나왔습니다. 다음 기능 릴리스 이후 약 2회 업데이트 후 종료되는 셈입니다. — [Oracle Licensing FAQ](https://www.oracle.com/java/technologies/javase/jdk-faqs.html)

### Inferences
- 무료 장기 사용이 목적이면 Temurin과 Corretto가 가장 긴 공개 일정을 제시합니다. Java 8과 11은 2030–2032년까지 무료 업데이트 경로가 있습니다.
- Microsoft의 11과 17 종료일(2027-09)은 다른 벤더보다 짧습니다. Azure를 쓰지 않는 사용자에게는 차이가 날 수 있습니다.
- Red Hat 기준으로 Java 8 Full Support가 2026-11-30에 이미 끝나, 지금은 유료 ELS 구간입니다.

### Gaps
- Oracle이 아닌 벤더 엔지니어가 OpenJDK 8u/11u/17u 업데이트 프로젝트를 이끈다는 거버넌스 정보는 이번에 1차 출처로 확인하지 않았습니다.
- Azul 페이지 상단에 "Java4Shell (CVE-2026-114938)" 취약점 배너가 있었으나 범위 밖이라 검증하지 않았습니다.

## 5. 주요 OpenJDK 프로젝트와 성과 (Amber, Loom, Panama, Valhalla, Leyden, Jigsaw)

### Takeaway
기능 대부분은 장기 프로젝트에서 preview를 여러 번 거쳐 정식 기능이 됩니다. 프로젝트별 상태는 다음과 같습니다.
- Jigsaw(모듈 시스템): JDK 9에서 완료
- Amber(언어 생산성): var부터 패턴 매칭과 compact source까지 다수 완료
- Loom: virtual threads(21), scoped values(25), structured concurrency(28) 확정
- Panama: FFM API(22) 확정. Vector API는 여전히 incubator입니다.
- Leyden: AOT 기능을 24, 25, 26에 단계적으로 제공
- Valhalla: value objects가 JDK 28에서 첫 preview

### Cited Findings
- Jigsaw: JEP 261 Module System, Release 9. — [JEP 261](https://openjdk.org/jeps/261)
- Amber에서 정식화된 JEP:

  | JEP | 기능 | 릴리스(이번에 확인한 경우) |
  |---|---|---|
  | 286 | var | |
  | 323 | 람다 매개변수의 var | |
  | 361 | switch 식 | |
  | 378 | text blocks | |
  | 394 | instanceof 패턴 | |
  | 395 | records | |
  | 409 | sealed classes | |
  | 440 | record patterns | |
  | 441 | switch 패턴 매칭 | |
  | 456 | unnamed variables | |
  | 458 | 다중 파일 소스 코드 프로그램 실행 | |
  | 511 | module imports | JDK 25 |
  | 512 | compact source files | JDK 25 |
  | 513 | flexible constructor bodies | JDK 25 |

  - String Templates(465)는 철회(withdrawn)되었습니다.
  - 진행 중: 468 Derived Record Creation (Preview)
  - Primitive Types in Patterns는 6차 preview 초안 단계입니다.

  — [Project Amber](https://openjdk.org/projects/amber/), [JDK 25](https://openjdk.org/projects/jdk/25/)
- Loom:
  - Virtual Threads: JEP 425 preview(JDK 19), JEP 444 정식(JDK 21)
  - JEP 491 Synchronize Virtual Threads without Pinning (JDK 24)
  - JEP 506 Scoped Values 정식(JDK 25)
  - JEP 543 Structured Concurrency 정식(JDK 28, Integrated). JDK 21~27까지 preview를 7회 거쳤습니다.

  — [JEP 425](https://openjdk.org/jeps/425), [JEP 444](https://openjdk.org/jeps/444), [JEP 491](https://openjdk.org/jeps/491), [JEP 506](https://openjdk.org/jeps/506), [JEP 543](https://openjdk.org/jeps/543), [JDK 27](https://openjdk.org/projects/jdk/27/)
- Panama:
  - JEP 454 Foreign Function & Memory API 정식(JDK 22)
  - Vector API는 JDK 27에서 12차 incubator(JEP 537), JDK 28에서 13차 incubator(JEP 548)입니다.

  — [JEP 454](https://openjdk.org/jeps/454), [Project Panama](https://openjdk.org/projects/panama/), [JDK 28](https://openjdk.org/projects/jdk/28/)
- Leyden(목표: 시작 시간, 최고 성능 도달 시간, 메모리 사용량 개선):
  - JEP 483 AOT Class Loading & Linking (JDK 24)
  - JEP 514 AOT 명령줄 ergonomics, JEP 515 AOT Method Profiling (JDK 25)
  - JEP 516 AOT Object Caching with Any GC (JDK 26)
  - JEP 544 AOT Code Compilation (JDK 28 예정)

  — [Project Leyden](https://openjdk.org/projects/leyden/)
- Valhalla: 2026년 8월에 JEP 401 Value Objects (Preview)와 JEP 539 Strict Field Initialization in the JVM (Preview)이 통합되었고 JDK 28에 포함됩니다. — [Project Valhalla](https://openjdk.org/projects/valhalla/)
- 런타임 기본값 변화:
  - JDK 25: Compact Object Headers(JEP 519), Generational Shenandoah(JEP 521), 32-bit x86 포트 제거(JEP 503)
  - JDK 27: G1이 모든 환경의 기본 GC(JEP 523), Compact Object Headers 기본 활성(JEP 534), TLS 1.3 PQ 하이브리드 키 교환(JEP 527)
  - JDK 28: Shenandoah generational 모드 기본(JEP 535), Simple JSON API incubator(JEP 540), macOS/x64 포트 제거 예정 deprecate(JEP 541)

  — [JDK 25](https://openjdk.org/projects/jdk/25/), [JDK 27](https://openjdk.org/projects/jdk/27/), [JDK 28](https://openjdk.org/projects/jdk/28/)

### Inferences
- LTS 기준으로 보면 21에서 virtual threads, 25에서 scoped values와 Leyden AOT 1단계, compact source를 얻습니다. structured concurrency 정식과 Valhalla preview는 다음 LTS인 29를 기다려야 합니다.

### Gaps
- Amber JEP 286~458의 정식 릴리스 번호는 이번에 개별 JEP 페이지로 확인하지 않았습니다. 이 때문에 표에서 해당 칸을 비워 두었습니다. 기존 지식으로는 286은 10, 361은 14, 395는 16, 409는 17, 441과 440은 21입니다.
- Loom 위키 페이지는 오류로 열리지 않았습니다.

## 6. 주요 생태계의 최소 Java 버전 (마이그레이션 맥락)

### Takeaway
Spring Framework 6과 7, Spring Boot 3과 4, Jakarta EE 11은 모두 Java 17을 최소 요구사항으로 둡니다. Spring 7은 JDK 25 사용을 권장합니다. Java 8에 머무르면 Spring 5.3과 javax 기반 Java EE 8까지만 쓸 수 있습니다.

### Cited Findings
- Spring Framework 지원 JDK 범위:
  - 7.x: JDK 17–25+
  - 6.2: JDK 17–25
  - 5.3: JDK 8–21

  Spring은 LTS(17/21/25)에서 완전히 테스트합니다. 중간 릴리스는 best-effort로 지원합니다. 원문: "We recommend JDK 25 or higher for production use with Spring Framework 7.x."
  EE 호환 범위: 7.x는 Jakarta EE 11–12, 6.2는 Jakarta EE 9–10, 5.3은 Java EE 7–8(javax)입니다. — [Spring Framework Versions wiki](https://github.com/spring-projects/spring-framework/wiki/Spring-Framework-Versions)
- Spring Boot 4.0.0(2025-11-20): "First class support for Java 25 (whilst retaining Java 17 compatibility)". — [spring.io blog](https://spring.io/blog/2025/11/20/spring-boot-4-0-0-available-now)
- Spring Boot 4.2.0은 "requires at least Java 17 and is compatible with versions up to and including Java 27"이며, Spring Framework 7.1.0 이상이 필요합니다. — [Spring Boot System Requirements](https://docs.spring.io/spring-boot/system-requirements.html)
- Jakarta EE 11의 최소 Java SE 버전은 "Java SE 17 or higher"입니다. Records 지원, Virtual Threads 인지, Jakarta Data 1.0, SecurityManager 요구 제거가 포함됩니다. — [Jakarta EE Platform 11](https://jakarta.ee/specifications/platform/11/)

### Inferences
- Java 8에서 마이그레이션한다면 최소 목표는 17입니다. 다만 Oracle과 Microsoft의 17 지원 종료가 다가오고(Oracle Premier는 2026-09 종료), Spring이 25를 권장하므로 새로 이전한다면 21 또는 25 LTS가 합리적입니다.

### Gaps
- Spring Boot 3.x의 OSS 지원 종료일은 확인하지 못했습니다.
- Jakarta EE 12의 최소 Java 버전은 확인하지 못했습니다.
- Quarkus와 Micronaut 등 다른 프레임워크의 기준 버전은 확인하지 못했습니다.
