import json
import subprocess
import sys

from backend.app.services.ingestion.git_discovery import discover_python_sources
from backend.app.services.parsing.python_parser import extract_symbols


def test_indexes_four_symbols_from_committed_source(tmp_path):
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], text=True   
        ).strip()
        
    git("init", "-q")
    git("config", "user.name", "BaseVoyager Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    
    source = (
        "class UserService:\n"
        "    def authenticate(self, username, password):\n"
        "        return True\n"
        "\n"
        "    def find_user(self, username):\n"
        "        return username\n"
        "\n"
        "def calculate_total(items):\n"
        "    return sum(items)\n"
    )
    
    app = tmp_path / "app.py"
    app.write_bytes(source.encode("utf-8"))
    (tmp_path / "README.md").write_bytes(b"Fixture\n")
    git("add", "app.py", "README.md")
    git("commit", "-qm", "Four-symbol sample")
    commit = git("rev-parse", "HEAD")
    
    app.write_bytes(b"def dirty_only(): pass\n")
    (tmp_path / "untracked.py").write_bytes(b"def untracked_only(): pass\n")
    
    entries = discover_python_sources(tmp_path, commit, max_bytes=4096)
    assert [entry.path for entry in entries] == ["README.md", "app.py"]
    assert entries[1].source == source.encode("utf-8")
    
    symbols = extract_symbols(entries[1].source.decode("utf-8"), file_path="app.py")
    assert [(symbol.qualified_name, symbol.type) for symbol in symbols] == [
        ("UserService", "class"),
        ("UserService.authenticate", "function"),
        ("UserService.find_user", "function"),
        ("calculate_total", "function"),
    ]
    
    output = subprocess.check_output(
        [sys.executable, "-m", "backend.app.cli", str(tmp_path), "--revision", commit],
        text=True,
    )
    report = json.loads(output)
    assert report.pop("elapsed_seconds") >= 0
    assert report == {
        "commit": commit,
        "discovered": 2,
        "indexed": 1,
        "skipped": 1,
        "failed": 0,
        "functions": 3,
        "classes": 1,
        "symbol_count": 4,
        "errors": [],
    }