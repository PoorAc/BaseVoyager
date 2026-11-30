from dataclasses import dataclass

import tree_sitter_python
from tree_sitter import Language, Node, Parser


# Data class to represent the data returned after a search query in BaseVoyager
@dataclass
class CodeSymbol:
    name: str
    qualified_name: str
    type: str
    file_path: str
    start_line: int
    end_line: int
    source_code: str

# Function to extract code, its location and other relevant information from a query
def extract_symbols(source_code: str, file_path: str) -> list[CodeSymbol]:
    source_bytes = source_code.encode("utf-8")
    parser = Parser(Language(tree_sitter_python.language()))
    root = parser.parse(source_bytes).root_node
    
    if root.has_error:
        raise ValueError(f"Python syntax error in {file_path}")
    
    symbols: list[CodeSymbol] = []
    symbol_kinds = {
        "class_definition": "class",
        "function_definition": "function",
    }

    # Function to explore a file and return symbols from all scopes including nested scopes
    def visit(node: Node, scope: tuple[str, ...]) -> None:
        kind = symbol_kinds.get(node.type)
        if kind is not None:
            name_node = node.child_by_field_name("name")
            if name_node is None:
                raise ValueError(f"Unnamed {kind} in {file_path}")

            name = source_bytes[name_node.start_byte:name_node.end_byte].decode("utf-8")
            scope = (*scope, name)
            
            span = node
            parent = node.parent
            
            if parent is not None and parent.type == "decorated_definition":
                span = parent
                
            end_row, end_column = span.end_point
            end_line = end_row if end_column == 0 else end_row + 1
            snippet = source_bytes[span.start_byte:span.end_byte].decode("utf-8")
            
            symbols.append(
                CodeSymbol(
                    name=name,
                    qualified_name=".".join(scope),
                    type=kind,
                    file_path=file_path,
                    start_line=span.start_point.row + 1,
                    end_line=end_line,
                    source_code=snippet
                )
            )
            
        for child in node.named_children:
            visit(child, scope)
    
    visit(root, ())
    
    return symbols