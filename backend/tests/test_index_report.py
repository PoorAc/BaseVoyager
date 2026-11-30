from backend.app.services.ingestion.git_discovery import DiscoveryResult
from backend.app.services.ingestion.index_report import summarize_files


def test_summary_counts_files_and_continues_after_parse_error():
    files = [
        DiscoveryResult("broken.py", "a", b"def broken(:\n", None),
        DiscoveryResult("README.md", "b", None, "unsupported_language"),
        DiscoveryResult("empty.py", "c", b"", None),
        DiscoveryResult(
            "app.py", "d", b"class App:\n    def run(self): pass\n", None
        ),
    ]
    
    report = summarize_files(files)
    
    assert report == {
        "discovered": 4,
        "indexed": 2,
        "skipped": 1,
        "failed": 1,
        "functions": 1,
        "classes": 1,
        "symbol_count": 2,
        "errors": [{"path": "broken.py", "error": "Python syntax error in broken.py"}],
    }