#!/usr/bin/env python3
"""
Setup verification script for ESL Tutor Agent.
Checks that all dependencies are installed and API key is configured.
"""

import sys
from pathlib import Path


def check_imports():
    """Check that all required packages can be imported."""
    print("Checking package imports...")
    try:
        import langgraph
        import langchain_anthropic
        import langchain_core
        import pydantic
        import dotenv
        print("  ✓ All packages importable")
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        print("  Run: pip install -r requirements.txt")
        return False
    try:
        import langchain_ollama  # noqa: F401
        print("  ✓ langchain-ollama installed (optional, for --provider ollama)")
    except ImportError:
        print("  - langchain-ollama not installed (optional, only for --provider ollama)")
    return True


def check_env_file():
    """Check if .env file exists."""
    print("\nChecking .env file...")
    env_file = Path(".env")
    if env_file.exists():
        print("  ✓ .env file exists")
        return True
    else:
        print("  ✗ .env file not found")
        print("  Run: cp .env.example .env")
        print("  Then edit .env and add your ANTHROPIC_API_KEY")
        return False


def check_api_key():
    """Check if API key is configured."""
    print("\nChecking API key configuration...")
    try:
        from dotenv import load_dotenv
        import os

        # Load .env file
        load_dotenv()

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            print("  ✗ ANTHROPIC_API_KEY not set")
            print("  Edit .env and add: ANTHROPIC_API_KEY=your_key_here")
            return False

        if api_key == "your_api_key_here":
            print("  ✗ ANTHROPIC_API_KEY still has placeholder value")
            print("  Edit .env and replace with your actual API key")
            print("  Get key from: https://console.anthropic.com/settings/keys")
            return False

        # Check if it looks like a valid key
        if not api_key.startswith("sk-"):
            print(f"  ⚠ Warning: API key doesn't start with 'sk-'")
            print("  Make sure you're using a valid Anthropic API key")

        print(f"  ✓ API key configured (starts with {api_key[:10]}...)")
        return True

    except Exception as e:
        print(f"  ✗ Error checking API key: {e}")
        return False


def check_esl_tutor_package():
    """Check if esl_tutor package can be imported."""
    print("\nChecking esl_tutor package...")
    try:
        from esl_tutor.models import StudentModel
        from esl_tutor.config import get_llm
        from esl_tutor.graph import build_graph
        print("  ✓ esl_tutor package importable")
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        print("  Run: pip install -e .")
        return False


def check_database_directory():
    """Check if artifacts directory exists."""
    print("\nChecking artifacts directory...")
    artifacts = Path("artifacts")
    if artifacts.exists() and artifacts.is_dir():
        print("  ✓ artifacts/ directory exists")
        return True
    else:
        print("  ✗ artifacts/ directory not found")
        print("  It should have been created during setup")
        return False


def main():
    """Run all checks."""
    print("="*60)
    print("ESL Tutor Agent - Setup Verification")
    print("="*60)

    checks = [
        check_imports(),
        check_esl_tutor_package(),
        check_env_file(),
        check_api_key(),
        check_database_directory(),
    ]

    print("\n" + "="*60)
    if all(checks):
        print("✅ All checks passed! Setup is complete.")
        print("\nYou can now run:")
        print("  esl-tutor --help")
        print("  esl-tutor --student-id stu_001 --name Gilli --grade 7")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
