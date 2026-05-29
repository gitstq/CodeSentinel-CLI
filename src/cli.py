#!/usr/bin/env python3
"""
CLI Entry Point - CodeSentinel-CLI

Handles command-line argument parsing and orchestrates the analysis pipeline.
"""

import argparse
import sys
import os
from pathlib import Path

from src.__init__ import __version__
from src.analyzer import CodeAnalyzer
from src.reporter import ReportGenerator
from src.config import ConfigManager


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="codesentinel",
        description="🛡️ CodeSentinel-CLI - AI Coding Era Code Quality Guardian Engine",
        epilog="Example: python run.py scan ./my_project --format detailed",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # scan command
    scan_parser = subparsers.add_parser(
        "scan",
        help="🔍 Scan code files for quality issues",
        description="Perform comprehensive code quality analysis on the specified path.",
    )
    scan_parser.add_argument(
        "path",
        type=str,
        help="Path to file or directory to scan",
    )
    scan_parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["compact", "detailed", "json"],
        default="detailed",
        help="Output format (default: detailed)",
    )
    scan_parser.add_argument(
        "-t", "--type",
        type=str,
        choices=["all", "complexity", "security", "ai-detect", "smell", "practice"],
        default="all",
        help="Analysis type to run (default: all)",
    )
    scan_parser.add_argument(
        "--min-score",
        type=float,
        default=0.0,
        help="Minimum score threshold (0-100). Only show files below this score.",
    )
    scan_parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    scan_parser.add_argument(
        "-e", "--exclude",
        type=str,
        default="",
        help="Comma-separated directory/file patterns to exclude",
    )

    # report command
    report_parser = subparsers.add_parser(
        "report",
        help="📊 Generate a comprehensive quality report",
        description="Generate a detailed quality report with scores and recommendations.",
    )
    report_parser.add_argument(
        "path",
        type=str,
        help="Path to file or directory to analyze",
    )
    report_parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path for the report (default: stdout)",
    )
    report_parser.add_argument(
        "--format",
        type=str,
        choices=["text", "markdown", "json"],
        default="text",
        help="Report format (default: text)",
    )

    # config command
    config_parser = subparsers.add_parser(
        "config",
        help="⚙️ Manage configuration",
        description="View or modify CodeSentinel configuration.",
    )
    config_parser.add_argument(
        "--show",
        action="store_true",
        help="Show current configuration",
    )
    config_parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset configuration to defaults",
    )
    config_parser.add_argument(
        "--set",
        type=str,
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="Set a configuration value",
    )

    return parser


def main():
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    config = ConfigManager()

    if args.command == "config":
        _handle_config(args, config)
        return

    if args.command in ("scan", "report"):
        target_path = Path(args.path)
        if not target_path.exists():
            print(f"❌ Error: Path '{args.path}' does not exist.")
            sys.exit(1)

        analyzer = CodeAnalyzer(config)
        reporter = ReportGenerator(config, no_color=getattr(args, "no_color", False))

        if args.command == "scan":
            _handle_scan(args, analyzer, reporter, config)
        elif args.command == "report":
            _handle_report(args, analyzer, reporter, config)


def _handle_config(args, config: ConfigManager):
    """Handle the config command."""
    if args.reset:
        config.reset()
        print("✅ Configuration reset to defaults.")
    elif args.set:
        key, value = args.set
        config.set(key, value)
        print(f"✅ Set {key} = {value}")
    elif args.show:
        config.show()
    else:
        config.show()


def _handle_scan(args, analyzer: CodeAnalyzer, reporter: ReportGenerator, config: ConfigManager):
    """Handle the scan command."""
    exclude_patterns = []
    if hasattr(args, "exclude") and args.exclude:
        exclude_patterns = [p.strip() for p in args.exclude.split(",")]

    results = analyzer.scan(
        path=args.path,
        analysis_type=args.type,
        exclude_patterns=exclude_patterns,
    )

    reporter.print_scan_results(
        results=results,
        output_format=args.format,
        min_score=args.min_score,
    )


def _handle_report(args, analyzer: CodeAnalyzer, reporter: ReportGenerator, config: ConfigManager):
    """Handle the report command."""
    results = analyzer.scan(path=args.path, analysis_type="all")

    report_content = reporter.generate_report(
        results=results,
        report_format=args.format,
        project_path=args.path,
    )

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report_content, encoding="utf-8")
        print(f"📊 Report saved to: {args.output}")
    else:
        print(report_content)


if __name__ == "__main__":
    main()
