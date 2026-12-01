from dataclasses import dataclass
from hashlib import sha256

from backend.app.services.parsing.python_parser import CodeSymbol


@dataclass(frozen=True)
class SourceChunk:
    symbol: CodeSymbol | None
    start_line: int
    end_line: int
    text: str
    
    @property
    def content_hash(self) -> str:
        return sha256(self.text.encode("utf-8")).hexdigest()
    
# Building the code chunks out of received sources and returning them
def build_python_chunks(source: str, symbols: list[CodeSymbol]) -> list[SourceChunk]:
    # Split on LF to match the parser's line numbering and preserve CRLF text
    lines = source.split("\n")
    last_line = len(lines)
    if source.endswith("\n"):
        last_line -= 1
        
    chunks: list[SourceChunk] = []
    next_line = 1
    
    def add_gap(start: int, end: int) -> None:
        if start > end:
            return

        text = "\n".join(lines[start - 1 : end])
        if end < len(lines):
            text += "\n"
        if text.strip():
            chunks.append(SourceChunk(None, start, end, text))
            
    for symbol in symbols:
        add_gap(next_line, symbol.start_line - 1)
        chunks.append(
            SourceChunk(symbol, symbol.start_line, symbol.end_line, symbol.source_code)
        )
        next_line = max(next_line, symbol.end_line + 1)
        
    add_gap(next_line, last_line)
    
    return chunks