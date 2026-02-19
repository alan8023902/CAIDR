from pathlib import Path
import sys

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app


client = TestClient(app)


def test_api_flow():
    issues = [
        {"id": "DEF-1", "title": "登录失败", "description": "鉴权异常", "priority": "high", "module": "auth"}
    ]
    code_entities = [
        {"id": "CODE-1", "file_path": "app/auth.py", "name": "login_user", "type": "function", "callers": []}
    ]
    docs = [
        {"id": "DOC-1", "title": "鉴权说明", "content": "登录 token", "keywords": ["auth"]}
    ]

    assert client.post("/api/ingest/issues", json=issues).status_code == 200
    assert client.post("/api/ingest/repo", json=code_entities).status_code == 200
    assert client.post("/api/ingest/docs", json=docs).status_code == 200

    build = client.post("/api/graph/build")
    assert build.status_code == 200

    rec = client.get("/api/recommend/code", params={"defect_id": "DEF-1", "top_k": 3})
    assert rec.status_code == 200

    impact = client.get("/api/analyze/impact", params={"code_entity_id": "CODE-1", "depth": 2})
    assert impact.status_code == 200

    metrics = client.get("/api/metrics/summary")
    assert metrics.status_code == 200

    metrics_v1 = client.get("/api/v1/metrics/summary")
    assert metrics_v1.status_code == 200

    preview = client.get("/api/graph/preview")
    assert preview.status_code == 200

    config = client.get("/api/config/summary")
    assert config.status_code == 200

    queue = client.get("/api/tasks/queue")
    assert queue.status_code == 200


