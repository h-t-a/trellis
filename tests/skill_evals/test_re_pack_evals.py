"""Requirement-linked evaluations for the Authorized Reverse Engineering Pack ([REQ-TRL-43..45])."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


class TestRePackEvals(unittest.TestCase):
    """Verify re-policy standard, mandatory Tier 3 auth gate, clean-room rules, and routing ([REQ-TRL-43..45])."""

    def test_req_trl_43_re_policy_and_authorization_gate_rejection(self) -> None:
        """[REQ-TRL-43] docs/standards/re-policy.md resolves and check_re_authorization blocks missing/incomplete auth files."""
        from trellis_mcp.tools import (
            STANDARD_FILE_MAP,
            check_re_authorization,
            tool_trellis_get_standard,
            tool_trellis_skill_route,
        )

        std_path = REPO_ROOT / "docs" / "standards" / "re-policy.md"
        self.assertTrue(std_path.is_file(), f"Missing re-policy standard file: {std_path}")
        self.assertIn("re-policy", STANDARD_FILE_MAP)

        res = tool_trellis_get_standard({"name": "re-policy"}, workspace_root=REPO_ROOT)
        self.assertFalse(res.get("isError", False))
        text = res["content"][0]["text"]

        for required_term in (
            "Authorization Gate",
            "docs/re/",
            "Lab Isolation",
            "Static",
            "Hypothesis",
            "Clean-Room",
            "Zero-Weaponization",
        ):
            self.assertIn(required_term, text, f"Missing '{required_term}' in re-policy.md")

        # Programmatic Tier 3 authorization gate check in an isolated workspace
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "trellis"
            ws.mkdir(parents=True)

            # 1. Missing authorization file must FAIL closed (BLOCKED)
            ok, msg = check_re_authorization("legacy-parser", workspace_root=ws)
            self.assertFalse(ok)
            self.assertIn("BLOCKED", msg)
            self.assertIn("pb-re-authorize", msg)

            # 2. Path traversal target must be rejected
            ok_trav, msg_trav = check_re_authorization("../escape", workspace_root=ws)
            self.assertFalse(ok_trav)
            self.assertIn("BLOCKED", msg_trav)

            # 3. Incomplete authorization file (missing Human Approver) must FAIL closed
            auth_dir = ws / "docs" / "re"
            auth_dir.mkdir(parents=True)
            auth_file = auth_dir / "legacy-parser-authorization.md"
            auth_file.write_text(
                "# Authorization: legacy-parser\n"
                "- **Ownership Basis:** Own legacy component\n"
                "- **Authorized Scope:** Static binary inspection only\n",
                encoding="utf-8",
            )
            ok_inc, msg_inc = check_re_authorization("legacy-parser", workspace_root=ws)
            self.assertFalse(ok_inc)
            self.assertIn("BLOCKED", msg_inc)

            # 4. Complete UNSIGNED authorization file must STILL be BLOCKED ([REQ-TRL-46])
            auth_file.write_text(
                "# Authorization: legacy-parser\n"
                "- **Ownership Basis:** Own legacy internal software recovery\n"
                "- **Authorized Scope:** Static analysis of libparser.so in offline container\n"
                "- **Lab Isolation:** Network-isolated ephemeral VM snapshot\n"
                "- **Human Approver:** Jane Engineer (2026-11-22)\n",
                encoding="utf-8",
            )
            ok_unsigned, msg_unsigned = check_re_authorization("legacy-parser", workspace_root=ws)
            self.assertFalse(ok_unsigned)
            self.assertIn("BLOCKED", msg_unsigned)

            # 5. Human Ed25519-signed authorization record with live SHA-256 and <=30d expiry PASSES
            from trellis_mcp.signing import find_ssh_keygen
            from trellis_mcp.tools import create_re_authorization

            ssh_keygen = find_ssh_keygen()
            if ssh_keygen:
                key_dir = Path(tmp) / "human_keys"
                key_dir.mkdir()
                priv_key = key_dir / "approver_ed25519"
                proc = subprocess.run(
                    [ssh_keygen, "-q", "-t", "ed25519", "-N", "", "-C", "jane@example.test", "-f", str(priv_key)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                pub_parts = priv_key.with_suffix(".pub").read_text(encoding="utf-8").strip().split()
                (auth_dir / "allowed_signers").write_text(
                    f"jane@example.test {pub_parts[0]} {pub_parts[1]}\n",
                    encoding="utf-8",
                )
                sample_bin = ws / "libparser.so"
                sample_bin.write_bytes(b"\x7fELF-sample-legacy-parser")
                create_re_authorization(
                    target="legacy-parser",
                    artifact_path=sample_bin,
                    ownership_basis="Own legacy internal software recovery",
                    authorized_scope="Static analysis of libparser.so in offline container",
                    lab_isolation="Network-isolated ephemeral VM snapshot",
                    human_approver="Jane Engineer",
                    expires_days=7,
                    signing_key=priv_key,
                    workspace_root=ws,
                )
                ok_pass, msg_pass = check_re_authorization(
                    "legacy-parser", workspace_root=ws, artifact_path=sample_bin
                )
                self.assertTrue(ok_pass, msg_pass)
                self.assertIn("AUTHORIZED", msg_pass)

        # Verify trellis_skill_route flags authorization gate prerequisite when target is unauthorized
        route_unauth = tool_trellis_skill_route(
            {
                "task": "reverse engineer legacy binary behavior with static disassembly and hypothesis log",
                "target": "unapproved-target",
            },
            workspace_root=REPO_ROOT,
        )
        self.assertEqual(route_unauth["skills"][0]["id"], "pb-re-authorize")
        self.assertFalse(route_unauth.get("authorized", True))
        self.assertIn("Tier 3", route_unauth.get("gate", ""))

    def test_req_trl_44_re_pack_skills_conform_to_schema_and_guardrails(self) -> None:
        """[REQ-TRL-44] Reverse engineering skills stay <=40 lines and enforce auth gate, evidence-first, and clean-room rules."""
        expected_skills = [
            "pb-re-authorize",
            "pb-re-understand",
            "pb-re-document",
        ]
        index_file = REPO_ROOT / "skills" / "skills.index.json"
        self.assertTrue(index_file.is_file())
        index_data = json.loads(index_file.read_text(encoding="utf-8"))
        indexed_ids = {s["id"]: s for s in index_data.get("skills", [])}

        for sid in expected_skills:
            skill_path = REPO_ROOT / "skills" / "reverse" / sid / "SKILL.md"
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
            self.assertIn("pack: reverse", m_body)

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
            self.assertEqual(entry["pack"], "reverse")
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

        # Verify mandatory guardrails in each RE skill
        understand_text = (
            REPO_ROOT / "skills" / "reverse" / "pb-re-understand" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("docs/re/<target>-authorization.md", understand_text)
        self.assertIn("pb-re-authorize", understand_text)
        self.assertIn("hypothesis", understand_text.lower())

        doc_text = (
            REPO_ROOT / "skills" / "reverse" / "pb-re-document" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("clean-room", doc_text.lower())
        self.assertIn("copyrighted", doc_text.lower())

    def test_req_trl_45_re_pack_routing_and_all_packs_install(self) -> None:
        """[REQ-TRL-45] trellis_skill_route routes 3 golden prompts per RE skill and --packs all installs all 5 packs."""
        from trellis_mcp.installer import install_global
        from trellis_mcp.tools import tool_trellis_skill_route

        golden_cases = [
            # pb-re-authorize (3 golden tasks)
            ("authorize reverse engineering ownership basis and lab isolation gate", "pb-re-authorize", 3),
            ("create docs/re authorization file before inspecting legacy binary", "pb-re-authorize", 3),
            ("verify re authorization scope and human approver sign-off", "pb-re-authorize", 3),
            # pb-re-understand (3 golden tasks)
            ("reverse engineer authorized legacy binary with static analysis and hypothesis log", "pb-re-understand", 3),
            ("inspect decompiled block byte offset and symbol table for unfamiliar protocol", "pb-re-understand", 3),
            ("trace authorized legacy component behavior using static before dynamic analysis", "pb-re-understand", 3),
            # pb-re-document (3 golden tasks)
            ("write clean-room specification and mermaid sequence diagram from re findings", "pb-re-document", 2),
            ("document legacy api signatures and data contracts without copyrighted decompiled source", "pb-re-document", 2),
            ("produce clean-room protocol spec and state diagram after reverse engineering", "pb-re-document", 2),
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
            self.assertEqual(top["pack"], "reverse")
            self.assertEqual(top["tier"], expected_tier)
            if expected_tier == 3:
                self.assertIn("Tier 3", res.get("gate", ""))

        # Verify install_global with packs=["all"] installs all 32 skills across all 5 packs
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            out = install_global(REPO_ROOT, home_dir=fake_home, packs=["all"])
            self.assertIn("32 skills", out)
            for sample_skill in (
                "pb-plan",
                "pb-db-erd",
                "pb-sec-threat-model",
                "pb-net-diagnose",
                "pb-re-authorize",
                "pb-re-understand",
                "pb-re-document",
            ):
                self.assertTrue(
                    (fake_home / ".claude" / "skills" / sample_skill / "SKILL.md").is_file(),
                    f"Missing globally installed skill: {sample_skill}",
                )
