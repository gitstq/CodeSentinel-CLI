#!/usr/bin/env python3
"""
Test suite for CodeSentinel-CLI
"""

import sys
import os
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import ConfigManager
from src.complexity import ComplexityAnalyzer
from src.security import SecurityScanner
from src.ai_detector import AICodeDetector
from src.smell import CodeSmellDetector
from src.practice import BestPracticeChecker
from src.file_scanner import FileScanner
from src.analyzer import CodeAnalyzer


class TestConfigManager(unittest.TestCase):
    """Test configuration management."""

    def setUp(self):
        self.config = ConfigManager()

    def test_default_config_loaded(self):
        """Test that default configuration is loaded."""
        self.assertIsNotNone(self.config.config)
        self.assertIn("analysis", self.config.config)
        self.assertIn("scoring", self.config.config)

    def test_get_value(self):
        """Test getting config values."""
        max_cc = self.config.get("analysis.max_cyclomatic_complexity")
        self.assertEqual(max_cc, 10)

    def test_get_nonexistent_value(self):
        """Test getting nonexistent config values."""
        value = self.config.get("nonexistent.key", "default")
        self.assertEqual(value, "default")

    def test_set_value(self):
        """Test setting config values."""
        # Use a temp config to avoid modifying user config
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            temp_config = ConfigManager(temp_path)
            temp_config.set("test.key", "value")
            self.assertEqual(temp_config.get("test.key"), "value")
        finally:
            os.unlink(temp_path)


class TestComplexityAnalyzer(unittest.TestCase):
    """Test code complexity analysis."""

    def setUp(self):
        self.config = ConfigManager()
        self.analyzer = ComplexityAnalyzer(self.config)

    def test_simple_function(self):
        """Test analysis of a simple function."""
        code = """def hello():
    print("Hello, World!")
"""
        lines = code.split("\n")
        result = self.analyzer.analyze(code, lines, "python")
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(len(result["functions"]), 1)

    def test_complex_function(self):
        """Test analysis of a complex function."""
        code = """def complex_func(x, y, z, a, b, c):
    if x > 0:
        for i in range(y):
            if i % 2 == 0:
                while z > 0:
                    if a and b or c:
                        z -= 1
"""
        lines = code.split("\n")
        result = self.analyzer.analyze(code, lines, "python")
        self.assertLess(result["score"], 100.0)
        self.assertTrue(len(result["issues"]) > 0)

    def test_empty_code(self):
        """Test analysis of empty code."""
        code = ""
        lines = code.split("\n")
        result = self.analyzer.analyze(code, lines, "python")
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(len(result["functions"]), 0)


class TestSecurityScanner(unittest.TestCase):
    """Test security vulnerability scanning."""

    def setUp(self):
        self.config = ConfigManager()
        self.scanner = SecurityScanner(self.config)

    def test_hardcoded_password(self):
        """Test detection of hardcoded passwords."""
        code = 'password = "my_secret_password_123"'
        lines = code.split("\n")
        result = self.scanner.scan(code, lines, "python")
        self.assertLess(result["score"], 100.0)
        self.assertTrue(any("password" in i["message"].lower() for i in result["issues"]))

    def test_eval_usage(self):
        """Test detection of eval usage."""
        code = 'result = eval(user_input)'
        lines = code.split("\n")
        result = self.scanner.scan(code, lines, "python")
        self.assertLess(result["score"], 100.0)
        self.assertTrue(any("eval" in i["message"].lower() for i in result["issues"]))

    def test_clean_code(self):
        """Test that clean code gets a good score."""
        code = """import os

def get_path():
    return os.path.join("data", "file.txt")
"""
        lines = code.split("\n")
        result = self.scanner.scan(code, lines, "python")
        self.assertGreater(result["score"], 80.0)

    def test_placeholder_not_flagged(self):
        """Test that placeholder values are not flagged."""
        code = '# password = "your_password_here"'
        lines = code.split("\n")
        result = self.scanner.scan(code, lines, "python")
        self.assertEqual(result["score"], 100.0)


class TestAICodeDetector(unittest.TestCase):
    """Test AI-generated code detection."""

    def setUp(self):
        self.config = ConfigManager()
        self.detector = AICodeDetector(self.config)

    def test_ai_style_comments(self):
        """Test detection of AI-style comments."""
        code = """# Here's the implementation
# This function calculates the sum
def calculate_sum(a, b):
    return a + b
"""
        lines = code.split("\n")
        result = self.detector.detect(code, lines, "python")
        self.assertLess(result["score"], 100.0)

    def test_human_code(self):
        """Test that human-written code gets a good score."""
        code = """def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)
"""
        lines = code.split("\n")
        result = self.detector.detect(code, lines, "python")
        self.assertGreater(result["score"], 80.0)


class TestCodeSmellDetector(unittest.TestCase):
    """Test code smell detection."""

    def setUp(self):
        self.config = ConfigManager()
        self.detector = CodeSmellDetector(self.config)

    def test_long_lines(self):
        """Test detection of long lines."""
        long_line = "x" * 200
        code = f"x = '{long_line}'"
        lines = code.split("\n")
        result = self.detector.detect(code, lines, "python")
        self.assertLess(result["score"], 100.0)

    def test_todo_comments(self):
        """Test detection of TODO comments."""
        code = "# TODO: implement this later"
        lines = code.split("\n")
        result = self.detector.detect(code, lines, "python")
        self.assertTrue(any("TODO" in i["message"] for i in result["issues"]))

    def test_duplicate_lines(self):
        """Test detection of duplicate lines."""
        code = "\n".join(["result = process_data(input_value)"] * 5)
        lines = code.split("\n")
        result = self.detector.detect(code, lines, "python")
        has_dup = any("duplicate" in i["message"].lower() for i in result["issues"])
        self.assertTrue(has_dup, f"No duplicate issues found. Issues: {result['issues']}")


class TestBestPracticeChecker(unittest.TestCase):
    """Test best practice checking."""

    def setUp(self):
        self.config = ConfigManager()
        self.checker = BestPracticeChecker(self.config)

    def test_bare_except(self):
        """Test detection of bare except clauses."""
        code = """try:
    x = 1 / 0
except:
    pass
"""
        lines = code.split("\n")
        result = self.checker.check(code, lines, "python")
        self.assertTrue(any("bare" in i["message"].lower() or "except" in i["message"].lower() for i in result["issues"]))

    def test_well_documented_code(self):
        """Test that well-documented code gets a good score."""
        code = '''"""Module docstring."""

def add(a, b):
    """Add two numbers."""
    return a + b
'''
        lines = code.split("\n")
        result = self.checker.check(code, lines, "python")
        self.assertGreater(result["score"], 80.0)


class TestFileScanner(unittest.TestCase):
    """Test file scanning."""

    def setUp(self):
        self.config = ConfigManager()
        self.scanner = FileScanner(self.config)

    def test_collect_python_files(self):
        """Test collecting Python files."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            (Path(tmpdir) / "test.py").write_text("print('hello')")
            (Path(tmpdir) / "test.js").write_text("console.log('hello')")
            (Path(tmpdir) / "test.txt").write_text("hello")
            (Path(tmpdir) / "README.md").write_text("# Test")

            files = self.scanner.collect_files(Path(tmpdir))
            self.assertEqual(len(files), 2)  # .py and .js

    def test_exclude_dirs(self):
        """Test directory exclusion."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "test.py").write_text("print('hello')")
            node_modules = Path(tmpdir) / "node_modules"
            node_modules.mkdir()
            (node_modules / "lib.js").write_text("console.log('hello')")

            files = self.scanner.collect_files(Path(tmpdir))
            self.assertEqual(len(files), 1)


class TestCodeAnalyzer(unittest.TestCase):
    """Test the main analyzer."""

    def setUp(self):
        self.config = ConfigManager()
        self.analyzer = CodeAnalyzer(self.config)

    def test_analyze_single_file(self):
        """Test analyzing a single file."""
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False) as f:
            f.write('def hello():\n    print("Hello")\n')
            temp_path = f.name

        try:
            result = self.analyzer.scan(temp_path, analysis_type="all")
            self.assertEqual(result.total_files_scanned, 1)
            self.assertGreater(result.project_score, 0)
        finally:
            os.unlink(temp_path)

    def test_analyze_directory(self):
        """Test analyzing a directory."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "a.py").write_text("x = 1")
            (Path(tmpdir) / "b.py").write_text("y = 2")

            result = self.analyzer.scan(tmpdir, analysis_type="all")
            self.assertEqual(result.total_files_scanned, 2)

    def test_nonexistent_path(self):
        """Test handling of nonexistent paths."""
        result = self.analyzer.scan("/nonexistent/path", analysis_type="all")
        self.assertEqual(result.total_files_scanned, 0)


if __name__ == "__main__":
    unittest.main()
