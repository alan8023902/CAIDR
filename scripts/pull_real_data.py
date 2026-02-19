import os
import sys
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.tasks.pipeline import build_pipeline


load_dotenv(dotenv_path=os.path.join(ROOT, ".env"), override=True)





def main():

    owner = os.getenv("GITHUB_OWNER")
    repo = os.getenv("GITHUB_REPO")
    if len(sys.argv) >= 3:
        owner = sys.argv[1]
        repo = sys.argv[2]

    if not owner or not repo:
        raise SystemExit("请提供 GITHUB_OWNER 与 GITHUB_REPO，或通过命令行参数传入")

    query = {
        "issues": {"owner": owner, "repo": repo, "state": "all"},
        "repo": {"owner": owner, "repo": repo, "name": repo},
        "docs": {"paths": ["./docs"]},
    }
    summary = build_pipeline(issue_source="github", repo_source="git", doc_source="paths", query=query)
    print(summary)


if __name__ == "__main__":
    main()
