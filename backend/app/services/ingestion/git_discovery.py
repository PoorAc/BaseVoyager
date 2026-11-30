import os
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


# Data class to define the committed blobs in git
@dataclass(frozen=True)
class CommittedBlob:
    path: str
    object_id: str
    mode: str

# Function to list all the committed blobs from git with their modes and IDs
def list_committed_entries(repo_path: Path, revision: str) -> list[CommittedBlob]:
    commit = resolve_commit(repo_path=repo_path, revision=revision)
    
    tree = subprocess.check_output(
        ["git", "-C", str(repo_path), "ls-tree", "-r", "-z", commit]
    )
    
    blobs = []
    
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        
        metadata, path = entry.split(b"\t", 1)
        mode, object_type, object_id = metadata.decode("ascii").split()
        if object_type in {"blob", "commit"}:
            blobs.append(
                CommittedBlob(
                os.fsdecode(path),
                object_id,
                mode
            )
        )
    
    return blobs

# Uses same functionality as list_committed_entries, but only for blobs
# as previously lce was only used for blobs. (Kept for redundancy)
def list_committed_blobs(repo_path: Path, revision: str) -> list[CommittedBlob]:
    return [
        entry
        for entry in list_committed_entries(repo_path, revision)
        if entry.mode != "160000"
    ]

# Function that determines paths to skip such as dependency paths or build paths
def path_skip_reason(path: str, mode: str) -> str | None:
    if mode == "160000":
        return "submodule"
    if mode == "120000":
        return "symlink"
    if mode not in {"100644", "100755"}:
        return "unsupported_mode"

    entry = PurePosixPath(path)
    
    if entry.suffix != ".py":
        return "unsupported_language"
    if {"build", "dist", "generated"}.intersection(entry.parts[:-1]):
        return "generated"
    if {".venv", "venv", "vendor", "node_modules"}.intersection(entry.parts[:-1]):
        return "dependency"
    return None

# Reads and returns the committed blob bytes within a ceratin limit
def read_blob_if_small(
    repo_path: Path,
    blob: CommittedBlob,
    *,
    max_bytes: int,
) -> bytes | None:
    if max_bytes < 0:
        raise ValueError("max_bytes must be non-negative")
    
    git = ["git", "-C", str(repo_path), "cat-file"]
    size = int(subprocess.check_output([*git, "-s", blob.object_id]))
    if size > max_bytes:
        return None
    
    return subprocess.check_output([*git, "blob", blob.object_id])

@dataclass(frozen=True)
class DiscoveryResult:
    path: str
    object_id: str
    source: bytes | None
    skip_reason: str | None
    
def discover_python_sources(
    repo_path: Path,
    revision: str,
    *,
    max_bytes: int,
) -> list[DiscoveryResult]:
    if max_bytes < 0:
        raise ValueError("max_bytes must be non-negative")
    
    results = []
    for entry in list_committed_entries(repo_path, revision):
        reason = path_skip_reason(entry.path, entry.mode)
        source = None
        
        if reason is None:
            source = read_blob_if_small(repo_path, entry, max_bytes=max_bytes)
            if source is None:
                reason = "oversized"
            elif b"\0" in source:
                reason = "binary"
                source = None
                
        results.append(
            DiscoveryResult(
                path=entry.path,
                object_id=entry.object_id,
                source=source,
                skip_reason=reason
            )
        )
        
    return results

def resolve_commit(repo_path: Path, revision: str) -> str:
    return subprocess.check_output(
        [
            "git", "-C", str(repo_path),
            "rev-parse", "--verify", "--end-of-options",
            f"{revision}^{{commit}}",
        ],
        text=True,
    ).strip()