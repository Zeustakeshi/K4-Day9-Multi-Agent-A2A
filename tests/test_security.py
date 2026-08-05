"""Regression checks for repository secret hygiene."""

from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCANNED_SUFFIXES = frozenset((".py", ".md", ".json", ".toml"))
SCANNED_NAMES = frozenset((".gitignore", ".env.example"))
SECRET_PATTERN = re.compile("sk-" + "(?:or-v1-)?" + "[A-Za-z0-9_-]{16,}")


def _scanned_paths() -> tuple[Path, ...]:
    candidates = PROJECT_ROOT.rglob("*")
    return tuple(
        filter(
            lambda path: path.is_file()
            and path.name != ".env"
            and ".git" not in path.parts
            and ".venv" not in path.parts
            and (
                path.suffix.lower() in SCANNED_SUFFIXES
                or path.name in SCANNED_NAMES
            ),
            candidates,
        )
    )


def test_no_openrouter_secret_in_repository_files() -> None:
    contents = map(
        lambda path: (path, path.read_text(encoding="utf-8", errors="ignore")),
        _scanned_paths(),
    )
    hits = tuple(
        map(
            lambda item: str(item[0]),
            filter(lambda item: SECRET_PATTERN.search(item[1]) is not None, contents),
        )
    )
    assert hits == ()


def test_env_rules_keep_secrets_local() -> None:
    ignore_text = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
    example_text = (PROJECT_ROOT / ".env.example").read_text(encoding="utf-8")
    assert ".env" in ignore_text.splitlines()
    assert "!.env.example" in ignore_text.splitlines()
    assert example_text.strip() == "OPENROUTER_API_KEY="
