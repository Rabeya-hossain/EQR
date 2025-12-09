# eqr/utils.py

import json
import re
import sqlglot


# ---------------------------------------------------------
# 1. Pretty JSON Printer
# ---------------------------------------------------------
def pretty_json(obj):
    """Pretty-print any JSON-like dictionary."""
    return json.dumps(obj, indent=2)


# ---------------------------------------------------------
# 2. Safety wrapper for SQL parsing (robust error handling)
# ---------------------------------------------------------
def safe_parse(sql_string):
    """
    Safe wrapper around sqlglot parsing.
    Returns AST or None.
    """
    try:
        return sqlglot.parse_one(sql_string)
    except Exception:
        return None


# ---------------------------------------------------------
# 3. Normalize SQL text (clean whitespace/newlines)
# ---------------------------------------------------------
def normalize_sql(sql_string):
    """
    Strip useless whitespace and normalize spacing.
    """
    sql = sql_string.replace("\n", " ").strip()
    sql = re.sub(r"\s+", " ", sql)
    return sql


# ---------------------------------------------------------
# 4. Safe lower-cased keyword operation
# ---------------------------------------------------------
def safe_lower(text):
    if isinstance(text, str):
        return text.lower()
    return text


# ---------------------------------------------------------
# 5. Simple keyword match (used for semantic alignment)
# ---------------------------------------------------------
def keyword_match_score(candidate_sql, narrative_text):
    """
    Score how many keywords in candidate_sql appear in LLM narrative.
    """
    candidate_words = set(candidate_sql.lower().split())
    narrative_words = set(narrative_text.lower().split())
    return len(candidate_words.intersection(narrative_words))


# ---------------------------------------------------------
# 6. Frequency normalizer
# ---------------------------------------------------------
def normalize_frequency(count, max_count):
    """
    Normalizes a frequency to [0,1].
    """
    if max_count == 0:
        return 0
    return count / max_count


# ---------------------------------------------------------
# 7. Cache decorator for expensive operations (optional)
# ---------------------------------------------------------
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_canonical(sql_string):
    """
    Useful when canonicalizing many similar queries repeatedly.
    """
    return normalize_sql(sql_string)


# ---------------------------------------------------------
# 8. Build safe prompt (escape JSON)
# ---------------------------------------------------------
def safe_for_prompt(text):
    """Escapes braces and problematic characters for LLM prompts."""
    return text.replace("{", "{{").replace("}", "}}")


# ---------------------------------------------------------
# 9. Small AST validators (optional helpers)
# ---------------------------------------------------------
def has_where(ast):
    """Return True if AST contains a WHERE clause."""
    return ast.find("Where") is not None

def has_groupby(ast):
    return ast.find("Group") is not None

def has_limit(ast):
    return ast.find("Limit") is not None


# ---------------------------------------------------------
# 10. Utility for merging evidence lists
# ---------------------------------------------------------
def merge_evidence(*items):
    """
    Merge multiple evidence strings, removing None or duplicates.
    """
    cleaned = [i for i in items if i and i.strip()]
    unique = list(dict.fromkeys(cleaned))
    return "\n".join(unique)
