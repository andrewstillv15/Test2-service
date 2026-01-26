#!/usr/bin/env python3
"""
Validation script to confirm 'matterhorn' presence in README files.

This script can be used in CI/CD pipelines or as a pre-commit hook
to ensure all README files contain the required 'matterhorn' string.

Usage:
    python validate_readme.py [--path <repository_path>]

Exit Codes:
    0: All README files contain 'matterhorn'
    1: One or more README files are missing 'matterhorn'
"""
import os
import sys
import argparse
from pathlib import Path


def find_readme_files(root_dir):
    """
    Find all README files in the repository.

    Args:
        root_dir (str): Root directory to search

    Returns:
        list: List of paths to README files
    """
    readme_files = []

    for root, dirs, files in os.walk(root_dir):
        # Skip hidden directories (e.g., .git, .venv)
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        for file in files:
            # Check if file matches README pattern (case-insensitive)
            if file.upper().startswith('README'):
                readme_files.append(os.path.join(root, file))

    return sorted(readme_files)


def check_matterhorn_in_file(file_path):
    """
    Check if 'matterhorn' string exists in the file.

    Args:
        file_path (str): Path to the file to check

    Returns:
        bool: True if 'matterhorn' is found, False otherwise
    """
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            # Check for case-insensitive match
            return 'matterhorn' in content.lower()
    except Exception as e:
        print(f"Error reading {file_path}: {e}", file=sys.stderr)
        return False


def validate_readmes(repo_root, verbose=True):
    """
    Validate that all README files contain 'matterhorn'.

    Args:
        repo_root (str): Root directory of the repository
        verbose (bool): Whether to print detailed output

    Returns:
        tuple: (success: bool, missing_files: list)
    """
    if verbose:
        print(f"Validating README files in: {repo_root}")
        print("=" * 70)

    # Find all README files
    readme_files = find_readme_files(repo_root)

    if not readme_files:
        if verbose:
            print("⚠️  WARNING: No README files found in the repository!")
        return False, []

    if verbose:
        print(f"\nFound {len(readme_files)} README file(s):\n")

    missing_matterhorn = []

    for readme in readme_files:
        relative_path = os.path.relpath(readme, repo_root)
        has_matterhorn = check_matterhorn_in_file(readme)

        if verbose:
            status = "✓ PASS" if has_matterhorn else "✗ FAIL"
            print(f"  {status}: {relative_path}")

        if not has_matterhorn:
            missing_matterhorn.append(readme)

    if verbose:
        print("\n" + "=" * 70)

    success = len(missing_matterhorn) == 0

    if verbose:
        if missing_matterhorn:
            print(f"\n❌ VALIDATION FAILED: {len(missing_matterhorn)} README file(s) missing 'matterhorn' string:\n")
            for readme in missing_matterhorn:
                print(f"  - {os.path.relpath(readme, repo_root)}")
            print("\nPlease add the 'matterhorn' string to the above README file(s).")
        else:
            print("\n✅ VALIDATION PASSED: All README files contain 'matterhorn' string!")

    return success, missing_matterhorn


def main():
    """Main entry point for the validation script."""
    parser = argparse.ArgumentParser(
        description="Validate that all README files contain the 'matterhorn' string.",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--path',
        default='.',
        help='Path to the repository root (default: current directory)'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress output (only return exit code)'
    )

    args = parser.parse_args()

    repo_root = os.path.abspath(args.path)

    if not os.path.isdir(repo_root):
        print(f"Error: '{repo_root}' is not a valid directory", file=sys.stderr)
        return 1

    success, _ = validate_readmes(repo_root, verbose=not args.quiet)

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
