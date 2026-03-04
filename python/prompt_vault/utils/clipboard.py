"""
Prompt Vault - Clipboard Utilities

Cross-platform clipboard support.
"""

import subprocess
import sys
from typing import Optional


def copy_to_clipboard(text: str) -> bool:
    """
    Copy text to clipboard.

    Works on macOS, Linux, and Windows.
    """
    try:
        # Try pyperclip first (most reliable)
        import pyperclip

        pyperclip.copy(text)
        return True

    except ImportError:
        pass
    except Exception:
        pass

    # Fallback to platform-specific commands
    platform = sys.platform

    try:
        if platform == "darwin":
            # macOS
            proc = subprocess.Popen(
                ["pbcopy"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.communicate(text.encode("utf-8"))
            return proc.returncode == 0

        elif platform == "win32":
            # Windows
            proc = subprocess.Popen(
                ["clip"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.communicate(text.encode("utf-8"))
            return proc.returncode == 0

        else:
            # Linux - try xclip, then xsel
            for cmd in [["xclip", "-selection", "clipboard"], ["xsel", "--clipboard"]]:
                try:
                    proc = subprocess.Popen(
                        cmd,
                        stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    proc.communicate(text.encode("utf-8"))
                    if proc.returncode == 0:
                        return True
                except FileNotFoundError:
                    continue

            return False

    except Exception:
        return False


def get_from_clipboard() -> Optional[str]:
    """
    Get text from clipboard.

    Returns None if clipboard is empty or error occurs.
    """
    try:
        # Try pyperclip first
        import pyperclip

        return pyperclip.paste()

    except ImportError:
        pass
    except Exception:
        pass

    # Fallback to platform-specific commands
    platform = sys.platform

    try:
        if platform == "darwin":
            # macOS
            result = subprocess.run(
                ["pbpaste"],
                capture_output=True,
                text=True,
            )
            return result.stdout if result.returncode == 0 else None

        elif platform == "win32":
            # Windows - PowerShell
            result = subprocess.run(
                ["powershell", "-command", "Get-Clipboard"],
                capture_output=True,
                text=True,
            )
            return result.stdout if result.returncode == 0 else None

        else:
            # Linux - try xclip, then xsel
            for cmd in [["xclip", "-selection", "clipboard", "-o"], ["xsel", "--clipboard", "--output"]]:
                try:
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                    )
                    if result.returncode == 0:
                        return result.stdout
                except FileNotFoundError:
                    continue

            return None

    except Exception:
        return None
