from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)




class Settings(BaseSettings):
    model_config = {
        "protected_namespaces": ("settings_",),
    }

    app_name: str = "CAIDR Prototype"

    data_dir: str = str(BASE_DIR / "data")


    neo4j_uri: str | None = None
    neo4j_user: str | None = None
    neo4j_password: str | None = None

    github_token: str | None = None
    github_api: str = "https://api.github.com"

    gitlab_token: str | None = None
    gitlab_api: str = "https://gitlab.com/api/v4"

    gitee_token: str | None = None
    gitee_api: str = "https://gitee.com/api/v5"

    jira_base_url: str | None = None
    jira_user: str | None = None
    jira_token: str | None = None

    database_url: str | None = None
    issue_db_query: str | None = None

    model_path: str = "data/model.joblib"

    redis_url: str | None = None
    cache_ttl_seconds: int = 300
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None


settings = Settings()


