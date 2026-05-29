#!/usr/bin/env python3
"""
Complexity Analyzer - CodeSentinel-CLI

Analyzes code complexity including cyclomatic complexity, cognitive complexity,
nesting depth, function length, and parameter count.
"""

import re
from typing import Dict, List, Any


class ComplexityAnalyzer:
    """Analyzes code complexity metrics."""

    # Language-aware patterns for branching keywords
    BRANCH_PATTERNS = {
        "python": [
            r"\bif\b", r"\belif\b", r"\bfor\b", r"\bwhile\b",
            r"\bexcept\b", r"\band\b", r"\bor\b", r"\blambda\b",
        ],
        "javascript": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"\?[^?]", r"&&", r"\|\|",
        ],
        "typescript": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"\?[^?]", r"&&", r"\|\|",
        ],
        "java": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
        "go": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bselect\b",
            r"\bcase\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
        "rust": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bloop\b", r"\bmatch\b", r"\?[^?]", r"&&", r"\|\|",
        ],
        "ruby": [
            r"\bif\b", r"\belsif\b", r"\bunless\b", r"\bfor\b",
            r"\bwhile\b", r"\buntil\b", r"\bcase\b", r"\bwhen\b",
            r"\b&&\b", r"\b\|\|\b",
        ],
        "php": [
            r"\bif\b", r"\belseif\b", r"\belse\s+if\b", r"\bfor\b",
            r"\bforeach\b", r"\bwhile\b", r"\bcase\b", r"\bcatch\b",
            r"&&", r"\|\|",
        ],
        "c": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
        "cpp": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
        "csharp": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bforeach\b",
            r"\bwhile\b", r"\bcase\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
        "swift": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bcase\b", r"\bcatch\b", r"\?[^?]", r"&&", r"\|\|",
        ],
        "kotlin": [
            r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b",
            r"\bwhen\b", r"\bcatch\b", r"&&", r"\|\|",
        ],
    }

    # Function detection patterns
    FUNCTION_PATTERNS = {
        "python": r"^\s*def\s+(\w+)\s*\(([^)]*)\)",
        "javascript": r"(?:function\s+(\w+)\s*\(([^)]*)\)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[^=])\s*=>)",
        "typescript": r"(?:function\s+(\w+)\s*\(([^)]*)\)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[^=])\s*=>)",
        "java": r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*\(([^)]*)\)",
        "go": r"func\s+(?:\([^)]*\)\s+)?(\w+)\s*\(([^)]*)\)",
        "rust": r"(?:pub\s+)?(?:async\s+)?fn\s+(\w+)\s*(?:<[^>]*>)?\s*\(([^)]*)\)",
        "ruby": r"^\s*def\s+(\w+)\s*(?:\(([^)]*)\))?",
        "php": r"function\s+(\w+)\s*\(([^)]*)\)",
        "c": r"(?:static\s+)?[\w*]+\s+(\w+)\s*\(([^)]*)\)",
        "cpp": r"(?:[\w:<>*&]+\s+)+(\w+)\s*\(([^)]*)\)",
        "csharp": r"(?:public|private|protected|internal|static|virtual|override|\s)+[\w<>\[\]?]+\s+(\w+)\s*\(([^)]*)\)",
        "swift": r"(?:public|private|internal|static|func)\s+(?:mutating\s+)?(?:async\s+)?func\s+(\w+)\s*\(([^)]*)\)",
        "kotlin": r"(?:fun\s+(\w+)\s*\(([^)]*)\))",
        "scala": r"(?:def\s+(\w+)\s*\(([^)]*)\))",
        "shell": r"^\s*(\w+)\s*\(\s*\)",
        "lua": r"function\s+(?:[\w.]+[\.:])?(\w+)\s*\(([^)]*)\)",
    }

    def __init__(self, config):
        self.config = config
        self._max_complexity = config.get("analysis.max_cyclomatic_complexity", 10)
        self._max_nesting = config.get("analysis.max_nesting_depth", 4)
        self._max_func_length = config.get("analysis.max_function_length", 50)
        self._max_params = config.get("analysis.max_function_params", 5)

    def analyze(self, content: str, lines: List[str], language: str) -> Dict[str, Any]:
        """Analyze code complexity."""
        issues = []
        functions = []
        metrics = {}

        # Detect functions
        functions = self._detect_functions(content, lines, language)

        # Analyze each function
        max_complexity = 0
        max_nesting = 0
        total_complexity = 0

        for func in functions:
            cc = func.get("cyclomatic_complexity", 1)
            nesting = func.get("max_nesting_depth", 0)
            length = func.get("length", 0)
            params = func.get("param_count", 0)

            max_complexity = max(max_complexity, cc)
            max_nesting = max(max_nesting, nesting)
            total_complexity += cc

            if cc > self._max_complexity:
                issues.append({
                    "type": "complexity",
                    "severity": "high" if cc > self._max_complexity * 2 else "medium",
                    "message": f"Function '{func['name']}' has high cyclomatic complexity ({cc}), max recommended: {self._max_complexity}",
                    "line": func.get("start_line", 0),
                    "category": "complexity",
                })

            if nesting > self._max_nesting:
                issues.append({
                    "type": "nesting",
                    "severity": "medium",
                    "message": f"Function '{func['name']}' has deep nesting (depth: {nesting}), max recommended: {self._max_nesting}",
                    "line": func.get("start_line", 0),
                    "category": "complexity",
                })

            if length > self._max_func_length:
                issues.append({
                    "type": "length",
                    "severity": "medium" if length < self._max_func_length * 2 else "high",
                    "message": f"Function '{func['name']}' is too long ({length} lines), max recommended: {self._max_func_length}",
                    "line": func.get("start_line", 0),
                    "category": "complexity",
                })

            if params > self._max_params:
                issues.append({
                    "type": "parameters",
                    "severity": "low",
                    "message": f"Function '{func['name']}' has too many parameters ({params}), max recommended: {self._max_params}",
                    "line": func.get("start_line", 0),
                    "category": "complexity",
                })

        # Calculate metrics
        avg_complexity = total_complexity / len(functions) if functions else 0
        metrics = {
            "total_functions": len(functions),
            "max_cyclomatic_complexity": max_complexity,
            "avg_cyclomatic_complexity": round(avg_complexity, 1),
            "max_nesting_depth": max_nesting,
        }

        # Calculate score
        score = self._calculate_score(issues, functions, metrics)

        return {
            "score": score,
            "issues": issues,
            "metrics": metrics,
            "functions": functions,
        }

    def _detect_functions(self, content: str, lines: List[str], language: str) -> List[Dict]:
        """Detect functions in the code."""
        functions = []
        pattern = self.FUNCTION_PATTERNS.get(language, self.FUNCTION_PATTERNS.get("python", r"^\s*def\s+(\w+)\s*\(([^)]*)\)"))

        try:
            regex = re.compile(pattern, re.MULTILINE)
        except re.error:
            return functions

        for match in regex.finditer(content):
            name = match.group(1) or "anonymous"
            params_str = match.group(2) or ""
            start_pos = match.start()

            # Calculate start line
            start_line = content[:start_pos].count("\n") + 1

            # Count parameters
            params = [p.strip() for p in params_str.split(",") if p.strip() and p.strip() != "self" and p.strip() != "cls"]
            param_count = len(params)

            # Find function body (simplified: count lines until next function or dedent)
            func_body = self._extract_function_body(lines, start_line - 1, language)
            func_lines = len(func_body)

            # Calculate cyclomatic complexity
            cc = self._calculate_cyclomatic_complexity(func_body, language)

            # Calculate max nesting depth
            nesting = self._calculate_nesting_depth(func_body, language)

            functions.append({
                "name": name,
                "start_line": start_line,
                "length": func_lines,
                "param_count": param_count,
                "cyclomatic_complexity": cc,
                "max_nesting_depth": nesting,
            })

        return functions

    def _extract_function_body(self, lines: List[str], start_idx: int, language: str) -> List[str]:
        """Extract the body of a function starting from the given line index."""
        if start_idx >= len(lines):
            return []

        body = []
        base_indent = len(lines[start_idx]) - len(lines[start_idx].lstrip())

        for i in range(start_idx, min(start_idx + 500, len(lines))):
            line = lines[i]
            if i > start_idx and line.strip():
                current_indent = len(line) - len(line.lstrip())
                if current_indent <= base_indent and line.strip():
                    break
            body.append(line)

        return body

    def _calculate_cyclomatic_complexity(self, lines: List[str], language: str) -> int:
        """Calculate cyclomatic complexity of a code block."""
        complexity = 1  # Base complexity
        patterns = self.BRANCH_PATTERNS.get(language, self.BRANCH_PATTERNS.get("python", []))

        for line in lines:
            stripped = line.strip()
            # Skip comments and empty lines
            if not stripped or stripped.startswith("#") or stripped.startswith("//"):
                continue

            for pattern in patterns:
                if re.search(pattern, stripped):
                    complexity += 1
                    break  # Count each line only once

        return complexity

    def _calculate_nesting_depth(self, lines: List[str], language: str) -> int:
        """Calculate maximum nesting depth."""
        max_depth = 0
        current_depth = 0

        indent_patterns = {
            "python": (r"^\s*def\b", r"^\s*class\b", r"^\s*if\b", r"^\s*for\b", r"^\s*while\b", r"^\s*try\b", r"^\s*with\b"),
        }

        # Generic approach using indentation for Python, brace counting for others
        if language == "python":
            base_indent = None
            for line in lines:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue

                current_indent = len(line) - len(line.lstrip())
                if base_indent is None:
                    base_indent = current_indent

                # Calculate depth based on indentation
                if current_indent > base_indent:
                    depth = (current_indent - base_indent) // 4
                    max_depth = max(max_depth, depth)
        else:
            # Brace-based depth counting
            for line in lines:
                stripped = line.strip()
                if not stripped or stripped.startswith("//") or stripped.startswith("/*"):
                    continue

                current_depth += stripped.count("{") - stripped.count("}")
                max_depth = max(max_depth, current_depth)
                current_depth = max(0, current_depth)

        return max_depth

    def _calculate_score(self, issues: List[Dict], functions: List[Dict], metrics: Dict) -> float:
        """Calculate complexity score (0-100)."""
        if not functions:
            return 100.0

        score = 100.0

        # Deduct for complexity issues
        for issue in issues:
            if issue["severity"] == "critical":
                score -= 15
            elif issue["severity"] == "high":
                score -= 10
            elif issue["severity"] == "medium":
                score -= 5
            elif issue["severity"] == "low":
                score -= 2

        # Additional deduction for high average complexity
        avg_cc = metrics.get("avg_cyclomatic_complexity", 0)
        if avg_cc > self._max_complexity:
            score -= min(20, (avg_cc - self._max_complexity) * 2)

        return max(0.0, min(100.0, score))
