"""Requirement-linked evaluations for the Data & Database Management Pack ([REQ-TRL-34..36])."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


class TestDataPackEvals(unittest.TestCase):
    """Verify database-standard, data pack skills, schema adherence, and routing ([REQ-TRL-34..36])."""

    def test_req_trl_34_database_standard_exists_and_resolves(self) -> None:
        """[REQ-TRL-34] docs/standards/database-standard.md exists, resolves via trellis_get_standard, and covers SQLi/migrations."""
        from trellis_mcp.tools import STANDARD_FILE_MAP, tool_trellis_get_standard

        std_path = REPO_ROOT / "docs" / "standards" / "database-standard.md"
        self.assertTrue(std_path.is_file(), f"Missing database standard file: {std_path}")
        self.assertIn("database-standard", STANDARD_FILE_MAP)

        res = tool_trellis_get_standard({"name": "database-standard"}, workspace_root=REPO_ROOT)
        self.assertFalse(res.get("isError", False))
        text = res["content"][0]["text"]

        # Verify key canonical sections
        self.assertIn("SQL Injection Defense", text)
        self.assertIn("Parameterized Queries", text)
        self.assertIn("Indexing Guidelines", text)
        self.assertIn("Connection Pooling", text)
        self.assertIn("Expand/Contract", text)

    def test_req_trl_35_data_pack_skills_conform_to_schema(self) -> None:
        """[REQ-TRL-35] Data pack skills exist, stay <=40 lines, and conform to Skill Card Schema."""
        expected_skills = [
            "pb-db-erd",
            "pb-db-sqli-defense",
            "pb-db-review",
            "pb-db-migration",
        ]
        index_file = REPO_ROOT / "skills" / "skills.index.json"
        self.assertTrue(index_file.is_file())
        index_data = json.loads(index_file.read_text(encoding="utf-8"))
        indexed_ids = {s["id"]: s for s in index_data.get("skills", [])}

        for sid in expected_skills:
            skill_path = REPO_ROOT / "skills" / "data" / sid / "SKILL.md"
            self.assertTrue(skill_path.is_file(), f"Missing skill file: {skill_path}")

            lines = skill_path.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(
                len(lines),
                40,
                f"Skill {sid} has {len(lines)} lines, exceeding the <=40 line budget",
            )

            content = "\n".join(lines)
            # Frontmatter check
            self.assertTrue(content.startswith("---\n"))
            self.assertIn("\n---\n", content[4:])
            fm_part = content[4:content.find("\n---\n", 4)]

            # Name & description
            desc_match = re.search(r"^description:\s*(.*?)$", fm_part, re.MULTILINE)
            self.assertIsNotNone(desc_match, f"Missing description in {sid}")
            desc = desc_match.group(1).strip()
            self.assertLessEqual(len(desc), 180, f"Description in {sid} exceeds 180 chars")
            self.assertIn("Use when", desc)
            self.assertIn("Not for", desc)

            # Metadata
            meta_match = re.search(r"^metadata:\s*\{([^}]+)\}", fm_part, re.MULTILINE)
            self.assertIsNotNone(meta_match, f"Missing metadata in {sid}")
            m_body = meta_match.group(1)
            self.assertIn("pack: data", m_body)

            # Standards referenced must exist on disk
            stds_match = re.search(r"standards:\s*\[([^\]]*)\]", m_body)
            self.assertIsNotNone(stds_match)
            stds = [s.strip().strip("'\"") for s in stds_match.group(1).split(",") if s.strip()]
            for std in stds:
                target_std = REPO_ROOT / "docs" / "standards" / f"{std}.md"
                self.assertTrue(
                    target_std.is_file(),
                    f"Skill {sid} references non-existent standard {std} ({target_std})",
                )

            # Index registration
            self.assertIn(sid, indexed_ids, f"Skill {sid} not registered in skills.index.json")
            entry = indexed_ids[sid]
            self.assertEqual(entry["pack"], "data")
            self.assertGreater(len(entry["triggers"]), 0)
            self.assertGreater(len(entry["not_for"]), 0)

            # Check standard sections & evidence-first Output Contract markers
            self.assertIn("## Gate", content)
            self.assertIn("## Fast Path", content)
            self.assertIn("## Deep Path", content)
            self.assertIn("## Output Contract", content)
            self.assertIn("**Answer:**", content)
            self.assertIn("**Evidence:**", content)
            self.assertIn("**Limits:**", content)
            self.assertIn("**Next Step:**", content)
            self.assertIn("## Budget & Stop", content)
            self.assertIn("## Verification", content)

        # Verify zero-weaponization guardrail in SQLi defense skill
        sqli_text = (REPO_ROOT / "skills" / "data" / "pb-db-sqli-defense" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Prohibit writing weaponized exploit payloads", sqli_text)
        self.assertIn("allowlist", sqli_text.lower())

    def test_req_trl_36_data_pack_routing_and_evals(self) -> None:
        """[REQ-TRL-36] trellis_skill_route accurately routes 3 golden prompts per data skill."""
        from trellis_mcp.tools import tool_trellis_skill_route

        golden_cases = [
            # pb-db-erd (3 golden tasks)
            ("generate mermaid er diagram from postgres ddl schema", "pb-db-erd", 1),
            ("draw entity relationship diagram for sqlalchemy models", "pb-db-erd", 1),
            ("visualize schema and foreign keys as database diagram", "pb-db-erd", 1),
            # pb-db-sqli-defense (3 golden tasks)
            ("detect and parameterize sql injection sinks and author benign negative tests", "pb-db-sqli-defense", 2),
            ("remediate sqli defense issue with parameterized statements", "pb-db-sqli-defense", 2),
            ("audit sql injection vulnerability in order by clause", "pb-db-sqli-defense", 2),
            # pb-db-review (3 golden tasks)
            ("review postgres explain analyze execution plan for slow queries and composite indexes", "pb-db-review", 2),
            ("fix n+1 query and inspect query plan buffer hits", "pb-db-review", 2),
            ("analyze composite index and deadlock risk on ledger table", "pb-db-review", 2),
            # pb-db-migration (3 golden tasks)
            ("plan zero-downtime expand contract database migration with rollback ddl", "pb-db-migration", 2),
            ("design schema migration and batched backfill script", "pb-db-migration", 2),
            ("create zero-downtime migration plan for column rename", "pb-db-migration", 2),
        ]

        for prompt, expected_id, expected_tier in golden_cases:
            res = tool_trellis_skill_route({"task": prompt}, workspace_root=REPO_ROOT)
            self.assertIn("skills", res, f"No skills key for prompt: {prompt}")
            self.assertGreater(len(res["skills"]), 0, f"Empty match for prompt: {prompt}")
            top = res["skills"][0]
            self.assertEqual(top["id"], expected_id, f"Prompt '{prompt}' routed to {top['id']} instead of {expected_id}")
            self.assertEqual(top["pack"], "data")
            self.assertEqual(top["tier"], expected_tier)
            if expected_tier == 2:
                self.assertIn("Tier 2", res.get("gate", ""))
