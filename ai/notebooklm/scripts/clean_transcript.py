#!/usr/bin/env python3
"""
Clean and smooth lecture transcript text with deterministic rules.

Input: Parsed segments from parse_transcript.py
Output: Cleaned segments with light, rule-based smoothing

Cleaning includes:
- Fix common Whisper errors (Norwegian words, technical terms)
- Remove filler words ("sort of like", "kind of", "um")
- Tidy spacing and punctuation

The heavier "light editing" (folding in class questions, dropping private
chatter, joining fragments by meaning) is done when hand-authoring the published
transcript, not here. These helpers — FILLER_PATTERNS in particular — are a
reference for that work.
"""

import re
from dataclasses import dataclass

from parse_transcript import Segment, seconds_to_timestamp


# Common Whisper transcription errors and corrections
TRANSCRIPTION_FIXES = {
    # Norwegian terms that might be mistranscribed
    r'\bsamfunns[øo]konomi\b': 'samfunnsøkonomi',
    r'\bretss?[øo]konomi\b': 'rettsøkonomi',
    r'\bgodkjent\b': 'godkjent',
    r'\bikke godkjent\b': 'ikke godkjent',
    # Common mishearings
    r'\blaw and economic\b': 'law and economics',
    r'\btort law\b': 'tort law',
    r'\bPar[ea]to\b': 'Pareto',
    r'\bCoase\b': 'Coase',
    r'\bNash\b': 'Nash',
    r'\bKaldor[\s-]?Hicks\b': 'Kaldor-Hicks',
}

# Filler words and phrases to remove
FILLER_PATTERNS = [
    r'\b(um+|uh+|er+|ah+)\b',
    r'\b(you know)\b',
    r'\b(I mean)\b',
    r'\b(basically)\b(?=.*\b(basically)\b)',  # Remove duplicate "basically"
    r'\b(like)\b(?=\s+\b(like)\b)',  # Remove duplicate "like"
]


@dataclass
class CleanedSegment:
    """A cleaned transcript segment."""
    original: Segment
    cleaned_text: str

    @property
    def timestamp(self) -> str:
        return seconds_to_timestamp(self.original.start_seconds)


def apply_basic_fixes(text: str) -> str:
    """Apply deterministic fixes to text."""
    # Apply transcription fixes
    for pattern, replacement in TRANSCRIPTION_FIXES.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Remove obvious fillers (be conservative)
    for pattern in FILLER_PATTERNS:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Clean up multiple spaces
    text = re.sub(r'\s+', ' ', text)

    # Fix spacing around punctuation
    text = re.sub(r'\s+([.,!?])', r'\1', text)
    text = re.sub(r'([.,!?])(?=[A-Za-z])', r'\1 ', text)

    return text.strip()


def clean_basic(segments: list[Segment]) -> list[CleanedSegment]:
    """Clean segments using only deterministic rules."""
    return [
        CleanedSegment(original=seg, cleaned_text=apply_basic_fixes(seg.text))
        for seg in segments
    ]


def clean_transcript(segments: list[Segment]) -> list[CleanedSegment]:
    """Clean transcript segments with deterministic rules."""
    return clean_basic(segments)


if __name__ == '__main__':
    import sys
    from parse_transcript import parse_transcript, join_fragmented_sentences

    if len(sys.argv) < 2:
        print("Usage: python clean_transcript.py <transcript.txt>")
        sys.exit(1)

    file_path = sys.argv[1]

    print(f"Parsing {file_path}...")
    segments = parse_transcript(file_path)
    segments = join_fragmented_sentences(segments)

    print(f"Cleaning {len(segments)} segments...")
    cleaned = clean_transcript(segments)

    print("\n--- First 3 cleaned segments ---\n")
    for seg in cleaned[:3]:
        print(f"[{seg.timestamp}]")
        print(f"Original: {seg.original.text[:200]}...")
        print(f"Cleaned:  {seg.cleaned_text[:200]}...")
        print()
