"""Core Pack Skill Card Schema & Golden Routing Evals ([REQ-TRL-60])."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

CORE_SKILLS: tuple[str, ...] = (
    "pb-data-classification",
    "pb-doc",
    "pb-enhance",
    "pb-git-convention",
    "pb-handoff",
    "pb-knowledge",
    "pb-mcp-audit",
    "pb-perf-test",
    "pb-pipeline",
    "pb-plan",
    "pb-rca",
    "pb-release-check",
    "pb-review",
    "pb-route",
    "pb-security-audit",
    "pb-spec",
    "pb-synthesize",
    "pb-test-writer",
)

REQUIRED_SECTIONS: tuple[str, ...] = (
    "## Gate",
    "## Fast Path",
    "## Deep Path",
    "## Output Contract",
    "## Budget & Stop",
    "## Verification",
)


class TestCorePackEvals(unittest.TestCase):
    """Verify all 18 core skills enforce the 6-section Skill Card schema and deterministic routing ([REQ-TRL-60])."""

    def test_req_trl_60_core_pack_skills_conform_to_six_section_card_schema(self) -> None:
        """[REQ-TRL-60] All 18 core skills stay <=40 lines and implement the 6-section Skill Card schema enforced by doctor."""
        from trellis_mcp.tools import tool_trellis_doctor

        index_data = json.loads((REPO_ROOT / "skills" / "skills.index.json").read_text(encoding="utf-8"))
        indexed_ids = {s["id"]: s for s in index_data.get("skills", [])}

        for sid in CORE_SKILLS:
            self.assertIn(sid, indexed_ids, f"{sid} missing from skills/skills.index.json")
            self.assertEqual(indexed_ids[sid]["pack"], "core")

            skill_path = REPO_ROOT / "skills" / "core" / sid / "SKILL.md"
            self.assertTrue(skill_path.is_file(), f"Missing canonical core skill: {skill_path}")
            content = skill_path.read_text(encoding="utf-8")
            lines = content.splitlines()
            self.assertLessEqual(len(lines), 40, f"{sid} exceeds 40-line cap ({len(lines)} lines)")

            self.assertTrue(content.startswith("---\n"), f"{sid} missing YAML frontmatter")
            fm = content[4:content.find("\n---\n", 4)]
            desc_m = re.search(r"^description:\s*(.*?)$", fm, re.MULTILINE)
            self.assertIsNotNone(desc_m, f"{sid} missing description")
            desc = desc_m.group(1).strip() if desc_m else ""
            self.assertLessEqual(len(desc), 180, f"{sid} description > 180 chars ({len(desc)})")
            self.assertIn("Use when", desc, f"{sid} description missing 'Use when'")
            self.assertIn("Not for", desc, f"{sid} description missing 'Not for'")

            for section in REQUIRED_SECTIONS:
                self.assertIn(section, content, f"{sid} missing required section '{section}'")
            for contract_field in ("**Answer:**", "**Evidence:**", "**Limits:**", "**Next Step:**"):
                self.assertIn(contract_field, content, f"{sid} missing Output Contract field '{contract_field}'")

        # Doctor must flag a skill card missing any of the 6 required sections
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "trellis"
            sk_dir = ws / "skills" / "core" / "pb-incomplete-card"
            sk_dir.mkdir(parents=True)
            (ws / "docs" / "standards").mkdir(parents=True)
            (ws / "docs" / "standards" / "testing-standard.md").write_text("# Test\n", encoding="utf-8")
            (sk_dir / "SKILL.md").write_text(
                "---\n"
                "name: pb-incomplete-card\n"
                "description: Use when testing doctor card schema. Not for production.\n"
                "metadata: {pack: core, tier: 1, quota_class: S, standards: [testing-standard]}\n"
                "---\n\n"
                "# Incomplete Skill\n\n"
                "## Execution Steps\n1. Do work.\n",
                encoding="utf-8",
            )
            doc_txt = tool_trellis_doctor({"workspace_path": str(ws)})["content"][0]["text"]
            self.assertIn("**ISSUES_FOUND**", doc_txt)
            self.assertIn("## Gate", doc_txt)
            self.assertIn("## Output Contract", doc_txt)

    def test_req_trl_60_core_pack_golden_routing(self) -> None:
        """[REQ-TRL-60] trellis_skill_route accurately routes golden prompts across all 18 core skills."""
        from trellis_mcp.tools import tool_trellis_skill_route

        golden_cases: list[tuple[str, str]] = [
            ("classify data into confidential tier and scan pii or pan scan", "pb-data-classification"),
            ("run doc audit and scaffold documentation with diataxis and adr", "pb-doc"),
            ("analyze big-o time space complexity and optimize performance io round-trips", "pb-enhance"),
            ("check conventional commits format branch name and pre-push check", "pb-git-convention"),
            ("save state and generate compact context session handoff summary", "pb-handoff"),
            ("run knowledge search and prior rca search across standards", "pb-knowledge"),
            ("run mcp audit to verify mcp provenance and tool budget telemetry", "pb-mcp-audit"),
            ("design performance test with littles law load test and latency sla", "pb-perf-test"),
            ("orchestrate stages and enforce workflow governance stage transition", "pb-pipeline"),
            ("scope task estimate cost and draft implementation plan for tier 2 approval", "pb-plan"),
            ("debug failing test deadlock and run root cause rca", "pb-rca"),
            ("run release check for deployment verification and rollback plan", "pb-release-check"),
            ("perform pre-pr pull request review and definition of done dod check", "pb-review"),
            ("route model selection for on-prem model or litellm config", "pb-route"),
            ("run security audit and ai boundary audit with credential scan", "pb-security-audit"),
            ("author micro-spec and traceable specification with requirements", "pb-spec"),
            ("synthesize cross-model consensus and model divergence agreement matrix", "pb-synthesize"),
            ("write failing tests using tdd test driven req test verification", "pb-test-writer"),
        ]

        for prompt, expected_skill in golden_cases:
            res = tool_trellis_skill_route({"task": prompt}, workspace_root=REPO_ROOT)
            self.assertFalse(res.get("isError", False), f"Route error for {prompt!r}: {res}")
            top_id = res["skills"][0]["id"] if res.get("skills") else None
            self.assertEqual(
                top_id,
                expected_skill,
                f"Expected `{expected_skill}` for {prompt!r}, got `{top_id}` (top3={[s['id'] for s in res.get('skills', [])[:3]]})",
            )


if __name__ == "__main__":
    unittest.main()
