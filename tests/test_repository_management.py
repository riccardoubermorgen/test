"""
Tests for GitHub Repository Management operations.
"""
import pytest
import requests
from tests.conftest import create_test_repo_name, cleanup_test_repo

class TestRepositoryManagement:
    """Test cases for repository management operations."""

    def test_create_repository_success(self, headers, api_base_url, github_username):
        """Test successful repository creation with all parameters."""
        repo_name = create_test_repo_name("test-repo-success")
        
        data = {
            "name": repo_name,
            "description": "Test repository created via API",
            "private": True,
            "auto_init": True
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 201
        repo_data = response.json()
        assert repo_data["name"] == repo_name
        assert repo_data["description"] == data["description"]
        assert repo_data["private"] == data["private"]
        
        # Cleanup
        cleanup_test_repo(github_username, repo_name)

    def test_create_repository_minimal_params(self, headers, api_base_url, github_username):
        """Test repository creation with only required parameters."""
        repo_name = create_test_repo_name("test-repo-minimal")
        
        data = {
            "name": repo_name
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 201
        repo_data = response.json()
        assert repo_data["name"] == repo_name
        assert repo_data["private"] == False  # Default is public
        
        # Cleanup
        cleanup_test_repo(github_username, repo_name)

    def test_create_repository_public(self, headers, api_base_url, github_username):
        """Test creating a public repository."""
        repo_name = create_test_repo_name("test-repo-public")
        
        data = {
            "name": repo_name,
            "description": "Public test repository",
            "private": False,
            "auto_init": True
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 201
        repo_data = response.json()
        assert repo_data["private"] == False
        
        # Cleanup
        cleanup_test_repo(github_username, repo_name)

    def test_create_repository_with_auto_init(self, headers, api_base_url, github_username):
        """Test repository creation with auto initialization."""
        repo_name = create_test_repo_name("test-repo-auto-init")
        
        data = {
            "name": repo_name,
            "auto_init": True
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 201
        repo_data = response.json()
        
        # Verify README was created
        readme_response = requests.get(
            f"{api_base_url}/repos/{github_username}/{repo_name}/contents/README.md",
            headers=headers
        )
        assert readme_response.status_code == 200
        
        # Cleanup
        cleanup_test_repo(github_username, repo_name)

    def test_create_repository_duplicate_name(self, headers, api_base_url):
        """Test creating repository with duplicate name (should fail)."""
        # First, create a repository
        repo_name = create_test_repo_name("test-repo-duplicate")
        
        data = {
            "name": repo_name,
            "description": "First repository"
        }
        
        response1 = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        assert response1.status_code == 201
        
        # Try to create another with same name
        response2 = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        assert response2.status_code == 422  # Validation failed
        
        # Cleanup
        cleanup_test_repo(headers["Authorization"].split()[1], repo_name)

    def test_create_repository_invalid_name(self, headers, api_base_url):
        """Test creating repository with invalid name."""
        data = {
            "name": "invalid-name-with-spaces-and-special-chars!@#",
            "description": "This should fail"
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 422

    def test_create_repository_missing_name(self, headers, api_base_url):
        """Test creating repository without required name parameter."""
        data = {
            "description": "Repository without name"
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 422

    def test_create_repository_unauthorized(self, api_base_url):
        """Test creating repository without authentication."""
        data = {
            "name": "test-repo-unauthorized",
            "description": "This should fail"
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            json=data
        )
        
        assert response.status_code == 401

    def test_create_repository_with_topics(self, headers, api_base_url, github_username):
        """Test creating repository with topics."""
        repo_name = create_test_repo_name("test-repo-topics")
        
        data = {
            "name": repo_name,
            "description": "Repository with topics",
            "topics": ["test", "api", "github"]
        }
        
        response = requests.post(
            f"{api_base_url}/user/repos",
            headers=headers,
            json=data
        )
        
        assert response.status_code == 201
        repo_data = response.json()
        assert repo_data["name"] == repo_name
        
        # Verify topics were set
        topics_response = requests.get(
            f"{api_base_url}/repos/{github_username}/{repo_name}/topics",
            headers=headers
        )
        assert topics_response.status_code == 200
        topics_data = topics_response.json()
        assert "test" in topics_data["names"]
        
        # Cleanup
        cleanup_test_repo(github_username, repo_name)

def cleanup_test_repo(token, repo_name):
    """Helper function to cleanup test repositories."""
    import requests
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    try:
        response = requests.delete(
            f"https://api.github.com/repos/{repo_name}",
            headers=headers
        )
        if response.status_code == 204:
            print(f"Cleaned up test repository: {repo_name}")
        else:
            print(f"Failed to cleanup repository {repo_name}: {response.status_code}")
    except Exception as e:
        print(f"Error cleaning up repository {repo_name}: {e}") 