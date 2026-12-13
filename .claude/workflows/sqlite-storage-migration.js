export const meta = {
  name: 'sqlite-storage-migration',
  description: 'quote-cli의 JSON→SQLite 저장소 전환을 검증·보완하고 테스트로 확인',
  phases: [
    { title: 'Verify', detail: '테스트 실행 + 전환 완전성 리뷰 (병렬)' },
    { title: 'Fix', detail: '확인된 문제 수정, 문서/ignore 정리' },
    { title: 'Retest', detail: '최종 pytest' },
  ],
}

const ROOT = 'C:/DEV/recent-ai/chapter6/quote-cli'

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
          file: { type: 'string' },
          line: { type: 'number' },
          problem: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'file', 'problem', 'fix'],
      },
    },
  },
  required: ['findings'],
}

phase('Verify')
const [tests, review] = await parallel([
  () => agent(
    `${ROOT} 에서 \`uv run pytest -v\` 를 실행하고 통과/실패 수와 실패 원인을 요약하세요.`,
    { label: 'pytest', phase: 'Verify', agentType: 'test-runner' }),
  () => agent(
    `${ROOT}/main.py 는 명언 저장소를 quotes.json 직접 읽기/쓰기에서 SQLite(quotes.db)로 전환한 상태입니다.
최초 연결 시 PRAGMA user_version 으로 스키마를 만들고 quotes.json 을 시드로 1회 이관합니다.
다음을 검증하세요(코드는 수정하지 마세요):
1. 저장/조회 경로 중 아직 JSON 파일을 데이터 저장소로 쓰는 곳이 남아 있는지 (MCP tool/resource/prompt, CLI 모두).
2. 실제 quotes.json 을 스크래치 임시 폴더에 복사하고, DB_FILE/SEED_FILE 을 그 폴더로 바꾼 짧은 파이썬 스크립트(uv run python)로 이관을 실행해, 원본의 모든 항목이 순서대로 DB에 들어가는지 확인하세요. 프로젝트 폴더에 quotes.db 를 만들지 마세요.
3. 커넥션 누수, 트랜잭션/롤백, 동시 최초 실행, 예외→종료 코드 매핑의 정확성.
4. README.md 와 .gitignore 가 새 저장 방식(quotes.db)을 반영하는지.
실제로 재현했거나 코드로 확인한 문제만 보고하세요. 문제가 없으면 빈 배열.`,
    { label: 'review:sqlite', phase: 'Verify', schema: FINDINGS }),
])

const findings = (review?.findings ?? [])
log(`리뷰 결과 ${findings.length}건`)

let fixReport = '수정할 항목 없음'
if (findings.length) {
  phase('Fix')
  fixReport = await agent(
    `${ROOT} 에서 다음 검증된 문제들을 수정하세요. 범위는 JSON→SQLite 저장소 전환에 직접 관련된 것으로 한정합니다
(main.py, tests/test_search.py, README.md 의 저장 방식 설명, .gitignore 에 quotes.db 추가 등).
수정한 동작마다 테스트를 추가/갱신하고, 끝나면 \`uv run pytest -q\` 가 통과하는지 확인하세요. 프로젝트 폴더에 quotes.db 를 남기지 마세요.
테스트 기준 결과: ${tests ?? '(실행 실패)'}

문제 목록:
${JSON.stringify(findings, null, 2)}

마지막에 파일별 변경 요약과 적용하지 않은 항목(이유 포함)을 반환하세요.`,
    { label: 'fix', phase: 'Fix' })
}

phase('Retest')
const finalTests = await agent(
  `${ROOT} 에서 \`uv run pytest -v\` 를 실행하고 통과/실패 수와 실패 원인을 요약하세요.`,
  { label: 'pytest:final', phase: 'Retest', agentType: 'test-runner' })

return { initialTests: tests, findings, fixReport, finalTests }
