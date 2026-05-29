#!/usr/bin/env python3
"""
Core Analyzer - CodeSentinel-CLI

Orchestrates all analysis modules and produces unified results.
"""

import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Any

from src.complexity import ComplexityAnalyzer
from src.security import SecurityScanner
from src.ai_detector import AICodeDetector
from src.smell import CodeSmellDetector
from src.practice import BestPracticeChecker
from src.file_scanner import FileScanner


class AnalysisResult:
    """Holds analysis results for a single file."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.language = ""
        self.total_lines = 0
        self.code_lines = 0
        self.comment_lines = 0
        self.blank_lines = 0
        self.complexity_score = 100.0
        self.security_score = 100.0
        self.ai_detection_score = 100.0
        self.smell_score = 100.0
        self.practice_score = 100.0
        self.overall_score = 100.0
        self.issues: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {}
        self.functions: List[Dict[str, Any]] = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "file_path": self.file_path,
            "language": self.language,
            "total_lines": self.total_lines,
            "code_lines": self.code_lines,
            "comment_lines": self.comment_lines,
            "blank_lines": self.blank_lines,
            "complexity_score": round(self.complexity_score, 1),
            "security_score": round(self.security_score, 1),
            "ai_detection_score": round(self.ai_detection_score, 1),
            "smell_score": round(self.smell_score, 1),
            "practice_score": round(self.practice_score, 1),
            "overall_score": round(self.overall_score, 1),
            "issues": self.issues,
            "metrics": self.metrics,
            "functions": self.functions,
        }


class ProjectResult:
    """Holds analysis results for an entire project."""

    def __init__(self):
        self.files: List[AnalysisResult] = []
        self.scan_time_ms: float = 0.0
        self.total_files_scanned: int = 0
        self.total_issues: int = 0
        self.project_score: float = 100.0
        self.summary: Dict[str, Any] = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "project_score": round(self.project_score, 1),
            "total_files_scanned": self.total_files_scanned,
            "total_issues": self.total_issues,
            "scan_time_ms": round(self.scan_time_ms, 0),
            "files": [f.to_dict() for f in self.files],
            "summary": self.summary,
        }


class CodeAnalyzer:
    """Main analyzer that orchestrates all analysis modules."""

    def __init__(self, config):
        self.config = config
        self.complexity_analyzer = ComplexityAnalyzer(config)
        self.security_scanner = SecurityScanner(config)
        self.ai_detector = AICodeDetector(config)
        self.smell_detector = CodeSmellDetector(config)
        self.practice_checker = BestPracticeChecker(config)
        self.file_scanner = FileScanner(config)

    def scan(
        self,
        path: str,
        analysis_type: str = "all",
        exclude_patterns: Optional[List[str]] = None,
    ) -> ProjectResult:
        """Scan files at the given path and return analysis results."""
        start_time = time.time()
        project_result = ProjectResult()

        # Collect files to analyze
        target_path = Path(path)
        files = self.file_scanner.collect_files(target_path, exclude_patterns)

        if not files:
            project_result.summary["warning"] = "No supported files found at the specified path."
            return project_result

        # Determine which analyzers to run
        analyzers = self._get_analyzers(analysis_type)

        # Analyze each file
        for file_path in files:
            try:
                result = self._analyze_file(file_path, analyzers)
                project_result.files.append(result)
            except Exception as e:
                # Create a minimal result for files that fail to analyze
                error_result = AnalysisResult(str(file_path))
                error_result.issues.append({
                    "type": "error",
                    "severity": "high",
                    "message": f"Failed to analyze file: {str(e)}",
                    "line": 0,
                    "category": "system",
                })
                error_result.overall_score = 0.0
                project_result.files.append(error_result)

        # Calculate project-level metrics
        project_result.scan_time_ms = (time.time() - start_time) * 1000
        project_result.total_files_scanned = len(files)
        project_result.total_issues = sum(len(f.issues) for f in project_result.files)

        if project_result.files:
            scores = [f.overall_score for f in project_result.files if f.overall_score > 0]
            project_result.project_score = sum(scores) / len(scores) if scores else 0.0

        # Build summary
        project_result.summary = self._build_summary(project_result)

        return project_result

    def _get_analyzers(self, analysis_type: str) -> Dict[str, Any]:
        """Get the set of analyzers to use based on analysis type."""
        all_analyzers = {
            "complexity": self.complexity_analyzer,
            "security": self.security_scanner,
            "ai-detect": self.ai_detector,
            "smell": self.smell_detector,
            "practice": self.practice_checker,
        }

        if analysis_type == "all":
            return all_analyzers

        type_map = {
            "complexity": ["complexity"],
            "security": ["security"],
            "ai-detect": ["ai-detect"],
            "smell": ["smell"],
            "practice": ["practice"],
        }

        selected = type_map.get(analysis_type, [])
        return {k: v for k, v in all_analyzers.items() if k in selected}

    def _analyze_file(
        self, file_path: Path, analyzers: Dict[str, Any]
    ) -> AnalysisResult:
        """Analyze a single file using the specified analyzers."""
        result = AnalysisResult(str(file_path))

        # Read file content
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            try:
                content = file_path.read_text(encoding="latin-1")
            except Exception:
                result.issues.append({
                    "type": "error",
                    "severity": "high",
                    "message": "Unable to read file encoding",
                    "line": 0,
                    "category": "system",
                })
                return result

        lines = content.split("\n")
        result.total_lines = len(lines)

        # Detect language
        result.language = self._detect_language(file_path)

        # Count lines
        code_lines, comment_lines, blank_lines = self._count_lines(lines, result.language)
        result.code_lines = code_lines
        result.comment_lines = comment_lines
        result.blank_lines = blank_lines

        # Run each analyzer
        weights = self.config.get("scoring", {})

        if "complexity" in analyzers:
            c_result = self.complexity_analyzer.analyze(content, lines, result.language)
            result.complexity_score = c_result["score"]
            result.functions = c_result.get("functions", [])
            result.metrics.update(c_result.get("metrics", {}))
            result.issues.extend(c_result.get("issues", []))

        if "security" in analyzers:
            s_result = self.security_scanner.scan(content, lines, result.language)
            result.security_score = s_result["score"]
            result.issues.extend(s_result.get("issues", []))
            result.metrics.update(s_result.get("metrics", {}))

        if "ai-detect" in analyzers:
            a_result = self.ai_detector.detect(content, lines, result.language)
            result.ai_detection_score = a_result["score"]
            result.issues.extend(a_result.get("issues", []))
            result.metrics.update(a_result.get("metrics", {}))

        if "smell" in analyzers:
            sm_result = self.smell_detector.detect(content, lines, result.language)
            result.smell_score = sm_result["score"]
            result.issues.extend(sm_result.get("issues", []))
            result.metrics.update(sm_result.get("metrics", {}))

        if "practice" in analyzers:
            p_result = self.practice_checker.check(content, lines, result.language)
            result.practice_score = p_result["score"]
            result.issues.extend(p_result.get("issues", []))
            result.metrics.update(p_result.get("metrics", {}))

        # Calculate overall weighted score
        w = {
            "complexity": weights.get("complexity_weight", 0.25),
            "security": weights.get("security_weight", 0.30),
            "ai-detect": weights.get("ai_detect_weight", 0.15),
            "smell": weights.get("smell_weight", 0.15),
            "practice": weights.get("practice_weight", 0.15),
        }

        total_weight = sum(w.values())
        result.overall_score = (
            result.complexity_score * w["complexity"]
            + result.security_score * w["security"]
            + result.ai_detection_score * w["ai-detect"]
            + result.smell_score * w["smell"]
            + result.practice_score * w["practice"]
        ) / total_weight if total_weight > 0 else 0

        return result

    def _detect_language(self, file_path: Path) -> str:
        """Detect programming language from file extension."""
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".java": "java",
            ".go": "go",
            ".rs": "rust",
            ".rb": "ruby",
            ".php": "php",
            ".c": "c",
            ".cpp": "cpp",
            ".cc": "cpp",
            ".cxx": "cpp",
            ".h": "c",
            ".hpp": "cpp",
            ".cs": "csharp",
            ".swift": "swift",
            ".kt": "kotlin",
            ".scala": "scala",
            ".lua": "lua",
            ".r": "r",
            ".sh": "shell",
            ".bash": "shell",
            ".zsh": "shell",
            ".ps1": "powershell",
        }
        return ext_map.get(file_path.suffix.lower(), "unknown")

    def _count_lines(self, lines: List[str], language: str) -> tuple:
        """Count code, comment, and blank lines."""
        code_lines = 0
        comment_lines = 0
        blank_lines = 0
        in_block_comment = False

        comment_markers = {
            "python": ("#", '"""', "'''"),
            "javascript": ("//", "/*", "*/"),
            "typescript": ("//", "/*", "*/"),
            "java": ("//", "/*", "*/"),
            "go": ("//", "/*", "*/"),
            "rust": ("//", "/*", "*/"),
            "ruby": ("#", "=begin", "=end"),
            "php": ("//", "#", "/*", "*/"),
            "c": ("//", "/*", "*/"),
            "cpp": ("//", "/*", "*/"),
            "csharp": ("//", "/*", "*/"),
            "swift": ("//", "/*", "*/"),
            "kotlin": ("//", "/*", "*/"),
            "scala": ("//", "/*", "*/"),
            "shell": ("#",),
            "lua": ("--",),
            "r": ("#",),
        }

        markers = comment_markers.get(language, ("#",))

        for line in lines:
            stripped = line.strip()

            if not stripped:
                blank_lines += 1
                continue

            if in_block_comment:
                comment_lines += 1
                if len(markers) >= 3 and markers[2] in stripped:
                    in_block_comment = False
                continue

            is_comment = False
            for marker in markers:
                if stripped.startswith(marker):
                    comment_lines += 1
                    is_comment = True
                    break

            if not is_comment:
                code_lines += 1

        return code_lines, comment_lines, blank_lines

    def _build_summary(self, project_result: ProjectResult) -> Dict[str, Any]:
        """Build a summary of the project analysis."""
        files = project_result.files
        if not files:
            return {}

        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        category_counts = {}
        language_counts = {}
        total_code_lines = 0

        for f in files:
            total_code_lines += f.code_lines
            lang = f.language
            language_counts[lang] = language_counts.get(lang, 0) + 1

            for issue in f.issues:
                sev = issue.get("severity", "info")
                if sev in severity_counts:
                    severity_counts[sev] += 1

                cat = issue.get("category", "other")
                category_counts[cat] = category_counts.get(cat, 0) + 1

        # Sort by count descending
        top_issues = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_languages = sorted(language_counts.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "total_code_lines": total_code_lines,
            "severity_distribution": severity_counts,
            "top_issue_categories": top_issues,
            "language_distribution": top_languages,
            "files_by_score": {
                "excellent": len([f for f in files if f.overall_score >= 90]),
                "good": len([f for f in files if 70 <= f.overall_score < 90]),
                "fair": len([f for f in files if 50 <= f.overall_score < 70]),
                "poor": len([f for f in files if f.overall_score < 50]),
            },
        }
