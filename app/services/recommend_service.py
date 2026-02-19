from app.core.config import settings
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.repositories.doc_repo import DocRepository
from app.training.model import load_model
from app.training.predict import score_pairs
from app.services.cache_service import CacheService



def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in text.replace("/", " ").replace("_", " ").split() if t}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class CodeRecommendService:
    def __init__(self):
        self.issue_repo = IssueRepository()
        self.code_repo = CodeRepository()
        self.model = load_model(settings.model_path)
        self.cache = CacheService()


    def recommend(self, defect_id: str, top_k: int) -> list[dict]:
        cache_key = f"recommend:code:{defect_id}:{top_k}"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        issue = self.issue_repo.get(defect_id)
        if not issue:
            return []
        code_entities = self.code_repo.list_all()
        if self.model:
            result = score_pairs(self.model, issue, code_entities)[:top_k]
            self.cache.set_json(cache_key, result)
            return result
        issue_tokens = _tokenize(issue.get("title", "") + " " + issue.get("description", ""))
        scored = []
        for code in code_entities:
            code_tokens = _tokenize(code.get("name", "") + " " + code.get("file_path", ""))
            score = _jaccard(issue_tokens, code_tokens)
            scored.append({"id": code["id"], "score": score, "reason": "token overlap"})
        scored.sort(key=lambda x: x["score"], reverse=True)
        result = scored[:top_k]
        self.cache.set_json(cache_key, result)
        return result



class SolutionRecommendService:
    def __init__(self):
        self.issue_repo = IssueRepository()
        self.doc_repo = DocRepository()
        self.cache = CacheService()

    def recommend(self, defect_id: str, top_k: int) -> list[dict]:
        cache_key = f"recommend:solution:{defect_id}:{top_k}"
        cached = self.cache.get_json(cache_key)
        if cached is not None:
            return cached
        issue = self.issue_repo.get(defect_id)
        if not issue:
            return []
        issue_tokens = _tokenize(issue.get("title", "") + " " + issue.get("description", ""))
        scored = []
        for doc in self.doc_repo.list_all():
            doc_tokens = _tokenize(doc.get("title", "") + " " + doc.get("content", ""))
            score = _jaccard(issue_tokens, doc_tokens)
            scored.append({"id": doc["id"], "score": score, "reason": "doc similarity"})
        scored.sort(key=lambda x: x["score"], reverse=True)
        result = scored[:top_k]
        self.cache.set_json(cache_key, result)
        return result


