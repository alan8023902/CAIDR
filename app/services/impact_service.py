from collections import deque
from app.repositories.graph_repo import GraphRepository
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.repositories.doc_repo import DocRepository


class ImpactService:
    def __init__(self):
        self.graph_repo = GraphRepository()
        self.issue_repo = IssueRepository()
        self.code_repo = CodeRepository()
        self.doc_repo = DocRepository()

    def _reverse_edges(self) -> dict:
        reverse = {}
        for source, targets in self.graph_repo.graph_store_edges().items():
            for item in targets:
                if isinstance(item, (list, tuple)):
                    target_id = item[0]
                else:
                    target_id = item
                reverse.setdefault(target_id, set()).add(source)
        return reverse

    def _build_node_map(self) -> dict:
        nodes = {item["id"]: item for item in self.graph_repo.graph_store_nodes().values()}
        for code in self.code_repo.list_all():
            nodes.setdefault(code["id"], {"id": code["id"], "name": code.get("name"), "type": code.get("type", "code")})
        for doc in self.doc_repo.list_all():
            nodes.setdefault(doc["id"], {"id": doc["id"], "name": doc.get("title"), "type": "doc"})
        for issue in self.issue_repo.list_all():
            nodes.setdefault(issue["id"], {"id": issue["id"], "name": issue.get("title"), "type": "defect"})
        return nodes

    def analyze(self, code_entity_id: str, depth: int) -> dict:
        visited = set()
        queue = deque([(code_entity_id, 0)])
        affected = []
        reverse_edges = self._reverse_edges()
        node_map = self._build_node_map()
        while queue:
            node, d = queue.popleft()
            if node in visited or d > depth:
                continue
            visited.add(node)
            if node != code_entity_id:
                info = node_map.get(node, {"id": node, "name": None, "type": None})
                affected.append({
                    "id": info.get("id"),
                    "name": info.get("name"),
                    "type": info.get("type"),
                })
            neighbors = set(self.graph_repo.neighbors(node)) | reverse_edges.get(node, set())
            for neighbor in neighbors:
                queue.append((neighbor, d + 1))
        return {"start": code_entity_id, "depth": depth, "affected": affected}

