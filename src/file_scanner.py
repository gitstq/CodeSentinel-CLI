#!/usr/bin/env python3
"""
File Scanner - CodeSentinel-CLI

Handles file discovery, filtering, and collection for analysis.
"""

import os
from pathlib import Path
from typing import List, Optional, Set


class FileScanner:
    """Scans directories and collects files for analysis."""

    def __init__(self, config):
        self.config = config
        self._exclude_dirs: Set[str] = set(
            config.get("general.exclude_dirs", [])
        )
        self._exclude_extensions: Set[str] = set(
            config.get("general.exclude_extensions", [])
        )
        self._supported_extensions: Set[str] = set(
            config.get("general.supported_extensions", [])
        )
        self._max_file_size_kb: int = config.get("analysis.max_file_size_kb", 500)

    def collect_files(
        self,
        path: Path,
        exclude_patterns: Optional[List[str]] = None,
    ) -> List[Path]:
        """Collect all analyzable files from the given path."""
        if path.is_file():
            if self._is_analyzable(path):
                return [path]
            return []

        if not path.is_dir():
            return []

        exclude = self._exclude_dirs.copy()
        if exclude_patterns:
            exclude.update(p.strip() for p in exclude_patterns)

        files = []
        for root, dirs, filenames in os.walk(path):
            # Filter out excluded directories (modify in-place to prevent os.walk from descending)
            dirs[:] = [d for d in dirs if d not in exclude and not d.startswith(".")]

            for filename in filenames:
                file_path = Path(root) / filename
                if self._is_analyzable(file_path):
                    # Check file size
                    try:
                        size_kb = file_path.stat().st_size / 1024
                        if size_kb <= self._max_file_size_kb:
                            files.append(file_path)
                    except OSError:
                        continue

        return sorted(files)

    def _is_analyzable(self, file_path: Path) -> bool:
        """Check if a file should be analyzed."""
        # Check extension
        ext = file_path.suffix.lower()
        if ext not in self._supported_extensions:
            return False

        # Check excluded extensions
        name = file_path.name.lower()
        for excluded_ext in self._exclude_extensions:
            if name.endswith(excluded_ext):
                return False

        return True
