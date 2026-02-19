class NormalizeService:
    def normalize_issue(self, issue: dict) -> dict:
        issue["title"] = (issue.get("title") or "").strip()
        issue["description"] = (issue.get("description") or "").strip()
        return issue

    def normalize_code_entity(self, entity: dict) -> dict:
        entity["name"] = (entity.get("name") or "").strip()
        entity["file_path"] = (entity.get("file_path") or "").strip()
        return entity

    def normalize_doc(self, doc: dict) -> dict:
        doc["title"] = (doc.get("title") or "").strip()
        return doc
