#!/usr/bin/env python3
"""
Main test runner for GitHub API tests.
This script can be used to run all tests or specific test categories.
"""
import sys
import os
import argparse
import subprocess
from pathlib import Path

def run_tests(test_category=None, verbose=False, coverage=False):
    """
    Run the GitHub API tests.
    
    Args:
        test_category (str): Specific test category to run (repository, file, issues, pr)
        verbose (bool): Run tests in verbose mode
        coverage (bool): Run tests with coverage reporting
    """
    # Add the current directory to Python path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Check if requirements are installed
    try:
        import pytest
        import requests
        from github import Github
    except ImportError as e:
        print(f"Missing required dependencies: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=tests", "--cov-report=html", "--cov-report=term"])
    
    # Add test category if specified
    if test_category:
        test_files = {
            "repository": "tests/test_repository_management.py",
            "file": "tests/test_file_access.py", 
            "issues": "tests/test_issues.py",
            "pr": "tests/test_pull_requests.py"
        }
        
        if test_category not in test_files:
            print(f"Invalid test category: {test_category}")
            print(f"Available categories: {', '.join(test_files.keys())}")
            return False
        
        cmd.append(test_files[test_category])
    else:
        cmd.append("tests/")
    
    # Run the tests
    print(f"Running tests with command: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    return result.returncode == 0

def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(description="Run GitHub API tests")
    parser.add_argument(
        "--category", "-c",
        choices=["repository", "file", "issues", "pr"],
        help="Run specific test category"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Run tests in verbose mode"
    )
    parser.add_argument(
        "--coverage", "-cov",
        action="store_true", 
        help="Run tests with coverage reporting"
    )
    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List available test categories"
    )
    
    args = parser.parse_args()
    
    if args.list_categories:
        print("Available test categories:")
        print("  repository - Repository management tests (create_repository)")
        print("  file      - File/content access tests (get_file_contents)")
        print("  issues    - Issue management tests (create_issue, list_issues)")
        print("  pr        - Pull request tests (create_pull_request, list_pull_requests)")
        return
    
    success = run_tests(
        test_category=args.category,
        verbose=args.verbose,
        coverage=args.coverage
    )
    
    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 