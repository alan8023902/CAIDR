from app.core.config import settings


def _mask(value: str | None) -> str | None:
    if not value:
        return value
    if len(value) <= 4:
        return "****"
    return f"{value[:2]}****{value[-2:]}"


class ConfigService:
    def summary(self) -> dict:
        return {
            "github_api": settings.github_api,
            "gitlab_api": settings.gitlab_api,
            "jira_base_url": settings.jira_base_url,
            "database_url": settings.database_url,
            "neo4j_uri": settings.neo4j_uri,
            "redis_url": settings.redis_url,
            "tokens": {
                "github": _mask(settings.github_token),
                "gitlab": _mask(settings.gitlab_token),
                "gitee": _mask(settings.gitee_token),
                "jira": _mask(settings.jira_token),
            },
        }
