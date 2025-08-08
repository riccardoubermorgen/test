"""
Utility functions for GitHub API tests.
"""
import time
import base64
import requests
from typing import Dict, List, Optional, Tuple

def create_test_repo_name(base_name: str = "test-repo") -> str:
    """Create a unique test repository name."""
    timestamp = int(time.time())
    return f"{base_name}-{timestamp}"

def cleanup_test_repo(token: str, repo_name: str) -> bool:
    """Clean up a test repository."""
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
            return True
        else:
            print(f"Failed to cleanup repository {repo_name}: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error cleaning up repository {repo_name}: {e}")
        return False

def create_test_branch(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str,
    branch_name: str
) -> bool:
    """Create a test branch."""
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
        
        return ref_response.status_code == 201
        
    except Exception as e:
        print(f"Error creating test branch: {e}")
        return False

def create_test_file(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str,
    file_path: str,
    content: str,
    branch: str = "main",
    message: Optional[str] = None
) -> bool:
    """Create a test file in the repository."""
    try:
        if message is None:
            message = f"Add {file_path}"
            
        file_data = {
            "message": message,
            "content": base64.b64encode(content.encode()).decode(),
            "branch": branch
        }
        
        response = requests.put(
            f"{api_base_url}/repos/{owner}/{repo}/contents/{file_path}",
            headers=headers,
            json=file_data
        )
        
        return response.status_code == 201
        
    except Exception as e:
        print(f"Error creating test file: {e}")
        return False

def delete_test_branch(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str,
    branch_name: str
) -> bool:
    """Delete a test branch."""
    try:
        response = requests.delete(
            f"{api_base_url}/repos/{owner}/{repo}/git/refs/heads/{branch_name}",
            headers=headers
        )
        
        if response.status_code == 204:
            print(f"Deleted branch: {branch_name}")
            return True
        else:
            print(f"Failed to delete branch {branch_name}: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error deleting branch {branch_name}: {e}")
        return False

def close_issue(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str,
    issue_number: int
) -> bool:
    """Close an issue."""
    try:
        response = requests.patch(
            f"{api_base_url}/repos/{owner}/{repo}/issues/{issue_number}",
            headers=headers,
            json={"state": "closed"}
        )
        
        if response.status_code == 200:
            print(f"Closed issue #{issue_number}")
            return True
        else:
            print(f"Failed to close issue #{issue_number}: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error closing issue #{issue_number}: {e}")
        return False

def close_pull_request(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str,
    pr_number: int
) -> bool:
    """Close a pull request."""
    try:
        response = requests.patch(
            f"{api_base_url}/repos/{owner}/{repo}/pulls/{pr_number}",
            headers=headers,
            json={"state": "closed"}
        )
        
        if response.status_code == 200:
            print(f"Closed PR #{pr_number}")
            return True
        else:
            print(f"Failed to close PR #{pr_number}: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error closing PR #{pr_number}: {e}")
        return False

def get_repository_info(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str
) -> Optional[Dict]:
    """Get repository information."""
    try:
        response = requests.get(
            f"{api_base_url}/repos/{owner}/{repo}",
            headers=headers
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        print(f"Error getting repository info: {e}")
        return None

def check_repository_exists(
    headers: Dict[str, str],
    api_base_url: str,
    owner: str,
    repo: str
) -> bool:
    """Check if a repository exists."""
    try:
        response = requests.get(
            f"{api_base_url}/repos/{owner}/{repo}",
            headers=headers
        )
        
        return response.status_code == 200
        
    except Exception:
        return False

def get_user_info(headers: Dict[str, str], api_base_url: str) -> Optional[Dict]:
    """Get authenticated user information."""
    try:
        response = requests.get(
            f"{api_base_url}/user",
            headers=headers
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        print(f"Error getting user info: {e}")
        return None

def validate_response_structure(response_data: Dict, required_fields: List[str]) -> Tuple[bool, List[str]]:
    """Validate that response data contains required fields."""
    missing_fields = []
    
    for field in required_fields:
        if field not in response_data:
            missing_fields.append(field)
    
    return len(missing_fields) == 0, missing_fields

def wait_for_rate_limit(headers: Dict[str, str], api_base_url: str) -> None:
    """Wait if rate limit is exceeded."""
    try:
        response = requests.get(f"{api_base_url}/rate_limit", headers=headers)
        if response.status_code == 200:
            rate_limit = response.json()
            remaining = rate_limit["resources"]["core"]["remaining"]
            reset_time = rate_limit["resources"]["core"]["reset"]
            
            if remaining == 0:
                current_time = int(time.time())
                wait_time = reset_time - current_time + 10  # Add 10 seconds buffer
                if wait_time > 0:
                    print(f"Rate limit exceeded. Waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    
    except Exception as e:
        print(f"Error checking rate limit: {e}")

def create_test_issue_data(
    title: str,
    body: Optional[str] = None,
    labels: Optional[List[str]] = None,
    assignees: Optional[List[str]] = None,
    milestone: Optional[int] = None
) -> Dict:
    """Create test issue data."""
    data = {"title": title}
    
    if body:
        data["body"] = body
    if labels:
        data["labels"] = labels
    if assignees:
        data["assignees"] = assignees
    if milestone:
        data["milestone"] = milestone
        
    return data

def create_test_pr_data(
    title: str,
    head: str,
    base: str,
    body: Optional[str] = None,
    draft: bool = False,
    maintainer_can_modify: bool = True
) -> Dict:
    """Create test pull request data."""
    data = {
        "title": title,
        "head": head,
        "base": base,
        "draft": draft,
        "maintainer_can_modify": maintainer_can_modify
    }
    
    if body:
        data["body"] = body
        
    return data 