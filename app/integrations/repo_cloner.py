import subprocess
from pathlib import Path
from app.core.config import settings


class RepoCloner:
    def __init__(self):
        self.base_dir = Path(settings.data_dir) / "repos"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def clone_or_pull_git(self, repo_url: str, name: str) -> Path:
        repo_path = self.base_dir / name
        if repo_path.exists():
            subprocess.run(["git", "-C", str(repo_path), "config", "core.longpaths", "true"], check=False)
            subprocess.run(["git", "-C", str(repo_path), "pull"], check=False)
        else:
            subprocess.run(["git", "clone", repo_url, str(repo_path)], check=False)
            subprocess.run(["git", "-C", str(repo_path), "config", "core.longpaths", "true"], check=False)
        return repo_path


    def checkout_svn(self, repo_url: str, name: str) -> Path:
        repo_path = self.base_dir / name
        if repo_path.exists():
            subprocess.run(["svn", "update", str(repo_path)], check=False)
        else:
            subprocess.run(["svn", "checkout", repo_url, str(repo_path)], check=False)
        return repo_path
