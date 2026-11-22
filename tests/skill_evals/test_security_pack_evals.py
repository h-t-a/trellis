"""Requirement-linked evaluations for the Cybersecurity & Governance Pack ([REQ-TRL-37..39])."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


class TestSecurityPackEvals(unittest.TestCase):
    """Verify threat-modeling standard, security pack skills, alias, guardrails, and routing ([REQ-TRL-37..39])."""

    def test_req_trl_37_threat_modeling_standard_exists_and_resolves(self) -> None:
        """[REQ-TRL-37] docs/standards/threat-modeling-guide.md exists, resolves via trellis_get_standard (canonical & alias), and covers STRIDE/compliance."""
        from trellis_mcp.tools import STANDARD_FILE_MAP, tool_trellis_get_standard

        std_path = REPO_ROOT / "docs" / "standards" / "threat-modeling-guide.md"
        self.assertTrue(std_path.is_file(), f"Missing threat-modeling-guide standard file: {std_path}")
        self.assertIn("threat-modeling-guide", STANDARD_FILE_MAP)

        res = tool_trellis_get_standard({"name": "threat-modeling-guide"}, workspace_root=REPO_ROOT)
        self.assertFalse(res.get("isError", False))
        alias_res = tool_trellis_get_standard({"name": "threat-modeling"}, workspace_root=REPO_ROOT)
        self.assertFalse(alias_res.get("isError", False))
        text = res["content"][0]["text"]

        # Verify canonical methodology, compliance frameworks, and zero-weaponization controls
        for required_term in (
            "STRIDE",
            "Trust Boundaries",
            "Abuse Cases",
            "OWASP ASVS",
            "NIST",
            "ISO 27001",
            "SOC 2",
            "BIAN",
            "EU AI Act",
            "Zero-Weaponization",
        ):
            self.assertIn(required_term, text, f"Missing '{required_term}' in threat-modeling-guide.md")

    def test_req_trl_38_security_pack_skills_and_alias_conform_to_schema(self) -> None:
        """[REQ-TRL-38] Security pack skills stay <=40 lines, enforce zero-weaponization, and alias pb-security-audit."""
        expected_skills = [
            "pb-sec-threat-model",
            "pb-sec-review",
            "pb-sec-standards-map",
            "pb-sec-defense-tests",
        ]
        index_file = REPO_ROOT / "skills" / "skills.index.json"
        self.assertTrue(index_file.is_file())
        index_data = json.loads(index_file.read_text(encoding="utf-8"))
        indexed_ids = {s["id"]: s for s in index_data.get("skills", [])}

        for sid in expected_skills:
            skill_path = REPO_ROOT / "skills" / "security" / sid / "SKILL.md"
            self.assertTrue(skill_path.is_file(), f"Missing skill file: {skill_path}")

            lines = skill_path.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(
                len(lines),
                40,
                f"Skill {sid} has {len(lines)} lines, exceeding the <=40 line budget",
            )

            content = "\n".join(lines)
            self.assertTrue(content.startswith("---\n"))
            self.assertIn("\n---\n", content[4:])
            fm_part = content[4 : content.find("\n---\n", 4)]

            desc_match = re.search(r"^description:\s*(.*?)$", fm_part, re.MULTILINE)
            self.assertIsNotNone(desc_match, f"Missing description in {sid}")
            desc = desc_match.group(1).strip()
            self.assertLessEqual(len(desc), 180, f"Description in {sid} exceeds 180 chars")
            self.assertIn("Use when", desc)
            self.assertIn("Not for", desc)

            meta_match = re.search(r"^metadata:\s*\{([^}]+)\}", fm_part, re.MULTILINE)
            self.assertIsNotNone(meta_match, f"Missing metadata in {sid}")
            m_body = meta_match.group(1)
            self.assertIn("pack: security", m_body)

            stds_match = re.search(r"standards:\s*\[([^\]]*)\]", m_body)
            self.assertIsNotNone(stds_match)
            stds = [s.strip().strip("'\"") for s in stds_match.group(1).split(",") if s.strip()]
            for std in stds:
                target_std = REPO_ROOT / "docs" / "standards" / f"{std}.md"
                self.assertTrue(
                    target_std.is_file(),
                    f"Skill {sid} references non-existent standard {std} ({target_std})",
                )

            self.assertIn(sid, indexed_ids, f"Skill {sid} not registered in skills.index.json")
            entry = indexed_ids[sid]
            self.assertEqual(entry["pack"], "security")
            self.assertGreater(len(entry["triggers"]), 0)
            self.assertGreater(len(entry["not_for"]), 0)

            # Universal Skill Card Schema & Output Contract markers
            for section in (
                "## Gate",
                "## Fast Path",
                "## Deep Path",
                "## Output Contract",
                "**Answer:**",
                "**Evidence:**",
                "**Limits:**",
                "**Next Step:**",
                "## Budget & Stop",
                "## Verification",
            ):
                self.assertIn(section, content, f"Missing '{section}' in {sid}")

        # Zero-weaponization guardrail in pb-sec-defense-tests
        defense_text = (
            REPO_ROOT / "skills" / "security" / "pb-sec-defense-tests" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("weaponized", defense_text.lower())
        self.assertIn("benign", defense_text.lower())

        # Backward-compatible alias from pb-security-audit -> pb-sec-review
        alias_path = REPO_ROOT / "skills" / "core" / "pb-security-audit" / "SKILL.md"
        alias_text = alias_path.read_text(encoding="utf-8")
        self.assertIn("pb-sec-review", alias_text)
        self.assertEqual(indexed_ids["pb-security-audit"].get("alias_of"), "pb-sec-review")

    def test_req_trl_39_security_pack_routing_and_evals(self) -> None:
        """[REQ-TRL-39] trellis_skill_route accurately routes 3 golden prompts per security skill."""
        from trellis_mcp.tools import tool_trellis_skill_route

        golden_cases = [
            # pb-sec-threat-model (3 golden tasks)
            ("perform stride threat modeling and map trust boundaries for payment webhook", "pb-sec-threat-model", 2),
            ("build abuse cases and stride per element threat model for oauth login", "pb-sec-threat-model", 2),
            ("analyze entry points and trust boundaries for new file upload feature", "pb-sec-threat-model", 2),
            # pb-sec-review (3 golden tasks)
            ("run owasp top 10 vulnerability review on authentication and ssrf sinks", "pb-sec-review", 2),
            ("perform security code review checking authz cryptography and sensitive data logging", "pb-sec-review", 2),
            ("audit code changes for ssrf injection sinks and broken access control", "pb-sec-review", 2),
            # pb-sec-standards-map (3 golden tasks)
            ("map security controls to owasp asvs nist ssdf and iso 27001 compliance", "pb-sec-standards-map", 1),
            ("generate compliance mapping for soc 2 bian banking and eu ai act", "pb-sec-standards-map", 1),
            ("crosswalk feature security controls against nist 800-218 and iso 27001", "pb-sec-standards-map", 1),
            # pb-sec-defense-tests (3 golden tasks)
            ("write benign security defense tests proving authz blocks unauthorized access", "pb-sec-defense-tests", 2),
            ("author negative security tests for ssrf allowlist and malformed input rejection", "pb-sec-defense-tests", 2),
            ("create security regression tests verifying rate limit and csrf defense controls", "pb-sec-defense-tests", 2),
        ]

        for prompt, expected_id, expected_tier in golden_cases:
            res = tool_trellis_skill_route({"task": prompt}, workspace_root=REPO_ROOT)
            self.assertIn("skills", res, f"No skills key for prompt: {prompt}")
            self.assertGreater(len(res["skills"]), 0, f"Empty match for prompt: {prompt}")
            top = res["skills"][0]
            self.assertEqual(
                top["id"],
                expected_id,
                f"Prompt '{prompt}' routed to {top['id']} instead of {expected_id}",
            )
            self.assertEqual(top["pack"], "security")
            self.assertEqual(top["tier"], expected_tier)
            if expected_tier == 2:
                self.assertIn("Tier 2", res.get("gate", ""))
