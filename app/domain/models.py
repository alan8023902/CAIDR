from dataclasses import dataclass


@dataclass
class Defect:
    id: str
    title: str
    description: str
    priority: str
    module: str | None = None


@dataclass
class CodeEntity:
    id: str
    file_path: str
    name: str
    type: str
    callers: list[str]
    commit_id: str | None = None


@dataclass
class DocEntity:
    id: str
    title: str
    content: str
    keywords: list[str]
