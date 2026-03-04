"""
Prompt Vault - Save, tag, search, and version your best prompts.

A CLI tool with interactive TUI for managing AI prompts.
"""

__version__ = "0.1.0"
__author__ = "larryste1"
__email__ = "coding2013@evv.bz"

from .core.vault import Vault
from .core.search import search_prompts
from .core.versioning import VersionManager
from .core.config import Config

__all__ = [
    "Vault",
    "search_prompts",
    "VersionManager",
    "Config",
]
