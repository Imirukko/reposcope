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

    json_data_str = json.dumps(data, ensure_ascii=False)

    # 2. Генерация HTML
    html_content = f"""
<!DOCTYPE html>
<html lang="ru" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RepoScope Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.0.0"></script>
    <style>
        :root[data-theme="dark"] {{
            --bg: #0d1117; --card-bg: #161b22; --border: #30363d;
            --text: #c9d1d9; --text-muted: #8b949e;
            --accent: #58a6ff; --success: #3fb950; --purple: #bc8cff;
            --header-bg: rgba(13, 17, 23, 0.8);
        }}
        :root[data-theme="light"] {{
            --bg: #f6f8fa; --card-bg: #ffffff; --border: #d0d7de;
            --text: #24292f; --text-muted: #57606a;
            --accent: #0969da; --success: #1a7f37; --purple: #8250df;
            --header-bg: rgba(246, 248, 250, 0.8);
        }}
        * {{
            box-sizing: border-box;
            transition: background-color 0.3s, color 0.3s;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica,
                Arial, sans-serif;
            background-color: var(--bg); color: var(--text);
            margin: 0; padding: 0;
        }}
        .header {{
            position: sticky; top: 0; z-index: 100;
            background: var(--header-bg); backdrop-filter: blur(10px);
            border-bottom: 1px solid var(--border);
            padding: 15px 40px; display: flex; justify-content: space-between;
            align-items: center;
        }}
        .header h1 {{
            margin: 0; font-size: 1.5rem; font-weight: 700;
            background: linear-gradient(90deg, var(--accent), var(--purple));
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }}
        .header-controls {{ display: flex; gap: 15px; align-items: center; }}
        .btn {{
            background: var(--card-bg); border: 1px solid var(--border);
            color: var(--text); padding: 8px 16px; border-radius: 6px;
            cursor: pointer; font-weight: 600; text-decoration: none;
            display: flex; align-items: center; gap: 8px; font-size: 0.9rem;
        }}
        .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
        .container {{ max-width: 1000px; margin: 40px auto; padding: 0 20px; }}
        .subtitle {{ color: var(--text-muted); margin-bottom: 30px; }}
        .section-title {{
            font-size: 1.2rem; border-bottom: 1px solid var(--border);
            padding-bottom: 10px; margin-top: 40px; margin-bottom: 20px;
        }}
        .grid {{ display: grid; gap: 20px; }}
        .grid-2 {{ grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }}
        .grid-3 {{ grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }}
        .card {{
            background-color: var(--card-bg); border: 1px solid var(--border);
            border-radius: 12px; padding: 24px; display: flex;
            flex-direction: column; cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
        }}
        .card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.15);
            border-color: var(--accent);
        }}
        .card-header {{
            display: flex; justify-content: space-between;
            align-items: center; margin-bottom: 16px;
        }}
        .card-title {{
            font-size: 0.9rem; color: var(--text-muted); font-weight: 600;
            margin: 0; text-transform: uppercase; letter-spacing: 0.5px;
        }}
        .icon {{ font-size: 1.5rem; }}
        .metric-value {{
            font-size: 3rem; font-weight: 800; line-height: 1; margin-bottom: 8px;
        }}
        .accent {{ color: var(--accent); }}
        .success {{ color: var(--success); }}
        .metric-label {{ color: var(--text-muted); font-size: 0.85rem; }}
        dialog {{
            border: 1px solid var(--border); border-radius: 12px;
            background: var(--card-bg); color: var(--text);
            padding: 0; max-width: 600px; width: 100%;
            box-shadow: 0 20px 40px rgba(0,0,0,0.5);
        }}
        dialog::backdrop {{
            background: rgba(0,0,0,0.6); backdrop-filter: blur(2px);
        }}
        .modal-header {{
            display: flex; justify-content: space-between; align-items: center;
            padding: 20px; border-bottom: 1px solid var(--border);
        }}
        .modal-header h2 {{ margin: 0; font-size: 1.2rem; }}
        .close-btn {{
            background: none; border: none; font-size: 1.5rem;
            color: var(--text-muted); cursor: pointer;
        }}
        .close-btn:hover {{ color: var(--text); }}
        .modal-body {{ padding: 20px; }}
        .author-list {{ list-style: none; padding: 0; margin: 0; }}
        .author-list li {{
            padding: 12px 10px; border-bottom: 1px solid var(--border);
            display: flex; align-items: center; justify-content: space-between;
        }}
        .author-name {{ display: flex; align-items: center; gap: 10px; }}
        .author-count {{
            color: var(--text-muted); font-size: 0.9rem; font-weight: 600;
            background: var(--border); padding: 4px 8px; border-radius: 12px;
        }}
        .chart-container {{ position: relative; height: 300px; width: 100%; }}
    </style>
</head>
<body>
    <header class="header">
        <h1>RepoScope Dashboard</h1>
        <div class="header-controls">
            <button class="btn" onclick="toggleTheme()" id="theme-btn">🌙 Тема</button>
            <a href="https://github.com/Imirukko/reposcope" class="btn" target="_blank">
                GitHub
            </a>
        </div>
    </header>

    <div class="container">
        <p class="subtitle">
            Анализ ветки <b>{branch}</b>. Нажми на карточку для деталей.
        </p>

        <h2 class="section-title">📦 Git Метрики</h2>
        <div class="grid grid-2">
            <div class="card" onclick="openModal('commits')">
                <div class="card-header">
                    <h3 class="card-title">Всего коммитов</h3>
                    <span class="icon">📝</span>
                </div>
                <div class="metric-value accent">{commits}</div>
                <div class="metric-label">История изменений</div>
            </div>

            <div class="card" onclick="openModal('authors')">
                <div class="card-header">
                    <h3 class="card-title">Авторы</h3>
                    <span class="icon">👥</span>
                </div>
                <div class="metric-value accent">{authors}</div>
                <div class="metric-label">Уникальные контрибьюторы</div>
            </div>
        </div>

        <h2 class="section-title">🐍 Код Метрики</h2>
        <div class="grid grid-3">
            <div class="card" onclick="openModal('files')">
                <div class="card-header">
                    <h3 class="card-title">Python файлы</h3>
                    <span class="icon">📁</span>
                </div>
                <div class="metric-value success">{py_files}</div>
                <div class="metric-label">Проанализировано</div>
            </div>

            <div class="card" onclick="openModal('loc')">
                <div class="card-header">
                    <h3 class="card-title">Строк кода</h3>
                    <span class="icon">💻</span>
                </div>
                <div class="metric-value success">{loc}</div>
                <div class="metric-label">LOC</div>
            </div>

            <div class="card" onclick="openModal('complexity')">
                <div class="card-header">
                    <h3 class="card-title">Сложность</h3>
                    <span class="icon">🧠</span>
                </div>
                <div class="metric-value">{complexity}</div>
                <div class="metric-label">Средняя цикломатическая</div>
            </div>
        </div>
    </div>

    <dialog id="info-modal">
        <div class="modal-header">
            <h2 id="modal-title">Заголовок</h2>
            <button class="close-btn" onclick="closeModal()">×</button>
        </div>
        <div class="modal-body" id="modal-body"></div>
    </dialog>

    <script>
        // Регистрируем плагин для отображения цифр на графиках
        Chart.register(ChartDataLabels);

        const data = {json_data_str};
        const themeBtn = document.getElementById('theme-btn');
        const modal = document.getElementById('info-modal');
        let currentChart = null;

        function closeModal() {{
            modal.close();
        }}

        function updateThemeBtn(theme) {{
            const isDark = theme === 'dark';
            themeBtn.innerText = isDark ? '🌙 Тема' : '☀️ Тема';
        }}

        function toggleTheme() {{
            const html = document.documentElement;
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-theme', newTheme);
            updateThemeBtn(newTheme);
            localStorage.setItem('theme', newTheme);
        }}

        const savedTheme = localStorage.getItem('theme') || 'dark';
        document.documentElement.setAttribute('data-theme', savedTheme);
        updateThemeBtn(savedTheme);

        function openModal(type) {{
            const modalTitle = document.getElementById('modal-title');
            const modalBody = document.getElementById('modal-body');
            modalTitle.innerText = '';
            modalBody.innerHTML = '';

            if (currentChart) {{
                currentChart.destroy();
                currentChart = null;
            }}

            if (type === 'authors') {{
                modalTitle.innerText = 'Топ авторов';
                const list = document.createElement('ul');
                list.className = 'author-list';

                Object.entries(data.git.authors).forEach(([name, count]) => {{
                    const li = document.createElement('li');
                    li.innerHTML = `
                        <div class="author-name">
                            <span>👤</span> ${{name}}
                        </div>
                        <div class="author-count">${{count}} коммитов</div>
                    `;
                    list.appendChild(li);
                }});

                if (Object.keys(data.git.authors).length === 0) {{
                    list.innerHTML = '<li>Нет данных</li>';
                }}
                modalBody.appendChild(list);
            }} else {{
                modalTitle.innerText = 'Визуализация';
                const chartDiv = document.createElement('div');
                chartDiv.className = 'chart-container';
                const canvas = document.createElement('canvas');
                chartDiv.appendChild(canvas);
                modalBody.appendChild(chartDiv);

                let chartData = {{}};
                let chartType = 'bar';
                let customOptions = {{}};

                const textColor = getComputedStyle(document.body)
                    .getPropertyValue('--text');
                const mutedColor = getComputedStyle(document.body)
                    .getPropertyValue('--text-muted');

                if (type === 'commits') {{
                    modalTitle.innerText = 'Всего коммитов';
                    chartType = 'doughnut';
                    chartData = {{
                        labels: ['Коммиты'],
                        datasets: [{{
                            data: [data.git.total_commits],
                            backgroundColor: ['#58a6ff'],
                            borderWidth: 0
                        }}]
                    }};
                }} else if (type === 'files') {{
                    modalTitle.innerText = 'Python файлы';
                    chartType = 'doughnut';
                    chartData = {{
                        labels: ['Python', 'Остальные'],
                        datasets: [{{
                            data: [data.code.python_files, 1],
                            backgroundColor: ['#3fb950', '#30363d'],
                            borderWidth: 0
                        }}]
                    }};
                }} else if (type === 'loc') {{
                    modalTitle.innerText = 'Строки кода (LOC)';
                    chartType = 'bar';
                    chartData = {{
                        labels: ['Строк кода'],
                        datasets: [{{
                            label: 'Строк',
                            data: [data.code.total_lines],
                            backgroundColor: ['#3fb950'],
                            borderRadius: 6
                        }}]
                    }};
                    customOptions = {{
                        indexAxis: 'y', // Горизонтальный бар
                        scales: {{
                            x: {{ ticks: {{ color: mutedColor }} }},
                            y: {{ ticks: {{ color: textColor }} }}
                        }}
                    }};
                }} else if (type === 'complexity') {{
                    modalTitle.innerText = 'Сложность (0-10)';
                    chartType = 'doughnut';
                    // Спидометр: считаем остаток до 10
                    const maxScore = 10;
                    const currentScore = data.code.avg_complexity;
                    const remainingScore = Math.max(0, maxScore - currentScore);

                    chartData = {{
                        labels: ['Сложность', 'Запас'],
                        datasets: [{{
                            data: [currentScore, remainingScore],
                            backgroundColor: [
                                currentScore > 5 ? '#f85149' : '#3fb950',
                                'transparent'
                            ],
                            borderWidth: 0,
                            circumference: 180, // Полукруг
                            rotation: 270 // Поворот, чтобы было похоже на спидометр
                        }}]
                    }};
                }}

                // Настройки для цифр на графиках
                const datalabelsConfig = {{
                    color: textColor,
                    font: {{ weight: 'bold', size: 16 }},
                    formatter: (value, context) => {{
                        // Не показываем цифру для прозрачного сектора
                        if (context.dataset.backgroundColor[context.dataIndex] === 'transparent') {{
                            return null;
                        }}
                        return value;
                    }}
                }};

                currentChart = new Chart(canvas, {{
                    type: chartType,
                    data: chartData,
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                labels: {{ color: textColor }},
                                display: chartType === 'doughnut' && type !== 'complexity'
                            }},
                            datalabels: datalabelsConfig
                        }},
                        ...customOptions
                    }}
                }});
            }}
            modal.showModal();
        }}
    </script>
</body>
</html>
"""
    html_file = out_dir / "report.html"
    html_file.write_text(html_content, encoding="utf-8")
