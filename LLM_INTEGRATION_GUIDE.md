# LLM Integration Guide for GitHub API Tests

This guide explains how to integrate the GitHub API test suite with LLM chat interfaces for testing GitHub API operations.

## Overview

The test suite provides comprehensive testing for the following GitHub API operations:

1. **Repository Management** - `create_repository`
2. **File/Content Access** - `get_file_contents`
3. **Issues Management** - `create_issue`, `list_issues`
4. **Pull Requests** - `create_pull_request`, `list_pull_requests`

## Setup

### 1. Environment Configuration

Create a `.env` file with your GitHub credentials:

```bash
# GitHub API Configuration
GITHUB_TOKEN=your_github_personal_access_token_here
GITHUB_USERNAME=your_github_username

# Test Configuration
TEST_REPO_OWNER=octocat
TEST_REPO_NAME=Hello-World
TEST_BRANCH_NAME=main
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Verify Setup

```bash
python run_tests.py --list-categories
```

## Integration with LLM Chat Interfaces

### Method 1: Direct Function Calls

You can directly call the test functions from your LLM chat interface:

```python
from example_usage import GitHubAPITester

# Initialize the tester
tester = GitHubAPITester()

# Test repository creation
result = tester.create_repository(
    name="my-test-repo",
    description="Repository created via LLM",
    private=True,
    auto_init=True
)
print(result['message'])
```

### Method 2: Command-Line Interface

Use the test runner from your LLM chat interface:

```python
import subprocess

# Run all tests
result = subprocess.run(['python', 'run_tests.py'], capture_output=True, text=True)

# Run specific test category
result = subprocess.run(['python', 'run_tests.py', '--category', 'repository'], capture_output=True, text=True)

# Run with verbose output
result = subprocess.run(['python', 'run_tests.py', '--verbose'], capture_output=True, text=True)
```

### Method 3: Individual Test Execution

Run specific test files:

```python
import subprocess

# Run repository management tests
subprocess.run(['python', '-m', 'pytest', 'tests/test_repository_management.py', '-v'])

# Run file access tests
subprocess.run(['python', '-m', 'pytest', 'tests/test_file_access.py', '-v'])

# Run issue management tests
subprocess.run(['python', '-m', 'pytest', 'tests/test_issues.py', '-v'])

# Run pull request tests
subprocess.run(['python', '-m', 'pytest', 'tests/test_pull_requests.py', '-v'])
```

## Available Test Functions

### 1. Repository Management

#### `create_repository`
- **Parameters:**
  - `name` (required): Repository name
  - `description` (optional): Repository description
  - `private` (optional): Whether repository is private (default: False)
  - `auto_init` (optional): Initialize with README (default: False)

- **Example:**
```python
result = tester.create_repository(
    name="my-new-repo",
    description="A test repository",
    private=True,
    auto_init=True
)
```

### 2. File/Content Access

#### `get_file_contents`
- **Parameters:**
  - `owner` (required): Repository owner
  - `repo` (required): Repository name
  - `path` (optional): File or directory path (default: "")
  - `ref` (optional): Branch, tag, or commit reference
  - `sha` (optional): Specific commit SHA

- **Example:**
```python
result = tester.get_file_contents(
    owner="octocat",
    repo="Hello-World",
    path="README.md",
    ref="main"
)
```

### 3. Issues Management

#### `create_issue`
- **Parameters:**
  - `owner` (required): Repository owner
  - `repo` (required): Repository name
  - `title` (required): Issue title
  - `body` (optional): Issue body
  - `labels` (optional): List of label names
  - `assignees` (optional): List of assignee usernames
  - `milestone` (optional): Milestone number

- **Example:**
```python
result = tester.create_issue(
    owner="octocat",
    repo="Hello-World",
    title="Bug Report",
    body="This is a test issue",
    labels=["bug", "documentation"],
    assignees=["username"]
)
```

#### `list_issues`
- **Parameters:**
  - `owner` (required): Repository owner
  - `repo` (required): Repository name
  - `state` (optional): Issue state - "open", "closed", "all" (default: "open")
  - `labels` (optional): Comma-separated list of label names
  - `sort` (optional): Sort field - "created", "updated", "comments" (default: "created")
  - `direction` (optional): Sort direction - "asc", "desc" (default: "desc")
  - `since` (optional): ISO 8601 formatted timestamp
  - `page` (optional): Page number (default: 1)
  - `per_page` (optional): Items per page, max 100 (default: 30)

- **Example:**
```python
result = tester.list_issues(
    owner="octocat",
    repo="Hello-World",
    state="open",
    labels="bug",
    sort="created",
    direction="desc",
    per_page=10
)
```

### 4. Pull Requests

#### `create_pull_request`
- **Parameters:**
  - `owner` (required): Repository owner
  - `repo` (required): Repository name
  - `title` (required): Pull request title
  - `head` (required): Head branch
  - `base` (required): Base branch
  - `body` (optional): Pull request body
  - `draft` (optional): Whether PR is a draft (default: False)
  - `maintainer_can_modify` (optional): Whether maintainers can modify (default: True)

- **Example:**
```python
result = tester.create_pull_request(
    owner="octocat",
    repo="Hello-World",
    title="Add new feature",
    head="feature-branch",
    base="main",
    body="This PR adds a new feature",
    draft=False
)
```

#### `list_pull_requests`
- **Parameters:**
  - `owner` (required): Repository owner
  - `repo` (required): Repository name
  - `state` (optional): PR state - "open", "closed", "all" (default: "open")
  - `head` (optional): Filter by head branch
  - `base` (optional): Filter by base branch
  - `sort` (optional): Sort field - "created", "updated", "popularity", "long-running" (default: "created")
  - `direction` (optional): Sort direction - "asc", "desc" (default: "desc")
  - `page` (optional): Page number (default: 1)
  - `per_page` (optional): Items per page, max 100 (default: 30)

- **Example:**
```python
result = tester.list_pull_requests(
    owner="octocat",
    repo="Hello-World",
    state="open",
    base="main",
    sort="created",
    direction="desc",
    per_page=10
)
```

## Response Format

All test functions return a standardized response format:

```python
{
    "success": bool,           # Whether the operation succeeded
    "message": str,           # Human-readable message
    "data": dict,            # Operation-specific data (if successful)
    "error": dict            # Error details (if failed)
}
```

### Success Response Example:
```python
{
    "success": True,
    "message": "Repository 'my-repo' created successfully",
    "data": {
        "name": "my-repo",
        "description": "A test repository",
        "private": True,
        "html_url": "https://github.com/username/my-repo"
    }
}
```

### Error Response Example:
```python
{
    "success": False,
    "message": "Failed to create repository: 422",
    "error": {
        "message": "Repository creation failed.",
        "errors": [
            {
                "resource": "Repository",
                "code": "custom",
                "field": "name",
                "message": "name already exists on this account"
            }
        ]
    }
}
```

## Error Handling

The test suite includes comprehensive error handling:

1. **Authentication Errors** (401): Invalid or missing token
2. **Validation Errors** (422): Invalid parameters or data
3. **Not Found Errors** (404): Repository or resource doesn't exist
4. **Rate Limiting**: Automatic handling of GitHub API rate limits
5. **Network Errors**: Connection timeouts and network issues

## Best Practices for LLM Integration

### 1. Environment Validation
Always check that required environment variables are set:

```python
import os
from dotenv import load_dotenv

load_dotenv()

if not os.getenv("GITHUB_TOKEN"):
    print("Error: GITHUB_TOKEN not set")
    exit(1)
```

### 2. Error Handling
Implement proper error handling in your LLM chat interface:

```python
try:
    result = tester.create_repository(name="test-repo")
    if result['success']:
        print(f"✅ {result['message']}")
    else:
        print(f"❌ {result['message']}")
        if result.get('error'):
            print(f"Error details: {result['error']}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### 3. Rate Limiting
Be mindful of GitHub API rate limits:

```python
# Check rate limit before making requests
response = requests.get("https://api.github.com/rate_limit", headers=headers)
rate_limit = response.json()
remaining = rate_limit["resources"]["core"]["remaining"]
print(f"API calls remaining: {remaining}")
```

### 4. Cleanup
Always clean up test resources:

```python
# Clean up test repositories
if result['success'] and 'data' in result:
    repo_name = result['data']['name']
    cleanup_result = tester.cleanup_test_repo(repo_name)
    if cleanup_result:
        print(f"Cleaned up repository: {repo_name}")
```

## Testing Scenarios

### 1. Repository Management Tests
- Create public and private repositories
- Test with and without auto-initialization
- Test duplicate name handling
- Test invalid repository names

### 2. File Access Tests
- Retrieve file contents from public repositories
- Test with different branch references
- Test directory listing
- Test non-existent files

### 3. Issue Management Tests
- Create issues with various parameters
- List issues with different filters
- Test issue creation in non-existent repositories
- Test unauthorized access

### 4. Pull Request Tests
- Create pull requests between branches
- Test draft pull requests
- List pull requests with filters
- Test PR creation with invalid parameters

## Security Considerations

1. **Token Security**: Never commit GitHub tokens to version control
2. **Repository Access**: Only test with repositories you own or have permission to modify
3. **Rate Limiting**: Respect GitHub API rate limits
4. **Cleanup**: Always clean up test resources to avoid clutter

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Check that `GITHUB_TOKEN` is set correctly
   - Verify token has necessary permissions

2. **Repository Not Found**
   - Ensure repository exists and is accessible
   - Check owner and repository name spelling

3. **Rate Limit Exceeded**
   - Wait for rate limit reset
   - Implement rate limit checking

4. **Validation Errors**
   - Check parameter formats and requirements
   - Verify required fields are provided

### Debug Mode

Enable verbose output for debugging:

```python
# Run tests with verbose output
subprocess.run(['python', 'run_tests.py', '--verbose'])

# Run specific test with pytest verbose output
subprocess.run(['python', '-m', 'pytest', 'tests/test_repository_management.py', '-v', '-s'])
```

## Support

For issues or questions:
1. Check the test output for specific error messages
2. Review GitHub API documentation for parameter requirements
3. Verify your GitHub token has the necessary permissions
4. Check network connectivity and GitHub API status 