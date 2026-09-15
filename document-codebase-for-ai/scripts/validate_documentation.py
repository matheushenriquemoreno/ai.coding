#!/usr/bin/env python3
"""Validate the AI codebase documentation package contract."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys


REQUIRED_MARKDOWN = [
    "README.md",
    "SYSTEM-OVERVIEW.md",
    "CODEBASE-MAP.md",
    "API-AND-CONTRACTS.md",
    "DOMAIN-AND-BUSINESS-RULES.md",
    "INTEGRATIONS-AND-DATA.md",
    "ENGINEERING-GUIDE.md",
    "RELEASES.md",
]

REQUIRED_METADATA = {
    "title",
    "documentation_version",
    "created_at",
    "last_used_at",
    "last_updated_at",
    "source_revision",
    "status",
    "managed_by",
}

REQUIRED_MANIFEST = {
    "schema_version",
    "generated_by",
    "documentation_version",
    "language",
    "created_at",
    "last_used_at",
    "last_updated_at",
    "status",
    "source_repositories",
    "exclusions",
    "documents",
    "coverage",
    "findings",
    "instruction_references",
}

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
FINDING_ID = re.compile(r"^FND-\d{3}$")
SOURCE_REF = re.compile(r"\[source:\s*([^\]#]+?)(?:#[^\]]+)?\]")
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
WINDOWS_ABSOLUTE = re.compile(r"(?i)(?:[A-Z]:\\|[A-Z]:/|file://)")

FINDING_COMMON_FIELDS = {
    "id",
    "type",
    "summary",
    "impact",
    "affected_areas",
}
FINDING_TYPE_FIELDS = {
    "gap": {"required_by", "inspected_sources"},
    "documentation_divergence": {
        "authoritative_source",
        "conflicting_sources",
        "suggested_resolution",
    },
    "analysis_limitation": {"blocked_sources", "coverage_impact"},
}


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text
    normalized = text.replace("\r\n", "\n")
    parts = normalized.split("---\n", 2)
    if len(parts) < 3:
        return {}, normalized
    metadata: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip('"\'')
    return metadata, parts[2]


def valid_timestamp(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def validate(docs_dir: Path, source_root: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = docs_dir / "MANIFEST.json"

    for name in [*REQUIRED_MARKDOWN, "MANIFEST.json"]:
        if not (docs_dir / name).is_file():
            errors.append(f"missing required file: {name}")

    if not manifest_path.is_file():
        return errors

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"invalid MANIFEST.json: {exc}")
        return errors

    missing_manifest = REQUIRED_MANIFEST - set(manifest)
    if missing_manifest:
        errors.append(f"MANIFEST.json missing keys: {', '.join(sorted(missing_manifest))}")

    schema_version = manifest.get("schema_version")
    if schema_version != 2:
        errors.append("MANIFEST.json schema_version must be 2")
    if "known_gaps" in manifest:
        errors.append("MANIFEST.json schema 2 must use findings instead of known_gaps")

    version = manifest.get("documentation_version")
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        errors.append("MANIFEST.json documentation_version must use MAJOR.MINOR.PATCH")

    for key in ("created_at", "last_used_at", "last_updated_at"):
        if not valid_timestamp(manifest.get(key)):
            errors.append(f"MANIFEST.json {key} must be ISO 8601 with timezone")

    if manifest.get("generated_by") != "document-codebase-for-ai":
        errors.append("MANIFEST.json generated_by is inconsistent")

    instruction_references = manifest.get("instruction_references")
    if not isinstance(instruction_references, list) or not instruction_references:
        errors.append("MANIFEST.json instruction_references must contain at least one entry")
        instruction_references = []

    for reference in instruction_references:
        if not isinstance(reference, dict):
            errors.append("MANIFEST.json has an invalid instruction_references entry")
            continue
        required_reference = {
            "path",
            "kind",
            "action",
            "reference_path",
            "documentation_version",
            "last_structural_update",
        }
        missing_reference = required_reference - set(reference)
        if missing_reference:
            errors.append(
                "instruction_references entry missing keys: "
                + ", ".join(sorted(missing_reference))
            )
            continue
        reference_path = Path(str(reference["path"]))
        index_path = Path(str(reference["reference_path"]))
        if reference_path.is_absolute() or ".." in reference_path.parts:
            errors.append(f"instruction reference path must be relative: {reference_path}")
        if index_path.is_absolute() or ".." in index_path.parts:
            errors.append(f"instruction index path must be relative: {index_path}")
        if reference.get("action") not in {"created", "added", "updated", "unchanged"}:
            errors.append(f"invalid instruction reference action: {reference.get('action')}")
        if reference.get("documentation_version") != version:
            errors.append("instruction reference version differs from MANIFEST.json")
        if not valid_timestamp(reference.get("last_structural_update")):
            errors.append("instruction reference last_structural_update must be ISO 8601 with timezone")
        instruction_file = source_root / reference_path
        if not instruction_file.is_file():
            errors.append(f"instruction reference file does not exist: {reference_path}")
        else:
            try:
                instruction_text = instruction_file.read_text(encoding="utf-8")
            except OSError as exc:
                errors.append(f"cannot read instruction reference file {reference_path}: {exc}")
            else:
                if "<!-- document-codebase-for-ai:start -->" not in instruction_text:
                    errors.append(f"instruction reference block missing in {reference_path}")
                if "<!-- document-codebase-for-ai:end -->" not in instruction_text:
                    errors.append(f"instruction reference block is not closed in {reference_path}")
                if "document-codebase-for-ai" not in instruction_text:
                    errors.append(f"skill name missing from instruction reference: {reference_path}")

    repository_roots: list[Path] = [source_root.resolve()]
    repository_prefixes: list[str] = []
    for repository in manifest.get("source_repositories", []):
        if not isinstance(repository, dict) or not isinstance(repository.get("path"), str):
            errors.append("MANIFEST.json has an invalid source_repositories entry")
            continue
        relative = Path(repository["path"])
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"source repository path must be relative: {relative}")
            continue
        repository_roots.append((source_root / relative).resolve())
        if relative.as_posix() != ".":
            repository_prefixes.append(relative.as_posix().rstrip("/") + "/")

    def validate_manifest_source_ref(value: object, field: str) -> None:
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} must be a non-empty source reference")
            return
        relative_text = value.split("#", 1)[0].strip().replace("\\", "/")
        relative = Path(relative_text)
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"{field} must use a relative source reference: {value}")
            return
        is_root_qualified = not repository_prefixes or any(
            relative_text.startswith(prefix) for prefix in repository_prefixes
        )
        exists = (source_root / relative).exists() or any(
            (root / relative).exists() for root in repository_roots[1:]
        )
        if repository_prefixes and not is_root_qualified and not (source_root / relative).exists():
            errors.append(f"{field} is ambiguous in a multi-repository codebase: {value}")
        elif not exists:
            errors.append(f"{field} references a missing source: {value}")

    coverage = manifest.get("coverage")
    coverage_areas: set[str] = set()
    if not isinstance(coverage, list):
        errors.append("MANIFEST.json coverage must be a list")
    else:
        for index, entry in enumerate(coverage):
            if not isinstance(entry, dict) or not isinstance(entry.get("area"), str):
                errors.append(f"MANIFEST.json coverage[{index}] must declare a string area")
                continue
            coverage_areas.add(entry["area"])

    findings = manifest.get("findings")
    finding_ids: set[str] = set()
    if not isinstance(findings, list):
        errors.append("MANIFEST.json findings must be a list")
        findings = []

    for index, finding in enumerate(findings):
        field_prefix = f"MANIFEST.json findings[{index}]"
        if not isinstance(finding, dict):
            errors.append(f"{field_prefix} must be an object")
            continue

        finding_type = finding.get("type")
        if finding_type not in FINDING_TYPE_FIELDS:
            errors.append(
                f"{field_prefix}.type must be gap, documentation_divergence, or analysis_limitation"
            )
            continue

        expected_fields = FINDING_COMMON_FIELDS | FINDING_TYPE_FIELDS[finding_type]
        missing_fields = expected_fields - set(finding)
        extra_fields = set(finding) - expected_fields
        if missing_fields:
            errors.append(
                f"{field_prefix} missing fields: {', '.join(sorted(missing_fields))}"
            )
        if extra_fields:
            errors.append(
                f"{field_prefix} has unsupported fields: {', '.join(sorted(extra_fields))}"
            )

        finding_id = finding.get("id")
        if not isinstance(finding_id, str) or not FINDING_ID.fullmatch(finding_id):
            errors.append(f"{field_prefix}.id must use FND-NNN")
        elif finding_id in finding_ids:
            errors.append(f"{field_prefix}.id is duplicated: {finding_id}")
        else:
            finding_ids.add(finding_id)

        for text_field in ("summary", "impact"):
            if not isinstance(finding.get(text_field), str) or not finding[text_field].strip():
                errors.append(f"{field_prefix}.{text_field} must be a non-empty string")

        affected_areas = finding.get("affected_areas")
        if not isinstance(affected_areas, list) or not affected_areas:
            errors.append(f"{field_prefix}.affected_areas must be a non-empty list")
        else:
            for area in affected_areas:
                if not isinstance(area, str) or area not in coverage_areas:
                    errors.append(f"{field_prefix}.affected_areas references an unknown area: {area}")

        if finding_type == "gap":
            required_by = finding.get("required_by")
            if not isinstance(required_by, list) or not required_by:
                errors.append(f"{field_prefix}.required_by must be a non-empty list")
            else:
                for value in required_by:
                    if isinstance(value, str) and value.startswith("user-request:") and value[13:].strip():
                        continue
                    validate_manifest_source_ref(value, f"{field_prefix}.required_by")

            inspected_sources = finding.get("inspected_sources")
            if not isinstance(inspected_sources, list) or not inspected_sources:
                errors.append(f"{field_prefix}.inspected_sources must be a non-empty list")
            else:
                for value in inspected_sources:
                    validate_manifest_source_ref(value, f"{field_prefix}.inspected_sources")

        elif finding_type == "documentation_divergence":
            validate_manifest_source_ref(
                finding.get("authoritative_source"),
                f"{field_prefix}.authoritative_source",
            )
            conflicting_sources = finding.get("conflicting_sources")
            if not isinstance(conflicting_sources, list) or not conflicting_sources:
                errors.append(f"{field_prefix}.conflicting_sources must be a non-empty list")
            else:
                for value in conflicting_sources:
                    validate_manifest_source_ref(value, f"{field_prefix}.conflicting_sources")
            if (
                not isinstance(finding.get("suggested_resolution"), str)
                or not finding["suggested_resolution"].strip()
            ):
                errors.append(f"{field_prefix}.suggested_resolution must be a non-empty string")

        elif finding_type == "analysis_limitation":
            blocked_sources = finding.get("blocked_sources")
            if not isinstance(blocked_sources, list) or not blocked_sources:
                errors.append(f"{field_prefix}.blocked_sources must be a non-empty list")
            else:
                for value in blocked_sources:
                    validate_manifest_source_ref(value, f"{field_prefix}.blocked_sources")
            if finding.get("coverage_impact") not in {"partial", "blocking"}:
                errors.append(f"{field_prefix}.coverage_impact must be partial or blocking")

    for name in REQUIRED_MARKDOWN:
        path = docs_dir / name
        if not path.is_file():
            continue
        metadata, body = parse_frontmatter(path)
        missing = REQUIRED_METADATA - set(metadata)
        if missing:
            errors.append(f"{name} missing frontmatter keys: {', '.join(sorted(missing))}")
        if metadata.get("documentation_version") != version:
            errors.append(f"{name} documentation_version differs from MANIFEST.json")
        if metadata.get("managed_by") != "document-codebase-for-ai":
            errors.append(f"{name} managed_by is inconsistent")
        for key in ("created_at", "last_used_at", "last_updated_at"):
            if not valid_timestamp(metadata.get(key)):
                errors.append(f"{name} {key} must be ISO 8601 with timezone")
        if WINDOWS_ABSOLUTE.search(body):
            errors.append(f"{name} contains an absolute machine path")

        for target in MARKDOWN_LINK.findall(body):
            clean = target.split("#", 1)[0].strip().strip("<>")
            if not clean or re.match(r"^[a-z]+://", clean, re.IGNORECASE) or clean.startswith("mailto:"):
                continue
            if not (path.parent / clean).resolve().exists():
                errors.append(f"{name} has a broken local link: {target}")

        for source_ref in SOURCE_REF.findall(body):
            relative_text = source_ref.strip().replace("\\", "/")
            relative = Path(relative_text)
            if relative.is_absolute() or ".." in relative.parts:
                errors.append(f"{name} has a non-relative source reference: {relative_text}")
                continue
            is_root_qualified = not repository_prefixes or any(
                relative_text.startswith(prefix) for prefix in repository_prefixes
            )
            exists = (source_root / relative).exists() or any(
                (root / relative).exists() for root in repository_roots[1:]
            )
            if repository_prefixes and not is_root_qualified and not (source_root / relative).exists():
                errors.append(
                    f"{name} has an ambiguous source reference in a multi-repository codebase: {relative_text}"
                )
            elif not exists:
                errors.append(f"{name} references a missing source: {relative_text}")

    releases = docs_dir / "RELEASES.md"
    if releases.is_file():
        _, body = parse_frontmatter(releases)
        if isinstance(version, str) and f"## [{version}]" not in body:
            errors.append("RELEASES.md does not contain the current version")
        if "## Auditorias sem release" not in body:
            errors.append("RELEASES.md is missing 'Auditorias sem release'")

    declared_documents = set(manifest.get("documents", []))
    missing_declarations = set(REQUIRED_MARKDOWN) - declared_documents
    if missing_declarations:
        errors.append(
            "MANIFEST.json documents missing entries: "
            + ", ".join(sorted(missing_declarations))
        )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docs_dir", type=Path)
    parser.add_argument("--source-root", type=Path, required=True)
    args = parser.parse_args()

    docs_dir = args.docs_dir.resolve()
    source_root = args.source_root.resolve()
    errors = validate(docs_dir, source_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"FAIL: {len(errors)} validation error(s)")
        return 1
    print("PASS: documentation package is structurally valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
