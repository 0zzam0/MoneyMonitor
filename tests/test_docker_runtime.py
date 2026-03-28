from pathlib import Path


def test_docker_runtime_files_exist() -> None:
    assert Path("docker-compose.yml").exists()
    assert Path("Dockerfile.backend").exists()
    assert Path("Dockerfile.frontend").exists()


def test_docker_compose_defines_full_stack() -> None:
    compose = Path("docker-compose.yml").read_text(encoding="utf-8")

    assert "frontend:" in compose
    assert "backend:" in compose
    assert "db:" in compose
    assert "VITE_BACKEND_PROXY_TARGET" in compose
