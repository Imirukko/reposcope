from click.testing import CliRunner
from pathlib import Path
from reposcope.cli import main


def test_cli_analyze(tmp_path: Path) -> None:
    runner = CliRunner()
    out_dir = tmp_path / "out"
    
    # Запускаем команду analyze с указанием временной папки
    result = runner.invoke(main, ["analyze", str(tmp_path), "--out", str(out_dir)])
    
    # Проверяем, что команда выполнилась успешно (exit code 0)
    assert result.exit_code == 0
    assert "Отчеты успешно созданы" in result.output
    
    # Проверяем, что файлы реально появились
    assert (out_dir / "report.json").exists()
    assert (out_dir / "report.html").exists()