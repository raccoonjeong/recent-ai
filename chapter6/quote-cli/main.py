import argparse
import json
import random
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from mcp.server.fastmcp import FastMCP
mcp= FastMCP("quote") # 1 서버 객체 생성
DB_FILE = Path(__file__).parent / "quotes.db"
SEED_FILE = Path(__file__).parent / "quotes.json"  # 최초 1회 DB로 옮겨 올 기존 데이터
SCHEMA_VERSION = 1


class SeedError(ValueError):
    """초기 명언 파일(SEED_FILE)을 읽거나 해석할 수 없을 때 발생합니다."""


def _read_seed() -> list[tuple[str, str]]:
    """SEED_FILE을 읽어 (text, author) 목록으로 검증·변환합니다."""
    try:
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:  # ValueError: JSONDecodeError, UnicodeDecodeError
        raise SeedError(str(e)) from e
    if not isinstance(seed, list):
        raise SeedError("최상위 값은 명언 객체의 배열이어야 합니다.")
    rows = []
    for n, q in enumerate(seed):
        if not isinstance(q, dict):
            raise SeedError(f"{n}번째 항목이 객체가 아닙니다.")
        text, author = q.get("text"), q.get("author", "작자 미상")
        if not isinstance(text, str) or not text.strip():
            raise SeedError(f"{n}번째 항목의 text가 비어 있거나 문자열이 아닙니다.")
        if not isinstance(author, str) or not author.strip():
            raise SeedError(f"{n}번째 항목의 author가 비어 있거나 문자열이 아닙니다.")
        rows.append((text.strip(), author.strip()))
    return rows


def connect() -> sqlite3.Connection:
    """DB에 연결하고, 스키마가 없으면 만든 뒤 SEED_FILE의 명언을 옮겨 옵니다."""
    # isolation_level=None: 트랜잭션을 직접 관리해 DDL까지 하나의 트랜잭션으로 묶음
    conn = sqlite3.connect(DB_FILE, isolation_level=None)
    try:
        if conn.execute("PRAGMA user_version").fetchone()[0] < SCHEMA_VERSION:
            # 쓰기 잠금을 먼저 잡고 버전을 다시 확인해, 동시에 처음 실행돼도 한 번만 이관
            conn.execute("BEGIN IMMEDIATE")
            try:
                if conn.execute("PRAGMA user_version").fetchone()[0] < SCHEMA_VERSION:
                    conn.execute(
                        "CREATE TABLE IF NOT EXISTS quotes ("
                        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
                        " text TEXT NOT NULL,"
                        " author TEXT NOT NULL)"
                    )
                    if SEED_FILE.exists():
                        conn.executemany(
                            "INSERT INTO quotes (text, author) VALUES (?, ?)",
                            _read_seed(),
                        )
                    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
                conn.execute("COMMIT")
            except BaseException:
                conn.execute("ROLLBACK")
                raise
    except BaseException:
        conn.close()
        raise
    return conn


def load_quotes() -> list:
    with closing(connect()) as conn:
        rows = conn.execute("SELECT text, author FROM quotes ORDER BY id").fetchall()
    return [{"text": text, "author": author} for text, author in rows]

@mcp.tool() # 2 무작위 명언 반환 도구
def get_random_quote() -> str:
    """무작위 명언 한 개를 반환합니다."""
    quotes = load_quotes()
    if not quotes:
        return "등록된 명언이 없습니다."
    quote = random.choice(quotes)
    return f'{quote["text"]} - {quote["author"]}'

@mcp. tool() # 3 명언 추가 도구(쓰기)
def add_quote(text: str, author: str) -> str:
    """새 명언을 명언 목록에 추가합니다."""
    text, author = text.strip(), author.strip()
    if not text or not author:
        raise ValueError("명언 본문과 저자는 비어 있을 수 없습니다.")
    with closing(connect()) as conn:
        conn.execute("INSERT INTO quotes (text, author) VALUES (?, ?)", (text, author))
        count = conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]
    return f"명언을 추가했습니다. 현재 {count}개입니다."

@mcp.resource("quote://all") # 4 214
def all_quotes() -> str:
    """전체 명언 목록을 반환합니다."""
    return json.dumps(load_quotes(), ensure_ascii=False, indent=2)

@mcp.prompt() # 5 프롬프트
def quote_post(topic: str) -> str:
    """명언을 인용한 짧은 글을 작성합니다."""
    return (
        f"등록된 명언 중 '{topic}' 주제와 가장 어울리는 것을 quote://all에서 고르고, "
        "그 명언을 인용한 세 문단 분량의 짧은 글을 작성해주세요."
    )

def search_quotes(keyword: str, quotes: list | None = None) -> list:
    """본문(text)에 키워드가 포함된 명언만 반환합니다. 대소문자는 구분하지 않습니다."""
    if quotes is None:
        quotes = load_quotes()
    needle = keyword.casefold()
    return [q for q in quotes if needle in str(q.get("text", "")).casefold()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="명언 MCP 서버 / 명언 검색 CLI")
    parser.add_argument(
        "--search",
        metavar="키워드",
        help="명언 본문에 키워드가 포함된 항목만 출력하고 종료합니다.",
    )
    args = parser.parse_args(argv)

    if args.search is None:
        mcp.run()  # 6 옵션이 없으면 stdio 전송으로 서버 실행
        return 0

    keyword = args.search.strip()
    if not keyword:
        parser.error("--search 키워드는 비어 있을 수 없습니다.")

    try:
        matches = search_quotes(keyword)
    except sqlite3.Error as e:
        print(f"명언 DB를 읽을 수 없습니다({DB_FILE}): {e}", file=sys.stderr)
        return 2
    except SeedError as e:
        print(f"초기 명언 파일 형식이 올바르지 않습니다({SEED_FILE}): {e}", file=sys.stderr)
        return 2

    if not matches:
        print(f"'{keyword}'이(가) 포함된 명언이 없습니다.")
        return 1
    for q in matches:
        print(f'{q["text"]} - {q.get("author", "작자 미상")}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
