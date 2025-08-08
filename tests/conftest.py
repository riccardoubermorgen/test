"""
Shared test fixtures and configuration for GitHub API tests.
"""
import os
import pytest
from dotenv import load_dotenv
import requests
from github import Github

# Load environment variables
load_dotenv()

@pytest.fixture(scope="session")
def github_token():
    """Get GitHub token from environment variables."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        pytest.skip("GITHUB_TOKEN not set in environment variables")
    return token

@pytest.fixture(scope="session")
def github_client(github_token):
    """Create GitHub client instance."""
    return Github(github_token)

@pytest.fixture(scope="session")
def test_owner():
    """Get test repository owner from environment or use default."""
    return os.getenv("TEST_REPO_OWNER", "octocat")

@pytest.fixture(scope="session")
def test_repo():
    """Get test repository name from environment or use default."""
    return os.getenv("TEST_REPO_NAME", "Hello-World")

@pytest.fixture(scope="session")
def test_branch():
    """Get test branch name from environment or use default."""
    return os.getenv("TEST_BRANCH_NAME", "main")

@pytest.fixture(scope="session")
def github_username():
    """Get GitHub username from environment."""
    username = os.getenv("GITHUB_USERNAME")
    if not username:
        pytest.skip("GITHUB_USERNAME not set in environment variables")
    return username

@pytest.fixture
def headers(github_token):
    """Get headers for GitHub API requests."""
    return {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }

@pytest.fixture
def api_base_url():
    """Get GitHub API base URL."""
    return "https://api.github.com"

def create_test_repo_name(base_name="test-repo"):
    """Create a unique test repository name."""
    import time
    timestamp = int(time.time())
    return f"{base_name}-{timestamp}"

def cleanup_test_repo(github_client, repo_name):
    """Clean up a test repository."""
    try:
        repo = github_client.get_user().get_repo(repo_name)
        repo.delete()
        print(f"Cleaned up test repository: {repo_name}")
    except Exception as e:
        print(f"Failed to cleanup repository {repo_name}: {e}") 