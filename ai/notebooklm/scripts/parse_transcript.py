#!/usr/bin/env python3
"""
Parse SRT-style lecture transcripts into structured segments.

Input: Raw .txt file (SRT format from Whisper auto-captions)
Output: List of segments with {timestamp, text}
"""

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Segment:
    """A single transcript segment with timestamp and text."""
    segment_number: int
    start_time: str
    end_time: str
    text: str

    @property
    def start_seconds(self) -> float:
        """Convert start timestamp to seconds."""
        return timestamp_to_seconds(self.start_time)

    @property
    def end_seconds(self) -> float:
        """Convert end timestamp to seconds."""
        return timestamp_to_seconds(self.end_time)


def timestamp_to_seconds(timestamp: str) -> float:
    """Convert SRT timestamp (HH:MM:SS,mmm) to seconds."""
    # Handle both comma and period as decimal separator
    timestamp = timestamp.replace(',', '.')
    parts = timestamp.split(':')
    hours = int(parts[0])
    minutes = int(parts[1])
    seconds = float(parts[2])
    return hours * 3600 + minutes * 60 + seconds


def seconds_to_timestamp(seconds: float) -> str:
    """Convert seconds to HH:MM:SS format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def parse_transcript(file_path: str | Path) -> list[Segment]:
    """
    Parse an SRT-style transcript file into segments.

    The SRT format is:
    1
    00:00:00,000 --> 00:00:05,000
    [Text content]

    2
    00:00:05,000 --> 00:00:10,000
    [More text]
    ...
    """
    file_path = Path(file_path)
    content = file_path.read_text(encoding='utf-8')

    segments = []

    # Pattern to match SRT blocks
    # Segment number, timestamp line, then text (possibly multiline)
    pattern = re.compile(
        r'^(\d+)\s*\n'  # Segment number
        r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*\n'  # Timestamps
        r'(.*?)(?=\n\d+\s*\n\d{2}:\d{2}|\Z)',  # Text until next segment or end
        re.MULTILINE | re.DOTALL
    )

    for match in pattern.finditer(content):
        segment_num = int(match.group(1))
        start_time = match.group(2)
        end_time = match.group(3)
        text = match.group(4).strip()

        # Skip the auto-caption notice (English or Portuguese variants)
        if ('[Automatic captions' in text
                or '[Transcrição gerada automaticamente' in text
                or '[Transcrição' in text):
            continue

        # Clean up text - join lines and normalize whitespace
        text = ' '.join(text.split())

        if text:  # Only add non-empty segments
            segments.append(Segment(
                segment_number=segment_num,
                start_time=start_time,
                end_time=end_time,
                text=text
            ))

    return segments


def join_fragmented_sentences(segments: list[Segment]) -> list[Segment]:
    """
    Join segments that contain fragmented sentences.

    Whisper often splits mid-sentence. This function joins segments
    where the text doesn't end with sentence-ending punctuation.
    """
    if not segments:
        return segments

    joined = []
    current = segments[0]

    for next_seg in segments[1:]:
        # Check if current segment ends mid-sentence
        text_stripped = current.text.rstrip()
        ends_sentence = text_stripped and text_stripped[-1] in '.!?'

        if not ends_sentence:
            # Join with next segment
            current = Segment(
                segment_number=current.segment_number,
                start_time=current.start_time,
                end_time=next_seg.end_time,
                text=current.text + ' ' + next_seg.text
            )
        else:
            joined.append(current)
            current = next_seg

    # Don't forget the last segment
    joined.append(current)

    return joined


def segments_to_text(segments: list[Segment], include_timestamps: bool = False) -> str:
    """Convert segments to plain text, optionally with timestamps."""
    lines = []
    for seg in segments:
        if include_timestamps:
            lines.append(f"[{seconds_to_timestamp(seg.start_seconds)}] {seg.text}")
        else:
            lines.append(seg.text)
    return '\n\n'.join(lines)


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python parse_transcript.py <transcript.txt>")
        sys.exit(1)

    file_path = sys.argv[1]
    segments = parse_transcript(file_path)
    segments = join_fragmented_sentences(segments)

    print(f"Parsed {len(segments)} segments")
    print(f"Duration: {seconds_to_timestamp(segments[-1].end_seconds)}")
    print("\n--- First 5 segments ---\n")
    for seg in segments[:5]:
        print(f"[{seconds_to_timestamp(seg.start_seconds)}] {seg.text}\n")
