#!/usr/bin/env python3
"""
Example usage of GitHub API tests from an LLM chat interface.

This script demonstrates how to invoke the various GitHub API test functions
that can be called from an LLM chat interface.
"""
import os
import sys
import requests
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GitHubAPITester:
    """Main class for testing GitHub API operations."""
    
    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.username = os.getenv("GITHUB_USERNAME")
        self.api_base_url = "https://api.github.com"
        
        if not self.token:
            raise ValueError("GITHUB_TOKEN not set in environment variables")
        
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def create_repository(
        self,
        name: str,
        description: Optional[str] = None,
        private: bool = False,
        auto_init: bool = False
    ) -> Dict[str, Any]:
        """
        Create a new GitHub repository.
        
        Args:
            name: Repository name (required)
            description: Repository description
            private: Whether repository is private
            auto_init: Whether to initialize with README
            
        Returns:
            Dictionary with test results
        """
        try:
            data = {"name": name}
            if description:
                data["description"] = description
            if private is not None:
                data["private"] = private
            if auto_init:
                data["auto_init"] = auto_init
            
            response = requests.post(
                f"{self.api_base_url}/user/repos",
                headers=self.headers,
                json=data
            )
            
            if response.status_code == 201:
                repo_data = response.json()
                return {
                    "success": True,
                    "message": f"Repository '{name}' created successfully",
                    "data": {
                        "name": repo_data["name"],
                        "description": repo_data["description"],
                        "private": repo_data["private"],
                        "html_url": repo_data["html_url"]
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to create repository: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error creating repository: {str(e)}"
            }
    
    def get_file_contents(
        self,
        owner: str,
        repo: str,
        path: str = "",
        ref: Optional[str] = None,
        sha: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get contents of a file or directory from a GitHub repository.
        
        Args:
            owner: Repository owner (required)
            repo: Repository name (required)
            path: File or directory path
            ref: Branch, tag, or commit reference
            sha: Specific commit SHA
            
        Returns:
            Dictionary with test results
        """
        try:
            params = {}
            if ref:
                params["ref"] = ref
            if sha:
                params["ref"] = sha
            
            response = requests.get(
                f"{self.api_base_url}/repos/{owner}/{repo}/contents/{path}",
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                content_data = response.json()
                return {
                    "success": True,
                    "message": f"Successfully retrieved contents of '{path}'",
                    "data": {
                        "name": content_data.get("name"),
                        "path": content_data.get("path"),
                        "type": content_data.get("type"),
                        "size": content_data.get("size"),
                        "sha": content_data.get("sha"),
                        "content": content_data.get("content")[:100] + "..." if content_data.get("content") else None
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to get file contents: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error getting file contents: {str(e)}"
            }
    
    def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None,
        assignees: Optional[List[str]] = None,
        milestone: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create a new issue in a GitHub repository.
        
        Args:
            owner: Repository owner (required)
            repo: Repository name (required)
            title: Issue title (required)
            body: Issue body
            labels: List of label names
            assignees: List of assignee usernames
            milestone: Milestone number
            
        Returns:
            Dictionary with test results
        """
        try:
            data = {"title": title}
            if body:
                data["body"] = body
            if labels:
                data["labels"] = labels
            if assignees:
                data["assignees"] = assignees
            if milestone:
                data["milestone"] = milestone
            
            response = requests.post(
                f"{self.api_base_url}/repos/{owner}/{repo}/issues",
                headers=self.headers,
                json=data
            )
            
            if response.status_code == 201:
                issue_data = response.json()
                return {
                    "success": True,
                    "message": f"Issue '{title}' created successfully",
                    "data": {
                        "number": issue_data["number"],
                        "title": issue_data["title"],
                        "state": issue_data["state"],
                        "html_url": issue_data["html_url"],
                        "labels": [label["name"] for label in issue_data["labels"]],
                        "assignees": [assignee["login"] for assignee in issue_data["assignees"]]
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to create issue: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error creating issue: {str(e)}"
            }
    
    def list_issues(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        labels: Optional[str] = None,
        sort: str = "created",
        direction: str = "desc",
        since: Optional[str] = None,
        page: int = 1,
        per_page: int = 30
    ) -> Dict[str, Any]:
        """
        List issues in a GitHub repository with filtering options.
        
        Args:
            owner: Repository owner (required)
            repo: Repository name (required)
            state: Issue state (open, closed, all)
            labels: Comma-separated list of label names
            sort: Sort field (created, updated, comments)
            direction: Sort direction (asc, desc)
            since: ISO 8601 formatted timestamp
            page: Page number
            per_page: Items per page (max 100)
            
        Returns:
            Dictionary with test results
        """
        try:
            params = {
                "state": state,
                "sort": sort,
                "direction": direction,
                "page": page,
                "per_page": per_page
            }
            if labels:
                params["labels"] = labels
            if since:
                params["since"] = since
            
            response = requests.get(
                f"{self.api_base_url}/repos/{owner}/{repo}/issues",
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                issues = response.json()
                return {
                    "success": True,
                    "message": f"Successfully retrieved {len(issues)} issues",
                    "data": {
                        "count": len(issues),
                        "issues": [
                            {
                                "number": issue["number"],
                                "title": issue["title"],
                                "state": issue["state"],
                                "created_at": issue["created_at"],
                                "labels": [label["name"] for label in issue["labels"]]
                            }
                            for issue in issues[:5]  # Limit to first 5 for display
                        ]
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to list issues: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error listing issues: {str(e)}"
            }
    
    def create_pull_request(
        self,
        owner: str,
        repo: str,
        title: str,
        head: str,
        base: str,
        body: Optional[str] = None,
        draft: bool = False,
        maintainer_can_modify: bool = True
    ) -> Dict[str, Any]:
        """
        Create a new pull request in a GitHub repository.
        
        Args:
            owner: Repository owner (required)
            repo: Repository name (required)
            title: Pull request title (required)
            head: Head branch (required)
            base: Base branch (required)
            body: Pull request body
            draft: Whether PR is a draft
            maintainer_can_modify: Whether maintainers can modify
            
        Returns:
            Dictionary with test results
        """
        try:
            data = {
                "title": title,
                "head": head,
                "base": base,
                "draft": draft,
                "maintainer_can_modify": maintainer_can_modify
            }
            if body:
                data["body"] = body
            
            response = requests.post(
                f"{self.api_base_url}/repos/{owner}/{repo}/pulls",
                headers=self.headers,
                json=data
            )
            
            if response.status_code == 201:
                pr_data = response.json()
                return {
                    "success": True,
                    "message": f"Pull request '{title}' created successfully",
                    "data": {
                        "number": pr_data["number"],
                        "title": pr_data["title"],
                        "state": pr_data["state"],
                        "head": pr_data["head"]["ref"],
                        "base": pr_data["base"]["ref"],
                        "draft": pr_data["draft"],
                        "html_url": pr_data["html_url"]
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to create pull request: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error creating pull request: {str(e)}"
            }
    
    def list_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        head: Optional[str] = None,
        base: Optional[str] = None,
        sort: str = "created",
        direction: str = "desc",
        page: int = 1,
        per_page: int = 30
    ) -> Dict[str, Any]:
        """
        List pull requests in a GitHub repository.
        
        Args:
            owner: Repository owner (required)
            repo: Repository name (required)
            state: PR state (open, closed, all)
            head: Filter by head branch
            base: Filter by base branch
            sort: Sort field (created, updated, popularity, long-running)
            direction: Sort direction (asc, desc)
            page: Page number
            per_page: Items per page (max 100)
            
        Returns:
            Dictionary with test results
        """
        try:
            params = {
                "state": state,
                "sort": sort,
                "direction": direction,
                "page": page,
                "per_page": per_page
            }
            if head:
                params["head"] = head
            if base:
                params["base"] = base
            
            response = requests.get(
                f"{self.api_base_url}/repos/{owner}/{repo}/pulls",
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                prs = response.json()
                return {
                    "success": True,
                    "message": f"Successfully retrieved {len(prs)} pull requests",
                    "data": {
                        "count": len(prs),
                        "pull_requests": [
                            {
                                "number": pr["number"],
                                "title": pr["title"],
                                "state": pr["state"],
                                "head": pr["head"]["ref"],
                                "base": pr["base"]["ref"],
                                "draft": pr["draft"],
                                "created_at": pr["created_at"]
                            }
                            for pr in prs[:5]  # Limit to first 5 for display
                        ]
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to list pull requests: {response.status_code}",
                    "error": response.json() if response.content else None
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error listing pull requests: {str(e)}"
            }

def main():
    """Example usage of the GitHub API tester."""
    try:
        tester = GitHubAPITester()
        
        print("GitHub API Test Examples")
        print("=" * 50)
        
        # Example 1: Create a repository
        print("\n1. Testing repository creation...")
        result = tester.create_repository(
            name="test-repo-example",
            description="Test repository created via API",
            private=True,
            auto_init=True
        )
        print(f"Result: {result['message']}")
        
        # Example 2: Get file contents
        print("\n2. Testing file content retrieval...")
        result = tester.get_file_contents(
            owner="octocat",
            repo="Hello-World",
            path="README.md"
        )
        print(f"Result: {result['message']}")
        
        # Example 3: List issues
        print("\n3. Testing issue listing...")
        result = tester.list_issues(
            owner="octocat",
            repo="Hello-World",
            state="open",
            per_page=5
        )
        print(f"Result: {result['message']}")
        
        # Example 4: List pull requests
        print("\n4. Testing pull request listing...")
        result = tester.list_pull_requests(
            owner="octocat",
            repo="Hello-World",
            state="open",
            per_page=5
        )
        print(f"Result: {result['message']}")
        
        print("\n" + "=" * 50)
        print("Example completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 