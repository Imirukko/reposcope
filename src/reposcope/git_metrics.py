"""Модуль для сбора Git-метрик."""

from collections import Counter
from pathlib import Path
from typing import Any

import git


def get_git_metrics(repo_path: Path) -> dict[str, Any]:
    """Собирает базовую статистику из git-репозитория."""
    try:
        repo = git.Repo(repo_path)
        commits = list(repo.iter_commits())

        # Считаем коммиты для каждого автора
        author_commits = Counter(commit.author.name for commit in commits)

        return {
            "error": None,
            "total_commits": len(commits),
            "authors_count": len(author_commits),
            "authors": dict(author_commits.most_common()), # Словарь: Имя -> Кол-во
            "branch": repo.active_branch.name if not repo.head.is_detached else "DETACHED",
        }
    except Exception as e:
        return {
            "error": f"Не удалось проанализировать Git: {e!s}",
            "total_commits": 0,
            "authors_count": 0,
            "authors": {},
            "branch": "unknown",
        }
