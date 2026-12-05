"""Модуль для анализа кода."""

from pathlib import Path
from typing import Any

import radon.complexity as radon_cc


def get_code_metrics(repo_path: Path) -> dict[str, Any]:
    """Анализирует Python-файлы: строки кода и сложность."""
    total_lines = 0
    total_complexity = 0
    files_count = 0
    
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
        except Exception:
            pass  # Пропускаем битые или нечитаемые файлы
            
    avg_complexity = round(total_complexity / files_count, 2) if files_count else 0.0
    
    return {
        "python_files": files_count,
        "total_lines": total_lines,
        "avg_complexity": avg_complexity,
    }