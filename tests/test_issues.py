"""
Tests for GitHub Issues Management operations.
"""
import pytest
import requests
import time

class TestIssues:
    """Test cases for issue management operations."""

    def test_create_issue_success(self, headers, api_base_url, test_owner, test_repo):
        """Test successful issue creation with all parameters."""
        issue_data = {
            "title": f"Test Issue {int(time.time())}",
            "body": "This is a test issue created via API",
            "labels": ["bug", "documentation"],
            "assignees": [],
            "milestone": None
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 201
        issue = response.json()
        assert issue["title"] == issue_data["title"]
        assert issue["body"] == issue_data["body"]
        assert issue["state"] == "open"
        
        # Cleanup - close the issue
        self._close_issue(headers, api_base_url, test_owner, test_repo, issue["number"])

    def test_create_issue_minimal_params(self, headers, api_base_url, test_owner, test_repo):
        """Test issue creation with only required parameters."""
        issue_data = {
            "title": f"Minimal Issue {int(time.time())}"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 201
        issue = response.json()
        assert issue["title"] == issue_data["title"]
        assert issue["body"] is None
        
        # Cleanup
        self._close_issue(headers, api_base_url, test_owner, test_repo, issue["number"])

    def test_create_issue_with_labels(self, headers, api_base_url, test_owner, test_repo):
        """Test issue creation with labels."""
        issue_data = {
            "title": f"Labeled Issue {int(time.time())}",
            "body": "Issue with labels",
            "labels": ["enhancement", "help wanted"]
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 201
        issue = response.json()
        assert len(issue["labels"]) == 2
        label_names = [label["name"] for label in issue["labels"]]
        assert "enhancement" in label_names
        assert "help wanted" in label_names
        
        # Cleanup
        self._close_issue(headers, api_base_url, test_owner, test_repo, issue["number"])

    def test_create_issue_with_assignees(self, headers, api_base_url, test_owner, test_repo, github_username):
        """Test issue creation with assignees."""
        issue_data = {
            "title": f"Assigned Issue {int(time.time())}",
            "body": "Issue with assignee",
            "assignees": [github_username]
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 201
        issue = response.json()
        assert len(issue["assignees"]) == 1
        assert issue["assignees"][0]["login"] == github_username
        
        # Cleanup
        self._close_issue(headers, api_base_url, test_owner, test_repo, issue["number"])

    def test_create_issue_missing_title(self, headers, api_base_url, test_owner, test_repo):
        """Test issue creation without required title."""
        issue_data = {
            "body": "Issue without title"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 422

    def test_create_issue_nonexistent_repo(self, headers, api_base_url):
        """Test creating issue in non-existent repository."""
        issue_data = {
            "title": "Test Issue",
            "body": "This should fail"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/nonexistent-owner/nonexistent-repo/issues",
            headers=headers,
            json=issue_data
        )
        
        assert response.status_code == 404

    def test_create_issue_unauthorized(self, api_base_url, test_owner, test_repo):
        """Test creating issue without authentication."""
        issue_data = {
            "title": "Unauthorized Issue",
            "body": "This should fail"
        }
        
        response = requests.post(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            json=issue_data
        )
        
        assert response.status_code == 401

    def test_list_issues_success(self, headers, api_base_url, test_owner, test_repo):
        """Test successful issue listing."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers
        )
        
        assert response.status_code == 200
        issues = response.json()
        assert isinstance(issues, list)

    def test_list_issues_with_state_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with state filter."""
        # Test open issues
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"state": "open"}
        )
        
        assert response.status_code == 200
        issues = response.json()
        for issue in issues:
            assert issue["state"] == "open"
        
        # Test closed issues
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"state": "closed"}
        )
        
        assert response.status_code == 200
        issues = response.json()
        for issue in issues:
            assert issue["state"] == "closed"

    def test_list_issues_with_labels_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with labels filter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"labels": "bug"}
        )
        
        assert response.status_code == 200
        issues = response.json()
        # Note: This test may pass even if no issues have the label

    def test_list_issues_with_sort(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with sorting."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"sort": "created", "direction": "desc"}
        )
        
        assert response.status_code == 200
        issues = response.json()
        
        # Verify sorting (if there are multiple issues)
        if len(issues) > 1:
            for i in range(len(issues) - 1):
                assert issues[i]["created_at"] >= issues[i + 1]["created_at"]

    def test_list_issues_with_pagination(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with pagination."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"page": 1, "per_page": 5}
        )
        
        assert response.status_code == 200
        issues = response.json()
        assert len(issues) <= 5

    def test_list_issues_with_since_filter(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with since filter."""
        # Get issues since a specific date
        since_date = "2023-01-01T00:00:00Z"
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"since": since_date}
        )
        
        assert response.status_code == 200
        issues = response.json()
        
        # Verify all issues are after the since date
        for issue in issues:
            assert issue["created_at"] >= since_date

    def test_list_issues_nonexistent_repo(self, headers, api_base_url):
        """Test listing issues from non-existent repository."""
        response = requests.get(
            f"{api_base_url}/repos/nonexistent-owner/nonexistent-repo/issues",
            headers=headers
        )
        
        assert response.status_code == 404

    def test_list_issues_unauthorized(self, api_base_url, test_owner, test_repo):
        """Test listing issues without authentication."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues"
        )
        
        # Should still work for public repositories
        assert response.status_code == 200

    def test_list_issues_with_invalid_state(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with invalid state parameter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"state": "invalid_state"}
        )
        
        # GitHub API should handle this gracefully
        assert response.status_code == 200

    def test_list_issues_with_invalid_sort(self, headers, api_base_url, test_owner, test_repo):
        """Test listing issues with invalid sort parameter."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers,
            params={"sort": "invalid_sort"}
        )
        
        # GitHub API should handle this gracefully
        assert response.status_code == 200

    def test_list_issues_response_structure(self, headers, api_base_url, test_owner, test_repo):
        """Test that issue list response has expected structure."""
        response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
            headers=headers
        )
        
        assert response.status_code == 200
        issues = response.json()
        
        if issues:
            issue = issues[0]
            required_fields = ["id", "number", "title", "state", "created_at", "updated_at", "user"]
            for field in required_fields:
                assert field in issue

    def test_create_issue_with_milestone(self, headers, api_base_url, test_owner, test_repo):
        """Test issue creation with milestone (if milestones exist)."""
        # First check if there are any milestones
        milestones_response = requests.get(
            f"{api_base_url}/repos/{test_owner}/{test_repo}/milestones",
            headers=headers
        )
        
        if milestones_response.status_code == 200 and milestones_response.json():
            milestone = milestones_response.json()[0]
            
            issue_data = {
                "title": f"Milestone Issue {int(time.time())}",
                "body": "Issue with milestone",
                "milestone": milestone["number"]
            }
            
            response = requests.post(
                f"{api_base_url}/repos/{test_owner}/{test_repo}/issues",
                headers=headers,
                json=issue_data
            )
            
            assert response.status_code == 201
            issue = response.json()
            assert issue["milestone"]["number"] == milestone["number"]
            
            # Cleanup
            self._close_issue(headers, api_base_url, test_owner, test_repo, issue["number"])

    def _close_issue(self, headers, api_base_url, owner, repo, issue_number):
        """Helper method to close an issue."""
        try:
            response = requests.patch(
                f"{api_base_url}/repos/{owner}/{repo}/issues/{issue_number}",
                headers=headers,
                json={"state": "closed"}
            )
            if response.status_code == 200:
                print(f"Closed issue #{issue_number}")
        except Exception as e:
            print(f"Failed to close issue #{issue_number}: {e}") 