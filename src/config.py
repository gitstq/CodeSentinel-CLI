#!/usr/bin/env python3
"""
Configuration Manager - CodeSentinel-CLI

Manages user configuration with sensible defaults.
Configuration file: ~/.codesentinel/config.json
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


DEFAULT_CONFIG = {
    "analysis": {
        "max_file_size_kb": 500,
        "max_line_length": 120,
        "max_function_length": 50,
        "max_cyclomatic_complexity": 10,
        "max_nesting_depth": 4,
        "max_function_params": 5,
        "max_class_methods": 20,
        "min_docstring_coverage": 0.6,
    },
    "scoring": {
        "complexity_weight": 0.25,
        "security_weight": 0.30,
        "ai_detect_weight": 0.15,
        "smell_weight": 0.15,
        "practice_weight": 0.15,
    },
    "security": {
        "check_hardcoded_secrets": True,
        "check_sql_injection": True,
        "check_insecure_functions": True,
        "check_eval_usage": True,
        "check_debug_code": True,
    },
    "ai_detection": {
        "check_boilerplate_comments": True,
        "check_template_patterns": True,
        "check_over_documentation": True,
        "check_uniform_structure": True,
    },
    "general": {
        "exclude_dirs": [
            "node_modules", ".git", "__pycache__", ".venv", "venv",
            "env", ".env", "dist", "build", ".next", ".nuxt", "target",
        ],
        "exclude_extensions": [
            ".min.js", ".min.css", ".map", ".lock", ".log",
            ".pyc", ".pyo", ".class", ".o", ".so", ".dll",
        ],
        "supported_extensions": [
            ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go",
            ".rs", ".rb", ".php", ".c", ".cpp", ".h", ".hpp",
            ".cs", ".swift", ".kt", ".scala", ".lua", ".r",
            ".sh", ".bash", ".zsh", ".ps1",
        ],
    },
}


class ConfigManager:
    """Manages CodeSentinel configuration."""

    def __init__(self, config_path: Optional[str] = None):
        self._config_dir = Path.home() / ".codesentinel"
        self._config_path = Path(config_path) if config_path else self._config_dir / "config.json"
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file, falling back to defaults."""
        if self._config_path.exists():
            try:
                with open(self._config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                return self._merge_config(DEFAULT_CONFIG, user_config)
            except (json.JSONDecodeError, IOError):
                return self._deep_copy(DEFAULT_CONFIG)
        return self._deep_copy(DEFAULT_CONFIG)

    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        """Deep merge user config into default config."""
        result = self._deep_copy(default)
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    @staticmethod
    def _deep_copy(obj):
        """Create a deep copy of an object using json serialization."""
        return json.loads(json.dumps(obj))

    def get(self, key_path: str, default: Any = None) -> Any:
        """Get a config value by dot-separated key path."""
        keys = key_path.split(".")
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

    def set(self, key_path: str, value: Any):
        """Set a config value by dot-separated key path."""
        keys = key_path.split(".")
        config = self._config
        for key in keys[:-1]:
            if key not in config or not isinstance(config[key], dict):
                config[key] = {}
            config = config[key]
        config[keys[-1]] = value
        self._save_config()

    def _save_config(self):
        """Save current configuration to file."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    def reset(self):
        """Reset configuration to defaults."""
        self._config = self._deep_copy(DEFAULT_CONFIG)
        self._save_config()

    def show(self):
        """Display current configuration."""
        print("╔══════════════════════════════════════════════╗")
        print("║   🛡️ CodeSentinel Configuration              ║")
        print("╚══════════════════════════════════════════════╝")
        print()
        self._print_section("Analysis Thresholds", self._config["analysis"])
        self._print_section("Scoring Weights", self._config["scoring"])
        self._print_section("Security Checks", self._config["security"])
        self._print_section("AI Detection", self._config["ai_detection"])
        print(f"📁 Config file: {self._config_path}")

    def _print_section(self, title: str, data: Dict):
        """Print a configuration section."""
        print(f"  📋 {title}:")
        for key, value in data.items():
            if isinstance(value, float):
                print(f"     {key}: {value:.2f}")
            elif isinstance(value, bool):
                status = "✅" if value else "❌"
                print(f"     {key}: {status}")
            elif isinstance(value, list) and len(value) > 3:
                print(f"     {key}: [{', '.join(str(v) for v in value[:3])}, ...]")
            else:
                print(f"     {key}: {value}")
        print()

    @property
    def config(self) -> Dict[str, Any]:
        """Return the full configuration dictionary."""
        return self._config
