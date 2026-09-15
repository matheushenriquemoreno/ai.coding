#!/usr/bin/env python3
"""Create a safe structural inventory without reading source or secret values."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys


EXCLUDED_DIRS = {
    ".git",
    ".next",
    ".nuxt",
    ".output",
    ".turbo",
    ".venv",
    "bin",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "obj",
    "out",
    "target",
    "vendor",
}

SENSITIVE_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519",
}

MANIFEST_NAMES = {
    "package.json",
    "pnpm-workspace.yaml",
    "yarn.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "global.json",
    "pyproject.toml",
    "requirements.txt",
    "pom.xml",
    "build.gradle",
    "go.mod",
    "Cargo.toml",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
}

INSTRUCTION_NAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    "CLOUD.md",
    "CONTRIBUTING.md",
    "README.md",
}

LANGUAGE_BY_EXTENSION = {
    ".cs": "C#",
    ".csproj": "C# project",
    ".fs": "F#",
    ".go": "Go",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "JavaScript/JSX",
    ".kt": "Kotlin",
    ".php": "PHP",
    ".py": "Python",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".ts": "TypeScript",
    ".tsx": "TypeScript/TSX",
    ".vue": "Vue",
}


def run_git(root: Path, *args: str) -> tuple[int, str]:
    process = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return process.returncode, process.stdout.strip()


def git_info(root: Path) -> dict[str, object] | None:
    code, top = run_git(root, "rev-parse", "--show-toplevel")
    if code != 0:
        return None

    top_path = Path(top).resolve()
    if top_path != root.resolve():
        return None

    _, revision = run_git(root, "rev-parse", "--short=12", "HEAD")
    _, branch = run_git(root, "branch", "--show-current")
    _, status = run_git(root, "status", "--porcelain")
    return {
        "path": ".",
        "revision": revision or "unborn",
        "branch": branch or None,
        "dirty": bool(status),
    }


def is_sensitive(path: Path) -> bool:
    name = path.name.lower()
    return (
        name in SENSITIVE_NAMES
        or name.startswith(".env.")
        or path.suffix.lower() in {".key", ".pem", ".p12", ".pfx"}
    )


def walk_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
        current_path = Path(current)
        for name in sorted(names):
            path = current_path / name
            if is_sensitive(path):
                continue
            files.append(path)
    return files


def find_repositories(root: Path) -> list[dict[str, object]]:
    repositories: list[dict[str, object]] = []
    candidates = [root]
    for current, dirs, names in os.walk(root):
        if ".git" in dirs or ".git" in names:
            candidates.append(Path(current))
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
    seen: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        info = git_info(resolved)
        if info is None:
            continue
        relative = resolved.relative_to(root.resolve()).as_posix() or "."
        info["path"] = relative
        repositories.append(info)
    return sorted(repositories, key=lambda item: str(item["path"]))


def metadata_fingerprint(root: Path, files: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in files:
        try:
            stat = path.stat()
        except OSError:
            continue
        relative = path.relative_to(root).as_posix()
        digest.update(f"{relative}\0{stat.st_size}\0{stat.st_mtime_ns}\n".encode())
    return digest.hexdigest()[:16]


def build_inventory(root: Path) -> dict[str, object]:
    files = walk_files(root)
    language_counts: Counter[str] = Counter()
    manifests: list[str] = []
    instructions: list[str] = []

    for path in files:
        relative = path.relative_to(root).as_posix()
        language = LANGUAGE_BY_EXTENSION.get(path.suffix.lower())
        if language:
            language_counts[language] += 1
        if path.name in MANIFEST_NAMES or path.suffix.lower() in {".sln", ".slnx"}:
            manifests.append(relative)
        if path.name in INSTRUCTION_NAMES:
            instructions.append(relative)

    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "root_name": root.name,
        "source_repositories": find_repositories(root),
        "file_count": len(files),
        "metadata_fingerprint": metadata_fingerprint(root, files),
        "languages": dict(language_counts.most_common()),
        "manifests": sorted(manifests),
        "instruction_files": sorted(instructions),
        "excluded_directories": sorted(EXCLUDED_DIRS),
        "security_note": "Secret-like files were excluded and no file contents were read.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Codebase root to inventory")
    parser.add_argument("--output", type=Path, help="Optional JSON output path")
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"root is not a directory: {root}")

    payload = json.dumps(build_inventory(root), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
