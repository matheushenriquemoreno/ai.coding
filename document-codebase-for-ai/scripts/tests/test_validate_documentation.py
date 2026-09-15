from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


MODULE_PATH = Path(__file__).parents[1] / "validate_documentation.py"
SPEC = importlib.util.spec_from_file_location("validate_documentation", MODULE_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ValidateDocumentationFindingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.source_root = Path(self.temp_dir.name)
        self.docs_dir = self.source_root / "docs" / "ai-context"
        self.docs_dir.mkdir(parents=True)

        (self.source_root / "AGENTS.md").write_text(
            "<!-- document-codebase-for-ai:start -->\n"
            "Leia docs/ai-context/README.md.\n"
            "<!-- document-codebase-for-ai:end -->\n",
            encoding="utf-8",
        )
        for relative in (
            "requirements/PRODUCT-REQUIREMENTS.md",
            "src/config.ts",
            "src/rate-limit.ts",
            "docs/adr/ADR-001.md",
            "docs/blocked.pdf",
        ):
            path = self.source_root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture\n", encoding="utf-8")

        self.manifest = self._base_manifest()
        self._write_package()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _base_manifest(self) -> dict[str, object]:
        timestamp = "2026-09-14T10:30:00-03:00"
        return {
            "schema_version": 2,
            "generated_by": "document-codebase-for-ai",
            "documentation_version": "2.0.0",
            "language": "pt-BR",
            "created_at": timestamp,
            "last_used_at": timestamp,
            "last_updated_at": timestamp,
            "status": "partial",
            "source_repositories": [{"path": ".", "revision": "abc1234", "dirty": False}],
            "exclusions": ["node_modules"],
            "documents": list(VALIDATOR.REQUIRED_MARKDOWN),
            "coverage": [
                {
                    "area": "configuration",
                    "status": "partial",
                    "documents": ["ENGINEERING-GUIDE.md"],
                    "source_paths": ["src/config.ts"],
                },
                {
                    "area": "rate-limit",
                    "status": "confirmed",
                    "documents": ["SYSTEM-OVERVIEW.md"],
                    "source_paths": ["src/rate-limit.ts"],
                },
            ],
            "findings": [
                {
                    "id": "FND-001",
                    "type": "gap",
                    "summary": "Prazo de retencao exigido nao foi encontrado.",
                    "impact": "A politica de descarte nao pode ser determinada.",
                    "affected_areas": ["configuration"],
                    "required_by": ["requirements/PRODUCT-REQUIREMENTS.md#RF-001"],
                    "inspected_sources": ["src/config.ts"],
                },
                {
                    "id": "FND-002",
                    "type": "documentation_divergence",
                    "summary": "A ADR e o codigo usam estrategias diferentes.",
                    "impact": "A ADR pode orientar manutencoes incorretas.",
                    "affected_areas": ["rate-limit"],
                    "authoritative_source": "src/rate-limit.ts#RateLimiter",
                    "conflicting_sources": ["docs/adr/ADR-001.md"],
                    "suggested_resolution": "Atualizar a ADR.",
                },
                {
                    "id": "FND-003",
                    "type": "analysis_limitation",
                    "summary": "Documento contratual relevante nao pode ser lido.",
                    "impact": "A cobertura de configuracao permanece parcial.",
                    "affected_areas": ["configuration"],
                    "blocked_sources": ["docs/blocked.pdf"],
                    "coverage_impact": "partial",
                },
            ],
            "instruction_references": [
                {
                    "path": "AGENTS.md",
                    "kind": "AGENTS.md",
                    "action": "unchanged",
                    "reference_path": "docs/ai-context/README.md",
                    "documentation_version": "2.0.0",
                    "last_structural_update": timestamp,
                }
            ],
        }

    def _write_package(self) -> None:
        timestamp = "2026-09-14T10:30:00-03:00"
        frontmatter = (
            "---\n"
            "title: Fixture\n"
            "documentation_version: 2.0.0\n"
            f"created_at: {timestamp}\n"
            f"last_used_at: {timestamp}\n"
            f"last_updated_at: {timestamp}\n"
            "source_revision: fixture@abc1234\n"
            "status: partial\n"
            "managed_by: document-codebase-for-ai\n"
            "---\n\n"
        )
        for name in VALIDATOR.REQUIRED_MARKDOWN:
            body = "# Fixture\n"
            if name == "RELEASES.md":
                body += "\n## [2.0.0] - 2026-09-14\n\n## Auditorias sem release\n"
            (self.docs_dir / name).write_text(frontmatter + body, encoding="utf-8")
        (self.docs_dir / "MANIFEST.json").write_text(
            json.dumps(self.manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def _validate(self) -> list[str]:
        self._write_package()
        return VALIDATOR.validate(self.docs_dir, self.source_root)

    def test_accepts_schema_two_with_all_finding_types(self) -> None:
        self.assertEqual([], self._validate())

    def test_rejects_schema_one_and_known_gaps(self) -> None:
        self.manifest["schema_version"] = 1
        self.manifest["known_gaps"] = []
        errors = self._validate()
        self.assertTrue(any("schema_version must be 2" in error for error in errors))
        self.assertTrue(any("must use findings instead of known_gaps" in error for error in errors))

    def test_gap_requires_basis_and_inspected_sources(self) -> None:
        gap = self.manifest["findings"][0]
        del gap["required_by"]
        gap["inspected_sources"] = []
        errors = self._validate()
        self.assertTrue(any("missing fields: required_by" in error for error in errors))
        self.assertTrue(any("inspected_sources must be a non-empty list" in error for error in errors))

    def test_divergence_and_limitation_require_type_specific_fields(self) -> None:
        divergence = self.manifest["findings"][1]
        divergence["conflicting_sources"] = []
        limitation = self.manifest["findings"][2]
        limitation["coverage_impact"] = "none"
        errors = self._validate()
        self.assertTrue(any("conflicting_sources must be a non-empty list" in error for error in errors))
        self.assertTrue(any("coverage_impact must be partial or blocking" in error for error in errors))

    def test_rejects_duplicate_ids_unknown_areas_and_missing_sources(self) -> None:
        second = self.manifest["findings"][1]
        second["id"] = "FND-001"
        second["affected_areas"] = ["unknown"]
        second["authoritative_source"] = "src/missing.ts"
        errors = self._validate()
        self.assertTrue(any("id is duplicated" in error for error in errors))
        self.assertTrue(any("unknown area" in error for error in errors))
        self.assertTrue(any("references a missing source" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
