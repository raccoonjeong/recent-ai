import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import main  # noqa: E402

SAMPLE = [
    {"text": "단순함은 신뢰성의 전제 조건이다.", "author": "다익스트라"},
    {"text": "Talk is cheap. Show me the code.", "author": "Linus"},
    {"text": "코드를 보여 달라.", "author": "리누스"},
]


@pytest.fixture
def quotes_file(tmp_path, monkeypatch):
    """SAMPLE을 시드로 쓰는 임시 SQLite DB를 사용하도록 설정합니다."""
    seed = tmp_path / "quotes.json"
    seed.write_text(json.dumps(SAMPLE, ensure_ascii=False), encoding="utf-8")
    db = tmp_path / "quotes.db"
    monkeypatch.setattr(main, "SEED_FILE", seed)
    monkeypatch.setattr(main, "DB_FILE", db)
    return db


def test_search_quotes_matches_text_only():
    # 저자 이름(리누스)은 검색 대상이 아님
    assert main.search_quotes("리누스", SAMPLE) == []
    assert main.search_quotes("코드", SAMPLE) == [SAMPLE[2]]


def test_search_quotes_case_insensitive():
    assert main.search_quotes("CODE", SAMPLE) == [SAMPLE[1]]


def test_cli_prints_matches(quotes_file, capsys):
    assert main.main(["--search", "단순함"]) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["단순함은 신뢰성의 전제 조건이다. - 다익스트라"]


def test_cli_no_match_returns_1(quotes_file, capsys):
    assert main.main(["--search", "우주"]) == 1
    assert "포함된 명언이 없습니다" in capsys.readouterr().out


def test_cli_strips_keyword(quotes_file, capsys):
    assert main.main(["--search", "  코드  "]) == 0
    assert "코드를 보여 달라." in capsys.readouterr().out


@pytest.mark.parametrize("kw", ["", "   "])
def test_cli_rejects_empty_keyword(quotes_file, kw):
    with pytest.raises(SystemExit) as exc:
        main.main(["--search", kw])
    assert exc.value.code == 2


def test_cli_missing_argument_value():
    with pytest.raises(SystemExit) as exc:
        main.main(["--search"])
    assert exc.value.code == 2


def test_seed_migrated_once(quotes_file):
    assert main.load_quotes() == SAMPLE
    # 두 번째 연결에서 시드가 다시 들어가면 안 됨
    assert main.load_quotes() == SAMPLE


def test_add_quote_persists(quotes_file):
    msg = main.add_quote("  새 명언  ", " 저자 ")
    assert "4개" in msg
    assert main.load_quotes()[-1] == {"text": "새 명언", "author": "저자"}
    assert "새 명언" in main.all_quotes()


@pytest.mark.parametrize("text,author", [("", "저자"), ("본문", "  ")])
def test_add_quote_rejects_empty(quotes_file, text, author):
    with pytest.raises(ValueError):
        main.add_quote(text, author)
    assert main.load_quotes() == SAMPLE


def test_no_seed_starts_empty(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "SEED_FILE", tmp_path / "nope.json")
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.main(["--search", "코드"]) == 1
    assert "포함된 명언이 없습니다" in capsys.readouterr().out


def test_cli_invalid_seed(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "quotes.json"
    bad.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(main, "SEED_FILE", bad)
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.main(["--search", "코드"]) == 2
    assert "형식이 올바르지 않습니다" in capsys.readouterr().err
    # 실패한 이관(테이블 생성 포함)은 롤백되어 다음 실행 때 다시 시도됨
    bad.write_text(json.dumps(SAMPLE, ensure_ascii=False), encoding="utf-8")
    assert main.load_quotes() == SAMPLE


@pytest.mark.parametrize(
    "content",
    [
        '{"text": "x"}',  # 최상위가 배열이 아님
        '["문자열"]',  # 항목이 객체가 아님
        '[{"author": "a"}]',  # text 없음
        '[{"text": "x", "author": null}]',  # null 값
        '[{"text": "   ", "author": "a"}]',  # 공백 text
    ],
)
def test_cli_invalid_seed_items(tmp_path, monkeypatch, capsys, content):
    seed = tmp_path / "quotes.json"
    seed.write_text(content, encoding="utf-8")
    monkeypatch.setattr(main, "SEED_FILE", seed)
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.main(["--search", "x"]) == 2
    assert "형식이 올바르지 않습니다" in capsys.readouterr().err


def test_cli_non_utf8_seed(tmp_path, monkeypatch, capsys):
    seed = tmp_path / "quotes.json"
    seed.write_bytes('[{"text": "코드"}]'.encode("cp949"))
    monkeypatch.setattr(main, "SEED_FILE", seed)
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.main(["--search", "코드"]) == 2
    assert "형식이 올바르지 않습니다" in capsys.readouterr().err


def test_seed_default_author(tmp_path, monkeypatch):
    seed = tmp_path / "quotes.json"
    seed.write_text('[{"text": "무명"}]', encoding="utf-8")
    monkeypatch.setattr(main, "SEED_FILE", seed)
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.load_quotes() == [{"text": "무명", "author": "작자 미상"}]


def test_seed_changes_ignored_after_migration(quotes_file):
    main.load_quotes()
    main.SEED_FILE.write_text("[]", encoding="utf-8")
    assert main.load_quotes() == SAMPLE


def test_all_quotes_is_json(quotes_file):
    assert json.loads(main.all_quotes()) == SAMPLE


def test_random_quote(quotes_file):
    assert main.get_random_quote() in {f"{q['text']} - {q['author']}" for q in SAMPLE}


def test_random_quote_empty_db(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "SEED_FILE", tmp_path / "nope.json")
    monkeypatch.setattr(main, "DB_FILE", tmp_path / "quotes.db")
    assert main.get_random_quote() == "등록된 명언이 없습니다."


def test_cli_corrupt_db(tmp_path, monkeypatch, capsys):
    db = tmp_path / "quotes.db"
    db.write_bytes(b"this is not a sqlite database" * 10)
    monkeypatch.setattr(main, "DB_FILE", db)
    assert main.main(["--search", "코드"]) == 2
    assert "DB를 읽을 수 없습니다" in capsys.readouterr().err


def test_no_option_runs_server(monkeypatch):
    called = []
    monkeypatch.setattr(main.mcp, "run", lambda: called.append(True))
    assert main.main([]) == 0
    assert called == [True]


def test_gitignore_excludes_sqlite_db():
    # quotes.db(및 저널/WAL 파일)는 사용자 데이터이므로 저장소에서 제외, 시드 quotes.json 은 추적
    root = Path(__file__).resolve().parent.parent
    lines = {
        line.strip()
        for line in (root / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    for name in ("quotes.db", "quotes.db-journal", "quotes.db-wal", "quotes.db-shm"):
        assert name in lines
    assert "quotes.json" not in lines
