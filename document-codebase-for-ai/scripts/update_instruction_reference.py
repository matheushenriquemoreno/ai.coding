#!/usr/bin/env python3
"""Safely add or refresh the managed AI documentation reference."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys


START = "<!-- document-codebase-for-ai:start -->"
END = "<!-- document-codebase-for-ai:end -->"
REFERENCE_NAMES = ("agents.md", "claude.md", "cloud.md")
BLOCK_PATTERN = re.compile(
    re.escape(START) + r".*?" + re.escape(END),
    flags=re.IGNORECASE | re.DOTALL,
)
MINIMAL_REFERENCE_PATTERN = re.compile(
    r"^## Contexto do codebase para IA\s*\n+"
    r"- Leia \*\*obrigatoriamente\*\* o (?:Índice|Indice) de contexto: "
    r"\[`[^`]+`\]\([^\)]+\)\s*$",
    flags=re.IGNORECASE,
)


def instruction_file(root: Path) -> tuple[Path, bool]:
    candidates = {
        path.name.casefold(): path
        for path in root.iterdir()
        if path.is_file() and path.name.casefold() in REFERENCE_NAMES
    }
    for name in REFERENCE_NAMES:
        if name in candidates:
            return candidates[name], True
    return root / "AGENTS.md", False


def relative_index(root: Path, instruction: Path, raw_index: str) -> str:
    candidate = Path(raw_index)
    if candidate.is_absolute():
        candidate = candidate.resolve()
        try:
            candidate = candidate.relative_to(root.resolve())
        except ValueError as exc:
            raise ValueError("docs index must be inside the codebase root") from exc
    candidate_text = candidate.as_posix().lstrip("./")
    resolved_index = (root / candidate).resolve()
    relative = Path(
        __import__("os").path.relpath(resolved_index, instruction.parent.resolve())
    ).as_posix()
    return relative if relative != "." else candidate_text


def make_block(reference_path: str, version: str, updated_at: str) -> str:
    return "\n".join(
        [
            START,
            "## Contexto do codebase para IA",
            "",
            f"- Leia **obrigatoriamente** o Índice de contexto: [`{reference_path}`]({reference_path})",
            END,
        ]
    )


def apply_reference(
    root: Path,
    docs_index: str,
    version: str,
    updated_at: str,
    structural_change: bool,
    apply: bool,
) -> dict[str, object]:
    instruction, existed = instruction_file(root)
    reference_path = relative_index(root, instruction, docs_index)
    block = make_block(reference_path, version, updated_at)
    old_text = instruction.read_text(encoding="utf-8") if existed else ""
    had_managed_block = bool(BLOCK_PATTERN.search(old_text))
    has_unmanaged_reference = (
        "document-codebase-for-ai" in old_text
        or docs_index.replace("\\", "/") in old_text
        or reference_path in old_text
    )

    if had_managed_block:
        current_match = BLOCK_PATTERN.search(old_text)
        assert current_match is not None
        current_block = current_match.group(0)
        needs_update = structural_change or current_block != block
        action = "updated" if needs_update else "unchanged"
        new_text = BLOCK_PATTERN.sub(block, old_text, count=1) if needs_update else old_text
    else:
        if existed and reference_path in old_text and MINIMAL_REFERENCE_PATTERN.fullmatch(old_text.strip()):
            action = "updated"
            new_text = f"{START}\n{old_text.strip()}\n{END}\n"
        else:
            action = "added" if existed else "created"
            separator = "" if not old_text else ("" if old_text.endswith("\n") else "\n")
            new_text = old_text + separator + ("" if not old_text else "\n") + block + "\n"
            if has_unmanaged_reference:
                action = "added"

    changed = new_text != old_text
    if apply and changed:
        instruction.parent.mkdir(parents=True, exist_ok=True)
        newline = "\r\n" if "\r\n" in old_text and "\n" in old_text else "\n"
        instruction.write_text(new_text.replace("\n", newline), encoding="utf-8")

    return {
        "path": instruction.relative_to(root).as_posix(),
        "kind": instruction.name,
        "action": action,
        "reference_path": reference_path,
        "documentation_version": version,
        "last_structural_update": updated_at,
        "changed": changed,
        "applied": apply,
        "structural_change": structural_change,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Codebase root")
    parser.add_argument("--docs-index", default="docs/ai-context/README.md")
    parser.add_argument("--version", required=True)
    parser.add_argument("--updated-at", required=True)
    parser.add_argument("--structural-change", action="store_true")
    parser.add_argument("--apply", action="store_true", help="Write the selected instruction file")
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"root is not a directory: {root}")
    try:
        datetime.fromisoformat(args.updated_at.replace("Z", "+00:00"))
    except ValueError:
        parser.error("--updated-at must be ISO 8601")

    try:
        result = apply_reference(
            root=root,
            docs_index=args.docs_index,
            version=args.version,
            updated_at=args.updated_at,
            structural_change=args.structural_change,
            apply=args.apply,
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
