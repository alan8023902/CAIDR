from app.repositories.storage import STORE, save_cache


class FeedbackService:
    def submit(self, defect_id: str, label: dict) -> None:
        STORE["feedback"].append({"defect_id": defect_id, "label": label})
        save_cache()

