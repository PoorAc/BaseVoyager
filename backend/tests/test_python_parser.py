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