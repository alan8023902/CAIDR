from collections import defaultdict
from app.core.config import settings
from app.repositories.storage import STORE, load_cache, save_cache



try:
    from neo4j import GraphDatabase
except Exception:  # pragma: no cover
    GraphDatabase = None


class GraphRepository:
    def __init__(self):
        self._driver = None
        if settings.neo4j_uri and GraphDatabase:
            self._driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
            )

    @staticmethod
    def _normalize_edges(edges: list) -> list[tuple[str, str, str | None]]:
        normalized = []
        for edge in edges:
            source = None
            target = None
            rel = None
            if isinstance(edge, dict):
                source = edge.get("source") or edge.get("s")
                target = edge.get("target") or edge.get("t")
                rel = edge.get("type") or edge.get("rel")
            else:
                try:
                    if len(edge) == 2:
                        source, target = edge
                    elif len(edge) == 3:
                        source, target, rel = edge
                except Exception:
                    continue
            if source and target:
                normalized.append((source, target, rel))
        return normalized

    @staticmethod
    def _resolve_rel_type(rel: str | None) -> str:
        if rel in {"MENTIONS", "CALLS", "FIXED_BY"}:
            return rel
        return "REL"

    def build_graph(self, nodes: list[dict], edges: list):
        normalized_edges = self._normalize_edges(edges)
        if self._driver:
            with self._driver.session() as session:
                for node in nodes:
                    session.run("MERGE (n:Entity {id: $id, name: $name, type: $type})", node)
                for source, target, rel in normalized_edges:
                    relation = self._resolve_rel_type(rel)
                    session.run(
                        f"MATCH (a:Entity {{id: $s}}), (b:Entity {{id: $t}}) MERGE (a)-[:{relation}]->(b)",
                        {"s": source, "t": target},
                    )
            return len(nodes), len(normalized_edges)

        STORE["graph_nodes"] = {node["id"]: node for node in nodes}
        STORE["graph_edges"] = defaultdict(set)
        for source, target, rel in normalized_edges:
            STORE["graph_edges"][source].add((target, rel))
        save_cache()
        return len(nodes), len(normalized_edges)


    def upsert_graph(self, nodes: list[dict], edges: list):
        normalized_edges = self._normalize_edges(edges)
        if self._driver:
            with self._driver.session() as session:
                for node in nodes:
                    session.run("MERGE (n:Entity {id: $id, name: $name, type: $type})", node)
                for source, target, rel in normalized_edges:
                    relation = self._resolve_rel_type(rel)
                    session.run(
                        f"MATCH (a:Entity {{id: $s}}), (b:Entity {{id: $t}}) MERGE (a)-[:{relation}]->(b)",
                        {"s": source, "t": target},
                    )
            return len(nodes), len(normalized_edges)

        for node in nodes:
            STORE["graph_nodes"][node["id"]] = node
        for source, target, rel in normalized_edges:
            STORE["graph_edges"][source].add((target, rel))
        save_cache()
        return len(nodes), len(normalized_edges)


    def neighbors(self, node_id: str) -> list[str]:
        if self._driver:
            with self._driver.session() as session:
                result = session.run(
                    "MATCH (a:Entity {id: $id})-[:REL]->(b) RETURN b.id as id", {"id": node_id}
                )
                return [record["id"] for record in result]
        if not STORE.get("graph_edges"):
            load_cache()
        neighbors = []
        for item in STORE["graph_edges"].get(node_id, set()):
            if isinstance(item, (list, tuple)):
                neighbors.append(item[0])
            else:
                neighbors.append(item)
        return neighbors


    def graph_store_nodes(self) -> dict:
        if not STORE.get("graph_nodes"):
            load_cache()
        return STORE["graph_nodes"]

    def graph_store_edges(self) -> dict:
        if not STORE.get("graph_edges"):
            load_cache()
        return STORE["graph_edges"]


    def snapshot(self) -> None:
        STORE["graph_snapshot"] = {
            "nodes": STORE["graph_nodes"],
            "edges": {k: list(v) for k, v in STORE["graph_edges"].items()},
        }
        save_cache()


    def restore_snapshot(self) -> dict:
        snapshot = STORE.get("graph_snapshot") or {"nodes": {}, "edges": {}}
        STORE["graph_nodes"] = snapshot.get("nodes", {})
        restored_edges = defaultdict(set)
        for source, targets in snapshot.get("edges", {}).items():
            for item in targets:
                if isinstance(item, (list, tuple)):
                    target = item[0]
                    rel = item[1] if len(item) > 1 else None
                    restored_edges[source].add((target, rel))
                else:
                    restored_edges[source].add(item)
        STORE["graph_edges"] = restored_edges
        save_cache()
        return {"nodes": len(STORE["graph_nodes"]), "edges": sum(len(v) for v in STORE["graph_edges"].values())}


