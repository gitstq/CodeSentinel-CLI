#!/usr/bin/env python3
"""
Best Practice Checker - CodeSentinel-CLI

Checks code against common best practices including naming conventions,
documentation coverage, exception handling, and code organization.
"""

import re
from typing import Dict, List, Any


class BestPracticeChecker:
    """Checks code against best practices."""

    # Naming convention patterns
    NAMING_PATTERNS = {
        "python": {
            "function": (r"^[a-z_][a-z0-9_]*$", "snake_case"),
            "class": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase"),
            "constant": (r"^[A-Z_][A-Z0-9_]*$", "UPPER_SNAKE_CASE"),
            "variable": (r"^[a-z_][a-z0-9_]*$", "snake_case"),
        },
        "javascript": {
            "function": (r"^[a-zA-Z_$][a-zA-Z0-9_$]*$", "camelCase"),
            "class": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase"),
            "constant": (r"^[A-Z_][A-Z0-9_]*$", "UPPER_SNAKE_CASE"),
            "variable": (r"^[a-zA-Z_$][a-zA-Z0-9_$]*$", "camelCase"),
        },
        "typescript": {
            "function": (r"^[a-zA-Z_$][a-zA-Z0-9_$]*$", "camelCase"),
            "class": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase"),
            "constant": (r"^[A-Z_][A-Z0-9_]*$", "UPPER_SNAKE_CASE"),
            "variable": (r"^[a-zA-Z_$][a-zA-Z0-9_$]*$", "camelCase"),
        },
        "java": {
            "function": (r"^[a-z][a-zA-Z0-9]*$", "camelCase"),
            "class": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase"),
            "constant": (r"^[A-Z_][A-Z0-9_]*$", "UPPER_SNAKE_CASE"),
            "variable": (r"^[a-z][a-zA-Z0-9]*$", "camelCase"),
        },
        "go": {
            "function": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase (exported) or camelCase (unexported)"),
            "class": None,
            "constant": None,
            "variable": (r"^[a-z][a-zA-Z0-9]*$", "camelCase"),
        },
        "rust": {
            "function": (r"^[a-z][a-zA-Z0-9_]*$", "snake_case"),
            "class": (r"^[A-Z][a-zA-Z0-9]*$", "PascalCase"),
            "constant": (r"^[A-Z_][A-Z0-9_]*$", "UPPER_SNAKE_CASE"),
            "variable": (r"^[a-z][a-zA-Z0-9_]*$", "snake_case"),
        },
    }

    def __init__(self, config):
        self.config = config
        self._min_doc_coverage = config.get("analysis.min_docstring_coverage", 0.6)

    def check(self, content: str, lines: List[str], language: str) -> Dict[str, Any]:
        """Check code against best practices."""
        issues = []
        metrics = {}

        # Check documentation coverage
        doc_issues, doc_coverage = self._check_documentation(lines, language)
        issues.extend(doc_issues)
        metrics["docstring_coverage"] = doc_coverage

        # Check exception handling
        exc_issues = self._check_exception_handling(lines, language)
        issues.extend(exc_issues)

        # Check naming conventions
        naming_issues = self._check_naming_conventions(content, lines, language)
        issues.extend(naming_issues)

        # Check file organization
        org_issues = self._check_file_organization(lines, language)
        issues.extend(org_issues)

        # Check encoding/header
        header_issues = self._check_file_header(lines, language)
        issues.extend(header_issues)

        metrics["total_issues"] = len(issues)

        score = self._calculate_score(issues, doc_coverage)

        return {
            "score": score,
            "issues": issues,
            "metrics": metrics,
        }

    def _check_documentation(self, lines: List[str], language: str) -> tuple:
        """Check documentation coverage."""
        issues = []
        functions_found = 0
        documented_functions = 0

        # Function/class detection patterns
        func_patterns = {
            "python": r"^\s*(?:async\s+)?def\s+\w+",
            "javascript": r"(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))",
            "typescript": r"(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))",
            "java": r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+\w+\s*\(",
            "go": r"func\s+(?:\([^)]*\)\s+)?\w+",
            "rust": r"(?:pub\s+)?(?:async\s+)?fn\s+\w+",
            "ruby": r"^\s*def\s+\w+",
            "php": r"function\s+\w+",
        }

        class_patterns = {
            "python": r"^\s*class\s+\w+",
            "javascript": r"class\s+\w+",
            "typescript": r"(?:class|interface|enum|type)\s+\w+",
            "java": r"(?:class|interface|enum)\s+\w+",
            "go": r"type\s+\w+\s+struct",
            "rust": r"(?:pub\s+)?(?:struct|enum|trait)\s+\w+",
            "ruby": r"^\s*class\s+\w+",
            "php": r"(?:class|interface|trait)\s+\w+",
        }

        func_pattern = func_patterns.get(language, func_patterns.get("python", r"^\s*def\s+\w+"))
        class_pattern = class_patterns.get(language, class_patterns.get("python", r"^\s*class\s+\w+"))

        for i, line in enumerate(lines):
            stripped = line.strip()

            # Check for function/class definitions
            if re.search(func_pattern, stripped) or re.search(class_pattern, stripped):
                functions_found += 1

                # Check if the preceding lines contain documentation
                has_doc = False
                for j in range(max(0, i - 3), i):
                    prev_line = lines[j].strip()
                    if prev_line.startswith('"""') or prev_line.startswith("'''"):
                        has_doc = True
                        break
                    if prev_line.startswith("/**") or prev_line.startswith("/*"):
                        has_doc = True
                        break
                    if prev_line.startswith("#") and len(prev_line) > 2:
                        has_doc = True
                        break
                    if prev_line.startswith("//") and len(prev_line) > 3:
                        has_doc = True
                        break

                # Check inline docstring
                if not has_doc and i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if next_line.startswith('"""') or next_line.startswith("'''") or next_line.startswith("/**"):
                        has_doc = True

                if has_doc:
                    documented_functions += 1

        # Calculate coverage
        coverage = documented_functions / functions_found if functions_found > 0 else 1.0

        if functions_found > 0 and coverage < self._min_doc_coverage:
            issues.append({
                "type": "documentation",
                "severity": "medium",
                "message": f"📄 Low documentation coverage ({coverage:.0%}, recommended: {self._min_doc_coverage:.0%})",
                "line": 0,
                "category": "practice",
            })

        return issues, round(coverage, 2)

    def _check_exception_handling(self, lines: List[str], language: str) -> List[Dict]:
        """Check for proper exception handling."""
        issues = []

        bare_except_pattern = r"^\s*except\s*:"
        broad_except_pattern = r"^\s*except\s+Exception\s*:"
        catch_all_pattern = r"catch\s*\(\s*\w*\s*\)"

        for i, line in enumerate(lines):
            stripped = line.strip()

            if language == "python":
                if re.match(bare_except_pattern, stripped):
                    issues.append({
                        "type": "exception_handling",
                        "severity": "medium",
                        "message": "⚠️ Bare 'except:' clause - catches all exceptions including KeyboardInterrupt",
                        "line": i + 1,
                        "category": "practice",
                    })
                elif re.match(broad_except_pattern, stripped):
                    # Check if it just passes
                    for j in range(i + 1, min(i + 3, len(lines))):
                        if lines[j].strip() == "pass":
                            issues.append({
                                "type": "exception_handling",
                                "severity": "medium",
                                "message": "⚠️ Broad 'except Exception' with only 'pass' - silently swallows errors",
                                "line": i + 1,
                                "category": "practice",
                            })
                            break

            elif language in ("javascript", "typescript"):
                if re.search(catch_all_pattern, stripped):
                    issues.append({
                        "type": "exception_handling",
                        "severity": "low",
                        "message": "⚠️ Empty catch block detected",
                        "line": i + 1,
                        "category": "practice",
                    })

        return issues

    def _check_naming_conventions(self, content: str, lines: List[str], language: str) -> List[Dict]:
        """Check naming conventions."""
        issues = []
        conventions = self.NAMING_PATTERNS.get(language)

        if not conventions:
            return issues

        # Check class names
        if conventions.get("class"):
            class_pattern = {
                "python": r"class\s+(\w+)",
                "javascript": r"class\s+(\w+)",
                "typescript": r"class\s+(\w+)",
                "java": r"class\s+(\w+)",
            }.get(language, r"class\s+(\w+)")

            for i, line in enumerate(lines):
                match = re.search(class_pattern, line)
                if match:
                    name = match.group(1)
                    pattern, convention = conventions["class"]
                    if not re.match(pattern, name):
                        issues.append({
                            "type": "naming_convention",
                            "severity": "low",
                            "message": f"🏷️ Class '{name}' doesn't follow {convention} convention",
                            "line": i + 1,
                            "category": "practice",
                        })

        return issues

    def _check_file_organization(self, lines: List[str], language: str) -> List[Dict]:
        """Check file organization best practices."""
        issues = []

        if not lines:
            return issues

        # Check if file starts with imports (for most languages)
        has_imports = False
        import_line = 0

        import_keywords = {
            "python": (r"^(?:import|from)\s+", 0),
            "javascript": (r"^(?:import|const\s+.*\s+from|require\s*\()", 0),
            "typescript": (r"^(?:import|const\s+.*\s+from|require\s*\()", 0),
            "java": (r"^import\s+", 0),
            "go": (r"^import\s*\(", 0),
            "rust": (r"^(?:use|mod)\s+", 0),
            "ruby": (r"^(?:require|include|extend)\s+", 0),
            "php": (r"^(?:use|require|include)\s+", 0),
        }

        pattern, _ = import_keywords.get(language, (r"^import\s+", 0))

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            if re.match(pattern, stripped):
                has_imports = True
                import_line = i
            elif has_imports and not re.match(pattern, stripped) and stripped:
                # Found first non-import line
                break

        # Check for imports after code (scattered imports)
        if has_imports:
            in_code = False
            for i, range_start in enumerate(lines):
                stripped = lines[i].strip()
                if stripped and not re.match(pattern, stripped):
                    in_code = True
                elif in_code and re.match(pattern, stripped):
                    issues.append({
                        "type": "organization",
                        "severity": "info",
                        "message": "📁 Import statement found after code - consider moving all imports to the top",
                        "line": i + 1,
                        "category": "practice",
                    })

        return issues

    def _check_file_header(self, lines: List[str], language: str) -> List[Dict]:
        """Check for proper file headers."""
        issues = []

        if not lines:
            return issues

        # Check for shebang on executable scripts
        if language == "python" or language == "shell":
            if lines[0].strip().startswith("#!") and len(lines) > 1:
                # Check for encoding declaration for Python
                if language == "python":
                    has_encoding = False
                    for line in lines[:5]:
                        if "encoding" in line.lower() or "coding" in line.lower():
                            has_encoding = True
                            break
                    # Not required in Python 3, so just info

        # Check for module docstring (Python)
        if language == "python":
            has_module_doc = False
            for i, line in enumerate(lines[:10]):
                stripped = line.strip()
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    has_module_doc = True
                    break
                if stripped and not stripped.startswith("#") and not stripped.startswith("import") and not stripped.startswith("from"):
                    break

            if not has_module_doc:
                issues.append({
                    "type": "documentation",
                    "severity": "info",
                    "message": "📄 Missing module-level docstring",
                    "line": 1,
                    "category": "practice",
                })

        return issues

    def _calculate_score(self, issues: List[Dict], doc_coverage: float) -> float:
        """Calculate best practice score (0-100)."""
        score = 100.0

        for issue in issues:
            severity = issue.get("severity", "info")
            if severity == "high":
                score -= 10
            elif severity == "medium":
                score -= 5
            elif severity == "low":
                score -= 2
            elif severity == "info":
                score -= 1

        # Deduct for low documentation coverage
        if doc_coverage < self._min_doc_coverage:
            score -= (self._min_doc_coverage - doc_coverage) * 20

        return max(0.0, min(100.0, score))
