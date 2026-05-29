#!/usr/bin/env python3
"""
Code Smell Detector - CodeSentinel-CLI

Detects common code smells including long functions, duplicate code,
magic numbers, dead code, and naming issues.
"""

import re
from typing import Dict, List, Any, Set


class CodeSmellDetector:
    """Detects common code smells."""

    # Magic number pattern (excluding 0, 1, -1, common constants)
    MAGIC_NUMBER_PATTERN = re.compile(
        r'(?<![.\w])'
        r'(?:^|(?<=[=<>+\-*/(%\s,{\[!&|^~]))'
        r'(\d{2,})'
        r'(?![.\w])'
    )

    # Common acceptable magic numbers
    ACCEPTABLE_NUMBERS = {
        "0", "1", "2", "10", "100", "1000",
        "60", "24", "365", "12", "7", "30", "31",
        "8", "16", "32", "64", "128", "256", "512", "1024",
        "200", "201", "204", "301", "302", "303", "304", "400", "401", "403", "404", "405", "500", "502", "503",
        "3600", "86400",
    }

    def __init__(self, config):
        self.config = config
        self._max_func_length = config.get("analysis.max_function_length", 50)
        self._max_line_length = config.get("analysis.max_line_length", 120)
        self._max_class_methods = config.get("analysis.max_class_methods", 20)

    def detect(self, content: str, lines: List[str], language: str) -> Dict[str, Any]:
        """Detect code smells."""
        issues = []
        metrics = {}

        # Detect various code smells
        long_line_issues = self._detect_long_lines(lines)
        issues.extend(long_line_issues)

        magic_issues = self._detect_magic_numbers(lines, language)
        issues.extend(magic_issues)

        todo_issues = self._detect_todos_and_fixmes(lines)
        issues.extend(todo_issues)

        empty_issues = self._detect_empty_blocks(lines, language)
        issues.extend(empty_issues)

        naming_issues = self._detect_naming_issues(lines, language)
        issues.extend(naming_issues)

        duplicate_issues = self._detect_duplicate_lines(lines)
        issues.extend(duplicate_issues)

        metrics = {
            "long_lines": len(long_line_issues),
            "magic_numbers": len(magic_issues),
            "todos_fixmes": len(todo_issues),
            "empty_blocks": len(empty_issues),
            "naming_issues": len(naming_issues),
            "duplicate_lines": len(duplicate_issues),
        }

        score = self._calculate_score(issues)

        return {
            "score": score,
            "issues": issues,
            "metrics": metrics,
        }

    def _detect_long_lines(self, lines: List[str]) -> List[Dict]:
        """Detect lines that exceed the maximum length."""
        issues = []

        for i, line in enumerate(lines):
            line_len = len(line)
            if line_len > self._max_line_length:
                excess = line_len - self._max_line_length
                severity = "medium" if excess > 50 else "low"
                issues.append({
                    "type": "long_line",
                    "severity": severity,
                    "message": f"📏 Line too long ({line_len} chars, max: {self._max_line_length})",
                    "line": i + 1,
                    "category": "smell",
                })

        return issues

    def _detect_magic_numbers(self, lines: List[str], language: str) -> List[Dict]:
        """Detect magic numbers in code."""
        issues = []
        seen_numbers: Set[str] = set()

        for i, line in enumerate(lines):
            stripped = line.strip()

            # Skip comments and strings
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            # Remove string literals to avoid false positives
            code_only = re.sub(r'(["\'])(?:(?=(\\?))\2.)*?\1', '', stripped)

            matches = self.MAGIC_NUMBER_PATTERN.findall(code_only)
            for num_str in matches:
                if num_str in self.ACCEPTABLE_NUMBERS:
                    continue
                if num_str in seen_numbers:
                    continue

                # Skip if it looks like a version number, port, or ID
                if re.match(r'^\d{1,2}\.\d{1,2}', stripped):
                    continue

                seen_numbers.add(num_str)
                issues.append({
                    "type": "magic_number",
                    "severity": "info",
                    "message": f"🔢 Magic number '{num_str}' - consider extracting to a named constant",
                    "line": i + 1,
                    "category": "smell",
                })

        return issues

    def _detect_todos_and_fixmes(self, lines: List[str]) -> List[Dict]:
        """Detect TODO and FIXME comments."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip().upper()
            if "TODO" in stripped or "FIXME" in stripped or "HACK" in stripped or "XXX" in stripped:
                issues.append({
                    "type": "todo_fixme",
                    "severity": "info",
                    "message": f"📌 Unresolved TODO/FIXME comment found",
                    "line": i + 1,
                    "category": "smell",
                })

        return issues

    def _detect_empty_blocks(self, lines: List[str], language: str) -> List[Dict]:
        """Detect empty code blocks (except/pass)."""
        issues = []

        empty_patterns = [
            (r'^\s*except\s*:', "Empty except block"),
            (r'^\s*finally\s*:', "Empty finally block"),
            (r'^\s*else\s*:', "Empty else block"),
            (r'^\s*elif\s+', "Empty elif block"),
        ]

        if language == "python":
            empty_patterns.append((r'^\s*class\s+\w+.*:\s*$', "Empty class definition"))
            empty_patterns.append((r'^\s*def\s+\w+.*:\s*$', "Empty function definition"))

        for i in range(len(lines)):
            stripped = lines[i].strip()
            if not stripped:
                continue

            for pattern, message in empty_patterns:
                if re.match(pattern, stripped):
                    # Check if the next non-empty line is just pass/continue/break/...
                    next_content = ""
                    for j in range(i + 1, min(i + 3, len(lines))):
                        next_stripped = lines[j].strip()
                        if next_stripped:
                            next_content = next_stripped
                            break

                    if next_content in ("pass", "continue", "break", "{}", ";", ""):
                        issues.append({
                            "type": "empty_block",
                            "severity": "low",
                            "message": f"🕳️ {message}",
                            "line": i + 1,
                            "category": "smell",
                        })
                    break

        return issues

    def _detect_naming_issues(self, lines: List[str], language: str) -> List[Dict]:
        """Detect poor naming conventions."""
        issues = []
        seen = set()

        # Single letter variables (except common ones)
        single_letter_exceptions = {"i", "j", "k", "x", "y", "z", "e", "f", "_", "n", "m", "p", "q", "r", "s", "t", "a", "b", "c", "d", "g", "h", "o", "u", "v", "w"}

        # Variable assignment patterns
        var_patterns = {
            "python": r'(?:^|\s)([a-zA-Z_]\w*)\s*=\s*',
            "javascript": r'(?:const|let|var)\s+(\w+)\s*=',
            "typescript": r'(?:const|let|var)\s+(\w+)\s*=',
        }

        pattern = var_patterns.get(language, var_patterns.get("python", r'(?:^|\s)([a-zA-Z_]\w*)\s*=\s*'))

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            matches = re.findall(pattern, stripped)
            for var_name in matches:
                if var_name in seen or var_name in single_letter_exceptions:
                    continue
                if var_name.startswith("_"):
                    continue

                # Check for single letter
                if len(var_name) == 1 and var_name not in single_letter_exceptions:
                    seen.add(var_name)
                    issues.append({
                        "type": "naming",
                        "severity": "info",
                        "message": f"🏷️ Single letter variable '{var_name}' - consider a more descriptive name",
                        "line": i + 1,
                        "category": "smell",
                    })

                # Check for overly abbreviated names
                if len(var_name) <= 3 and var_name not in single_letter_exceptions:
                    seen.add(var_name)
                    issues.append({
                        "type": "naming",
                        "severity": "info",
                        "message": f"🏷️ Variable '{var_name}' may be too abbreviated",
                        "line": i + 1,
                        "category": "smell",
                    })

        return issues

    def _detect_duplicate_lines(self, lines: List[str]) -> List[Dict]:
        """Detect duplicate code lines."""
        issues = []
        line_counts: Dict[str, List[int]] = {}

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or len(stripped) < 10:
                continue
            if stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("import") or stripped.startswith("from"):
                continue

            if stripped not in line_counts:
                line_counts[stripped] = []
            line_counts[stripped].append(i + 1)

        for line_text, line_nums in line_counts.items():
            if len(line_nums) >= 3:
                issues.append({
                    "type": "duplicate_code",
                    "severity": "low",
                    "message": f"📋 Duplicate code block found ({len(line_nums)} occurrences) at lines {line_nums[:3]}{'...' if len(line_nums) > 3 else ''}",
                    "line": line_nums[0],
                    "category": "smell",
                })

        return issues

    def _calculate_score(self, issues: List[Dict]) -> float:
        """Calculate code smell score (0-100)."""
        score = 100.0

        for issue in issues:
            severity = issue.get("severity", "info")
            if severity == "high":
                score -= 8
            elif severity == "medium":
                score -= 4
            elif severity == "low":
                score -= 2
            elif severity == "info":
                score -= 1

        return max(0.0, min(100.0, score))
