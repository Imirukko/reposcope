"""Генератор отчётов."""

import json
from pathlib import Path
from typing import Any


def generate_reports(data: dict[str, Any], out_dir: Path) -> None:
    """Генерирует JSON и HTML отчёты."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Генерация JSON
    json_file = out_dir / "report.json"
    json_file.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Достаем переменные, чтобы не делать длинные строки в HTML
    commits = data["git"].get("total_commits", 0)
    authors = data["git"].get("authors_count", 0)
    branch = data["git"].get("branch", "unknown")
    py_files = data["code"].get("python_files", 0)
    loc = data["code"].get("total_lines", 0)
    complexity = data["code"].get("avg_complexity", 0.0)

    # 2. Генерация HTML
    html_content = f"""
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>RepoScope Report</title>
    <style>
        body {{
            font-family: sans-serif;
            background: #0d1117;
            color: #c9d1d9;
            padding: 20px;
        }}
        .card {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 20px;
            margin-bottom: 20px;
            max-width: 600px;
        }}
        h1, h2 {{ color: #58a6ff; }}
        .metric {{
            font-size: 24px;
            font-weight: bold;
            color: #3fb950;
        }}
    </style>
</head>
<body>
    <h1>📊 RepoScope: Отчет о здоровье репозитория</h1>

    <div class="card">
        <h2>Git Метрики</h2>
        <p>Всего коммитов: <span class="metric">{commits}</span></p>
        <p>Уникальных авторов: <span class="metric">{authors}</span></p>
        <p>Текущая ветка: <b>{branch}</b></p>
    </div>

    <div class="card">
        <h2>Код Метрики</h2>
        <p>Python файлов: <span class="metric">{py_files}</span></p>
        <p>Строк кода (LOC): <span class="metric">{loc}</span></p>
        <p>Средняя сложность: <span class="metric">{complexity}</span></p>
    </div>
</body>
</html>
"""
    html_file = out_dir / "report.html"
    html_file.write_text(html_content, encoding="utf-8")
