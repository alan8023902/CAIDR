from pathlib import Path
import joblib

try:
    from sklearn.linear_model import LogisticRegression
except Exception as exc:  # pragma: no cover
    LogisticRegression = None
    _IMPORT_ERROR = exc
else:
    _IMPORT_ERROR = None


def train_model(X: list[list[float]], y: list[int], model_path: str) -> str:
    if not X:
        raise ValueError("Empty training data")
    if not LogisticRegression:
        raise RuntimeError(
            "scikit-learn 未安装或当前 Python 版本不兼容。"
            "请使用 Python 3.10/3.11 环境安装依赖，"
            "或在 Windows 安装 C++ Build Tools 后重试。"
        ) from _IMPORT_ERROR
    model = LogisticRegression(max_iter=200)
    model.fit(X, y)
    Path(model_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model_path


def load_model(model_path: str):
    path = Path(model_path)
    if not path.exists():
        return None
    return joblib.load(model_path)

