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

    # Достаем переменные
    commits = data["git"].get("total_commits", 0)
    authors = data["git"].get("authors_count", 0)
    branch = data["git"].get("branch", "unknown")
    py_files = data["code"].get("python_files", 0)
    loc = data["code"].get("total_lines", 0)
    complexity = data["code"].get("avg_complexity", 0.0)

    # 2. Генерация HTML (современный дизайн)
    html_content = f"""
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RepoScope Report</title>
    <style>
        :root {{
            --bg: #0d1117;
            --card-bg: #161b22;
            --border: #30363d;
            --text: #c9d1d9;
            --text-muted: #8b949e;
            --accent: #58a6ff;
            --success: #3fb950;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica,
                Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 40px 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        .container {{
            max-width: 900px;
            width: 100%;
        }}
        h1 {{
            font-size: 2.5rem;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #58a6ff, #bc8cff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
        }}
        .subtitle {{
            text-align: center;
            color: var(--text-muted);
            margin-bottom: 40px;
            font-size: 1.1rem;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }}
        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 24px;
            transition: transform 0.2s, box-shadow 0.2s;
            display: flex;
            flex-direction: column;
        }}
        .card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.3);
            border-color: var(--accent);
        }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }}
        .card-title {{
            font-size: 1.1rem;
            color: var(--text-muted);
            font-weight: 600;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .icon {{
            font-size: 1.5rem;
        }}
        .metric-value {{
            font-size: 3rem;
            font-weight: 800;
            color: var(--text);
            line-height: 1;
            margin-bottom: 8px;
        }}
        .metric-value.success {{ color: var(--success); }}
        .metric-value.accent {{ color: var(--accent); }}
        .metric-label {{
            color: var(--text-muted);
            font-size: 0.9rem;
        }}
        .footer {{
            margin-top: 60px;
            text-align: center;
            color: var(--text-muted);
            font-size: 0.8rem;
        }}
        .footer a {{
            color: var(--accent);
            text-decoration: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>RepoScope Dashboard</h1>
        <p class="subtitle">Анализ здоровья репозитория <b>{branch}</b></p>

        <div class="grid">
            <!-- Git Metrics -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">Всего коммитов</h3>
                    <span class="icon">📦</span>
                </div>
                <div class="metric-value accent">{commits}</div>
                <div class="metric-label">История изменений</div>
            </div>

            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">Авторы</h3>
                    <span class="icon">👥</span>
                </div>
                <div class="metric-value accent">{authors}</div>
                <div class="metric-label">Уникальные контрибьюторы</div>
            </div>

            <!-- Code Metrics -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">Python файлы</h3>
                    <span class="icon">🐍</span>
                </div>
                <div class="metric-value success">{py_files}</div>
                <div class="metric-label">Проанализировано файлов</div>
            </div>

            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">Строк кода (LOC)</h3>
                    <span class="icon">📝</span>
                </div>
                <div class="metric-value success">{loc}</div>
                <div class="metric-label">Всего строк кода</div>
            </div>

            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">Сложность</h3>
                    <span class="icon">🧠</span>
                </div>
                <div class="metric-value">{complexity}</div>
                <div class="metric-label">Средняя цикломатическая</div>
            </div>
        </div>
    </div>

    <div class="footer">
        Сгенерировано инструментом <b>RepoScope</b><br>
        Проект доступен на <a href="https://github.com/Imirukko/reposcope">GitHub</a>
    </div>
</body>
</html>
"""
    html_file = out_dir / "report.html"
    html_file.write_text(html_content, encoding="utf-8")
