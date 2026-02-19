from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.repositories.doc_repo import DocRepository
from app.repositories.graph_repo import GraphRepository
from app.services.cache_service import CacheService





RELATION_CALLS_KEYWORDS = ["call", "calls", "invoke", "invokes", "调用", "依赖", "调用链", "触发", "invoke"]
RELATION_FIXED_KEYWORDS = [
    "fix",
    "fixed",
    "fixes",
    "resolve",
    "resolved",
    "patch",
    "hotfix",
    "修复",
    "已修复",
    "解决",
    "修正",
]


def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in text.replace("/", " ").replace("_", " ").replace("-", " ").split() if t}


def _infer_relation(text: str) -> str:
    lowered = text.lower()
    if any(keyword in lowered for keyword in RELATION_FIXED_KEYWORDS):
        return "FIXED_BY"
    if any(keyword in lowered for keyword in RELATION_CALLS_KEYWORDS):
        return "CALLS"
    return "MENTIONS"


def _entity_tokens(items: list[dict], fields: list[str]) -> list[tuple[str, set[str]]]:
    index = []
    for item in items:
        text = " ".join([str(item.get(field, "")) for field in fields])
        tokens = _tokenize(text)
        if tokens:
            index.append((item["id"], tokens))
    return index


class GraphService:
    def __init__(self):
        self.issue_repo = IssueRepository()
        self.code_repo = CodeRepository()
        self.doc_repo = DocRepository()
        self.graph_repo = GraphRepository()

    def build(self) -> tuple[int, int]:
        issues = self.issue_repo.list_all()
        code_entities = self.code_repo.list_all()
        docs = self.doc_repo.list_all()

        nodes = []
        edge_set: set[tuple[str, str, str | None]] = set()

        code_index = _entity_tokens(code_entities, ["name", "file_path"])
        doc_index = _entity_tokens(docs, ["title", "content"])
        issue_index = _entity_tokens(issues, ["id", "title"])

        for issue in issues:
            nodes.append({"id": issue["id"], "name": issue["title"], "type": "defect"})
            for idx, comment in enumerate(issue.get("comments") or []):
                content = comment.get("content") or comment.get("body") or ""
                comment_id = f"{issue['id']}-C{idx + 1}"
                nodes.append({"id": comment_id, "name": content[:40] or "评论", "type": "comment"})
                edge_set.add((issue["id"], comment_id, None))

                comment_tokens = _tokenize(content)
                if not comment_tokens:
                    continue
                relation = _infer_relation(content)
                for target_id, tokens in code_index:
                    if comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))
                for target_id, tokens in doc_index:
                    if comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))
                for target_id, tokens in issue_index:
                    if target_id != issue["id"] and comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))

        for code in code_entities:
            nodes.append({"id": code["id"], "name": code["name"], "type": code.get("type", "code")})
        for doc in docs:
            nodes.append({"id": doc["id"], "name": doc["title"], "type": "doc"})

        for issue in issues:
            comment_text = " ".join(
                [str((c.get("content") or c.get("body") or "")) for c in (issue.get("comments") or [])]
            )
            issue_tokens = _tokenize(issue.get("title", "") + " " + issue.get("description", "") + " " + comment_text)
            for code in code_entities:
                code_tokens = _tokenize(code.get("name", "") + " " + code.get("file_path", ""))
                if issue_tokens & code_tokens:
                    edge_set.add((issue["id"], code["id"], "MENTIONS"))
            for doc in docs:
                doc_tokens = _tokenize(doc.get("title", "") + " " + doc.get("content", ""))
                if issue_tokens & doc_tokens:
                    edge_set.add((issue["id"], doc["id"], "MENTIONS"))

        for code in code_entities:
            for caller_id in code.get("callers") or []:
                edge_set.add((caller_id, code["id"], "CALLS"))

        edges = []
        for source, target, relation in edge_set:

            edge = {"source": source, "target": target}
            if relation:
                edge["type"] = relation
            edges.append(edge)

        result = self.graph_repo.build_graph(nodes, edges)
        CacheService().delete("metrics:summary")
        return result


    def build_incremental(self, batch_size: int = 200, force: bool = False) -> tuple[int, int]:
        issues = self.issue_repo.list_all()
        code_entities = self.code_repo.list_all()
        docs = self.doc_repo.list_all()
        existing_nodes = set(self.graph_repo.graph_store_nodes().keys())

        nodes = []
        edge_set: set[tuple[str, str, str | None]] = set()

        code_index = _entity_tokens(code_entities, ["name", "file_path"])
        doc_index = _entity_tokens(docs, ["title", "content"])
        issue_index = _entity_tokens(issues, ["id", "title"])

        new_issues = [item for item in issues if item["id"] not in existing_nodes]
        issues_for_nodes = issues if force else new_issues
        issues_for_edges = issues if force else new_issues

        for issue in issues_for_nodes:
            nodes.append({"id": issue["id"], "name": issue["title"], "type": "defect"})
            for idx, comment in enumerate(issue.get("comments") or []):
                content = comment.get("content") or comment.get("body") or ""
                comment_id = f"{issue['id']}-C{idx + 1}"
                nodes.append({"id": comment_id, "name": content[:40] or "评论", "type": "comment"})
                edge_set.add((issue["id"], comment_id, None))

                comment_tokens = _tokenize(content)
                if not comment_tokens:
                    continue
                relation = _infer_relation(content)
                for target_id, tokens in code_index:
                    if comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))
                for target_id, tokens in doc_index:
                    if comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))
                for target_id, tokens in issue_index:
                    if target_id != issue["id"] and comment_tokens & tokens:
                        edge_set.add((comment_id, target_id, relation))


        new_codes = [item for item in code_entities if item["id"] not in existing_nodes]
        for code in new_codes:
            nodes.append({"id": code["id"], "name": code["name"], "type": code.get("type", "code")})

        new_docs = [item for item in docs if item["id"] not in existing_nodes]
        for doc in new_docs:
            nodes.append({"id": doc["id"], "name": doc["title"], "type": "doc"})

        for start in range(0, len(issues_for_edges), batch_size):
            batch = issues_for_edges[start : start + batch_size]
            for issue in batch:
                comment_text = " ".join(
                    [str((c.get("content") or c.get("body") or "")) for c in (issue.get("comments") or [])]
                )
                issue_tokens = _tokenize(issue.get("title", "") + " " + issue.get("description", "") + " " + comment_text)
                for code in code_entities:
                    code_tokens = _tokenize(code.get("name", "") + " " + code.get("file_path", ""))
                    if issue_tokens & code_tokens:
                        edge_set.add((issue["id"], code["id"], "MENTIONS"))
                for doc in docs:
                    doc_tokens = _tokenize(doc.get("title", "") + " " + doc.get("content", ""))
                    if issue_tokens & doc_tokens:
                        edge_set.add((issue["id"], doc["id"], "MENTIONS"))

        for code in code_entities:
            for caller_id in code.get("callers") or []:
                edge_set.add((caller_id, code["id"], "CALLS"))

        edges = []
        for source, target, relation in edge_set:

            edge = {"source": source, "target": target}
            if relation:
                edge["type"] = relation
            edges.append(edge)

        result = self.graph_repo.upsert_graph(nodes, edges)
        CacheService().delete("metrics:summary")
        return result


    def rebuild(self) -> tuple[int, int]:
        self.graph_repo.snapshot()
        return self.build()

    def rollback(self) -> dict:
        return self.graph_repo.restore_snapshot()

    def preview(self, limit: int = 200) -> dict:
        nodes = list(self.graph_repo.graph_store_nodes().values())[:limit]
        normalized_nodes = []
        for node in nodes:
            node_type = node.get("type")
            if node_type not in {"defect", "doc", "comment"}:
                node_type = "code"
            normalized_nodes.append({**node, "type": node_type})

        edges = []
        if normalized_nodes:
            node_ids = {node["id"] for node in normalized_nodes}
            for source, targets in self.graph_repo.graph_store_edges().items():
                for target in targets:
                    if isinstance(target, (list, tuple)):
                        target_id = target[0]
                        relation = target[1] if len(target) > 1 else None
                    else:
                        target_id = target
                        relation = None
                    if source in node_ids and target_id in node_ids:
                        edge = {"source": source, "target": target_id}
                        if relation:
                            edge["type"] = relation
                        edges.append(edge)
                        if len(edges) >= limit:
                            return {"nodes": normalized_nodes, "edges": edges}
        return {"nodes": normalized_nodes, "edges": edges}







