from collections import defaultdict
import json
from pathlib import Path
from app.core.config import settings

DATA_DIR = Path(settings.data_dir) / "cache"
DATA_DIR.mkdir(parents=True, exist_ok=True)

STORE = {
    "issues": {},
    "code_entities": {},
    "doc_entities": {},
    "graph_nodes": {},
    "graph_edges": defaultdict(set),
    "graph_snapshot": {"nodes": {}, "edges": {}},
    "feedback": [],
}



def _load_json(path: Path) -> dict | list:
    if not path.exists():
        return {} if path.suffix == ".json" else []
    return json.loads(path.read_text(encoding="utf-8"))


def load_cache():
    STORE["issues"] = {item["id"]: item for item in _load_json(DATA_DIR / "issues.json")}
    STORE["code_entities"] = {item["id"]: item for item in _load_json(DATA_DIR / "code_entities.json")}
    STORE["doc_entities"] = {item["id"]: item for item in _load_json(DATA_DIR / "doc_entities.json")}
    STORE["feedback"] = _load_json(DATA_DIR / "feedback.json") or []
    STORE["graph_snapshot"] = _load_json(DATA_DIR / "graph_snapshot.json") or {"nodes": {}, "edges": {}}

    graph_nodes = _load_json(DATA_DIR / "graph_nodes.json") or []
    graph_edges = _load_json(DATA_DIR / "graph_edges.json") or {}
    STORE["graph_nodes"] = {item["id"]: item for item in graph_nodes} if isinstance(graph_nodes, list) else {}
    edges_store = defaultdict(set)
    if isinstance(graph_edges, dict):
        for source, targets in graph_edges.items():
            for item in targets:
                if isinstance(item, (list, tuple)):
                    target = item[0]
                    rel = item[1] if len(item) > 1 else None
                    edges_store[source].add((target, rel))
                else:
                    edges_store[source].add(item)
    STORE["graph_edges"] = edges_store



def save_cache():
    (DATA_DIR / "issues.json").write_text(json.dumps(list(STORE["issues"].values()), ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "code_entities.json").write_text(json.dumps(list(STORE["code_entities"].values()), ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "doc_entities.json").write_text(json.dumps(list(STORE["doc_entities"].values()), ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "feedback.json").write_text(json.dumps(STORE["feedback"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "graph_snapshot.json").write_text(json.dumps(STORE["graph_snapshot"], ensure_ascii=False, indent=2), encoding="utf-8")

    (DATA_DIR / "graph_nodes.json").write_text(
        json.dumps(list(STORE["graph_nodes"].values()), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    graph_edges_payload = {}
    for source, targets in STORE["graph_edges"].items():
        graph_edges_payload[source] = [list(item) if isinstance(item, (list, tuple)) else item for item in targets]
    (DATA_DIR / "graph_edges.json").write_text(
        json.dumps(graph_edges_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )




def reset_store():
    for key in ["issues", "code_entities", "doc_entities", "graph_nodes"]:
        STORE[key] = {}
    STORE["graph_edges"] = defaultdict(set)
    STORE["feedback"] = []
    save_cache()


load_cache()

