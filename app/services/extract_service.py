class IssueExtractService:
    def parse_fields(self, raw_issue: dict) -> dict:
        return {
            "id": raw_issue.get("id"),
            "title": raw_issue.get("title"),
            "description": raw_issue.get("description"),
            "priority": raw_issue.get("priority", "medium"),
            "module": raw_issue.get("module"),
        }


class CodeExtractService:
    def parse_ast(self, repo_entities: list[dict]) -> list[dict]:
        return repo_entities

    def build_call_graph(self, entities: list[dict]) -> list[tuple[str, str]]:
        edges = []
        for entity in entities:
            for caller in entity.get("callers", []):
                edges.append((caller, entity["id"]))
        return edges


class DocExtractService:
    def extract_entities(self, doc: dict) -> dict:
        return doc
