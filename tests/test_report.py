from pathlib import Path
from reposcope.report import generate_reports

def test_generate_reports(tmp_path: Path) -> None:
    test_data = {
        "git": {"total_commits": 5, "authors_count": 2, "branch": "main"},
        "code": {"python_files": 3, "total_lines": 150, "avg_complexity": 2.5}
    }
    
    generate_reports(test_data, tmp_path)
    
    json_file = tmp_path / "report.json"
    html_file = tmp_path / "report.html"
    
    assert json_file.exists()
    assert html_file.exists()
    
    # Проверяем, что данные в JSON верные
    import json
    saved_data = json.loads(json_file.read_text(encoding="utf-8"))
    assert saved_data["git"]["total_commits"] == 5