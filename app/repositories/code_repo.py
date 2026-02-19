from app.repositories.storage import STORE, save_cache


class CodeRepository:
    def save_many(self, entities: list[dict]) -> int:
        for item in entities:
            STORE["code_entities"][item["id"]] = item
        save_cache()
        return len(entities)

    def list_all(self) -> list[dict]:
        return list(STORE["code_entities"].values())

    def get(self, entity_id: str) -> dict | None:
        return STORE["code_entities"].get(entity_id)

