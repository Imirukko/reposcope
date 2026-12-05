"""Модуль для анализа кода."""

from pathlib import Path
from typing import Any

import radon.complexity as radon_cc
import radon.raw as radon_raw


def get_code_metrics(repo_path: Path) -> dict[str, Any]:
    """Анализирует Python-файлы: строки кода, комментарии и сложность."""
    total_lines = 0
    total_complexity = 0
    files_count = 0
    sloc_total = 0
    comments_total = 0
    blank_total = 0

    # Ищем все .py файлы, игнорируя виртуальные окружения и сам .git
    for p in repo_path.rglob("*.py"):
        if any(part in p.parts for part in (".git", "venv", ".venv")):
            continue

        files_count += 1
        try:
            content = p.read_text(encoding="utf-8")
            total_lines += len(content.splitlines())

            # Считаем сложность
            blocks = radon_cc.cc_visit(content)
            total_complexity += sum(b.complexity for b in blocks)

            # Считаем сырую статистику (код, комменты, пустые строки)
            raw_metrics = radon_raw.analyze(content)
            sloc_total += raw_metrics.sloc
            comments_total += raw_metrics.comments
            blank_total += raw_metrics.blank
        except Exception:
            pass  # Пропускаем битые или нечитаемые файлы

    avg_complexity = round(total_complexity / files_count, 2) if files_count else 0.0

    return {
        "python_files": files_count,
        "total_lines": total_lines,
        "avg_complexity": avg_complexity,
        "sloc": sloc_total,          # Source Lines of Code (чистый код)
        "comments": comments_total,  # Количество комментариев
        "blank": blank_total,        # Пустые строки
    }
