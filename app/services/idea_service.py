from app.repositories.issue_repo import IssueRepository


class RepairIdeaService:
    def __init__(self):
        self.issue_repo = IssueRepository()

    def generate(self, defect_id: str) -> dict:
        issue = self.issue_repo.get(defect_id)
        if not issue:
            return {"defect_id": defect_id, "idea": "未找到缺陷"}
        return {
            "defect_id": defect_id,
            "idea": f"优先检查模块 {issue.get('module')} 的相关函数与近期提交，结合推荐结果验证。",
        }
