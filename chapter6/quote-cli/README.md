# quote-cli

명언을 관리하는 MCP 서버이자, 명언을 검색하는 간단한 CLI입니다.

## 데이터 저장 방식

- 명언은 `main.py` 와 같은 폴더의 SQLite 데이터베이스 **`quotes.db`** 에 저장됩니다.
- `quotes.json` 은 **초기 데이터(시드)** 입니다. `quotes.db` 가 아직 없을 때(첫 연결 시) 한 번만
  DB로 가져오며, 가져온 뒤에는 DB의 `PRAGMA user_version` 이 1로 설정되어 다시 읽지 않습니다.
- 따라서 `quotes.db` 가 생긴 뒤에 `quotes.json` 을 수정해도 **반영되지 않습니다.**
  시드를 다시 가져오려면 `quotes.db` 를 삭제한 뒤 다시 실행하세요(그동안 `add_quote` 로 추가한 명언은 사라집니다).
- `quotes.json` 이 없으면 빈 DB로 시작합니다.
- `quotes.db` 는 사용자 데이터이므로 `.gitignore` 로 저장소에서 제외됩니다.

## MCP 서버 실행

```sh
uv run main.py
```

옵션 없이 실행하면 stdio 전송으로 MCP 서버가 실행됩니다.

- 도구: `get_random_quote`, `add_quote(text, author)`
- 리소스: `quote://all` (전체 명언 JSON)
- 프롬프트: `quote_post(topic)`

## 명언 검색 CLI

```sh
uv run main.py --search 코드
```

명언 본문(`text`)에 키워드가 포함된 항목을 `본문 - 저자` 형식으로 출력합니다.
대소문자는 구분하지 않으며, 저자 이름은 검색 대상이 아닙니다. 키워드 앞뒤 공백은 무시합니다.

종료 코드:

| 코드 | 의미 |
| --- | --- |
| 0 | 일치하는 명언이 있음 |
| 1 | 일치하는 명언이 없음 |
| 2 | DB/시드 파일 오류, 또는 빈 키워드 |

## 테스트

```sh
uv run pytest -q
```
