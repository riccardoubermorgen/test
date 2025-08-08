# GitHub API Test Suite

This repository contains comprehensive tests for GitHub API operations that can be invoked from an LLM chat interface.

## Test Scenarios

### 1. Repository Management
- **create_repository**: Create a new GitHub repository
  - Parameters: name (required), description, private, autoInit

### 2. File/Content Access
- **get_file_contents**: Get contents of files or directories from GitHub repositories
  - Parameters: owner (required), repo (required), path, ref, sha

### 3. Issues Management
- **create_issue**: Create new issues in GitHub repositories
  - Parameters: owner (required), repo (required), title (required), body, labels, assignees, milestone
- **list_issues**: List issues with filtering options
  - Parameters: owner (required), repo (required), state, labels, sort, direction, since, page, perPage

### 4. Pull Requests
- **create_pull_request**: Create new pull requests
  - Parameters: owner (required), repo (required), title (required), head (required), base (required), body, draft, maintainer_can_modify
- **list_pull_requests**: List pull requests with filtering
  - Parameters: owner (required), repo (required), state, head, base, sort, direction, page, perPage

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your GitHub token
```

3. Run tests:
```bash
pytest tests/ -v
```

## Usage from LLM Chat

Each test function can be invoked individually from an LLM chat interface. The tests are designed to be self-contained and provide clear feedback on success/failure.

## Test Structure

- `tests/` - Main test directory
  - `test_repository_management.py` - Repository creation tests
  - `test_file_access.py` - File content access tests
  - `test_issues.py` - Issue management tests
  - `test_pull_requests.py` - Pull request tests
  - `conftest.py` - Shared test fixtures and configuration

## Notes

- Tests use public repositories for demonstration
- Some operations require GitHub authentication
- Tests include both positive and negative scenarios
- Error handling and edge cases are covered 


test