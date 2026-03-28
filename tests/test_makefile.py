from pathlib import Path


def test_make_dev_sets_pythonpath() -> None:
    makefile = Path("Makefile").read_text(encoding="utf-8")

    assert "PYTHONPATH=src" in makefile


def test_makefile_installs_and_tests_frontend() -> None:
    makefile = Path("Makefile").read_text(encoding="utf-8")

    assert "npm install" in makefile
    assert "npm run typecheck" in makefile
    assert "npm run test:ui" in makefile
