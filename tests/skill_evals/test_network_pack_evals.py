"""Requirement-linked evaluations for the Network Engineering & Triage Pack ([REQ-TRL-40..42])."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


class TestNetworkPackEvals(unittest.TestCase):
    """Verify network-standard, network pack skills, schema adherence, and routing ([REQ-TRL-40..42])."""

    def test_req_trl_40_network_standard_exists_and_resolves(self) -> None:
        """[REQ-TRL-40] docs/standards/network-standard.md exists, resolves via trellis_get_standard, and covers triage/firewall/resilience."""
        from trellis_mcp.tools import STANDARD_FILE_MAP, tool_trellis_get_standard

        std_path = REPO_ROOT / "docs" / "standards" / "network-standard.md"
        self.assertTrue(std_path.is_file(), f"Missing network standard file: {std_path}")
        self.assertIn("network-standard", STANDARD_FILE_MAP)

        res = tool_trellis_get_standard({"name": "network-standard"}, workspace_root=REPO_ROOT)
        self.assertFalse(res.get("isError", False))
        text = res["content"][0]["text"]

        for required_term in (
            "Diagnostic Ladder",
            "DNS",
            "TCP",
            "TLS",
            "Default-Deny",
            "Reverse Proxy",
            "CIDR",
            "Jitter",
            "Circuit Breaker",
        ):
            self.assertIn(required_term, text, f"Missing '{required_term}' in network-standard.md")

    def test_req_trl_41_network_pack_skills_conform_to_schema(self) -> None:
        """[REQ-TRL-41] Network pack skills stay <=40 lines, enforce read-only triage, and follow Skill Card Schema."""
        expected_skills = [
            "pb-net-diagnose",
            "pb-net-review",
            "pb-net-design",
        ]
        index_file = REPO_ROOT / "skills" / "skills.index.json"
        self.assertTrue(index_file.is_file())
        index_data = json.loads(index_file.read_text(encoding="utf-8"))
        indexed_ids = {s["id"]: s for s in index_data.get("skills", [])}

        for sid in expected_skills:
            skill_path = REPO_ROOT / "skills" / "network" / sid / "SKILL.md"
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
            self.assertIn("pack: network", m_body)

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
            self.assertEqual(entry["pack"], "network")
            self.assertGreater(len(entry["triggers"]), 0)
            self.assertGreater(len(entry["not_for"]), 0)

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

        # Verify read-only diagnostic safety guardrail and layered ladder in pb-net-diagnose
        diag_text = (
            REPO_ROOT / "skills" / "network" / "pb-net-diagnose" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("read-only", diag_text.lower())
        for layer in ("DNS", "TCP", "TLS", "HTTP"):
            self.assertIn(layer, diag_text, f"Missing layer '{layer}' in pb-net-diagnose")

    def test_req_trl_42_network_pack_routing_and_evals(self) -> None:
        """[REQ-TRL-42] trellis_skill_route accurately routes 3 golden prompts per network skill."""
        from trellis_mcp.tools import tool_trellis_skill_route

        golden_cases = [
            # pb-net-diagnose (3 golden tasks)
            ("troubleshoot dns resolution tcp handshake and tls timeout to upstream api", "pb-net-diagnose", 1),
            ("run layered network triage ladder for connection refused and http 502 error", "pb-net-diagnose", 1),
            ("diagnose tls handshake failure and socket timeout using read-only network diagnostics", "pb-net-diagnose", 1),
            # pb-net-review (3 golden tasks)
            ("audit open ports firewall rules and tls cipher suites on production vm", "pb-net-review", 2),
            ("check reverse proxy timeouts and exposed listening ports for default-deny compliance", "pb-net-review", 2),
            ("inspect firewall exposure winrm listener and nginx tls configuration", "pb-net-review", 2),
            # pb-net-design (3 golden tasks)
            ("design network architecture zone boundaries cidr subnets and circuit breaker thresholds", "pb-net-design", 2),
            ("specify http keep-alive connection pooling limits and retry backoff with jitter", "pb-net-design", 2),
            ("architect private subnet cidr planning and egress gateway boundaries", "pb-net-design", 2),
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
            self.assertEqual(top["pack"], "network")
            self.assertEqual(top["tier"], expected_tier)
            if expected_tier == 2:
                self.assertIn("Tier 2", res.get("gate", ""))
