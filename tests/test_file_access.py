"""
Tests for GitHub File/Content Access operations.
"""
import pytest
import requests
import base64

class TestFileAccess:
    """Test cases for file and content access operations."""

    def test_get_file_contents_success(self, headers, api_base_url, test_owner, test_repo):
        """Test successful file content retrieval."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 200
        file_data = response.json()
        assert file_data["name"] == "README.md"
        assert file_data["type"] == "file"
        assert "content" in file_data
        assert "encoding" in file_data
        assert file_data["encoding"] == "base64"

    def test_get_file_contents_with_ref(self, headers, api_base_url, test_owner, test_repo, test_branch):
        """Test file content retrieval with specific branch reference."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers,
            params={"ref": test_branch}
        )
        
        assert response.status_code == 200
        file_data = response.json()
        assert file_data["name"] == "README.md"

    def test_get_file_contents_with_sha(self, headers, api_base_url, test_owner, test_repo):
        """Test file content retrieval with specific SHA."""
        # First get the file to get its SHA
        response1 = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response1.status_code == 200
        file_data = response1.json()
        sha = file_data["sha"]
        
        # Then get the same file using the SHA
        response2 = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers,
            params={"ref": sha}
        )
        
        assert response2.status_code == 200
        file_data2 = response2.json()
        assert file_data2["sha"] == sha

    def test_get_directory_contents(self, headers, api_base_url, test_owner, test_repo):
        """Test getting directory contents."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/",
            headers=headers
        )
        
        assert response.status_code == 200
        contents = response.json()
        assert isinstance(contents, list)
        
        # Should contain at least the README file
        file_names = [item["name"] for item in contents]
        assert "README.md" in file_names

    def test_get_file_contents_nonexistent_file(self, headers, api_base_url, test_owner, test_repo):
        """Test getting contents of a non-existent file."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/nonexistent-file.txt",
            headers=headers
        )
        
        assert response.status_code == 404

    def test_get_file_contents_nonexistent_repo(self, headers, api_base_url):
        """Test getting file contents from non-existent repository."""
        response = requests.get(
            f"{api_base_url}/repos/nonexistent-owner/nonexistent-repo/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 404

    def test_get_file_contents_unauthorized(self, api_base_url, test_owner, test_repo):
        """Test getting file contents without authentication."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md"
        )
        
        # Should still work for public repositories
        assert response.status_code == 200

    def test_get_file_contents_private_repo_unauthorized(self, api_base_url):
        """Test getting file contents from private repo without auth."""
        response = requests.get(
            f"{api_base_url}/repos/private-owner/private-repo/contents/README.md"
        )
        
        assert response.status_code == 404  # GitHub returns 404 for private repos

    def test_get_file_contents_with_path_parameter(self, headers, api_base_url, test_owner, test_repo):
        """Test getting file contents using path parameter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 200
        file_data = response.json()
        assert file_data["path"] == "README.md"

    def test_get_file_contents_decode_base64(self, headers, api_base_url, test_owner, test_repo):
        """Test decoding base64 content from file."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 200
        file_data = response.json()
        
        # Decode base64 content
        content = base64.b64decode(file_data["content"]).decode('utf-8')
        assert isinstance(content, str)
        assert len(content) > 0

    def test_get_file_contents_large_file(self, headers, api_base_url, test_owner, test_repo):
        """Test getting contents of a large file (if exists)."""
        # This test checks if the API handles large files properly
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 200
        file_data = response.json()
        
        # Check if size is reasonable
        assert file_data["size"] > 0
        assert file_data["size"] < 1000000  # Less than 1MB

    def test_get_file_contents_with_media_type(self, headers, api_base_url, test_owner, test_repo):
        """Test getting file contents with different media types."""
        # Test raw content
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers={**headers, "Accept": "application/vnd.github.v3.raw"}
        )
        
        assert response.status_code == 200
        content = response.text
        assert isinstance(content, str)
        assert len(content) > 0

    def test_get_file_contents_with_html_media_type(self, headers, api_base_url, test_owner, test_repo):
        """Test getting file contents with HTML media type."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers={**headers, "Accept": "application/vnd.github.v3.html"}
        )
        
        assert response.status_code == 200
        content = response.text
        assert isinstance(content, str)
        assert "<html" in content.lower() or len(content) > 0

    def test_get_file_contents_subdirectory(self, headers, api_base_url, test_owner, test_repo):
        """Test getting file contents from a subdirectory."""
        # First check if there are any subdirectories
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/",
            headers=headers
        )
        
        if response.status_code == 200:
            contents = response.json()
            directories = [item for item in contents if item["type"] == "dir"]
            
            if directories:
                # Test getting contents of first subdirectory
                subdir_name = directories[0]["name"]
                subdir_response = requests.get(
                    f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/{subdir_name}",
                    headers=headers
                )
                
                assert subdir_response.status_code == 200
                subdir_contents = subdir_response.json()
                assert isinstance(subdir_contents, list)

    def test_get_file_contents_with_invalid_ref(self, headers, api_base_url, test_owner, test_repo):
        """Test getting file contents with invalid reference."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers,
            params={"ref": "invalid-branch-name"}
        )
        
        assert response.status_code == 404

    def test_get_file_contents_with_empty_path(self, headers, api_base_url, test_owner, test_repo):
        """Test getting contents with empty path (should return root directory)."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents",
            headers=headers
        )
        
        assert response.status_code == 200
        contents = response.json()
        assert isinstance(contents, list)

    def test_get_file_contents_response_structure(self, headers, api_base_url, test_owner, test_repo):
        """Test that file content response has expected structure."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/README.md",
            headers=headers
        )
        
        assert response.status_code == 200
        file_data = response.json()
        
        # Check required fields
        required_fields = ["name", "path", "sha", "size", "url", "html_url", "git_url", "download_url", "type", "content", "encoding"]
        for field in required_fields:
            assert field in file_data 