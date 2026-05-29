#!/usr/bin/env python3
"""
Report Generator - CodeSentinel-CLI

Generates formatted output reports for analysis results.
Supports compact, detailed, JSON, text, and markdown formats.
"""

import json
from typing import Dict, List, Any, Optional


# ANSI color codes
class Colors:
    """Terminal color codes."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"


class ReportGenerator:
    """Generates formatted analysis reports."""

    SEVERITY_ICONS = {
        "critical": "🔴",
        "high": "🟠",
        "medium": "🟡",
        "low": "🔵",
        "info": "⚪",
    }

    SEVERITY_COLORS = {
        "critical": Colors.RED,
        "high": Colors.YELLOW,
        "medium": Colors.YELLOW,
        "low": Colors.BLUE,
        "info": Colors.DIM,
    }

    CATEGORY_LABELS = {
        "complexity": "Complexity",
        "security": "Security",
        "ai_detection": "AI Detection",
        "smell": "Code Smell",
        "practice": "Best Practice",
        "system": "System",
    }

    def __init__(self, config, no_color: bool = False):
        self.config = config
        self.no_color = no_color

    def _c(self, text: str, color: str) -> str:
        """Apply color to text if colors are enabled."""
        if self.no_color:
            return text
        return f"{color}{text}{Colors.RESET}"

    def _score_color(self, score: float) -> str:
        """Get color based on score."""
        if score >= 90:
            return Colors.GREEN
        elif score >= 70:
            return Colors.YELLOW
        elif score >= 50:
            return Colors.YELLOW
        else:
            return Colors.RED

    def _score_grade(self, score: float) -> str:
        """Get grade letter based on score."""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"

    def print_scan_results(
        self,
        results: Any,
        output_format: str = "detailed",
        min_score: float = 0.0,
    ):
        """Print scan results to stdout."""
        if output_format == "json":
            print(json.dumps(results.to_dict(), indent=2, ensure_ascii=False))
            return

        self._print_header(results)

        if output_format == "compact":
            self._print_compact(results, min_score)
        else:
            self._print_detailed(results, min_score)

        self._print_footer(results)

    def _print_header(self, results: Any):
        """Print report header."""
        print()
        print(self._c("╔══════════════════════════════════════════════════════════════╗", Colors.CYAN))
        print(self._c("║  🛡️  CodeSentinel-CLI - Code Quality Analysis Report        ║", Colors.CYAN))
        print(self._c("╚══════════════════════════════════════════════════════════════╝", Colors.CYAN))
        print()

    def _print_footer(self, results: Any):
        """Print report footer."""
        print()
        score = results.project_score
        grade = self._score_grade(score)
        color = self._score_color(score)

        print(f"  📊 Project Score: {self._c(f'{score:.1f}/100', color)} ({self._c(grade, color)})")
        print(f"  📁 Files Scanned: {results.total_files_scanned}")
        print(f"  ⚠️  Total Issues: {results.total_issues}")
        print(f"  ⏱️  Scan Time: {results.scan_time_ms:.0f}ms")
        print()

    def _print_compact(self, results: Any, min_score: float):
        """Print compact results."""
        print(f"  {'File':<50} {'Score':>6} {'Grade':>5} {'Issues':>7}")
        print(f"  {'─' * 50} {'─' * 6} {'─' * 5} {'─' * 7}")

        for file_result in results.files:
            if file_result.overall_score < min_score and min_score > 0:
                continue

            score = file_result.overall_score
            grade = self._score_grade(score)
            color = self._score_color(score)
            issue_count = len(file_result.issues)

            # Truncate file path
            path = file_result.file_path
            if len(path) > 47:
                path = "..." + path[-44:]

            print(f"  {path:<50} {self._c(f'{score:>5.1f}', color)} {self._c(grade, color):>5} {issue_count:>7}")

    def _print_detailed(self, results: Any, min_score: float):
        """Print detailed results."""
        # Print summary first
        summary = results.summary
        if summary:
            self._print_summary(summary)

        # Print per-file results
        for file_result in results.files:
            if file_result.overall_score < min_score and min_score > 0:
                continue

            self._print_file_result(file_result)

    def _print_summary(self, summary: Dict):
        """Print project summary."""
        print(self._c("  📋 Project Summary", Colors.BOLD))
        print()

        # Severity distribution
        sev_dist = summary.get("severity_distribution", {})
        if sev_dist:
            print("  Issue Severity Distribution:")
            for sev in ["critical", "high", "medium", "low", "info"]:
                count = sev_dist.get(sev, 0)
                if count > 0:
                    icon = self.SEVERITY_ICONS.get(sev, "⚪")
                    color = self.SEVERITY_COLORS.get(sev, Colors.RESET)
                    bar = "█" * min(count, 30)
                    print(f"    {icon} {sev.capitalize():<10} {self._c(f'{count:>4}', color)}  {self._c(bar, color)}")
            print()

        # Files by score
        score_dist = summary.get("files_by_score", {})
        if score_dist:
            print("  Files by Score:")
            labels = [
                ("excellent", "🟢 Excellent (≥90)", Colors.GREEN),
                ("good", "🟡 Good (70-89)", Colors.YELLOW),
                ("fair", "🟠 Fair (50-69)", Colors.YELLOW),
                ("poor", "🔴 Poor (<50)", Colors.RED),
            ]
            for key, label, color in labels:
                count = score_dist.get(key, 0)
                print(f"    {label}: {self._c(str(count), color)}")
            print()

        # Language distribution
        lang_dist = summary.get("language_distribution", [])
        if lang_dist:
            print("  Language Distribution:")
            for lang, count in lang_dist:
                print(f"    📝 {lang}: {count} files")
            print()

    def _print_file_result(self, file_result: Any):
        """Print detailed results for a single file."""
        score = file_result.overall_score
        grade = self._score_grade(score)
        color = self._score_color(score)

        print(self._c("  ──────────────────────────────────────────────────────────", Colors.DIM))
        print(f"  📄 {file_result.file_path}")
        print(f"     Language: {file_result.language}  |  Lines: {file_result.total_lines}  |  Code: {file_result.code_lines}  |  Comments: {file_result.comment_lines}")
        print()

        # Score breakdown
        print(f"     Overall: {self._c(f'{score:.1f}/100', color)} ({self._c(grade, color)})")
        print(f"     ├─ Complexity:    {self._c(f'{file_result.complexity_score:.1f}', self._score_color(file_result.complexity_score))}")
        print(f"     ├─ Security:      {self._c(f'{file_result.security_score:.1f}', self._score_color(file_result.security_score))}")
        print(f"     ├─ AI Detection:  {self._c(f'{file_result.ai_detection_score:.1f}', self._score_color(file_result.ai_detection_score))}")
        print(f"     ├─ Code Smell:    {self._c(f'{file_result.smell_score:.1f}', self._score_color(file_result.smell_score))}")
        print(f"     └─ Best Practice: {self._c(f'{file_result.practice_score:.1f}', self._score_color(file_result.practice_score))}")

        # Top functions by complexity
        if file_result.functions:
            top_funcs = sorted(file_result.functions, key=lambda x: x.get("cyclomatic_complexity", 0), reverse=True)[:5]
            print()
            print("     Top Functions by Complexity:")
            for func in top_funcs:
                cc = func.get("cyclomatic_complexity", 0)
                fn_color = Colors.RED if cc > 10 else Colors.YELLOW if cc > 5 else Colors.GREEN
                print(f"       ├─ {func['name']}(): CC={self._c(str(cc), fn_color)}, Lines={func.get('length', 0)}, Params={func.get('param_count', 0)}")

        # Issues
        if file_result.issues:
            # Sort by severity
            severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
            sorted_issues = sorted(file_result.issues, key=lambda x: severity_order.get(x.get("severity", "info"), 5))

            # Show top issues (limit to avoid overwhelming output)
            shown_issues = sorted_issues[:15]
            remaining = len(sorted_issues) - len(shown_issues)

            print()
            print(f"     Issues ({len(file_result.issues)} total):")
            for issue in shown_issues:
                sev = issue.get("severity", "info")
                icon = self.SEVERITY_ICONS.get(sev, "⚪")
                sev_color = self.SEVERITY_COLORS.get(sev, Colors.RESET)
                line_num = issue.get("line", 0)
                msg = issue.get("message", "Unknown issue")
                cat = self.CATEGORY_LABELS.get(issue.get("category", ""), issue.get("category", ""))

                print(f"       {icon} {self._c(f'[{sev.upper()}]', sev_color)} L{line_num:>4} | {cat:<14} | {msg}")

            if remaining > 0:
                print(f"       ... and {remaining} more issues")

        print()

    def generate_report(
        self,
        results: Any,
        report_format: str = "text",
        project_path: str = "",
    ) -> str:
        """Generate a full report as a string."""
        if report_format == "json":
            return json.dumps(results.to_dict(), indent=2, ensure_ascii=False)

        if report_format == "markdown":
            return self._generate_markdown_report(results, project_path)

        return self._generate_text_report(results, project_path)

    def _generate_text_report(self, results: Any, project_path: str) -> str:
        """Generate a text format report."""
        lines = []
        lines.append("=" * 70)
        lines.append("  CodeSentinel-CLI - Code Quality Analysis Report")
        lines.append("=" * 70)
        lines.append(f"")
        lines.append(f"  Project: {project_path}")
        lines.append(f"  Project Score: {results.project_score:.1f}/100")
        lines.append(f"  Files Scanned: {results.total_files_scanned}")
        lines.append(f"  Total Issues: {results.total_issues}")
        lines.append(f"  Scan Time: {results.scan_time_ms:.0f}ms")
        lines.append(f"")

        for file_result in results.files:
            lines.append("-" * 70)
            lines.append(f"  File: {file_result.file_path}")
            lines.append(f"  Language: {file_result.language}")
            lines.append(f"  Score: {file_result.overall_score:.1f}/100")
            lines.append(f"  Complexity: {file_result.complexity_score:.1f} | Security: {file_result.security_score:.1f}")
            lines.append(f"  AI Detection: {file_result.ai_detection_score:.1f} | Smell: {file_result.smell_score:.1f}")
            lines.append(f"  Practice: {file_result.practice_score:.1f}")

            if file_result.issues:
                lines.append(f"  Issues ({len(file_result.issues)}):")
                for issue in file_result.issues[:20]:
                    sev = issue.get("severity", "info")
                    line_num = issue.get("line", 0)
                    msg = issue.get("message", "")
                    lines.append(f"    [{sev.upper()}] L{line_num} | {msg}")

            lines.append("")

        lines.append("=" * 70)
        lines.append("  Generated by CodeSentinel-CLI v1.0.0")
        lines.append("=" * 70)

        return "\n".join(lines)

    def _generate_markdown_report(self, results: Any, project_path: str) -> str:
        """Generate a Markdown format report."""
        lines = []
        lines.append("# 🛡️ CodeSentinel-CLI - Code Quality Analysis Report")
        lines.append("")
        lines.append(f"**Project**: `{project_path}`")
        lines.append(f"**Project Score**: **{results.project_score:.1f}/100**")
        lines.append(f"**Files Scanned**: {results.total_files_scanned}")
        lines.append(f"**Total Issues**: {results.total_issues}")
        lines.append(f"**Scan Time**: {results.scan_time_ms:.0f}ms")
        lines.append("")

        # Summary
        summary = results.summary
        if summary:
            lines.append("## 📋 Summary")
            lines.append("")

            sev_dist = summary.get("severity_distribution", {})
            if sev_dist:
                lines.append("| Severity | Count |")
                lines.append("|----------|-------|")
                for sev in ["critical", "high", "medium", "low", "info"]:
                    count = sev_dist.get(sev, 0)
                    if count > 0:
                        lines.append(f"| {sev.capitalize()} | {count} |")
                lines.append("")

        # Per-file results
        lines.append("## 📄 File Analysis")
        lines.append("")

        for file_result in results.files:
            score = file_result.overall_score
            grade = self._score_grade(score)
            lines.append(f"### `{file_result.file_path}`")
            lines.append("")
            lines.append(f"- **Score**: {score:.1f}/100 (Grade: {grade})")
            lines.append(f"- **Language**: {file_result.language}")
            lines.append(f"- **Lines**: {file_result.total_lines} (Code: {file_result.code_lines}, Comments: {file_result.comment_lines})")
            lines.append("")
            lines.append("| Dimension | Score |")
            lines.append("|-----------|-------|")
            lines.append(f"| Complexity | {file_result.complexity_score:.1f} |")
            lines.append(f"| Security | {file_result.security_score:.1f} |")
            lines.append(f"| AI Detection | {file_result.ai_detection_score:.1f} |")
            lines.append(f"| Code Smell | {file_result.smell_score:.1f} |")
            lines.append(f"| Best Practice | {file_result.practice_score:.1f} |")
            lines.append("")

            if file_result.issues:
                lines.append(f"**Issues** ({len(file_result.issues)}):")
                lines.append("")
                for issue in file_result.issues[:10]:
                    sev = issue.get("severity", "info")
                    line_num = issue.get("line", 0)
                    msg = issue.get("message", "")
                    lines.append(f"- `L{line_num}` [{sev.upper()}] {msg}")
                lines.append("")

        lines.append("---")
        lines.append("*Generated by [CodeSentinel-CLI](https://github.com/gitstq/CodeSentinel-CLI) v1.0.0*")

        return "\n".join(lines)
