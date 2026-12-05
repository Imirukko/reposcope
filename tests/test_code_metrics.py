from pathlib import Path

from reposcope.code_metrics import get_code_metrics


def test_get_code_metrics_empty_dir(tmp_path: Path) -> None:
    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 0
    assert metrics["total_lines"] == 0
    assert metrics["avg_complexity"] == 0.0
    assert metrics["sloc"] == 0


def test_get_code_metrics_with_code(tmp_path: Path) -> None:
    code_file = tmp_path / "script.py"
    code_file.write_text(
        "def add(a, b):\n"
        "    # Комментарий\n"
        "    if a > 0:\n"
        "        return a + b\n"
        "    return b\n",
        encoding="utf-8"
    )

    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 1
    assert metrics["total_lines"] == 5
    assert metrics["sloc"] > 0
    assert metrics["comments"] == 1
    assert metrics["blank"] == 0
    assert metrics["avg_complexity"] > 1.0


def test_get_code_metrics_ignores_venv(tmp_path: Path) -> None:
    venv_dir = tmp_path / ".venv"
    venv_dir.mkdir()
    (venv_dir / "ignored.py").write_text("print('hello')", encoding="utf-8")

    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 0


def test_get_code_metrics_handles_broken_python(tmp_path: Path) -> None:
    broken_file = tmp_path / "broken.py"
    broken_file.write_text("def broken(:\n    pass", encoding="utf-8")

    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 1
    assert metrics["avg_complexity"] == 0.0
