"""
Prompt Vault - Configuration

Handle TOML/YAML configuration files.
"""

import os
import json
from pathlib import Path
from typing import Optional, Any

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class Config:
    """Configuration manager for Prompt Vault."""

    DEFAULT_CONFIG = {
        "data_dir": "~/.prompt_vault",
        "default_tags": [],
        "auto_copy": True,
        "auto_version": True,
        "search_limit": 10,
        "list_limit": 50,
    }

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration."""
        if config_path is None:
            config_path = os.environ.get(
                "PROMPT_VAULT_CONFIG",
                Path.home() / ".prompt_vault" / "config.toml",
            )

        self.config_path = Path(config_path)
        self.config = self.DEFAULT_CONFIG.copy()
        self._load()

    def _load(self):
        """Load configuration from file."""
        if not self.config_path.exists():
            return

        try:
            content = self.config_path.read_text()

            if self.config_path.suffix == ".toml" and tomllib:
                loaded = tomllib.loads(content)
                self.config.update(loaded)
            elif self.config_path.suffix in (".yaml", ".yml") and YAML_AVAILABLE:
                loaded = yaml.safe_load(content)
                self.config.update(loaded or {})
            elif self.config_path.suffix == ".json":
                loaded = json.loads(content)
                self.config.update(loaded)

        except Exception:
            pass  # Use defaults on error

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
        self._save()

    def _save(self):
        """Save configuration to file."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)

            if self.config_path.suffix == ".toml":
                # Simple TOML writer
                lines = []
                for key, value in self.config.items():
                    if isinstance(value, str):
                        lines.append(f'{key} = "{value}"')
                    elif isinstance(value, bool):
                        lines.append(f"{key} = {str(value).lower()}")
                    elif isinstance(value, list):
                        items = ", ".join(f'"{v}"' for v in value)
                        lines.append(f"{key} = [{items}]")
                    else:
                        lines.append(f"{key} = {value}")
                self.config_path.write_text("\n".join(lines))
            elif self.config_path.suffix in (".yaml", ".yml") and YAML_AVAILABLE:
                with open(self.config_path, "w") as f:
                    yaml.dump(self.config, f, default_flow_style=False)
            elif self.config_path.suffix == ".json":
                with open(self.config_path, "w") as f:
                    json.dump(self.config, f, indent=2)

        except Exception:
            pass  # Silent fail on save
