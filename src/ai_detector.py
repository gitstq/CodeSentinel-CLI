#!/usr/bin/env python3
"""
AI Code Detector - CodeSentinel-CLI

Detects patterns commonly found in AI-generated code, including
boilerplate comments, template patterns, over-documentation, and
uniform structural patterns.
"""

import re
import math
from typing import Dict, List, Any


class AICodeDetector:
    """Detects patterns indicative of AI-generated code."""

    # Common AI-generated comment patterns
    AI_COMMENT_PATTERNS = [
        (r'^\s*#\s*(?:Here\'s|Here is|This code|The following|Below is|Above is|This function|This class|This module|This script)', "AI-style introductory comment"),
        (r'^\s*#\s*(?:Sure!|Certainly!|Of course!|Great!|Absolutely!|Here you go)', "AI-style enthusiastic opening"),
        (r'^\s*#\s*(?:Let me|I\'ll|I will|I have|I\'ve created|I\'ve written)', "AI first-person comment"),
        (r'^\s*#\s*(?:Note:|Important:|Please note:|Keep in mind:|Remember:)', "AI-style note/comment pattern"),
        (r'^\s*#\s*(?:Step \d+:|Step \d:|Approach:|Solution:|Implementation:)', "AI-style numbered step comment"),
        (r'^\s*#\s*(?:In this (?:code|function|class|module|implementation))', "AI-style descriptive comment"),
        (r'^\s*#\s*(?:We (?:first|then|next|also|can|need to|will|should))', "AI-style explanatory comment"),
        (r'^\s*//\s*(?:Here\'s|Here is|This code|The following|Below is|This function)', "AI-style JS/TS introductory comment"),
        (r'^\s*//\s*(?:Sure!|Certainly!|Of course!|Great!|Absolutely!)', "AI-style JS/TS enthusiastic opening"),
        (r'^\s*//\s*(?:Let me|I\'ll|I will|I have|I\'ve created)', "AI-style JS/TS first-person comment"),
    ]

    # AI boilerplate patterns
    BOILERPLATE_PATTERNS = [
        (r'^\s*#\s*={3,}.*={3,}\s*$', "AI-style header separator"),
        (r'^\s*#\s*-{3,}.*-{3,}\s*$', "AI-style section separator"),
        (r'^\s*#\s*\*\s*\*\s*\*\s*$', "AI-style decorative separator"),
        (r'^\s*"""[\s\S]*?"""', "Multi-line docstring (potential AI boilerplate)"),
        (r'^\s*\'\'\'[\s\S]*?\'\'\'', "Multi-line docstring (potential AI boilerplate)"),
    ]

    # Over-documentation indicators
    OVER_DOC_PATTERNS = [
        (r'^\s*#\s*Args:\s*$', "Excessive parameter documentation"),
        (r'^\s*#\s*Returns:\s*$', "Excessive return documentation"),
        (r'^\s*#\s*Raises:\s*$', "Excessive exception documentation"),
        (r'^\s*#\s*Parameters:\s*$', "Excessive parameter documentation"),
        (r'^\s*#\s*(?:param|arg|argument|return|returns|yield|yields|raises|raise|throw|throws)\s+\w+\s*:', "AI-style typed parameter docs"),
    ]

    # Template/uniform structure patterns
    TEMPLATE_PATTERNS = [
        (r'(?:def|function|fn|func)\s+\w+\s*\([^)]*\)\s*->\s*None:\s*\n\s+pass', "Empty function stub (AI template)"),
        (r'(?:def|function|fn|func)\s+\w+\s*\([^)]*\)\s*:\s*\n\s+"""[^"]*"""\s*\n\s+pass', "Documented empty function (AI template)"),
        (r'class\s+\w+\s*:\s*\n\s+pass', "Empty class stub (AI template)"),
        (r'# TODO: Implement', "TODO placeholder (potential AI template)"),
        (r'# FIXME: Implement', "FIXME placeholder (potential AI template)"),
        (r'raise\s+NotImplementedError', "NotImplementedError (AI template)"),
        (r'pass\s*# TODO', "Pass with TODO (AI template)"),
    ]

    def __init__(self, config):
        self.config = config
        self._check_boilerplate = config.get("ai_detection.check_boilerplate_comments", True)
        self._check_templates = config.get("ai_detection.check_template_patterns", True)
        self._check_over_doc = config.get("ai_detection.check_over_documentation", True)
        self._check_uniform = config.get("ai_detection.check_uniform_structure", True)

    def detect(self, content: str, lines: List[str], language: str) -> Dict[str, Any]:
        """Detect AI-generated code patterns."""
        issues = []
        metrics = {
            "ai_indicators_found": 0,
            "total_lines_checked": len(lines),
            "suspicious_ratio": 0.0,
        }

        total_indicators = 0

        if self._check_boilerplate:
            comment_issues = self._check_ai_comments(lines, language)
            issues.extend(comment_issues)
            total_indicators += len(comment_issues)

        if self._check_templates:
            template_issues = self._check_template_patterns(content, lines)
            issues.extend(template_issues)
            total_indicators += len(template_issues)

        if self._check_over_doc:
            doc_issues = self._check_over_documentation(lines, language)
            issues.extend(doc_issues)
            total_indicators += len(doc_issues)

        if self._check_uniform:
            uniform_issues = self._check_uniform_structure(lines)
            issues.extend(uniform_issues)
            total_indicators += len(uniform_issues)

        # Calculate suspicious ratio
        non_empty_lines = max(1, len([l for l in lines if l.strip()]))
        metrics["ai_indicators_found"] = total_indicators
        metrics["suspicious_ratio"] = round(total_indicators / non_empty_lines, 3)

        score = self._calculate_score(total_indicators, non_empty_lines, issues)

        return {
            "score": score,
            "issues": issues,
            "metrics": metrics,
        }

    def _check_ai_comments(self, lines: List[str], language: str) -> List[Dict]:
        """Check for AI-style comment patterns."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue

            for pattern, message in self.AI_COMMENT_PATTERNS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    issues.append({
                        "type": "ai_comment",
                        "severity": "low",
                        "message": f"🤖 {message}",
                        "line": i + 1,
                        "category": "ai_detection",
                    })
                    break

        return issues

    def _check_template_patterns(self, content: str, lines: List[str]) -> List[Dict]:
        """Check for AI template patterns."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue

            for pattern, message in self.TEMPLATE_PATTERNS:
                if re.search(pattern, stripped):
                    issues.append({
                        "type": "ai_template",
                        "severity": "low",
                        "message": f"🤖 {message}",
                        "line": i + 1,
                        "category": "ai_detection",
                    })
                    break

        return issues

    def _check_over_documentation(self, lines: List[str], language: str) -> List[Dict]:
        """Check for excessive documentation patterns."""
        issues = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue

            for pattern, message in self.OVER_DOC_PATTERNS:
                if re.search(pattern, stripped, re.IGNORECASE):
                    issues.append({
                        "type": "over_documentation",
                        "severity": "info",
                        "message": f"📝 {message}",
                        "line": i + 1,
                        "category": "ai_detection",
                    })
                    break

        return issues

    def _check_uniform_structure(self, lines: List[str]) -> List[Dict]:
        """Check for overly uniform code structure (AI tendency)."""
        issues = []

        # Check if all non-empty, non-comment lines have very similar lengths
        code_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and not stripped.startswith("//"):
                code_lines.append(len(stripped))

        if len(code_lines) < 10:
            return issues

        # Calculate standard deviation of line lengths
        avg_len = sum(code_lines) / len(code_lines)
        if avg_len == 0:
            return issues

        variance = sum((x - avg_len) ** 2 for x in code_lines) / len(code_lines)
        std_dev = math.sqrt(variance)
        cv = std_dev / avg_len if avg_len > 0 else 0  # Coefficient of variation

        # Very low coefficient of variation suggests AI-generated uniform code
        if cv < 0.2 and avg_len > 20:
            issues.append({
                "type": "uniform_structure",
                "severity": "info",
                "message": f"📐 Code structure is unusually uniform (CV: {cv:.2f}) - possible AI generation indicator",
                "line": 0,
                "category": "ai_detection",
            })

        return issues

    def _calculate_score(self, total_indicators: int, total_lines: int, issues: List[Dict]) -> float:
        """Calculate AI detection score (0-100, higher = more human-like)."""
        if total_lines == 0:
            return 100.0

        ratio = total_indicators / total_lines

        # Score decreases as AI indicators increase
        score = 100.0 - (ratio * 500)

        # Additional deductions for high-severity findings
        for issue in issues:
            if issue["severity"] == "low":
                score -= 1
            elif issue["severity"] == "info":
                score -= 0.5

        return max(0.0, min(100.0, score))
