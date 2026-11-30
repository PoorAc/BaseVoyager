import argparse
import json
import subprocess
from pathlib import Path
from time import perf_counter

from backend.app.services.ingestion.git_discovery import (
    discover_python_sources,
    resolve_commit,
)
from backend.app.services.ingestion.index_report import summarize_files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="summarize python symbols at a Git revision."
    )
    parser.add_argument("repo", type=Path, help="Path to github repository")
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--max-bytes", type=int, default=1024*1024)
    args = parser.parse_args()
    
    if args.max_bytes < 0:
        parser.error("--max-bytes must be non-negative")
        
    started = perf_counter()
    try:
        commit = resolve_commit(args.repo, args.revision)
        files = discover_python_sources(args.repo, commit, max_bytes=args.max_bytes)
    except (OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Could not load repository {args.repo} : {exc}\n")
        
    report = summarize_files(files)
    report["commit"] = commit
    report["elapsed_seconds"] = round(perf_counter() - started, 6)
    print(json.dumps(report, indent=2))
    return 1 if report["failed"] else 0


if __name__ == "__main__":
        raise SystemExit(main())