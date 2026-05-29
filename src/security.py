#!/usr/bin/env python3
"""
Security Scanner - CodeSentinel-CLI

Scans code for security vulnerabilities including hardcoded secrets,
SQL injection patterns, insecure functions, eval usage, and debug code.
"""

import re
from typing import Dict, List, Any


class SecurityScanner:
    """Scans code for security vulnerabilities."""

    # Patterns for hardcoded secrets
    SECRET_PATTERNS = [
        (r'(?:password|passwd|pwd)\s*[:=]\s*["\'](?!\s*["\'])[^\s"\']{4,}["\']', "Hardcoded password detected"),
        (r'(?:api[_-]?key|apikey|api[_-]?secret)\s*[:=]\s*["\'](?!\s*["\'])[^\s"\']{8,}["\']', "Hardcoded API key detected"),
        (r'(?:secret|token|auth[_-]?token|access[_-]?token)\s*[:=]\s*["\'](?!\s*["\'])[^\s"\']{8,}["\']', "Hardcoded secret/token detected"),
        (r'(?:private[_-]?key|ssh[_-]?key)\s*[:=]\s*["\'](?!\s*["\'])[^\s"\']{16,}["\']', "Hardcoded private key detected"),
        (r'(?:connection[_-]?string|conn[_-]?str|db[_-]?url)\s*[:=]\s*["\'](?!\s*["\'])[^\s"\']{10,}["\']', "Hardcoded connection string detected"),
        (r'-----BEGIN\s+(?:RSA\s+|EC\s+|OPENSSH\s+)?PRIVATE\s+KEY-----', "Hardcoded private key block detected"),
        (r'(?:AWS_ACCESS_KEY|AWS_SECRET|AZURE_KEY|GCP_KEY)\s*[:=]\s*["\'][A-Za-z0-9/+=]{16,}["\']', "Hardcoded cloud API key detected"),
    ]

    # Patterns for SQL injection
    SQL_INJECTION_PATTERNS = [
        (r'(?:execute|query|raw|cursor\.execute)\s*\(\s*["\'].*%[sd].*["\']', "Potential SQL injection via string formatting"),
        (r'(?:execute|query|raw)\s*\(\s*f["\'].*\{.*\}.*["\']', "Potential SQL injection via f-string"),
        (r'(?:execute|query|raw)\s*\(\s*["\'].*\+\s*(?:request|params|input|user)', "Potential SQL injection via string concatenation"),
        (r'\.format\s*\(\s*.*(?:request|params|input|user)', "Potential SQL injection via .format()"),
    ]

    # Insecure functions
    INSECURE_FUNCTIONS = {
        "python": [
            (r'\beval\s*\(', "eval() usage - potential code injection vulnerability"),
            (r'\bexec\s*\(', "exec() usage - potential code injection vulnerability"),
            (r'\bpickle\.loads?\s*\(', "pickle usage - potential arbitrary code execution"),
            (r'\bsubprocess\.call\s*\(\s*shell\s*=\s*True', "subprocess with shell=True - command injection risk"),
            (r'\bos\.system\s*\(', "os.system() usage - command injection risk"),
            (r'\binput\s*\(', "input() usage - potential security issue in Python 2"),
            (r'\bcompile\s*\(', "compile() usage - potential code injection"),
            (r'\b__import__\s*\(', "Dynamic import usage - potential code injection"),
            (r'\bmarshal\.loads?\s*\(', "marshal usage - potential arbitrary code execution"),
            (r'\byaml\.load\s*\(', "yaml.load() without Loader - potential arbitrary code execution"),
        ],
        "javascript": [
            (r'\beval\s*\(', "eval() usage - potential code injection vulnerability"),
            (r'\bnew\s+Function\s*\(', "new Function() usage - potential code injection"),
            (r'\bdocument\.write\s*\(', "document.write() usage - potential XSS vulnerability"),
            (r'\binnerHTML\s*=', "innerHTML assignment - potential XSS vulnerability"),
            (r'\bouterHTML\s*=', "outerHTML assignment - potential XSS vulnerability"),
            (r'\bsetTimeout\s*\(\s*["\'].*\b', "setTimeout with string argument - potential code injection"),
            (r'\bsetInterval\s*\(\s*["\'].*\b', "setInterval with string argument - potential code injection"),
        ],
        "php": [
            (r'\beval\s*\(', "eval() usage - potential code injection vulnerability"),
            (r'\bexec\s*\(', "exec() usage - command injection risk"),
            (r'\bsystem\s*\(', "system() usage - command injection risk"),
            (r'\bpassthru\s*\(', "passthru() usage - command injection risk"),
            (r'\bshell_exec\s*\(', "shell_exec() usage - command injection risk"),
            (r'\b\$_(?:GET|POST|REQUEST)\s*\[', "Direct use of superglobals without sanitization"),
            (r'\bmysqli_query\s*\(\s*\$', "Direct SQL query with variable - potential SQL injection"),
            (r'\bmysql_query\s*\(', "Deprecated mysql_query() usage - use PDO or mysqli"),
            (r'\b unserialize\s*\(', "unserialize() usage - potential object injection"),
        ],
        "ruby": [
            (r'\beval\s*\(', "eval() usage - potential code injection vulnerability"),
            (r'\bsystem\s*\(', "system() usage - command injection risk"),
            (r'\bexec\s*\(', "exec() usage - command injection risk"),
            (r'\b`[^`]*#\{', "Command interpolation - potential command injection"),
            (r'\bYAML\.load\s*\(', "YAML.load() without safe_load - potential arbitrary code execution"),
            (r'\bMarshal\.load\s*\(', "Marshal.load() usage - potential arbitrary code execution"),
        ],
    }

    # Debug code patterns
    DEBUG_PATTERNS = [
        (r'\bconsole\.(log|debug|info|trace)\s*\(', "Debug console statement detected"),
        (r'\bprint\s*\(\s*(?:["\'].*debug|["\'].*test|["\'].*TODO|["\'].*FIXME)', "Debug print statement detected"),
        (r'\bdebugger\s*;?\s*$', "Debugger statement detected"),
        (r'\bbinding\.pry\s*$', "Pry debugger statement detected"),
        (r'\bbreakpoint\s*\(\s*\)', "Breakpoint call detected"),
        (r'\bimport\s+pdb\b', "Python debugger import detected"),
        (r'\bpdb\.set_trace\s*\(\s*\)', "PDB breakpoint detected"),
        (r'\bpprint\s*\(', "pprint debug output detected"),
        (r'\bvar_dump\s*\(', "var_dump debug output detected"),
        (r'\bconsole\.assert\s*\(', "Console assert for debugging"),
    ]

    def __init__(self, config):
        self.config = config
        self._check_secrets = config.get("security.check_hardcoded_secrets", True)
        self._check_sql = config.get("security.check_sql_injection", True)
        self._check_insecure = config.get("security.check_insecure_functions", True)
        self._check_eval = config.get("security.check_eval_usage", True)
        self._check_debug = config.get("security.check_debug_code", True)

    def scan(self, content: str, lines: List[str], language: str) -> Dict[str, Any]:
        """Scan code for security vulnerabilities."""
        issues = []
        metrics = {
            "total_findings": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        if self._check_secrets:
            secret_issues = self._check_hardcoded_secrets(content, lines)
            issues.extend(secret_issues)

        if self._check_sql:
            sql_issues = self._check_sql_injection(content, lines)
            issues.extend(sql_issues)

        if self._check_insecure or self._check_eval:
            func_issues = self._check_insecure_functions(content, lines, language)
            issues.extend(func_issues)

        if self._check_debug:
            debug_issues = self._check_debug_code(content, lines)
            issues.extend(debug_issues)

        # Update metrics
        for issue in issues:
            sev = issue.get("severity", "medium")
            metrics[sev] = metrics.get(sev, 0) + 1
            metrics["total_findings"] += 1

        score = self._calculate_score(issues)

        return {
            "score": score,
            "issues": issues,
            "metrics": metrics,
        }

    def _check_hardcoded_secrets(self, content: str, lines: List[str]) -> List[Dict]:
        """Check for hardcoded secrets and credentials."""
        issues = []
        seen_lines = set()

        for i, line in enumerate(lines):
            if i in seen_lines:
                continue

            stripped = line.strip()
            # Skip comments
            if stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*"):
                continue
            # Skip example/placeholder values
            if any(kw in stripped.lower() for kw in ["example", "placeholder", "xxx", "your_", "changeme", "todo", "fixme"]):
                continue

            for pattern, message in self.SECRET_PATTERNS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    issues.append({
                        "type": "hardcoded_secret",
                        "severity": "critical",
                        "message": f"🔐 {message}",
                        "line": i + 1,
                        "category": "security",
                    })
                    seen_lines.add(i)
                    break

        return issues

    def _check_sql_injection(self, content: str, lines: List[str]) -> List[Dict]:
        """Check for potential SQL injection vulnerabilities."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            for pattern, message in self.SQL_INJECTION_PATTERNS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    issues.append({
                        "type": "sql_injection",
                        "severity": "high",
                        "message": f"💉 {message}",
                        "line": i + 1,
                        "category": "security",
                    })
                    break

        return issues

    def _check_insecure_functions(self, content: str, lines: List[str], language: str) -> Dict:
        """Check for usage of insecure functions."""
        issues = []

        # Get language-specific patterns, fallback to python
        lang_patterns = self.INSECURE_FUNCTIONS.get(
            language, self.INSECURE_FUNCTIONS.get("python", [])
        )

        # Also check generic patterns
        generic_patterns = [
            (r'\beval\s*\(', "eval() usage - potential code injection"),
        ]

        all_patterns = list(lang_patterns) + generic_patterns
        seen = set()

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            for pattern, message in all_patterns:
                if re.search(pattern, stripped) and i not in seen:
                    severity = "high" if "eval" in message.lower() or "exec" in message.lower() else "medium"
                    issues.append({
                        "type": "insecure_function",
                        "severity": severity,
                        "message": f"⚠️ {message}",
                        "line": i + 1,
                        "category": "security",
                    })
                    seen.add(i)
                    break

        return issues

    def _check_debug_code(self, content: str, lines: List[str]) -> List[Dict]:
        """Check for debug code that should not be in production."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            for pattern, message in self.DEBUG_PATTERNS:
                if re.search(pattern, stripped):
                    issues.append({
                        "type": "debug_code",
                        "severity": "low",
                        "message": f"🐛 {message}",
                        "line": i + 1,
                        "category": "security",
                    })
                    break

        return issues

    def _calculate_score(self, issues: List[Dict]) -> float:
        """Calculate security score (0-100)."""
        score = 100.0

        for issue in issues:
            severity = issue.get("severity", "medium")
            if severity == "critical":
                score -= 25
            elif severity == "high":
                score -= 15
            elif severity == "medium":
                score -= 8
            elif severity == "low":
                score -= 2

        return max(0.0, min(100.0, score))
