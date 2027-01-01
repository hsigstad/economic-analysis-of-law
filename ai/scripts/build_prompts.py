"""
Build composite prompt files by concatenating core + output-format wrappers.

Reads from ai/prompts/ and writes to ai/dist/.

Usage:
    python3 ai/scripts/build_prompts.py
"""

from __future__ import annotations

import pathlib

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
AI_DIR = SCRIPT_DIR.parent  # ai/
PROMPTS_DIR = AI_DIR / "prompts"
DIST_DIR = AI_DIR / "dist"

CORE = PROMPTS_DIR / "feedback_core.md"

NOTEBOOKLM_DIR = AI_DIR / "notebooklm"

BUILDS = [
    {
        "wrapper": PROMPTS_DIR / "feedback_output_json.md",
        "output": DIST_DIR / "feedback_api_prompt.md",
    },
    {
        "wrapper": PROMPTS_DIR / "feedback_output_text.md",
        "output": DIST_DIR / "feedback_ui_prompt.md",
    },
    {
        "wrapper": PROMPTS_DIR / "feedback_output_notebooklm.md",
        "output": NOTEBOOKLM_DIR / "feedback_guide.md",
    },
]


def build(core_path: pathlib.Path, wrapper_path: pathlib.Path, output_path: pathlib.Path) -> None:
    core = core_path.read_text(encoding="utf-8")
    wrapper = wrapper_path.read_text(encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(core + "\n\n" + wrapper, encoding="utf-8")
    print(f"  {output_path.relative_to(AI_DIR)}")


def main() -> None:
    print("Building prompt files...")
    for spec in BUILDS:
        build(CORE, spec["wrapper"], spec["output"])
    print("Done.")


if __name__ == "__main__":
    main()
