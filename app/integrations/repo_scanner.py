import re
from pathlib import Path


EXTENSIONS = {".py", ".js", ".ts", ".java", ".go", ".cpp", ".c", ".cs"}


def scan_repo(repo_path: Path) -> list[dict]:
    entities: list[dict] = []
    for path in repo_path.rglob("*"):
        if path.suffix.lower() not in EXTENSIONS or not path.is_file():
            continue
        file_text = path.read_text(encoding="utf-8", errors="ignore")
        base_id = str(path).replace("\\", "/")
        entities.append(
            {
                "id": f"FILE::{base_id}",
                "file_path": str(path).replace("\\", "/"),
                "name": path.stem,
                "type": "file",
                "callers": [],
            }
        )
        for match in re.finditer(r"\bclass\s+(\w+)|\bdef\s+(\w+)|\bfunction\s+(\w+)", file_text):
            name = next(g for g in match.groups() if g)
            entities.append(
                {
                    "id": f"FUNC::{base_id}::{name}",
                    "file_path": str(path).replace("\\", "/"),
                    "name": name,
                    "type": "function",
                    "callers": [],
                }
            )
    return entities
