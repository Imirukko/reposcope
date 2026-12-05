"""CLI интерфейс для RepoScope."""

from pathlib import Path

import click

from reposcope.code_metrics import get_code_metrics
from reposcope.git_metrics import get_git_metrics
from reposcope.report import generate_reports


@click.group()
def main() -> None:
    """RepoScope — анализатор здоровья вашего Git-репозитория."""


@main.command()
@click.argument("path", default=".", type=click.Path(exists=True, file_okay=False))
@click.option("--out", default="report", help="Папка для сохранения отчетов")
def analyze(path: str, out: str) -> None:
    """Проанализировать репозиторий и сгенерировать отчет."""
    repo_path = Path(path).resolve()
    out_path = Path(out).resolve()

    click.echo(f"🔍 Анализ репозитория: {repo_path}")
    
    git_data = get_git_metrics(repo_path)
    code_data = get_code_metrics(repo_path)
    
    data = {"git": git_data, "code": code_data}
    
    generate_reports(data, out_path)
    click.echo(f"✅ Отчеты успешно созданы в папке: {out_path}")
    click.echo("   - report.json")
    click.echo("   - report.html")


if __name__ == "__main__":
    main()