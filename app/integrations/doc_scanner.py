from pathlib import Path


DOC_EXT = {".md", ".txt"}


def scan_docs(paths: list[str]) -> list[dict]:
    items = []
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            for file in path.rglob("*"):
                if file.suffix.lower() in DOC_EXT and file.is_file():
                    items.append(_read_doc(file))
        elif path.is_file() and path.suffix.lower() in DOC_EXT:
            items.append(_read_doc(path))
    return items


def _read_doc(path: Path) -> dict:
    content = path.read_text(encoding="utf-8", errors="ignore")
    normalized = path.as_posix()
    return {
        "id": f"DOC::{normalized}",
        "title": path.stem,
        "content": content[:4000],
        "keywords": [],
    }

