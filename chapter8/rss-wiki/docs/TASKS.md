# RSS Wiki — TASKS

`docs/PRD.md`를 기반으로 한 MVP 구현 작업 목록. 한 번에 한 항목씩 구현하고, 항목마다 테스트를 작성한다.
네트워크와 LLM 호출은 테스트에서 모두 가짜(mock)로 대체한다.

- [x] 1. 프로젝트 초기화: `pyproject.toml`(uv), `src/rss_wiki` 패키지, pytest 설정, 스모크 테스트
- [x] 2. 설정 로딩: `feeds.yaml` / `topics.yaml` / `settings.yaml` 읽기·검증·기본값 (PRD §4.3, §4.8, §5)
- [x] 3. SQLite 저장소: `feeds`, `articles`, `runs`, `failures` 스키마와 CRUD, 글 처리 상태 (PRD §5)
- [x] 4. 피드 수집: feedparser 파싱, ETag/Last-Modified 조건부 요청, 재시도(지수 백오프 3회), 4xx·파싱 실패 처리, 연속 실패 카운트와 "비활성 의심" (PRD §4.5)
- [x] 5. 중복 제거: URL 정규화, GUID/URL 중복 판별, 비슷한 제목 묶기 (PRD §2.1)
- [x] 6. 본문 확보: RSS 본문 우선, 500자 미만이면 원문에서 추출, 실패 시 RSS 본문으로 계속, LLM 입력 8,000자 자르기 (PRD §2.1, §4.8)
- [x] 7. LLM 처리: 글 요약·분류(JSON), 주제 요약 갱신, 응답 검증과 재시도, 토큰 사용량 기록과 일일 한도 (PRD §4.3, §4.8)
- [x] 8. 위키 렌더링: 주제 페이지(현재 요약·주요 흐름·타임라인), 30일 초과 항목 아카이브, 인덱스 페이지, 원자적 파일 쓰기 (PRD §4.2, §7)
- [x] 9. 파이프라인: `run` 전체 흐름, 잠금 파일, 실패 큐 재처리, 멱등성, 한도 초과 시 이월, 실행 로그 (PRD §3, §4.5, §4.6)
- [x] 10. CLI: `run`, `feeds add/list/remove/import`(OPML), `topics suggest`, `retry`, `status` (PRD §3)
