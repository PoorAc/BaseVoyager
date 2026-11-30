import subprocess

from backend.app.services.ingestion.git_discovery import (
    discover_python_sources,
    list_committed_blobs,
    path_skip_reason,
    read_blob_if_small,
)


def test_lists_blobs_from_the_requested_revision(tmp_path):
    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], text=True
        ).strip()
        
    git("init", "-q")
    git("config", "user.name", "BaseVoyager Test")
    git("config", "user.email", "test@example.invalid")
    
    source = tmp_path / "example.py"
    source.write_bytes(b"answer = 42\n")
    git("add", "example.py")
    git("commit", "-qm", "First revision")
    revision = git("rev-parse", "HEAD")
    original_blob = git("rev-parse", "HEAD:example.py")
    
    source.write_bytes(b"answer = 99\n")
    git("commit", "-qam", "Second revision")
    
    source.write_bytes(b"answer = 100\n")
    (tmp_path / "untracked.py").write_bytes(b"answer = 0\n")
    
    blobs = list_committed_blobs(tmp_path, revision)
    
    assert [(blob.path, blob.object_id, blob.mode) for blob in blobs] == [
        ("example.py", original_blob, "100644")
    ]
    
    expected = b"answer = 42\n"
    blob = blobs[0]
    
    assert read_blob_if_small(tmp_path, blob, max_bytes=len(expected)) == expected
    assert read_blob_if_small(tmp_path, blob, max_bytes=len(expected) - 1) is None
    
def test_path_skip_reasons():
    cases = [
        ("src/app.py", "100644", None),
        ("scripts/run.py", "100755", None),
        ("README.md", "100644", "unsupported_language"),
        ("src/generated/api.py", "100644", "generated"),
        ("vendor/pkg/lib.py", "100644", "dependency"),
        ("src/builders/app.py", "100644", None),
        ("link.py", "120000", "symlink"),
        ("external/lib", "160000", "submodule"),
    ]
    for path, mode, expected in cases:
        assert path_skip_reason(path, mode) == expected, (path, mode)
        
def test_discovers_committed_python_sources_and_reports_skips(tmp_path):
    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True)

    git("init", "-q")
    git("config", "user.name", "BaseVoyager Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")

    files = {
        "app.py": b"x = 1\n",
        "empty.py": b"",
        "binary.py": b"a\0b",
        "large.py": b"x" * 17,
        "README.md": b"notes",
        "build/generated.py": b"x = 2\n",
    }
    for name, data in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    git("add", ".")
    git("commit", "-qm", "Discovery fixture")
    (tmp_path / "app.py").unlink()

    results = discover_python_sources(tmp_path, "HEAD", max_bytes=16)

    assert {r.path: (r.source, r.skip_reason) for r in results} == {
        "app.py": (b"x = 1\n", None),
        "empty.py": (b"", None),
        "binary.py": (None, "binary"),
        "large.py": (None, "oversized"),
        "README.md": (None, "unsupported_language"),
        "build/generated.py": (None, "generated"),
    }