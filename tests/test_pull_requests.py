"""
Tests for GitHub Pull Request operations.
"""
import pytest
import requests
import time
import base64

class TestPullRequests:
    """Test cases for pull request operations."""

    def test_create_pull_request_success(self, headers, api_base_url, test_owner, test_repo, github_username):
        """Test successful pull request creation with all parameters."""
        # First, we need to create a branch and make some changes
        branch_name = f"test-branch-{int(time.time())}"
        
        # Get the main branch SHA
        main_response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/branches/main",
            headers=headers
        )
        
        if main_response.status_code == 200:
            main_sha = main_response.json()["commit"]["sha"]
            
            # Create a new branch
            ref_data = {
                "ref": f"refs/heads/{branch_name}",
                "sha": main_sha
            }
            
            ref_response = requests.post(
                f"{api_base_url}/repos/{test_owner}/{test_repo}/git/refs",
                headers=headers,
                json=ref_data
            )
            
            if ref_response.status_code == 201:
                # Create a file in the new branch
                file_data = {
                    "message": f"Add test file for PR {int(time.time())}",
                    "content": base64.b64encode("Test content for PR".encode()).decode(),
                    "branch": branch_name
                }
                
                file_response = requests.put(
                    f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/test-pr-file.txt",
                    headers=headers,
                    json=file_data
                )
                
                if file_response.status_code == 201:
                    # Now create the pull request
                    pr_data = {
                        "title": f"Test Pull Request {int(time.time())}",
                        "body": "This is a test pull request created via API",
                        "head": branch_name,
                        "base": "main",
                        "draft": False,
                        "maintainer_can_modify": True
                    }
                    
                    response = requests.post(
                        f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
                        headers=headers,
                        json=pr_data
                    )
                    
                    assert response.status_code == 201
                    pr = response.json()
                    assert pr["title"] == pr_data["title"]
                    assert pr["body"] == pr_data["body"]
                    assert pr["head"]["ref"] == branch_name
                    assert pr["base"]["ref"] == "main"
                    assert pr["draft"] == False
                    
                    # Cleanup - close the PR
                    self._close_pull_request(headers, api_base_url, test_owner, test_repo, pr["number"])
                    
                    # Cleanup - delete the branch
                    self._delete_branch(headers, api_base_url, test_owner, test_repo, branch_name)

    def test_create_pull_request_minimal_params(self, headers, api_base_url, test_owner, test_repo, github_username):
        """Test pull request creation with only required parameters."""
        branch_name = f"minimal-pr-branch-{int(time.time())}"
        
        # Create branch and file (similar to above)
        main_response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/branches/main",
            headers=headers
        )
        
        if main_response.status_code == 200:
            main_sha = main_response.json()["commit"]["sha"]
            
            # Create branch
            ref_data = {
                "ref": f"refs/heads/{branch_name}",
                "sha": main_sha
            }
            
            ref_response = requests.post(
                f"{api_base_url}/repos/{test_owner}/{test_repo}/git/refs",
                headers=headers,
                json=ref_data
            )
            
            if ref_response.status_code == 201:
                # Create file
                file_data = {
                    "message": "Add file for minimal PR",
                    "content": base64.b64encode("Minimal PR content".encode()).decode(),
                    "branch": branch_name
                }
                
                file_response = requests.put(
                    f"{api_base_url}/repos/{test_owner}/{test_repo}/contents/minimal-pr-file.txt",
                    headers=headers,
                    json=file_data
                )
                
                if file_response.status_code == 201:
                    # Create minimal PR
                    pr_data = {
                        "title": f"Minimal PR {int(time.time())}",
                        "head": branch_name,
                        "base": "main"
                    }
                    
                    response = requests.post(
                        f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
                        headers=headers,
                        json=pr_data
                    )
                    
                    assert response.status_code == 201
                    pr = response.json()
                    assert pr["title"] == pr_data["title"]
                    assert pr["body"] is None
                    
                    # Cleanup
                    self._close_pull_request(headers, api_base_url, test_owner, test_repo, pr["number"])
                    self._delete_branch(headers, api_base_url, test_owner, test_repo, branch_name)

    def test_create_pull_request_draft(self, headers, api_base_url, test_owner, test_repo, github_username):
        """Test creating a draft pull request."""
        branch_name = f"draft-pr-branch-{int(time.time())}"
        
        # Setup branch and file
        if self._setup_test_branch(headers, api_base_url, test_owner, test_repo, branch_name):
            pr_data = {
                "title": f"Draft PR {int(time.time())}",
                "body": "This is a draft pull request",
                "head": branch_name,
                "base": "main",
                "draft": True
            }
            
            response = requests.post(
                f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
                headers=headers,
                json=pr_data
            )
            
            assert response.status_code == 201
            pr = response.json()
            assert pr["draft"] == True
            
            # Cleanup
            self._close_pull_request(headers, api_base_url, test_owner, test_repo, pr["number"])
            self._delete_branch(headers, api_base_url, test_owner, test_repo, branch_name)

    def test_create_pull_request_missing_title(self, headers, api_base_url, test_owner, test_repo):
        """Test pull request creation without required title."""
        pr_data = {
            "body": "PR without title",
            "head": "test-branch",
            "base": "main"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            json=pr_data
        )
        
        assert response.status_code == 422

    def test_create_pull_request_missing_head(self, headers, api_base_url, test_owner, test_repo):
        """Test pull request creation without required head parameter."""
        pr_data = {
            "title": "PR without head",
            "base": "main"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            json=pr_data
        )
        
        assert response.status_code == 422

    def test_create_pull_request_missing_base(self, headers, api_base_url, test_owner, test_repo):
        """Test pull request creation without required base parameter."""
        pr_data = {
            "title": "PR without base",
            "head": "test-branch"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            json=pr_data
        )
        
        assert response.status_code == 422

    def test_create_pull_request_nonexistent_repo(self, headers, api_base_url):
        """Test creating pull request in non-existent repository."""
        pr_data = {
            "title": "Test PR",
            "head": "test-branch",
            "base": "main"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/nonexistent-owner/nonexistent-repo/pulls",
            headers=headers,
            json=pr_data
        )
        
        assert response.status_code == 404

    def test_create_pull_request_unauthorized(self, api_base_url, test_owner, test_repo):
        """Test creating pull request without authentication."""
        pr_data = {
            "title": "Unauthorized PR",
            "head": "test-branch",
            "base": "main"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            json=pr_data
        )
        
        assert response.status_code == 401

    def test_list_pull_requests_success(self, headers, api_base_url, test_owner, test_repo):
        """Test successful pull request listing."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers
        )
        
        assert response.status_code == 200
        prs = response.json()
        assert isinstance(prs, list)

    def test_list_pull_requests_with_state_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing pull requests with state filter."""
        # Test open PRs
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"state": "open"}
        )
        
        assert response.status_code == 200
        prs = response.json()
        for pr in prs:
            assert pr["state"] == "open"
        
        # Test closed PRs
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"state": "closed"}
        )
        
        assert response.status_code == 200
        prs = response.json()
        for pr in prs:
            assert pr["state"] == "closed"

    def test_list_pull_requests_with_head_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing pull requests with head filter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"head": f"{test_owner}:main"}
        )
        
        assert response.status_code == 200
        prs = response.json()
        # Note: This test may pass even if no PRs match the filter

    def test_list_pull_requests_with_base_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing pull requests with base filter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"base": "main"}
        )
        
        assert response.status_code == 200
        prs = response.json()
        for pr in prs:
            assert pr["base"]["ref"] == "main"

    def test_list_pull_requests_with_sort(self, headers, api_base_url, test_owner, test_repo):
        """Test listing pull requests with sorting."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"sort": "created", "direction": "desc"}
        )
        
        assert response.status_code == 200
        prs = response.json()
        
        # Verify sorting (if there are multiple PRs)
        if len(prs) > 1:
            for i in range(len(prs) - 1):
                assert prs[i]["created_at"] >= prs[i + 1]["created_at"]

    def test_list_pull_requests_with_pagination(self, headers, api_base_url, test_owner, test_repo):
        """Test listing pull requests with pagination."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            params={"page": 1, "per_page": 5}
        )
        
        assert response.status_code == 200
        prs = response.json()
        assert len(prs) <= 5

    def test_list_pull_requests_nonexistent_repo(self, headers, api_base_url):
        """Test listing pull requests from non-existent repository."""
        response = requests.get(
            f"{api_base_url}/repos/nonexistent-owner/nonexistent-repo/pulls",
            headers=headers
        )
        
        assert response.status_code == 404

    def test_list_pull_requests_unauthorized(self, api_base_url, test_owner, test_repo):
        """Test listing pull requests without authentication."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls"
        )
        
        # Should still work for public repositories
        assert response.status_code == 200

    def test_list_pull_requests_response_structure(self, headers, api_base_url, test_owner, test_repo):
        """Test that pull request list response has expected structure."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers
        )
        
        assert response.status_code == 200
        prs = response.json()
        
        if prs:
            pr = prs[0]
            required_fields = ["id", "number", "title", "state", "created_at", "updated_at", "user", "head", "base"]
            for field in required_fields:
                assert field in pr

    def test_create_pull_request_same_branch(self, headers, api_base_url, test_owner, test_repo):
        """Test creating pull request with same head and base (should fail)."""
        pr_data = {
            "title": "PR with same branches",
            "head": "main",
            "base": "main"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/pulls",
            headers=headers,
            json=pr_data
        )
        
        assert response.status_code == 422

    def _setup_test_branch(self, headers, api_base_url, owner, repo, branch_name):
        """Helper method to setup a test branch with a file."""
        try:
            # Get main branch SHA
            main_response = requests.get(
                f"{api_base_url}/repos/{owner}/{repo}/branches/main",
                headers=headers
            )
            
            if main_response.status_code != 200:
                return False
                
            main_sha = main_response.json()["commit"]["sha"]
            
            # Create branch
            ref_data = {
                "ref": f"refs/heads/{branch_name}",
                "sha": main_sha
            }
            
            ref_response = requests.post(
                f"{api_base_url}/repos/{owner}/{repo}/git/refs",
                headers=headers,
                json=ref_data
            )
            
            if ref_response.status_code != 201:
                return False
            
            # Create file
            file_data = {
                "message": f"Add file for {branch_name}",
                "content": base64.b64encode(f"Content for {branch_name}".encode()).decode(),
                "branch": branch_name
            }
            
            file_response = requests.put(
                f"{api_base_url}/repos/{owner}/{repo}/contents/{branch_name}-file.txt",
                headers=headers,
                json=file_data
            )
            
            return file_response.status_code == 201
            
        except Exception as e:
            print(f"Error setting up test branch: {e}")
            return False

    def _close_pull_request(self, headers, api_base_url, owner, repo, pr_number):
        """Helper method to close a pull request."""
        try:
            response = requests.patch(
                f"{api_base_url}/repos/{owner}/{repo}/pulls/{pr_number}",
                headers=headers,
                json={"state": "closed"}
            )
            if response.status_code == 200:
                print(f"Closed PR #{pr_number}")
        except Exception as e:
            print(f"Failed to close PR #{pr_number}: {e}")

    def _delete_branch(self, headers, api_base_url, owner, repo, branch_name):
        """Helper method to delete a branch."""
        try:
            response = requests.delete(
                f"{api_base_url}/repos/{owner}/{repo}/git/refs/heads/{branch_name}",
                headers=headers
            )
            if response.status_code == 204:
                print(f"Deleted branch: {branch_name}")
        except Exception as e:
            print(f"Failed to delete branch {branch_name}: {e}") 