import os
import re
import hashlib
from pathlib import Path
from git import Repo, GitCommandError
from dotenv import load_dotenv

load_dotenv()


def make_repo_id(repo_url: str) -> str:
    """Generate a deterministic repo_id from a GitHub URL.
    e.g. https://github.com/pallets/click -> 'pallets__click'
    """
    match = re.search(r"github\.com[:/]([^/]+)/([^/.]+?)(?:\.git)?/?$", repo_url)
    if match:
        owner, repo = match.group(1), match.group(2)
        return f"{owner}__{repo}"
    # Fallback: hash the URL
    return hashlib.md5(repo_url.encode()).hexdigest()[:12]


def clone_repo(repo_url: str, branch: str = "main") -> tuple[str, str]:
    """Clone a GitHub repo to a local folder.

    Returns (repo_id, absolute_local_path).
    If already cloned, attempts a `git pull` instead of re-cloning.
    Uses depth=1 (shallow) for speed.
    """
    base_path = Path(os.getenv("CLONED_REPOS_PATH", "./cloned_repos")).resolve()
    base_path.mkdir(parents=True, exist_ok=True)

    repo_id = make_repo_id(repo_url)
    local_path = base_path / repo_id

    if local_path.exists():
        # Already cloned -- try pulling latest
        try:
            repo = Repo(local_path)
            repo.remotes.origin.pull()
        except GitCommandError as e:
            # Pull failed but we have a copy; warn and proceed
            print(f"Warning: could not pull latest for {repo_id}: {e}")
        return repo_id, str(local_path)

    # First-time clone
    try:
        Repo.clone_from(repo_url, str(local_path), branch=branch, depth=1)
    except GitCommandError:
        # Branch might not exist (e.g., 'main' vs 'master'). Retry without branch.
        try:
            Repo.clone_from(repo_url, str(local_path), depth=1)
        except GitCommandError as e:
            raise ValueError(f"Failed to clone {repo_url}: {e}")

    return repo_id, str(local_path)