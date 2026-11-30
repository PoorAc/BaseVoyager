import pytest

from backend.app.services.parsing.python_parser import extract_symbols


def test_extracts_top_level_function():
    source = "def greet():\n    return 42\n"

    symbols = extract_symbols(source, file_path="examples/greetings.py")

    assert len(symbols) == 1
    symbol = symbols[0]
    assert symbol.name == "greet"
    assert symbol.qualified_name == "greet"
    assert symbol.type == "function"
    assert symbol.file_path == "examples/greetings.py"
    assert (symbol.start_line, symbol.end_line) == (1, 2)
    assert symbol.source_code == "def greet():\n    return 42"

def test_extracts_symbols_with_qualified_names_in_source_order  ():
    source = (
        "class Calculator:\n"
        "    def add(self, a, b):\n"
        "        def combine():\n"
        "            return a + b\n"
        "        return combine()\n"
        "\n"
        "def reset():\n"
        "    pass\n"
    )
    
    symbols = extract_symbols(source, file_path='examples/calculator.py')
    
    assert [(symbol.qualified_name, symbol.type) for symbol in symbols] == [
        ("Calculator", "class"),
        ("Calculator.add", "function"),
        ("Calculator.add.combine", "function"),
        ("reset", "function")
    ]
    
def test_decorated_symbols_keep_exact_utf8_source_and_lines():
    method = (
        "@first\n"
        "    @second\n"
        "    async def résumé(\n"
        "        self,\n"
        "    ):\n"
        "        return '☕'"
    )
    
    class_source = "@register\nclass Café:\n    " + method
    source = "# π\n" + class_source + "\n\nother = 1\n"
    path = "examples/café.py"
    
    cls, fn = extract_symbols(source, path)
    
    assert (cls.name, cls.qualified_name, cls.type) == ("Café", "Café", "class")
    assert (cls.file_path, cls.start_line, cls.end_line) == (path, 2, 9)
    assert cls.source_code == class_source

    assert (fn.name, fn.qualified_name, fn.type) == (
        "résumé", "Café.résumé", "function"
    )
    assert (fn.file_path, fn.start_line, fn.end_line) == (path, 4, 9)
    assert fn.source_code == method

def test_empty_source_has_no_symbols():
    assert extract_symbols("", "empty.py") == []
    
def test_malformed_source_reports_path():
    with pytest.raises(ValueError, match=r"Python syntax error in broken\.py"):
        extract_symbols("def valid(): pass\ndef broken(:\n", "broken.py")