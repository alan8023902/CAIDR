from app.training.features import build_features


def score_pairs(model, issue: dict, code_entities: list[dict]) -> list[dict]:
    items = []
    for code in code_entities:
        features = build_features(issue, code)
        score = float(model.predict_proba([features])[0][1])
        items.append({"id": code.get("id"), "score": score, "reason": "model"})
    items.sort(key=lambda x: x["score"], reverse=True)
    return items
