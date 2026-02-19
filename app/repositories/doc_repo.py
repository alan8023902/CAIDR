from app.repositories.storage import STORE, save_cache


class DocRepository:
    def save_many(self, entities: list[dict]) -> int:
        for item in entities:
            STORE["doc_entities"][item["id"]] = item
        save_cache()
        return len(entities)

    def list_all(self) -> list[dict]:
        return list(STORE["doc_entities"].values())

    def get(self, entity_id: str) -> dict | None:
        return STORE["doc_entities"].get(entity_id)

