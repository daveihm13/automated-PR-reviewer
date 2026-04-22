#!/usr/bin/env python3
"""
Local test script for PR Reviewer Agent
Useful for testing without GitHub Actions
"""

import os
import sys
import argparse
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from pr_reviewer import get_pr_diff, review_with_llm, post_review_comment


def test_fetch_diff(repo: str, pr_number: int):
    """Test fetching a real PR diff."""
    print(f"📥 Fetching diff for {repo}#{pr_number}...")
    try:
        diff = get_pr_diff(repo, pr_number)
        print(f"✅ Got diff ({len(diff)} chars)")
        print("\nFirst 500 chars:")
        print(diff[:500])
        return diff
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_review_llm(diff: str):
    """Test LLM review."""
    print("\n🤔 Testing LLM review...")
    try:
        review = review_with_llm(diff)
        print("✅ Got review:")
        print(review)
        return review
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_post_comment(repo: str, pr_number: int, review: str):
    """Test posting comment (requires write access)."""
    print(f"\n📤 Testing comment on {repo}#{pr_number}...")
    try:
        result = post_review_comment(repo, pr_number, review)
        if result:
            print("✅ Comment posted successfully")
        return result
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Test PR Reviewer Agent locally")
    parser.add_argument("--repo", required=True, help="Repository (owner/name)")
    parser.add_argument("--pr", type=int, required=True, help="PR number")
    parser.add_argument(
        "--test",
        choices=["diff", "review", "all"],
        default="all",
        help="What to test",
    )
    parser.add_argument(
        "--post", action="store_true", help="Post comment (requires write access)"
    )

    args = parser.parse_args()

    # Check environment
    if not os.getenv("GITHUB_TOKEN"):
        print("❌ GITHUB_TOKEN not set")
        sys.exit(1)

    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not set")
        sys.exit(1)

    diff = None

    if args.test in ["diff", "all"]:
        diff = test_fetch_diff(args.repo, args.pr)

    if diff and args.test in ["review", "all"]:
        review = test_review_llm(diff)
        
        if review and args.post:
            test_post_comment(args.repo, args.pr, review)


if __name__ == "__main__":
    main()
