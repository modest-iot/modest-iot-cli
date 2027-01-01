"""Check that Python package modules and definitions have docstrings."""

import ast
from pathlib import Path


def test_package_modules_classes_and_callables_have_docstrings() -> None:
    """Require a non-empty docstring for every package module and definition.

    Returns:
        ``None``.
    """
    package_root = Path(__file__).parents[1] / "src" / "modest_iot_cli"
    undocumented: list[str] = []

    for source_path in sorted(package_root.rglob("*.py")):
        module = ast.parse(
            source_path.read_text(encoding="utf-8"), filename=str(source_path)
        )
        relative_path = source_path.relative_to(package_root.parent.parent)
        for node in ast.walk(module):
            if not isinstance(
                node,
                (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
            ):
                continue
            if ast.get_docstring(node) and ast.get_docstring(node).strip():
                continue

            if isinstance(node, ast.Module):
                undocumented.append(f"{relative_path}:1: module")
            else:
                undocumented.append(
                    f"{relative_path}:{node.lineno}: {type(node).__name__} {node.name}"
                )

    assert not undocumented, "Missing docstrings:\n" + "\n".join(undocumented)
