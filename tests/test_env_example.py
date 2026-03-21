from pathlib import Path


def test_env_example_exists() -> None:
    assert Path(".env.example").exists()
