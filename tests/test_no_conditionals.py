"""Enforce the coach's fixed-flow, no-branch source constraint."""

import ast
from itertools import chain
from pathlib import Path
from token import NAME
from tokenize import generate_tokens


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PYTHON_ROOTS = (PROJECT_ROOT / "src", PROJECT_ROOT / "tests")
BLOCKED_NODES = (ast.If, ast.IfExp, ast.Match)
BLOCKED_NAME_TOKENS = frozenset(
    (
        "i" + "f",
        "el" + "i" + "f",
        "el" + "s" + "e",
        "mat" + "c" + "h",
        "ca" + "s" + "e",
    )
)


def _python_paths() -> tuple[Path, ...]:
    groups = map(lambda root: root.rglob("*.py"), PYTHON_ROOTS)
    return tuple(chain.from_iterable(groups))


def _tree(path: Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_no_branch_nodes() -> None:
    violations: list[tuple[str, int, str]] = []
    for path in _python_paths():
        nodes = filter(lambda node: isinstance(node, BLOCKED_NODES), ast.walk(_tree(path)))
        violations.extend(
            map(
                lambda node: (str(path), node.lineno, type(node).__name__),
                nodes,
            )
        )
    assert violations == []


def test_no_conditional_comprehensions() -> None:
    violations: list[tuple[str, int]] = []
    for path in _python_paths():
        nodes = ast.walk(_tree(path))
        generators = chain.from_iterable(map(lambda node: getattr(node, "generators", ()), nodes))
        filtered_generators = filter(lambda generator: len(generator.ifs) > 0, generators)
        violations.extend(
            map(
                lambda generator: (str(path), generator.target.lineno),
                filtered_generators,
            )
        )
    assert violations == []


def test_no_blocked_name_tokens() -> None:
    violations: list[tuple[str, int, str]] = []
    for path in _python_paths():
        tokens = generate_tokens(path.open(encoding="utf-8").readline)
        blocked = filter(
            lambda item: item.type == NAME and item.string in BLOCKED_NAME_TOKENS,
            tokens,
        )
        violations.extend(
            map(
                lambda item: (str(path), item.start[0], item.string),
                blocked,
            )
        )
    assert violations == []
