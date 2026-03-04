# Prompt Vault CLI - MVP Specification

**Version:** 0.1.0  
**Status:** Ready to build

---

## Core Functionality

Save, tag, search, and version your best prompts with a unified CLI.

---

## CLI Commands

### `vault create`
```bash
# Interactive creation
vault create --name "super-prompt"
vault create --name "code-review" --tags "code,review,analysis"

# From file
vault create --name "imported" --file ./prompt.txt

# From stdin
cat prompt.txt | vault create --name "stdin-prompt"
```

### `vault get`
```bash
# Get prompt (copies to clipboard)
vault get "super-prompt"
vault get "super-prompt" --no-copy  # Just display

# Get with metadata
vault get "super-prompt" --verbose

# Get specific version
vault get "super-prompt" --version 3
```

### `vault search`
```bash
# Fuzzy search
vault search "code analysis"
vault search "code" --tags "review"
vault search --tag "python"
```

### `vault list`
```bash
# List all prompts
vault list
vault list --tags  # Show tags column
vault list --limit 20
```

### `vault tags`
```bash
# List all tags
vault tags
vault tags --count  # Show usage count
```

### `vault version`
```bash
# View version history
vault version "super-prompt"
vault version "super-prompt" --diff 2  # Show diff with version 2

# Revert to version
vault version "super-prompt" --revert 3
```

### `vault export` / `vault import`
```bash
# Export all prompts
vault export --output ./backup.yaml
vault export --format json --output ./backup.json

# Import prompts
vault import ./backup.yaml
vault import ./backup.json --merge  # Don't overwrite existing
```

### `vault delete`
```bash
vault delete "old-prompt"
vault delete "old-prompt" --confirm
```

---

## Data Model

### Prompt Entry
```yaml
name: "super-prompt"
content: "You are an expert code analyzer..."
tags: ["code", "analysis", "python"]
created_at: "2026-02-27T10:00:00Z"
updated_at: "2026-02-27T15:30:00Z"
version: 5
versions:
  - version: 1
    content: "..."
    timestamp: "2026-02-27T10:00:00Z"
    message: "Initial version"
  - version: 2
    content: "..."
    timestamp: "2026-02-27T11:00:00Z"
    message: "Added error handling"
```

---

## Architecture

```
prompt_vault/
├── docker-compose.yml
├── Dockerfile.python
├── Dockerfile.go
├── README.md
├── MVP_SPEC.md
│
├── python/                      # Python implementation
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── vault_cli.py            # Main CLI entry
│   ├── core/
│   │   ├── vault.py            # CRUD operations
│   │   ├── search.py           # Fuzzy search
│   │   ├── versioning.py       # Git versioning
│   │   └── config.py           # Config handling
│   ├── utils/
│   │   ├── clipboard.py        # Cross-platform clipboard
│   │   └── output.py           # Rich formatting
│   └── tests/
│       └── test_vault.py
│
├── go/                          # Go implementation
│   ├── go.mod
│   ├── main.go                 # Main CLI entry
│   ├── cmd/
│   │   ├── create.go
│   │   ├── get.go
│   │   ├── search.go
│   │   ├── list.go
│   │   ├── tags.go
│   │   ├── version.go
│   │   ├── export.go
│   │   └── import.go
│   ├── internal/
│   │   ├── vault/
│   │   │   ├── vault.go
│   │   │   ├── search.go
│   │   │   └── versioning.go
│   │   ├── config/
│   │   │   └── config.go
│   │   └── clipboard/
│   │       └── clipboard.go
│   └── tests/
│       └── vault_test.go
│
└── data/                        # Shared data directory
    ├── prompts.db              # SQLite database
    ├── prompts.yaml            # YAML storage (alternative)
    └── .git                    # Version history
```

---

## Tech Stack

### Python Version
- **CLI:** Typer
- **Output:** Rich
- **Database:** SQLite (sqlite3)
- **Config:** PyYAML or tomli
- **Search:** thefuzz (fuzzy matching)
- **Clipboard:** pyperclip
- **Versioning:** GitPython

### Go Version
- **CLI:** cobra
- **Output:** tview / bubbletea
- **Database:** SQLite (modernc.org/sqlite - pure Go)
- **Config:** BurntSushi/toml
- **Search:** agext/levenshtein
- **Clipboard:** atotto/clipboard
- **Versioning:** go-git

### Docker
- Multi-stage builds for both Python and Go
- Volume mount for data persistence
- Pre-configured environment

---

## Success Criteria

- [ ] Store 100+ prompts without performance issues
- [ ] Search returns results in <100ms
- [ ] Clipboard works on macOS, Linux, Windows
- [ ] Version history preserved across exports
- [ ] Both Python and Go versions pass same test suite
- [ ] Docker images build and run correctly

---

## Implementation Order

1. **Day 1:** Python core (create, get, list) + SQLite + config
2. **Day 2:** Python search + clipboard + versioning
3. **Day 3:** Go core (create, get, list) + SQLite
4. **Day 4:** Go search + clipboard + versioning
5. **Day 5:** Docker + tests + documentation
