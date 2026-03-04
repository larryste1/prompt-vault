"""
Prompt Vault - Core Vault Operations

Handles CRUD operations for prompts with SQLite storage.
"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class Vault:
    """Core vault operations for prompt storage."""

    def __init__(self, data_dir: Optional[str] = None):
        """Initialize vault with data directory."""
        if data_dir is None:
            data_dir = os.environ.get("PROMPT_VAULT_DATA")
            if not data_dir:
                data_dir = Path.home() / ".prompt_vault"

        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = self.data_dir / "prompts.db"
        self._init_db()

    def _init_db(self):
        """Initialize SQLite database with schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Prompts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                content TEXT NOT NULL,
                tags TEXT DEFAULT '[]',
                version INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id INTEGER NOT NULL,
                version INTEGER NOT NULL,
                content TEXT NOT NULL,
                message TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
            )
        """)

        # Create index for faster searches
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_prompts_name ON prompts(name)
        """)

        conn.commit()
        conn.close()

    def create(
        self,
        name: str,
        content: str,
        tags: list = None,
        message: str = "Initial version",
        force: bool = False,
    ) -> dict:
        """Create a new prompt or update existing."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            now = datetime.utcnow().isoformat()

            tags = tags or []
            tags_json = json.dumps(tags)

            # Check if exists
            cursor.execute("SELECT id, version FROM prompts WHERE name = ?", (name,))
            existing = cursor.fetchone()

            if existing:
                if not force:
                    return {"success": False, "error": f"Prompt '{name}' already exists"}

                # Update existing
                prompt_id = existing[0]
                version = existing[1] + 1

                cursor.execute(
                    """
                    UPDATE prompts
                    SET content = ?, tags = ?, version = ?, updated_at = ?
                    WHERE id = ?
                """,
                    (content, tags_json, version, now, prompt_id),
                )

                # Save version
                cursor.execute(
                    """
                    INSERT INTO versions (prompt_id, version, content, message, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (prompt_id, version, content, message, now),
                )

            else:
                # Insert new
                cursor.execute(
                    """
                    INSERT INTO prompts (name, content, tags, version, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                    (name, content, tags_json, 1, now, now),
                )

                prompt_id = cursor.lastrowid

                # Save initial version
                cursor.execute(
                    """
                    INSERT INTO versions (prompt_id, version, content, message, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (prompt_id, 1, content, message, now),
                )

            conn.commit()
            conn.close()

            return {"success": True, "prompt_id": prompt_id}

        except sqlite3.IntegrityError as e:
            return {"success": False, "error": f"Database error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Error: {str(e)}"}

    def get(self, name: str, version: Optional[int] = None) -> dict:
        """Get a prompt by name, optionally a specific version."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            if version:
                # Get specific version
                cursor.execute(
                    """
                    SELECT v.content, v.version, v.message, v.created_at
                    FROM versions v
                    JOIN prompts p ON v.prompt_id = p.id
                    WHERE p.name = ? AND v.version = ?
                """,
                    (name, version),
                )
                row = cursor.fetchone()

                if not row:
                    conn.close()
                    return {"success": False, "error": f"Version {version} not found for '{name}'"}

                prompt = {
                    "name": name,
                    "content": row[0],
                    "version": row[1],
                    "message": row[2],
                    "created_at": row[3],
                }
            else:
                # Get current version
                cursor.execute(
                    "SELECT name, content, tags, version, created_at, updated_at FROM prompts WHERE name = ?",
                    (name,),
                )
                row = cursor.fetchone()

                if not row:
                    conn.close()
                    return {"success": False, "error": f"Prompt '{name}' not found"}

                prompt = {
                    "name": row[0],
                    "content": row[1],
                    "tags": json.loads(row[2]),
                    "version": row[3],
                    "created_at": row[4],
                    "updated_at": row[5],
                }

            conn.close()
            return {"success": True, "prompt": prompt}

        except Exception as e:
            return {"success": False, "error": f"Error: {str(e)}"}

    def delete(self, name: str) -> dict:
        """Delete a prompt."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("DELETE FROM prompts WHERE name = ?", (name,))

            if cursor.rowcount == 0:
                conn.close()
                return {"success": False, "error": f"Prompt '{name}' not found"}

            conn.commit()
            conn.close()

            return {"success": True}

        except Exception as e:
            return {"success": False, "error": f"Error: {str(e)}"}

    def list_all(self) -> dict:
        """List all prompts."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT name, content, tags, version, created_at, updated_at
                FROM prompts
                ORDER BY updated_at DESC
            """
            )

            prompts = []
            for row in cursor.fetchall():
                prompts.append(
                    {
                        "name": row[0],
                        "content": row[1],
                        "tags": json.loads(row[2]),
                        "version": row[3],
                        "created_at": row[4],
                        "updated_at": row[5],
                    }
                )

            conn.close()
            return {"success": True, "prompts": prompts}

        except Exception as e:
            return {"success": False, "error": f"Error: {str(e)}", "prompts": []}
