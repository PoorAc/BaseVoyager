# BaseVoyager

BaseVoyager analyzes Python code at a specific Git commit. Give the CLI a local repository and a revision, and it reports how many files it indexed, which files failed, and how many functions and classes it found. It reads source directly from Git, so you can inspect an older commit while keeping your current edits in place.

**Checkpoint 3 · Phase 1 complete.** Local Git ingestion, Tree-sitter symbol extraction, and the JSON reporting CLI are implemented. Phase 2 will add PostgreSQL persistence and an API.

## Quick start

With Git, Python 3.12, and uv installed, clone the repository and run the CLI on BaseVoyager itself.

```shell
git clone https://github.com/PoorAc/BaseVoyager.git
cd BaseVoyager
uv sync --locked
uv run --locked python -m backend.app.cli . --revision HEAD
```

To analyze another repository, pass the path to its local clone. The revision can be a branch, tag, or commit ID available in that clone.

```shell
uv run --locked python -m backend.app.cli "../my-project" --revision HEAD --max-bytes 524288
```

| Argument | Meaning | Default |
| --- | --- | --- |
| `repo` | Path to the local Git repository | Required |
| `--revision` | Revision to resolve to a commit | `HEAD` |
| `--max-bytes` | Largest accepted source file, in bytes | `1048576` (1 MiB) |

## Example report

Run this from the BaseVoyager root to reproduce the counts for Checkpoint 3. Elapsed time varies by run.

```shell
uv run --locked python -m backend.app.cli . --revision 678b413
```

```json
{
  "discovered": 13,
  "indexed": 8,
  "skipped": 5,
  "failed": 0,
  "functions": 23,
  "classes": 3,
  "symbol_count": 26,
  "errors": [],
  "commit": "678b413ea28581aba703a87046721cf7188232a9",
  "elapsed_seconds": 0.057177
}
```

Every discovered entry is counted once as indexed, skipped, or failed. An empty Python file counts as indexed and contributes zero symbols. If a file fails UTF-8 decoding or parsing, the CLI records its path and error, continues processing other files, and exits with status `1` after printing the report.

## How indexing works

1. **Select a snapshot.** Resolve the revision to a commit, enumerate its tree, and read eligible files by Git blob ID. This preserves the committed source even if a file has been edited or deleted in the working directory. Untracked files are excluded.
2. **Filter entries.** Accept regular `.py` files within the byte limit. Skip symlinks, submodules, and files under directories named `build`, `dist`, `generated`, `.venv`, `venv`, `vendor`, or `node_modules`. A NUL byte marks a blob as binary.
3. **Extract symbols.** Tree-sitter walks Python definitions in source order without importing or executing the indexed code. Each symbol includes its name, qualified name, kind, repository-relative path, inclusive 1-based line range, and exact source span including decorators. Methods count as functions. For example, `Calculator.add.combine` identifies a function nested inside the `add` method of `Calculator`.
4. **Summarize the run.** The CLI aggregates file and symbol counts into a JSON report for the selected commit. The parser exposes individual symbol records through `extract_symbols`.

## Development

Install the locked dependencies with `uv sync --locked`, then run the tests and lint checks from the repository root.

```shell
uv run --locked python -m pytest -q
uv run --locked ruff check .
```

All 10 tests and Ruff passed at Checkpoint 3. The end-to-end test commits a four-symbol Python sample, edits its working copy, and adds an untracked file. It verifies the original committed bytes, symbol order, and CLI counts for the selected commit.

## Project layout

| Path | Responsibility |
| --- | --- |
| `backend/app/cli.py` | CLI arguments, elapsed time, exit status, and JSON output |
| `backend/app/services/ingestion/git_discovery.py` | Revision resolution, file filtering, and bounded blob reads |
| `backend/app/services/parsing/python_parser.py` | Tree-sitter traversal and symbol metadata |
| `backend/app/services/ingestion/index_report.py` | File counts, symbol counts, and per-file errors |
| `backend/tests/` | Parser, discovery, reporting, and end-to-end tests |
| `pyproject.toml` and `uv.lock` | Project dependencies and locked versions |