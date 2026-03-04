"""
Prompt Vault - Version Management

Git-based versioning for prompts.
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

try:
    import git
    GIT_AVAILABLE = True
except ImportError:
    GIT_AVAILABLE = False


class VersionManager:
    """Manage prompt versions with Git."""

    def __init__(self, data_dir: Path):
        """Initialize version manager."""
        self.data_dir = Path(data_dir)
        self.versions_dir = self.data_dir / "versions"
        self.versions_dir.mkdir(exist_ok=True)

        # Initialize git repo if available
        self.repo = None
        if GIT_AVAILABLE:
            try:
                git_path = self.data_dir / ".git"
                if git_path.exists():
                    self.repo = git.Repo(self.data_dir)
                else:
                    self.repo = git.Repo.init(self.data_dir)
            except Exception:
                self.repo = None

    def save_version(self, name: str, content: str, message: str = "") -> dict:
        """Save a new version of a prompt."""
        try:
            version_file = self.versions_dir / f"{name}.json"
            now = datetime.utcnow().isoformat()

            # Load existing versions
            versions = []
            if version_file.exists():
                with open(version_file, "r") as f:
                    data = json.load(f)
                    versions = data.get("versions", [])

            # Get next version number
            next_version = len(versions) + 1

            # Add new version
            versions.append({
                "version": next_version,
                "content": content,
                "message": message or f"Version {next_version}",
                "timestamp": now,
            })

            # Save
            with open(version_file, "w") as f:
                json.dump({"name": name, "versions": versions}, f, indent=2)

            # Commit if git available
            if self.repo:
                self.repo.index.add([str(version_file)])
                self.repo.index.commit(f"Update {name} to v{next_version}: {message}")

            return {"success": True, "version": next_version}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_history(self, name: str) -> list:
        """Get version history for a prompt."""
        try:
            version_file = self.versions_dir / f"{name}.json"

            if not version_file.exists():
                return []

            with open(version_file, "r") as f:
                data = json.load(f)
                return data.get("versions", [])

        except Exception:
            return []

    def get_version(self, name: str, version: int) -> Optional[dict]:
        """Get specific version of a prompt."""
        history = self.get_history(name)

        for v in history:
            if v["version"] == version:
                return v

        return None

    def revert(self, name: str, version: int) -> dict:
        """Revert to a specific version."""
        try:
            version_data = self.get_version(name, version)

            if not version_data:
                return {"success": False, "error": f"Version {version} not found"}

            # Save as new version
            result = self.save_version(
                name,
                version_data["content"],
                f"Reverted to version {version}",
            )

            return result

        except Exception as e:
            return {"success": False, "error": str(e)}

    def diff(self, name: str, version1: int, version2: int) -> str:
        """Get diff between two versions."""
        try:
            v1 = self.get_version(name, version1)
            v2 = self.get_version(name, version2)

            if not v1 or not v2:
                return "Version not found"

            # Simple line-by-line diff
            lines1 = v1["content"].splitlines()
            lines2 = v2["content"].splitlines()

            diff_lines = []
            diff_lines.append(f"--- Version {version1}")
            diff_lines.append(f"+++ Version {version2}")
            diff_lines.append("")

            max_lines = max(len(lines1), len(lines2))
            for i in range(max_lines):
                line1 = lines1[i] if i < len(lines1) else ""
                line2 = lines2[i] if i < len(lines2) else ""

                if line1 != line2:
                    if line1:
                        diff_lines.append(f"- {line1}")
                    if line2:
                        diff_lines.append(f"+ {line2}")

            return "\n".join(diff_lines)

        except Exception as e:
            return f"Error: {str(e)}"
