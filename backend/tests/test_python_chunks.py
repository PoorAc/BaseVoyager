from hashlib import sha256

from backend.app.services.parsing.python_chunks import build_python_chunks
from backend.app.services.parsing.python_parser import extract_symbols


def test_python_chunks_keep_module_code_decorators_and_nested_symbols():
    source = (
        "LIMIT = 5\n"
        "\n"
        "@register\n"
        "class Café:\n"
        "    def run(self):\n"
        "        return LIMIT\n"
        "    label = '☕'\n"
        "\n"
        "enabled = True\n"
    )
    symbols = extract_symbols(source_code=source, file_path="example.py")
    chunks = build_python_chunks(source=source, symbols=symbols)
    
    assert [
        (c.symbol.qualified_name if c.symbol else None, c.start_line, c.end_line)
        for c in chunks
    ] == [
        (None, 1, 2),
        ("Café", 3, 7),
        ("Café.run", 5, 6),
        (None, 8, 9),
    ]
    assert chunks[0].text == "LIMIT = 5\n\n"
    assert chunks[1].text == symbols[0].source_code
    assert chunks[1].text.startswith("@register\n")
    assert chunks[2].text == "def run(self):\n        return LIMIT"
    assert chunks[3].text == "\nenabled = True\n"
    assert chunks[1].content_hash == sha256(
        symbols[0].source_code.encode("utf-8")
    ).hexdigest()
    
    
def test_file_without_symbols_keeps_code_and_skips_whitespaces_only():
    assert build_python_chunks(" \n\n", []) == []

    source = "import os\r\nLIMIT = 5"
    chunk, = build_python_chunks(source, [])
    assert chunk.symbol is None
    assert (chunk.start_line, chunk.end_line, chunk.text) == (1, 2, source)