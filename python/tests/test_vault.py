"""
Tests for Prompt Vault
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path

from core.vault import Vault
from core.search import search_prompts


class TestVault:
    """Test vault operations."""

    def setup_method(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.vault = Vault(self.test_dir)

    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir)

    def test_create_prompt(self):
        """Test creating a prompt."""
        result = self.vault.create("test-prompt", "Test content", ["test", "demo"])
        assert result["success"] is True
        assert "prompt_id" in result

    def test_create_duplicate(self):
        """Test creating duplicate prompt fails."""
        self.vault.create("test-prompt", "Test content", ["test"])
        result = self.vault.create("test-prompt", "Another content", ["test"])
        assert result["success"] is False
        assert "already exists" in result["error"]

    def test_get_prompt(self):
        """Test getting a prompt."""
        self.vault.create("test-prompt", "Test content", ["test", "demo"])
        result = self.vault.get("test-prompt")
        assert result["success"] is True
        assert result["prompt"]["name"] == "test-prompt"
        assert result["prompt"]["content"] == "Test content"
        assert "test" in result["prompt"]["tags"]

    def test_get_nonexistent(self):
        """Test getting nonexistent prompt."""
        result = self.vault.get("nonexistent")
        assert result["success"] is False
        assert "not found" in result["error"]

    def test_delete_prompt(self):
        """Test deleting a prompt."""
        self.vault.create("test-prompt", "Test content", ["test"])
        result = self.vault.delete("test-prompt")
        assert result["success"] is True

        # Verify deleted
        result = self.vault.get("test-prompt")
        assert result["success"] is False

    def test_list_prompts(self):
        """Test listing prompts."""
        self.vault.create("prompt-1", "Content 1", ["tag1"])
        self.vault.create("prompt-2", "Content 2", ["tag2"])
        result = self.vault.list_all()
        assert result["success"] is True
        assert len(result["prompts"]) == 2

    def test_version_increment(self):
        """Test version increments on update."""
        self.vault.create("test-prompt", "Version 1", ["test"], force=True)
        self.vault.create("test-prompt", "Version 2", ["test"], force=True)
        result = self.vault.get("test-prompt")
        assert result["prompt"]["version"] == 2


class TestSearch:
    """Test search functionality."""

    def test_search_by_name(self):
        """Test searching by name."""
        prompts = [
            {"name": "code-review", "content": "Review code", "tags": ["code"]},
            {"name": "writing-help", "content": "Help write", "tags": ["writing"]},
        ]
        results = search_prompts(prompts, "code")
        assert len(results) > 0
        assert results[0]["prompt"]["name"] == "code-review"

    def test_search_by_tag(self):
        """Test searching by tag."""
        prompts = [
            {"name": "prompt-1", "content": "Content", "tags": ["code", "python"]},
            {"name": "prompt-2", "content": "Content", "tags": ["writing"]},
        ]
        results = search_prompts(prompts, None, ["python"])
        assert len(results) == 1
        assert results[0]["prompt"]["name"] == "prompt-1"

    def test_search_no_results(self):
        """Test search with no results."""
        prompts = [
            {"name": "prompt-1", "content": "Content", "tags": ["code"]},
        ]
        results = search_prompts(prompts, "nonexistent")
        assert len(results) == 0

    def test_search_limit(self):
        """Test search limit."""
        prompts = [
            {"name": "prompt-1", "content": "Code content", "tags": ["code"]},
            {"name": "prompt-2", "content": "Code content", "tags": ["code"]},
            {"name": "prompt-3", "content": "Code content", "tags": ["code"]},
        ]
        results = search_prompts(prompts, "code", limit=2)
        assert len(results) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
