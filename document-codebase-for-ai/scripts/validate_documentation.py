#!/usr/bin/env python3
"""Validate the AI codebase documentation package contract."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote, urlsplit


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
MARKDOWN_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
WINDOWS_ABSOLUTE = re.compile(r"(?i)(?:[A-Z]:\\|[A-Z]:/|file://)")
HEX_REVISION = re.compile(r"^[0-9a-fA-F]{7,40}$")
FUTURE_TOLERANCE = timedelta(minutes=5)
THEMATIC_MARKDOWN = set(REQUIRED_MARKDOWN) - {"README.md", "RELEASES.md"}
PROHIBITED_SIDECARS = {
    "FINDINGS.md",
    "CONTEXT-RECEIPT.md",
    "USAGE-LOG.md",
}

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


def parse_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def valid_timestamp(value: object) -> bool:
    return parse_timestamp(value) is not None


def timestamp_is_future(value: object, now: datetime | None = None) -> bool:
    parsed = parse_timestamp(value)
    if parsed is None:
        return False
    current = now or datetime.now(timezone.utc)
    return parsed.astimezone(timezone.utc) > current + FUTURE_TOLERANCE


def normalize_text(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(char for char in decomposed if not unicodedata.combining(char)).casefold()


def normalize_whitespace(value: str) -> str:
    return " ".join(value.split())


def extract_markdown_section(body: str, heading: str) -> str:
    lines = body.splitlines()
    normalized_heading = normalize_text(heading).strip()
    start: int | None = None
    for index, line in enumerate(lines):
        normalized_line = normalize_text(line).strip()
        if start is None:
            if normalized_line == normalized_heading:
                start = index
            continue
        if normalized_line.startswith("## ") and not normalized_line.startswith("### "):
            return "\n".join(lines[start:index])
    return "\n".join(lines[start:]) if start is not None else ""


def parse_markdown_target(target: str) -> tuple[str, str] | None:
    raw = target.strip()
    if raw.startswith("<"):
        closing = raw.find(">")
        if closing == -1:
            return None
        raw = raw[1:closing]
    else:
        raw = raw.split(maxsplit=1)[0]
    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc or (not parsed.path and not parsed.fragment):
        return None
    return unquote(parsed.path), parsed.fragment


def contains_finding_id(body: str, finding_id: str) -> bool:
    return re.search(
        rf"(?<![A-Za-z0-9]){re.escape(finding_id)}(?![A-Za-z0-9])",
        body,
    ) is not None


def heading_slug(value: str) -> str:
    without_markup = re.sub(r"[`*_~]", "", value.strip().casefold())
    without_links = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", without_markup)
    allowed = "".join(
        char for char in without_links if char.isalnum() or char in {" ", "-", "_"}
    )
    return re.sub(r"\s+", "-", allowed).strip("-")


def markdown_anchors(body: str) -> set[str]:
    anchors: set[str] = set()
    occurrences: dict[str, int] = {}
    for line in body.splitlines():
        match = MARKDOWN_HEADING.match(line.strip())
        if match is None:
            continue
        base = heading_slug(match.group(2))
        occurrence = occurrences.get(base, 0)
        anchors.add(base if occurrence == 0 else f"{base}-{occurrence}")
        occurrences[base] = occurrence + 1
    return anchors


def finding_sections(body: str, finding_id: str) -> list[str]:
    lines = body.splitlines()
    sections: list[str] = []
    index = 0
    while index < len(lines):
        match = MARKDOWN_HEADING.match(lines[index].strip())
        if match is None or not contains_finding_id(match.group(2), finding_id):
            index += 1
            continue
        level = len(match.group(1))
        end = index + 1
        while end < len(lines):
            next_heading = MARKDOWN_HEADING.match(lines[end].strip())
            if next_heading is not None and len(next_heading.group(1)) <= level:
                break
            end += 1
        sections.append("\n".join(lines[index:end]))
        index = end
    return sections


def git_head(repository_root: Path) -> str | None:
    try:
        common_args = {
            "check": False,
            "capture_output": True,
            "text": True,
            "timeout": 5,
        }
        top_level = subprocess.run(
            ["git", "-C", str(repository_root), "rev-parse", "--show-toplevel"],
            **common_args,
        )
        if top_level.returncode != 0:
            return None
        if Path(top_level.stdout.strip()).resolve() != repository_root.resolve():
            return None
        result = subprocess.run(
            ["git", "-C", str(repository_root), "rev-parse", "HEAD"],
            **common_args,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    head = result.stdout.strip().lower()
    return head if result.returncode == 0 and HEX_REVISION.fullmatch(head) else None


def validate_manifest_core(
    manifest: dict[str, object], now: datetime, errors: list[str]
) -> str | None:
    missing = REQUIRED_MANIFEST - set(manifest)
    if missing:
        errors.append(f"MANIFEST.json missing keys: {', '.join(sorted(missing))}")
    if manifest.get("schema_version") != 2:
        errors.append("MANIFEST.json schema_version must be 2")
    if "known_gaps" in manifest:
        errors.append("MANIFEST.json schema 2 must use findings instead of known_gaps")
    version = manifest.get("documentation_version")
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        errors.append("MANIFEST.json documentation_version must use MAJOR.MINOR.PATCH")
        version = None
    if manifest.get("generated_by") != "document-codebase-for-ai":
        errors.append("MANIFEST.json generated_by is inconsistent")
    for key in ("created_at", "last_used_at", "last_updated_at"):
        validate_timestamp_field(manifest.get(key), f"MANIFEST.json {key}", now, errors)
    return version


def validate_timestamp_field(
    value: object, label: str, now: datetime, errors: list[str]
) -> None:
    if not valid_timestamp(value):
        errors.append(f"{label} must be ISO 8601 with timezone")
    elif timestamp_is_future(value, now):
        errors.append(f"{label} must not be in the future")


def validate_instruction_reference(
    reference: object,
    version: str | None,
    source_root: Path,
    now: datetime,
    errors: list[str],
) -> None:
    if not isinstance(reference, dict):
        errors.append("MANIFEST.json has an invalid instruction_references entry")
        return
    required = {
        "path", "kind", "action", "reference_path", "documentation_version",
        "last_structural_update",
    }
    missing = required - set(reference)
    if missing:
        errors.append("instruction_references entry missing keys: " + ", ".join(sorted(missing)))
        return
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
    validate_timestamp_field(
        reference.get("last_structural_update"),
        "instruction reference last_structural_update",
        now,
        errors,
    )
    validate_instruction_file(source_root / reference_path, reference_path, errors)


def validate_instruction_file(path: Path, relative: Path, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"instruction reference file does not exist: {relative}")
        return
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot read instruction reference file {relative}: {exc}")
        return
    required_markers = {
        "<!-- document-codebase-for-ai:start -->": "instruction reference block missing",
        "<!-- document-codebase-for-ai:end -->": "instruction reference block is not closed",
        "document-codebase-for-ai": "skill name missing from instruction reference",
    }
    for marker, message in required_markers.items():
        if marker not in text:
            errors.append(f"{message}: {relative}")


def validate_instruction_references(
    manifest: dict[str, object], version: str | None, source_root: Path,
    now: datetime, errors: list[str]
) -> None:
    references = manifest.get("instruction_references")
    if not isinstance(references, list) or not references:
        errors.append("MANIFEST.json instruction_references must contain at least one entry")
        return
    for reference in references:
        validate_instruction_reference(reference, version, source_root, now, errors)


def validate_repository_entry(
    repository: object, source_root: Path, status: object, errors: list[str]
) -> tuple[Path, str] | None:
    if not isinstance(repository, dict) or not isinstance(repository.get("path"), str):
        errors.append("MANIFEST.json has an invalid source_repositories entry")
        return None
    relative = Path(repository["path"])
    if relative.is_absolute() or ".." in relative.parts:
        errors.append(f"source repository path must be relative: {relative}")
        return None
    root = (source_root / relative).resolve()
    if not root.is_dir():
        errors.append(f"source repository path does not exist: {relative}")
    if not isinstance(repository.get("dirty"), bool):
        errors.append(f"source repository dirty flag must be boolean: {relative}")
    validate_repository_revision(repository.get("revision"), relative, root, status, errors)
    prefix = "" if relative.as_posix() == "." else relative.as_posix().rstrip("/") + "/"
    return root, prefix


def validate_repository_revision(
    revision: object, relative: Path, root: Path, status: object, errors: list[str]
) -> None:
    if not isinstance(revision, str) or not revision.strip():
        errors.append("source repository revision must be a non-empty string")
        return
    if revision.startswith("fingerprint:"):
        fingerprint = revision.removeprefix("fingerprint:").strip()
        if not HEX_REVISION.fullmatch(fingerprint):
            errors.append(f"invalid source repository fingerprint: {revision}")
        return
    if not HEX_REVISION.fullmatch(revision):
        errors.append(f"invalid source repository revision: {revision}")
        return
    head = git_head(root) if status == "current" else None
    if head is not None and not head.startswith(revision.lower()):
        errors.append(
            "current documentation revision differs from Git HEAD for "
            f"{relative}: recorded {revision}, current {head[:len(revision)]}"
        )


def validate_repositories(
    manifest: dict[str, object], source_root: Path, errors: list[str]
) -> tuple[list[Path], list[str]]:
    repositories = manifest.get("source_repositories")
    roots = [source_root.resolve()]
    prefixes: list[str] = []
    if not isinstance(repositories, list) or not repositories:
        errors.append("MANIFEST.json source_repositories must contain at least one entry")
        return roots, prefixes
    for repository in repositories:
        resolved = validate_repository_entry(
            repository, source_root, manifest.get("status"), errors
        )
        if resolved is None:
            continue
        root, prefix = resolved
        roots.append(root)
        if prefix:
            prefixes.append(prefix)
    return roots, prefixes


def source_candidates(relative: Path, source_root: Path, roots: list[Path]) -> list[Path]:
    return [source_root / relative, *[root / relative for root in roots[1:]]]


def validate_source_reference(
    value: object, field: str, source_root: Path, roots: list[Path],
    prefixes: list[str], errors: list[str]
) -> None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{field} must be a non-empty source reference")
        return
    relative_text = value.split("#", 1)[0].strip().replace("\\", "/")
    relative = Path(relative_text)
    if relative.is_absolute() or ".." in relative.parts:
        errors.append(f"{field} must use a relative source reference: {value}")
        return
    candidates = source_candidates(relative, source_root, roots)
    qualified = not prefixes or any(relative_text.startswith(prefix) for prefix in prefixes)
    if prefixes and not qualified and not candidates[0].exists():
        errors.append(f"{field} is ambiguous in a multi-repository codebase: {value}")
    elif not any(candidate.exists() for candidate in candidates):
        errors.append(f"{field} references a missing source: {value}")
    elif any(candidate.is_dir() for candidate in candidates):
        errors.append(f"{field} must reference a file, not a directory: {value}")


def validate_coverage(
    coverage: object, errors: list[str]
) -> tuple[set[str], dict[str, list[str]]]:
    areas: set[str] = set()
    documents_by_area: dict[str, list[str]] = {}
    if not isinstance(coverage, list):
        errors.append("MANIFEST.json coverage must be a list")
        return areas, documents_by_area
    for index, entry in enumerate(coverage):
        if not isinstance(entry, dict) or not isinstance(entry.get("area"), str):
            errors.append(f"MANIFEST.json coverage[{index}] must declare a string area")
            continue
        area = entry["area"]
        areas.add(area)
        documents = entry.get("documents")
        if not isinstance(documents, list) or not all(isinstance(item, str) for item in documents):
            errors.append(f"MANIFEST.json coverage[{index}].documents must be a list of strings")
            documents_by_area[area] = []
        else:
            documents_by_area[area] = documents
    return areas, documents_by_area


def validate_nonempty_list(value: object, label: str, errors: list[str]) -> list[object]:
    if not isinstance(value, list) or not value:
        errors.append(f"{label} must be a non-empty list")
        return []
    return value


def validate_finding_sources(
    finding: dict[str, object], prefix: str, source_root: Path,
    roots: list[Path], repository_prefixes: list[str], errors: list[str]
) -> None:
    finding_type = finding.get("type")
    if finding_type == "gap":
        for value in validate_nonempty_list(finding.get("required_by"), f"{prefix}.required_by", errors):
            if isinstance(value, str) and value.startswith("user-request:") and value[13:].strip():
                continue
            validate_source_reference(value, f"{prefix}.required_by", source_root, roots, repository_prefixes, errors)
        for value in validate_nonempty_list(finding.get("inspected_sources"), f"{prefix}.inspected_sources", errors):
            validate_source_reference(value, f"{prefix}.inspected_sources", source_root, roots, repository_prefixes, errors)
    elif finding_type == "documentation_divergence":
        validate_source_reference(finding.get("authoritative_source"), f"{prefix}.authoritative_source", source_root, roots, repository_prefixes, errors)
        for value in validate_nonempty_list(finding.get("conflicting_sources"), f"{prefix}.conflicting_sources", errors):
            validate_source_reference(value, f"{prefix}.conflicting_sources", source_root, roots, repository_prefixes, errors)
        if not isinstance(finding.get("suggested_resolution"), str) or not str(finding.get("suggested_resolution", "")).strip():
            errors.append(f"{prefix}.suggested_resolution must be a non-empty string")
    elif finding_type == "analysis_limitation":
        for value in validate_nonempty_list(finding.get("blocked_sources"), f"{prefix}.blocked_sources", errors):
            validate_source_reference(value, f"{prefix}.blocked_sources", source_root, roots, repository_prefixes, errors)
        if finding.get("coverage_impact") not in {"partial", "blocking"}:
            errors.append(f"{prefix}.coverage_impact must be partial or blocking")


def validate_finding(
    finding: object, index: int, seen: set[str], coverage_areas: set[str],
    source_root: Path, roots: list[Path], prefixes: list[str], errors: list[str]
) -> None:
    label = f"MANIFEST.json findings[{index}]"
    if not isinstance(finding, dict):
        errors.append(f"{label} must be an object")
        return
    finding_type = finding.get("type")
    if finding_type not in FINDING_TYPE_FIELDS:
        errors.append(f"{label}.type must be gap, documentation_divergence, or analysis_limitation")
        return
    expected = FINDING_COMMON_FIELDS | FINDING_TYPE_FIELDS[finding_type]
    missing, extra = expected - set(finding), set(finding) - expected
    if missing:
        errors.append(f"{label} missing fields: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"{label} has unsupported fields: {', '.join(sorted(extra))}")
    validate_finding_identity(finding, label, seen, coverage_areas, errors)
    validate_finding_sources(finding, label, source_root, roots, prefixes, errors)


def validate_finding_identity(
    finding: dict[str, object], label: str, seen: set[str],
    coverage_areas: set[str], errors: list[str]
) -> None:
    finding_id = finding.get("id")
    if not isinstance(finding_id, str) or not FINDING_ID.fullmatch(finding_id):
        errors.append(f"{label}.id must use FND-NNN")
    elif finding_id in seen:
        errors.append(f"{label}.id is duplicated: {finding_id}")
    else:
        seen.add(finding_id)
    for field in ("summary", "impact"):
        if not isinstance(finding.get(field), str) or not str(finding.get(field, "")).strip():
            errors.append(f"{label}.{field} must be a non-empty string")
    for area in validate_nonempty_list(finding.get("affected_areas"), f"{label}.affected_areas", errors):
        if not isinstance(area, str) or area not in coverage_areas:
            errors.append(f"{label}.affected_areas references an unknown area: {area}")


def validate_findings(
    value: object, coverage_areas: set[str], source_root: Path,
    roots: list[Path], prefixes: list[str], errors: list[str]
) -> list[dict[str, object]]:
    if not isinstance(value, list):
        errors.append("MANIFEST.json findings must be a list")
        return []
    seen: set[str] = set()
    for index, finding in enumerate(value):
        validate_finding(finding, index, seen, coverage_areas, source_root, roots, prefixes, errors)
    return [finding for finding in value if isinstance(finding, dict)]


def validate_local_link(name: str, path: Path, target: str, errors: list[str]) -> None:
    parsed = parse_markdown_target(target)
    if parsed is None:
        return
    clean, fragment = parsed
    if clean and Path(clean).is_absolute():
        errors.append(f"{name} has a non-relative local link: {target}")
        return
    destination = (path.parent / clean).resolve() if clean else path.resolve()
    if not destination.is_file():
        errors.append(f"{name} has a broken local link: {target}")
        return
    if fragment and destination.suffix.casefold() == ".md":
        try:
            target_body = parse_frontmatter(destination)[1]
        except OSError as exc:
            errors.append(f"{name} cannot read local link target {target}: {exc}")
            return
        if unquote(fragment).casefold() not in markdown_anchors(target_body):
            errors.append(f"{name} has a broken local link anchor: {target}")


def validate_markdown_source_ref(
    name: str, value: str, source_root: Path, roots: list[Path],
    prefixes: list[str], errors: list[str]
) -> None:
    before = len(errors)
    validate_source_reference(value, f"{name} source reference", source_root, roots, prefixes, errors)
    if name == "CODEBASE-MAP.md" and len(errors) == before + 1:
        directory_error = f"{name} source reference must reference a file, not a directory: {value}"
        if errors[-1] == directory_error:
            errors.pop()
    elif len(errors) > before and errors[-1].endswith(f"must reference a file, not a directory: {value}"):
        errors[-1] = f"{name} uses a directory as factual evidence: {value}"


def validate_markdown_document(
    name: str, path: Path, version: str | None, now: datetime,
    source_root: Path, roots: list[Path], prefixes: list[str], errors: list[str]
) -> str:
    metadata, body = parse_frontmatter(path)
    missing = REQUIRED_METADATA - set(metadata)
    if missing:
        errors.append(f"{name} missing frontmatter keys: {', '.join(sorted(missing))}")
    if metadata.get("documentation_version") != version:
        errors.append(f"{name} documentation_version differs from MANIFEST.json")
    if metadata.get("managed_by") != "document-codebase-for-ai":
        errors.append(f"{name} managed_by is inconsistent")
    for key in ("created_at", "last_used_at", "last_updated_at"):
        validate_timestamp_field(metadata.get(key), f"{name} {key}", now, errors)
    if WINDOWS_ABSOLUTE.search(body):
        errors.append(f"{name} contains an absolute machine path")
    for target in MARKDOWN_LINK.findall(body):
        validate_local_link(name, path, target, errors)
    for source_ref in SOURCE_REF.findall(body):
        validate_markdown_source_ref(name, source_ref.strip().replace("\\", "/"), source_root, roots, prefixes, errors)
    return body


def load_markdown_documents(
    docs_dir: Path, version: str | None, now: datetime, source_root: Path,
    roots: list[Path], prefixes: list[str], errors: list[str]
) -> dict[str, str]:
    bodies: dict[str, str] = {}
    for name in REQUIRED_MARKDOWN:
        path = docs_dir / name
        if path.is_file():
            bodies[name] = validate_markdown_document(
                name, path, version, now, source_root, roots, prefixes, errors
            )
    return bodies


def validate_protocol(readme_body: str, errors: list[str]) -> None:
    protocol = normalize_text(extract_markdown_section(readme_body, "## Protocolo de leitura para agentes"))
    requirements = {
        "reading protocol": r"## protocolo de leitura para agentes",
        "freshness section": r"### verificar atualidade do pacote",
        "Git revision command": r"git\s+-c\s+.+?\s+rev-parse\s+--short(?:=\d+)?\s+head",
        "Git status command": r"git\s+-c\s+.+?\s+status\s+--short",
        "manifest revision comparison": r"source_repositories\[\]\.revision",
        "stale-package guidance": r"potencialmente obsoleto|status\s+stale",
        "minimum reading section": r"### leitura minima por tipo de tarefa",
        "context receipt section": r"### recibo de contexto",
        "verified revision receipt field": r"revisao verificada",
        "full documents receipt field": r"documentos integrais",
        "complete sections receipt field": r"secoes completas",
        "opened evidence receipt field": r"evidencias abertas",
        "omissions receipt field": r"omissoes (?:ou bloqueios|relevantes)",
    }
    for label, pattern in requirements.items():
        if re.search(pattern, protocol) is None:
            errors.append(f"README.md is missing required {label}")


def finding_values(finding: dict[str, object]) -> list[str]:
    values = [finding[field] for field in ("summary", "impact") if isinstance(finding.get(field), str)]
    for field in FINDING_TYPE_FIELDS.get(str(finding.get("type")), set()):
        value = finding.get(field)
        if isinstance(value, str):
            values.append(value)
        elif isinstance(value, list):
            values.extend(item for item in value if isinstance(item, str))
    return [value for value in values if value.strip()]


def section_has_values(section: str, values: list[str]) -> bool:
    normalized = normalize_whitespace(section)
    return all(normalize_whitespace(value) in normalized for value in values)


def finding_link_targets(text: str) -> list[tuple[str, str]]:
    return [parsed for target in MARKDOWN_LINK.findall(text) if (parsed := parse_markdown_target(target))]


def link_matches_capsule(target: tuple[str, str], document: str, anchor: str) -> bool:
    path, fragment = target
    return Path(path).as_posix().removeprefix("./") == document and fragment.casefold() == anchor


def validate_readme_finding(
    finding: dict[str, object], readme: str, errors: list[str]
) -> None:
    finding_id = str(finding["id"])
    lines = [line for line in readme.splitlines() if contains_finding_id(line, finding_id)]
    if not lines:
        errors.append(f"README.md does not summarize finding {finding_id}")
        return
    entry = "\n".join(lines)
    for field in ("summary", "impact"):
        value = finding.get(field)
        if isinstance(value, str) and normalize_whitespace(value) not in normalize_whitespace(entry):
            errors.append(f"README.md finding {finding_id} must include its {field}")
    links = finding_link_targets(entry)
    if not any(Path(path).as_posix().removeprefix("./") in THEMATIC_MARKDOWN and fragment for path, fragment in links):
        errors.append(f"README.md finding {finding_id} must link to a thematic Markdown section")


def find_complete_capsules(
    finding: dict[str, object], bodies: dict[str, str]
) -> list[tuple[str, str]]:
    finding_id = str(finding["id"])
    values = finding_values(finding)
    complete: list[tuple[str, str]] = []
    for document in THEMATIC_MARKDOWN:
        for section in finding_sections(bodies.get(document, ""), finding_id):
            if section_has_values(section, values):
                heading = section.splitlines()[0]
                match = MARKDOWN_HEADING.match(heading.strip())
                if match is not None:
                    complete.append((document, heading_slug(match.group(2))))
    return complete


def validate_area_visibility(
    finding: dict[str, object], bodies: dict[str, str], coverage_documents: dict[str, list[str]],
    canonical: tuple[str, str] | None, errors: list[str]
) -> None:
    finding_id = str(finding["id"])
    for area in finding.get("affected_areas", []):
        if not isinstance(area, str):
            continue
        documents = set(coverage_documents.get(area, [])) & THEMATIC_MARKDOWN
        visible = [document for document in documents if contains_finding_id(bodies.get(document, ""), finding_id)]
        if not visible:
            errors.append(f"finding {finding_id} is not visible in a thematic document for area {area}")
        for document in visible:
            if canonical is not None and document != canonical[0]:
                validate_capsule_backlink(finding_id, document, bodies[document], canonical, errors)


def validate_capsule_backlink(
    finding_id: str, document: str, body: str, canonical: tuple[str, str], errors: list[str]
) -> None:
    relevant_lines = [line for line in body.splitlines() if contains_finding_id(line, finding_id)]
    targets = finding_link_targets("\n".join(relevant_lines))
    if not any(link_matches_capsule(target, *canonical) for target in targets):
        errors.append(f"{document} finding {finding_id} must link back to its canonical capsule")


def validate_divergence_links(
    finding: dict[str, object], canonical: tuple[str, str] | None,
    bodies: dict[str, str], errors: list[str]
) -> None:
    if finding.get("type") != "documentation_divergence" or canonical is None:
        return
    sections = finding_sections(bodies.get(canonical[0], ""), str(finding["id"]))
    section = next((item for item in sections if section_has_values(item, finding_values(finding))), "")
    if not any(path.endswith(".md") and fragment for path, fragment in finding_link_targets(section)):
        errors.append(f"finding {finding['id']} divergence capsule must link to a related Markdown section")


def validate_finding_visibility(
    findings: list[dict[str, object]], bodies: dict[str, str],
    coverage_documents: dict[str, list[str]], errors: list[str]
) -> None:
    readme = bodies.get("README.md", "")
    for finding in findings:
        finding_id = finding.get("id")
        if not isinstance(finding_id, str) or not FINDING_ID.fullmatch(finding_id):
            continue
        validate_readme_finding(finding, readme, errors)
        complete = find_complete_capsules(finding, bodies)
        if len(complete) != 1:
            errors.append(f"finding {finding_id} must have exactly one complete thematic capsule; found {len(complete)}")
        canonical = complete[0] if len(complete) == 1 else None
        validate_area_visibility(finding, bodies, coverage_documents, canonical, errors)
        validate_divergence_links(finding, canonical, bodies, errors)


def validate_release(version: str | None, body: str, errors: list[str]) -> None:
    if isinstance(version, str) and f"## [{version}]" not in body:
        errors.append("RELEASES.md does not contain the current version")
    if "## Auditorias sem release" not in body:
        errors.append("RELEASES.md is missing 'Auditorias sem release'")


def validate_managed_artifacts(
    docs_dir: Path, declared: object, errors: list[str]
) -> None:
    if not isinstance(declared, list) or set(declared) != set(REQUIRED_MARKDOWN) or len(declared) != len(REQUIRED_MARKDOWN):
        errors.append("MANIFEST.json documents must list exactly the eight managed Markdown files")
    for name in PROHIBITED_SIDECARS:
        if (docs_dir / name).exists():
            errors.append(f"prohibited managed sidecar exists: {name}")


def load_manifest(path: Path, errors: list[str]) -> dict[str, object] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"invalid MANIFEST.json: {exc}")
        return None
    if not isinstance(value, dict):
        errors.append("MANIFEST.json root must be an object")
        return None
    return value


def validate(docs_dir: Path, source_root: Path) -> list[str]:
    errors: list[str] = []
    for name in [*REQUIRED_MARKDOWN, "MANIFEST.json"]:
        if not (docs_dir / name).is_file():
            errors.append(f"missing required file: {name}")
    manifest_path = docs_dir / "MANIFEST.json"
    if not manifest_path.is_file():
        return errors
    manifest = load_manifest(manifest_path, errors)
    if manifest is None:
        return errors
    now = datetime.now(timezone.utc)
    version = validate_manifest_core(manifest, now, errors)
    validate_instruction_references(manifest, version, source_root, now, errors)
    roots, prefixes = validate_repositories(manifest, source_root, errors)
    coverage_areas, coverage_documents = validate_coverage(manifest.get("coverage"), errors)
    findings = validate_findings(
        manifest.get("findings"), coverage_areas, source_root, roots, prefixes, errors
    )
    bodies = load_markdown_documents(
        docs_dir, version, now, source_root, roots, prefixes, errors
    )
    validate_protocol(bodies.get("README.md", ""), errors)
    validate_finding_visibility(findings, bodies, coverage_documents, errors)
    validate_release(version, bodies.get("RELEASES.md", ""), errors)
    validate_managed_artifacts(docs_dir, manifest.get("documents"), errors)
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
