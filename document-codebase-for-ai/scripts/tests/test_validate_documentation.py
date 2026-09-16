from __future__ import annotations

import importlib.util
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock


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
        self.timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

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
        return {
            "schema_version": 2,
            "generated_by": "document-codebase-for-ai",
            "documentation_version": "2.0.0",
            "language": "pt-BR",
            "created_at": self.timestamp,
            "last_used_at": self.timestamp,
            "last_updated_at": self.timestamp,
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
                    "last_structural_update": self.timestamp,
                }
            ],
        }

    def _write_package(self) -> None:
        frontmatter = (
            "---\n"
            "title: Fixture\n"
            "documentation_version: 2.0.0\n"
            f"created_at: {self.timestamp}\n"
            f"last_used_at: {self.timestamp}\n"
            f"last_updated_at: {self.timestamp}\n"
            "source_revision: fixture@abc1234\n"
            "status: partial\n"
            "managed_by: document-codebase-for-ai\n"
            "---\n\n"
        )
        for name in VALIDATOR.REQUIRED_MARKDOWN:
            body = "# Fixture\n"
            if name == "README.md":
                first, second, third = self.manifest["findings"]
                body += (
                    "\n## Protocolo de leitura para agentes\n"
                    "\n### Verificar atualidade do pacote\n"
                    "`git -C <repositorio> rev-parse --short HEAD`\n"
                    "`git -C <repositorio> status --short`\n"
                    "Compare com `source_repositories[].revision`; se divergir, "
                    "trate como potencialmente obsoleto.\n"
                    "\n### Leitura minima por tipo de tarefa\n"
                    "Leia a secao completa relacionada a tarefa.\n"
                    "\n### Recibo de contexto\n"
                    "- Revisao verificada: repositorio@revisao\n"
                    "- Documentos integrais: README.md\n"
                    "- Secoes completas: documento#titulo\n"
                    "- Evidencias abertas: arquivo#simbolo\n"
                    "- Omissoes ou bloqueios: nenhum\n"
                    "\n## Achados\n"
                    f"- [FND-001](ENGINEERING-GUIDE.md#fnd-001) — {first['summary']} "
                    f"Impacto: {first['impact']}\n"
                    f"- [FND-002](SYSTEM-OVERVIEW.md#fnd-002) — {second['summary']} "
                    f"Impacto: {second['impact']}\n"
                    f"- [FND-003](ENGINEERING-GUIDE.md#fnd-003) — {third['summary']} "
                    f"Impacto: {third['impact']}\n"
                )
            elif name == "SYSTEM-OVERVIEW.md":
                finding = self.manifest["findings"][1]
                body += self._finding_capsule(finding)
                body += "- Secao relacionada: [Contratos](API-AND-CONTRACTS.md#fixture)\n"
            elif name == "ENGINEERING-GUIDE.md":
                body += self._finding_capsule(self.manifest["findings"][0])
                body += self._finding_capsule(self.manifest["findings"][2])
            if name == "RELEASES.md":
                body += "\n## [2.0.0] - 2026-09-14\n\n## Auditorias sem release\n"
            (self.docs_dir / name).write_text(frontmatter + body, encoding="utf-8")
        (self.docs_dir / "MANIFEST.json").write_text(
            json.dumps(self.manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    @staticmethod
    def _finding_capsule(finding: dict[str, object]) -> str:
        lines = [f"\n## {finding['id']}\n"]
        for key in ("summary", "impact"):
            lines.append(f"- {key}: {finding[key]}\n")
        finding_type = str(finding["type"])
        for key in VALIDATOR.FINDING_TYPE_FIELDS[finding_type]:
            if key not in finding:
                continue
            value = finding[key]
            if isinstance(value, list):
                for item in value:
                    lines.append(f"- {key}: {item}\n")
            else:
                lines.append(f"- {key}: {value}\n")
        return "".join(lines)

    def _initialize_git_repo(self) -> str:
        if shutil.which("git") is None:
            self.skipTest("git is required for revision validation")

        def run(*args: str) -> str:
            result = subprocess.run(
                ["git", "-C", str(self.source_root), *args],
                check=True,
                capture_output=True,
                text=True,
            )
            return result.stdout.strip()

        run("init")
        run("config", "user.email", "fixture@example.test")
        run("config", "user.name", "Fixture")
        run(
            "add",
            "AGENTS.md",
            "requirements/PRODUCT-REQUIREMENTS.md",
            "src/config.ts",
            "src/rate-limit.ts",
            "docs/adr/ADR-001.md",
            "docs/blocked.pdf",
        )
        run("commit", "-m", "test: create fixture")
        revision = run("rev-parse", "--short", "HEAD")
        self.manifest["source_repositories"][0]["revision"] = revision
        return revision

    def _validate(self) -> list[str]:
        self._write_package()
        return VALIDATOR.validate(self.docs_dir, self.source_root)

    def test_accepts_schema_two_with_all_finding_types(self) -> None:
        self._initialize_git_repo()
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

    def test_requires_freshness_and_context_receipt_protocol(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        text = readme.read_text(encoding="utf-8")
        text = text.replace("### Verificar atualidade do pacote", "### Atualidade")
        text = text.replace("### Recibo de contexto", "### Registro")
        readme.write_text(text, encoding="utf-8")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("freshness section" in error for error in errors))
        self.assertTrue(any("context receipt section" in error for error in errors))

    def test_requires_context_receipt_fields(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace(
                "Evidencias abertas",
                "Fontes consultadas",
            ),
            encoding="utf-8",
        )

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("opened evidence receipt field" in error for error in errors))

    def test_requires_findings_in_thematic_markdown(self) -> None:
        self._write_package()
        overview = self.docs_dir / "SYSTEM-OVERVIEW.md"
        overview.write_text(
            overview.read_text(encoding="utf-8").replace("FND-002", "FND-X02"),
            encoding="utf-8",
        )

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(
            any("finding FND-002 is not visible in a thematic document" in error for error in errors)
        )

    def test_requires_complete_divergence_capsule(self) -> None:
        self._write_package()
        overview = self.docs_dir / "SYSTEM-OVERVIEW.md"
        overview.write_text(
            overview.read_text(encoding="utf-8").replace(
                "src/rate-limit.ts#RateLimiter",
                "src/rate-limit.ts",
            ),
            encoding="utf-8",
        )

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("exactly one complete thematic capsule; found 0" in error for error in errors))

    def test_rejects_directory_as_factual_evidence(self) -> None:
        self._write_package()
        overview = self.docs_dir / "SYSTEM-OVERVIEW.md"
        with overview.open("a", encoding="utf-8") as stream:
            stream.write("\nFato amplo. [source: src]\n")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("uses a directory as factual evidence" in error for error in errors))

    def test_rejects_broken_local_link(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        with readme.open("a", encoding="utf-8") as stream:
            stream.write("\n[Documento ausente](MISSING.md)\n")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("has a broken local link" in error for error in errors))

    def test_rejects_future_timestamp(self) -> None:
        future = datetime.now(timezone.utc) + timedelta(hours=1)
        self.manifest["created_at"] = future.isoformat()

        errors = self._validate()

        self.assertTrue(any("created_at must not be in the future" in error for error in errors))

    def test_accepts_timestamp_within_future_tolerance(self) -> None:
        near_future = datetime.now(timezone.utc) + timedelta(minutes=4)
        self.manifest["created_at"] = near_future.isoformat()

        errors = self._validate()

        self.assertFalse(
            any("MANIFEST.json created_at must not be in the future" in error for error in errors)
        )

    def test_rejects_future_frontmatter_timestamp(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        readme.write_text(
            readme.read_text(encoding="utf-8").replace(self.timestamp, future),
            encoding="utf-8",
        )

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("README.md created_at must not be in the future" in error for error in errors))

    def test_rejects_future_instruction_reference_timestamp(self) -> None:
        future = datetime.now(timezone.utc) + timedelta(hours=1)
        reference = self.manifest["instruction_references"][0]
        reference["last_structural_update"] = future.isoformat()

        errors = self._validate()

        self.assertTrue(
            any("last_structural_update must not be in the future" in error for error in errors)
        )

    def test_rejects_current_package_with_revision_different_from_head(self) -> None:
        current_revision = self._initialize_git_repo()
        wrong_revision = "deadbee" if not current_revision.startswith("deadbee") else "abcdef0"
        self.manifest["source_repositories"][0]["revision"] = wrong_revision
        self.manifest["status"] = "current"

        errors = self._validate()

        self.assertTrue(any("revision differs from Git HEAD" in error for error in errors))

    def test_git_head_does_not_use_parent_repository(self) -> None:
        completed = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout=str(self.source_root.parent),
            stderr="",
        )
        with mock.patch.object(VALIDATOR.subprocess, "run", return_value=completed) as run:
            self.assertIsNone(VALIDATOR.git_head(self.source_root))
        self.assertEqual(1, run.call_count)

    def test_skips_git_check_for_fingerprint_revision(self) -> None:
        self.manifest["source_repositories"][0]["revision"] = "fingerprint:abcdef0"
        self.manifest["status"] = "current"

        with mock.patch.object(VALIDATOR, "git_head") as git_head:
            errors = self._validate()

        git_head.assert_not_called()
        self.assertFalse(any("revision differs from Git HEAD" in error for error in errors))

    def test_accepts_directory_inventory_in_codebase_map(self) -> None:
        self._write_package()
        codebase_map = self.docs_dir / "CODEBASE-MAP.md"
        with codebase_map.open("a", encoding="utf-8") as stream:
            stream.write("\nInventario de fontes. [source: src]\n")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertFalse(any("uses a directory as factual evidence" in error for error in errors))

    def test_accepts_encoded_local_link_with_query_fragment_and_title(self) -> None:
        self._write_package()
        linked = self.docs_dir / "guide file.md"
        linked.write_text("# Guide\n", encoding="utf-8")
        readme = self.docs_dir / "README.md"
        with readme.open("a", encoding="utf-8") as stream:
            stream.write('\n[Guia](<guide%20file.md?mode=1#guide> "titulo")\n')

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertFalse(any("has a broken local link" in error for error in errors))

    def test_rejects_broken_local_link_anchor(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        with readme.open("a", encoding="utf-8") as stream:
            stream.write("\n[Secao ausente](API-AND-CONTRACTS.md#nao-existe)\n")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("has a broken local link anchor" in error for error in errors))

    def test_requires_exact_managed_document_list(self) -> None:
        self.manifest["documents"].append("EXTRA.md")

        errors = self._validate()

        self.assertTrue(any("must list exactly the eight managed Markdown files" in error for error in errors))

    def test_rejects_prohibited_sidecar(self) -> None:
        self._write_package()
        (self.docs_dir / "FINDINGS.md").write_text("# Findings\n", encoding="utf-8")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("prohibited managed sidecar exists" in error for error in errors))

    def test_requires_readme_summary_and_impact(self) -> None:
        self._write_package()
        readme = self.docs_dir / "README.md"
        summary = self.manifest["findings"][0]["summary"]
        readme.write_text(readme.read_text(encoding="utf-8").replace(summary, "Resumo curto."), encoding="utf-8")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("FND-001 must include its summary" in error for error in errors))

    def test_requires_exactly_one_complete_capsule(self) -> None:
        self._write_package()
        api = self.docs_dir / "API-AND-CONTRACTS.md"
        with api.open("a", encoding="utf-8") as stream:
            stream.write(self._finding_capsule(self.manifest["findings"][1]))

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("exactly one complete thematic capsule; found 2" in error for error in errors))

    def test_requires_backlink_from_secondary_area(self) -> None:
        finding = self.manifest["findings"][1]
        finding["affected_areas"] = ["rate-limit", "configuration"]
        self._write_package()
        guide = self.docs_dir / "ENGINEERING-GUIDE.md"
        with guide.open("a", encoding="utf-8") as stream:
            stream.write("\n### FND-002 em configuracao\nResumo curto sem backlink.\n")

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("must link back to its canonical capsule" in error for error in errors))

    def test_requires_related_section_link_in_divergence_capsule(self) -> None:
        self._write_package()
        overview = self.docs_dir / "SYSTEM-OVERVIEW.md"
        overview.write_text(
            overview.read_text(encoding="utf-8").replace(
                "- Secao relacionada: [Contratos](API-AND-CONTRACTS.md#fixture)\n",
                "",
            ),
            encoding="utf-8",
        )

        errors = VALIDATOR.validate(self.docs_dir, self.source_root)

        self.assertTrue(any("divergence capsule must link to a related Markdown section" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
