#!/usr/bin/env python3
"""
CodeSentinel-CLI - AI Coding Era Code Quality Guardian Engine

A zero-dependency, lightweight terminal tool for comprehensive code quality analysis.
Supports complexity analysis, security scanning, AI code detection, code smell detection,
best practice checking, and multi-dimensional scoring.

Usage:
    python -m src.cli scan <path> [options]
    python -m src.cli report <path> [options]
    python -m src.cli config [options]
"""

import sys
import os

# Ensure the project root is in the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cli import main

if __name__ == "__main__":
    main()
