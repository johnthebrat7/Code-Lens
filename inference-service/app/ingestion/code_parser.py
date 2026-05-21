from pathlib import Path
from typing import List, Optional
from tree_sitter_language_pack import get_parser
from pydantic import BaseModel


# File extension → tree-sitter language name
EXTENSION_TO_LANGUAGE = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".c": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
}

# AST node types per language that represent meaningful semantic chunks
LANGUAGE_NODE_TYPES = {
    "python": ["function_definition", "class_definition", "decorated_definition"],
    "javascript": ["function_declaration", "class_declaration", "method_definition"],
    "typescript": ["function_declaration", "class_declaration", "method_definition", "interface_declaration"],
    "tsx": ["function_declaration", "class_declaration", "method_definition", "interface_declaration"],
    "java": ["method_declaration", "class_declaration", "interface_declaration"],
    "go": ["function_declaration", "method_declaration", "type_declaration"],
    "rust": ["function_item", "impl_item", "struct_item", "enum_item", "trait_item"],
    "c": ["function_definition", "struct_specifier"],
    "cpp": ["function_definition", "class_specifier", "struct_specifier"],
    "ruby": ["method", "class"],
    "php": ["function_definition", "class_declaration"],
    "csharp": ["method_declaration", "class_declaration"],
}

# Folders we never want to index (vendored code, build artifacts, IDE files)
IGNORE_DIRS = {
    ".git", "node_modules", "venv", "env", "__pycache__", ".pytest_cache",
    "dist", "build", "target", ".idea", ".vscode", "vendor", ".next",
    "coverage", ".mypy_cache", "site-packages", ".tox",
}

DOC_EXTENSIONS = {".md", ".rst", ".txt"}

MAX_FILE_BYTES = 1_000_000   # skip files larger than 1 MB
MAX_DOC_BYTES = 50_000       # skip very large markdown files
FALLBACK_FILE_BYTES = 5_000  # if no chunks extracted, accept whole file if smaller than this


class CodeChunk(BaseModel):
    file_path: str       # path relative to repo root, forward-slashed
    start_line: int      # 1-indexed
    end_line: int        # 1-indexed, inclusive
    language: str
    code: str
    chunk_type: str      # node type (e.g. "function_definition") or "doc"/"file"


def _should_skip(path: Path, repo_root: Path) -> bool:
    """Return True if any path part is an ignored dir or hidden."""
    try:
        parts = path.relative_to(repo_root).parts
    except ValueError:
        return True
    for part in parts:
        if part in IGNORE_DIRS or part.startswith("."):
            return True
    return False


def _rel_posix(path: Path, root: Path) -> str:
    """Path relative to root, with forward slashes (cross-platform)."""
    return path.relative_to(root).as_posix()


def _extract_code_chunks(file_path: Path, repo_root: Path, language: str) -> List[CodeChunk]:
    """Parse a source file and extract function/class/etc nodes as chunks."""
    try:
        code_bytes = file_path.read_bytes()
    except (IOError, OSError):
        return []

    if len(code_bytes) > MAX_FILE_BYTES:
        return []
    try:
        code_text = code_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return []

    try:
        parser = get_parser(language)
    except Exception:
        return []

    tree = parser.parse(code_bytes)
    relevant_types = LANGUAGE_NODE_TYPES.get(language, [])
    rel_path = _rel_posix(file_path, repo_root)
    chunks: List[CodeChunk] = []

    def walk(node):
        if node.type in relevant_types:
            chunk_code = code_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="replace")
            chunks.append(CodeChunk(
                file_path=rel_path,
                start_line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                language=language,
                code=chunk_code,
                chunk_type=node.type,
            ))
            return  # don't recurse into already-captured nodes
        for child in node.children:
            walk(child)

    walk(tree.root_node)

    # If nothing extracted but the file is small, capture it whole
    if not chunks and len(code_bytes) < FALLBACK_FILE_BYTES:
        chunks.append(CodeChunk(
            file_path=rel_path,
            start_line=1,
            end_line=code_text.count("\n") + 1,
            language=language,
            code=code_text,
            chunk_type="file",
        ))

    return chunks


def _extract_doc_chunk(file_path: Path, repo_root: Path) -> Optional[CodeChunk]:
    """Whole-file chunk for markdown/text docs."""
    try:
        size = file_path.stat().st_size
        if size > MAX_DOC_BYTES:
            return None
        text = file_path.read_text(encoding="utf-8")
    except (IOError, OSError, UnicodeDecodeError):
        return None

    return CodeChunk(
        file_path=_rel_posix(file_path, repo_root),
        start_line=1,
        end_line=text.count("\n") + 1,
        language="markdown",
        code=text,
        chunk_type="doc",
    )


def parse_repository(repo_path: str) -> tuple[List[CodeChunk], int]:
    """Walk a cloned repo and return (all_chunks, num_files_processed)."""
    repo_root = Path(repo_path).resolve()
    chunks: List[CodeChunk] = []
    files_processed = 0

    for file_path in repo_root.rglob("*"):
        if not file_path.is_file():
            continue
        if _should_skip(file_path, repo_root):
            continue

        ext = file_path.suffix.lower()
        if ext in EXTENSION_TO_LANGUAGE:
            language = EXTENSION_TO_LANGUAGE[ext]
            file_chunks = _extract_code_chunks(file_path, repo_root, language)
            if file_chunks:
                chunks.extend(file_chunks)
                files_processed += 1
        elif ext in DOC_EXTENSIONS:
            doc_chunk = _extract_doc_chunk(file_path, repo_root)
            if doc_chunk:
                chunks.append(doc_chunk)
                files_processed += 1

    return chunks, files_processed