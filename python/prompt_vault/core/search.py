"""
Prompt Vault - Fuzzy Search

Search prompts by keyword or tag with fuzzy matching.
"""

from thefuzz import fuzz
from typing import Optional


def search_prompts(
    prompts: list,
    query: Optional[str] = None,
    tags: list = None,
    limit: int = 10,
) -> list:
    """
    Search prompts with fuzzy matching.

    Args:
        prompts: List of prompt dictionaries
        query: Search query (optional)
        tags: Filter by tags (optional)
        limit: Maximum results to return

    Returns:
        List of matching prompts with scores
    """
    if not prompts:
        return []

    results = []
    tags = tags or []

    for prompt in prompts:
        # Filter by tags first
        if tags:
            prompt_tags = prompt.get("tags", [])
            if not any(tag in prompt_tags for tag in tags):
                continue

        # Calculate search score
        score = 0.0

        if query:
            name = prompt.get("name", "")
            content = prompt.get("content", "")
            prompt_tags = prompt.get("tags", [])

            # Name match (highest weight)
            name_score = fuzz.partial_ratio(query.lower(), name.lower())
            score += name_score * 0.5

            # Content match
            content_score = fuzz.partial_ratio(query.lower(), content.lower())
            score += content_score * 0.3

            # Tag match
            if prompt_tags:
                tag_score = max(
                    (fuzz.ratio(query.lower(), tag.lower()) for tag in prompt_tags),
                    default=0,
                )
                score += tag_score * 0.2
        else:
            # No query, just tag filter - give full score
            score = 100.0

        # Only include results above threshold (50%)
        if score >= 50:
            results.append({"prompt": prompt, "score": score})

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:limit]
