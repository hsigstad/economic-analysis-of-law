"""
Sentence segmentation for student answers.

Splits text into sentences and returns a list of {"id": "s1", "text": "..."} dicts.
Uses nltk.sent_tokenize when available; falls back to a regex-based splitter.
"""

from __future__ import annotations

import re
from typing import List, Dict

try:
    import nltk
    from nltk.tokenize import sent_tokenize as _nltk_sent_tokenize

    # Ensure punkt data is available (try both punkt_tab and punkt for
    # compatibility across nltk versions)
    try:
        nltk.data.find("tokenizers/punkt_tab")
    except (LookupError, OSError):
        try:
            nltk.data.find("tokenizers/punkt")
        except (LookupError, OSError):
            nltk.download("punkt", quiet=True)

    _HAS_NLTK = True
except (ImportError, OSError):
    _HAS_NLTK = False

# Regex fallback: split on sentence-ending punctuation followed by whitespace
# and an uppercase letter, or on list markers.
_SENT_RE = re.compile(
    r"(?<=[.!?])\s+(?=[A-Z])"  # period/excl/question + space + uppercase
)
_LIST_RE = re.compile(
    r"\n\s*(?:[-\u2022]\s|[0-9]+[.)]\s)"  # bullet or numbered list items
)


def _regex_split(text: str) -> List[str]:
    """Fallback sentence splitter using regex."""
    # First split on list markers
    parts: List[str] = []
    last = 0
    for m in _LIST_RE.finditer(text):
        if last < m.start():
            parts.append(text[last : m.start()])
        last = m.start()
    if last < len(text):
        parts.append(text[last:])

    # Then split each part on sentence boundaries
    sentences: List[str] = []
    for part in parts:
        sub = _SENT_RE.split(part.strip())
        sentences.extend(s.strip() for s in sub if s.strip())
    return sentences


def split_sentences(text: str) -> List[Dict[str, str]]:
    """Split text into sentences, return [{"id": "s1", "text": "..."}].

    Strategy:
      1. Try nltk.sent_tokenize (punkt tokenizer).
      2. Fall back to regex-based splitting on .!? + uppercase.
      3. Handle bullet/numbered lists by splitting on list markers.
    """
    text = text.strip()
    if not text:
        return []

    if _HAS_NLTK:
        raw = _nltk_sent_tokenize(text)
    else:
        raw = _regex_split(text)

    # Filter out empty strings and assign IDs
    sentences = [s.strip() for s in raw if s.strip()]
    return [{"id": f"s{i + 1}", "text": s} for i, s in enumerate(sentences)]


def format_sentence_list(sentences: List[Dict[str, str]]) -> str:
    """Format sentences as a numbered list for the API user message.

    Example output:
        [s1] The court held that ...
        [s2] This implies ...
    """
    return "\n".join(f"[{s['id']}] {s['text']}" for s in sentences)
