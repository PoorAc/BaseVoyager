from backend.app.services.ingestion.git_discovery import DiscoveryResult
from backend.app.services.parsing.python_parser import extract_symbols


def summarize_files(files: list[DiscoveryResult]) -> dict:
    indexed = 0
    skipped = 0
    functions = 0
    classes = 0
    errors = []
    
    for file in files:
        if file.skip_reason is not None:
            skipped += 1
            continue
            
        if file.source is None:
            errors.append({"path":file.path, "error":"missing source bytes"})
            continue
        
        try:
            source = file.source.decode("utf-8")
            symbols = extract_symbols(source_code=source, file_path=file.path)
        except ValueError as exc:
            errors.append({"path":file.path, "error":str(exc)})
            continue
        
        indexed += 1
        functions += sum(symbol.type == "function" for symbol in symbols)
        classes += sum(symbol.type == "class" for symbol in symbols)
        
    return {
        "discovered": len(files),
        "indexed": indexed,
        "skipped": skipped,
        "failed": len(errors),
        "functions": functions,
        "classes": classes,
        "symbol_count": functions + classes,
        "errors": errors,
    }