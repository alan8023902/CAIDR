from app.training.features import build_features


def build_dataset(issues: list[dict], code_entities: list[dict], label_mode: str = "heuristic") -> tuple[list[list[float]], list[int], list[tuple[str, str]]]:
    X: list[list[float]] = []
    y: list[int] = []
    pairs: list[tuple[str, str]] = []
    for issue in issues:
        for code in code_entities:
            features = build_features(issue, code)
            X.append(features)
            pairs.append((issue.get("id"), code.get("id")))
            if label_mode == "heuristic":
                overlap = features[0]
                module_match = features[1]
                label = 1 if (overlap > 0.0 or module_match > 0.0) else 0
            else:
                label = 0
            y.append(label)

    return X, y, pairs
