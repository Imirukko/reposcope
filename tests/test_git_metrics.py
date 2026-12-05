from pathlib import Path

import git
import pytest

from reposcope.git_metrics import get_git_metrics


@pytest.fixture
def dummy_repo(tmp_path: Path) -> Path:
    """Создает временный пустой git-репозиторий для теста."""
    repo = git.Repo.init(tmp_path)
    # Настраиваем юзера для временного репо
    repo.config_writer().set_value("user", "name", "Test User").release()
    repo.config_writer().set_value("user", "email", "test@example.com").release()

    # Создаем файл и делаем коммит
    file = tmp_path / "test.txt"
    file.write_text("hello")
    repo.index.add(["test.txt"])
    repo.index.commit("Initial commit")
    return tmp_path

def test_get_git_metrics_success(dummy_repo: Path) -> None:
    metrics = get_git_metrics(dummy_repo)
    assert metrics["error"] is None
    assert metrics["total_commits"] == 1
    assert metrics["authors_count"] == 1
    assert "Test User" in metrics["authors"]

def test_get_git_metrics_invalid_path() -> None:
    metrics = get_git_metrics(Path("no_such_path"))
    assert "error" in metrics
    assert metrics["total_commits"] == 0
