from pathlib import Path
from reposcope.code_metrics import get_code_metrics


def test_get_code_metrics_empty_dir(tmp_path: Path) -> None:
    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 0
    assert metrics["total_lines"] == 0
    assert metrics["avg_complexity"] == 0.0


def test_get_code_metrics_with_code(tmp_path: Path) -> None:
    # Создаем простой питон-файл
    code_file = tmp_path / "script.py"
    code_file.write_text(
        "def add(a, b):\n"
        "    if a > 0:\n"
        "        return a + b\n"
        "    return b\n",
        encoding="utf-8"
    )
    
    metrics = get_code_metrics(tmp_path)
    assert metrics["python_files"] == 1
    assert metrics["total_lines"] == 4
    # У функции if-else сложность будет больше 1 (в radon)
    assert metrics["avg_complexity"] > 1.0


def test_get_code_metrics_ignores_venv(tmp_path: Path) -> None:
    # Создаем папку .venv и файл в ней
    venv_dir = tmp_path / ".venv"
    venv_dir.mkdir()
    (venv_dir / "ignored.py").write_text("print('hello')", encoding="utf-8")
    
    metrics = get_code_metrics(tmp_path)
    # Файл в .venv не должен посчитаться
    assert metrics["python_files"] == 0


def test_get_code_metrics_handles_broken_python(tmp_path: Path) -> None:
    # Создаем файл с невалидным синтаксисом (radon упадет с ошибкой)
    broken_file = tmp_path / "broken.py"
    broken_file.write_text("def broken(:\n    pass", encoding="utf-8")
    
    metrics = get_code_metrics(tmp_path)
    # Он должен посчитаться в файлы, но сложность будет 0, так как сработал except
    assert metrics["python_files"] == 1
    assert metrics["avg_complexity"] == 0.0