from app.core.config import settings

try:
    from sqlalchemy import create_engine, text
except Exception:  # pragma: no cover
    create_engine = None
    text = None


class DatabaseIssuesClient:
    def fetch_issues(self) -> list[dict]:
        if not settings.database_url or not settings.issue_db_query:
            return []
        if not create_engine:
            return []
        engine = create_engine(settings.database_url)
        with engine.connect() as conn:
            result = conn.execute(text(settings.issue_db_query))
            return [dict(row._mapping) for row in result]
