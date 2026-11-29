# BaseVoyager

BaseVoyager is a codebase search and analysis tool in development. Its goal is to help developers explore unfamiliar repositories and find relevant code with file paths, line ranges, and commit references.

## Current status

Phase 1 focuses on Python symbol extraction with Tree-sitter. The parser has passed a test for extracting a top-level function, including its name, source text, and line range. Support for classes, methods, and nested functions is in progress.

Later phases will add repository indexing, search, and source-grounded answers. Planned language support includes JavaScript, TypeScript, and Java.

## Local development

The project uses Python 3.12 and uv. From the repository root, install the locked dependencies:

```shell
uv sync --locked
```

Run the parser tests:

```shell
uv run python -m pytest -v backend/tests/test_python_parser.py
```

## Project layout

- `backend/app/services/parsing/` contains the Python symbol extractor.
- `backend/tests/` contains parser tests.
- `pyproject.toml` declares project dependencies and development tools.
- `uv.lock` records the resolved dependency versions.