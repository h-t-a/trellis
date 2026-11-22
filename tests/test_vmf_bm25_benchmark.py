"""Held-Out Retrieval Benchmark: Okapi BM25 vs Sparse TF-IDF Cosine (vMF) vs Hybrid ([REQ-TRL-29, REQ-TRL-58]).

Evaluates Mean Reciprocal Rank (MRR) and Recall@3 across 55 realistic developer questions covering
all 16 canonical Trellis standards, using strict source-file ground truth (never text substring
matching). Honestly reports side-by-side metrics for BM25, sparse TF-IDF cosine, and BM25+TF-IDF hybrid.
"""

from __future__ import annotations

import unittest
from pathlib import Path
from typing import Any

from trellis_mcp.knowledge import (
    BM25Scorer,
    _build_tfidf_vectors,
    _collect_corpus_chunks,
    _cosine_sparse,
    _vectorize_query,
    combine_hybrid_scores,
)

REPO_ROOT = Path(__file__).resolve().parent.parent

# Backward-compatible export name for callers importing BM25Index
BM25Index = BM25Scorer

# 55 held-out developer queries mapped strictly to expected canonical standard source filename(s)
BENCHMARK_QUERIES: list[dict[str, Any]] = [
    # testing-standard.md (4)
    {
        "query": "how should we structure red green test driven development with requirement IDs",
        "expected_sources": ["testing-standard.md"],
    },
    {
        "query": "is an AI assistant allowed to skip or disable a broken unit test to make CI pass",
        "expected_sources": ["testing-standard.md", "definition-of-done.md"],
    },
    {
        "query": "what unit integration and end to end testing layers are expected before merge",
        "expected_sources": ["testing-standard.md"],
    },
    {
        "query": "how should deterministic test fixtures and flaky test retries be governed",
        "expected_sources": ["testing-standard.md"],
    },
    # performance-sla.md (4)
    {
        "query": "how many virtual users do we need for 100 transactions per second with think time",
        "expected_sources": ["performance-sla.md", "complexity-and-performance.md"],
    },
    {
        "query": "what p95 and p99 latency targets apply for API endpoints under load",
        "expected_sources": ["performance-sla.md"],
    },
    {
        "query": "how long should a sustained soak load test run to verify stability",
        "expected_sources": ["performance-sla.md"],
    },
    {
        "query": "what error rate threshold fails a sustained load acceptance test",
        "expected_sources": ["performance-sla.md"],
    },
    # complexity-and-performance.md (3)
    {
        "query": "how do we avoid quadratic nested loops and excessive N+1 database queries",
        "expected_sources": ["complexity-and-performance.md", "database-standard.md"],
    },
    {
        "query": "what Big-O algorithmic complexity and memory bounds prevent full scans",
        "expected_sources": ["complexity-and-performance.md"],
    },
    {
        "query": "how should I/O round trips and database locks be minimized in hot paths",
        "expected_sources": ["complexity-and-performance.md"],
    },
    # rca-playbook.md (4)
    {
        "query": "what step by step debugging sequence limits hypothesis sprawl during an outage",
        "expected_sources": ["rca-playbook.md"],
    },
    {
        "query": "how many call chain hops should we trace first when diagnosing a stack trace",
        "expected_sources": ["rca-playbook.md"],
    },
    {
        "query": "how must secrets and PII be redacted before analyzing incident error logs",
        "expected_sources": ["rca-playbook.md", "security-baseline.md"],
    },
    {
        "query": "what post mortem root cause verification prevents bug regressions",
        "expected_sources": ["rca-playbook.md"],
    },
    # quota-efficiency.md (3)
    {
        "query": "when does a single file edit auto upgrade from small class to medium spec class",
        "expected_sources": ["quota-efficiency.md"],
    },
    {
        "query": "how do we avoid wasting context window tokens on repeated full file reads",
        "expected_sources": ["quota-efficiency.md"],
    },
    {
        "query": "how are token budgets cost tiers and handoff packets managed across sessions",
        "expected_sources": ["quota-efficiency.md"],
    },
    # definition-of-done.md (4)
    {
        "query": "what checklist gates must pass before opening a pull request for a user story",
        "expected_sources": ["definition-of-done.md"],
    },
    {
        "query": "what release level verification and rollback plan are required before deployment",
        "expected_sources": ["definition-of-done.md"],
    },
    {
        "query": "when is an implementation plan and walkthrough artifact required for a change",
        "expected_sources": ["definition-of-done.md"],
    },
    {
        "query": "how are cross IDE skill mirrors kept synchronized before merging",
        "expected_sources": ["definition-of-done.md", "documentation-standard.md"],
    },
    # ai-boundary.md (4)
    {
        "query": "which actions are strictly human only Tier 3 and forbidden for autonomous agents",
        "expected_sources": ["ai-boundary.md"],
    },
    {
        "query": "which production code changes require Tier 2 human approval before editing",
        "expected_sources": ["ai-boundary.md"],
    },
    {
        "query": "how does cross model reviewer separation work for high risk changes",
        "expected_sources": ["ai-boundary.md"],
    },
    {
        "query": "how are approved MCP servers and commercial AI model catalogs restricted",
        "expected_sources": ["ai-boundary.md"],
    },
    # security-baseline.md (4)
    {
        "query": "what HttpOnly cookie flags and CSRF headers protect admin browser sessions",
        "expected_sources": ["security-baseline.md", "trellis-threat-model.md"],
    },
    {
        "query": "how should API keys be hashed stored and rotated safely",
        "expected_sources": ["security-baseline.md", "trellis-threat-model.md"],
    },
    {
        "query": "what input validation OWASP Top 10 and authentication controls are baseline",
        "expected_sources": ["security-baseline.md"],
    },
    {
        "query": "how are hardcoded secrets and Luhn PAN credit card numbers blocked in code",
        "expected_sources": ["security-baseline.md", "data-classification.md"],
    },
    # trellis-threat-model.md (3)
    {
        "query": "what STRIDE threats apply to the Trellis HTTP server and remote bundle installer",
        "expected_sources": ["trellis-threat-model.md"],
    },
    {
        "query": "how does Trellis mitigate DNS rebinding and host header spoofing on localhost",
        "expected_sources": ["trellis-threat-model.md"],
    },
    {
        "query": "what tampering defenses guard pyz bundle hot swap deployments and signed bundles",
        "expected_sources": ["trellis-threat-model.md"],
    },
    # threat-modeling-guide.md (3)
    {
        "query": "how do we run a STRIDE threat modeling exercise with trust boundaries for a feature",
        "expected_sources": ["threat-modeling-guide.md"],
    },
    {
        "query": "how do security controls map across OWASP ASVS NIST SSDF ISO 27001 and EU AI Act",
        "expected_sources": ["threat-modeling-guide.md"],
    },
    {
        "query": "what zero weaponization rules govern benign negative defense security tests",
        "expected_sources": ["threat-modeling-guide.md"],
    },
    # database-standard.md (4)
    {
        "query": "how do we prevent SQL injection using parameterized queries and prepared statements",
        "expected_sources": ["database-standard.md"],
    },
    {
        "query": "how should zero downtime expand and contract schema migrations drop a column safely",
        "expected_sources": ["database-standard.md"],
    },
    {
        "query": "what composite index column ordering optimizes filtered ORDER BY queries",
        "expected_sources": ["database-standard.md"],
    },
    {
        "query": "what transaction isolation levels and connection pooling limits avoid deadlocks",
        "expected_sources": ["database-standard.md"],
    },
    # network-standard.md (3)
    {
        "query": "what read only diagnostic ladder isolates DNS TCP handshake TLS and HTTP timeouts",
        "expected_sources": ["network-standard.md"],
    },
    {
        "query": "what default deny firewall rules and minimum TLS cipher versions are required",
        "expected_sources": ["network-standard.md"],
    },
    {
        "query": "how should retry jitter keep alive pools and circuit breakers protect HTTP clients",
        "expected_sources": ["network-standard.md"],
    },
    # re-policy.md (3)
    {
        "query": "what Ed25519 signed human approval is required before analyzing a legacy binary",
        "expected_sources": ["re-policy.md"],
    },
    {
        "query": "what lab isolation and network egress rules apply during authorized reverse engineering",
        "expected_sources": ["re-policy.md"],
    },
    {
        "query": "what clean room documentation rules prohibit copying decompiled proprietary code",
        "expected_sources": ["re-policy.md"],
    },
    # git-convention.md (3)
    {
        "query": "what conventional commit types and subject line length rules govern git commits",
        "expected_sources": ["git-convention.md"],
    },
    {
        "query": "what semantic branch naming convention applies to security and bugfix branches",
        "expected_sources": ["git-convention.md"],
    },
    {
        "query": "what pre push verification checks must run before pushing a branch to remote",
        "expected_sources": ["git-convention.md"],
    },
    # data-classification.md (3)
    {
        "query": "how are public internal confidential and restricted data tiers defined for AI prompts",
        "expected_sources": ["data-classification.md"],
    },
    {
        "query": "how should IBAN bank accounts Myanmar NRC numbers and phone numbers be classified",
        "expected_sources": ["data-classification.md"],
    },
    {
        "query": "which data sensitivity tiers require on prem inference and forbid external cloud APIs",
        "expected_sources": ["data-classification.md", "ai-boundary.md"],
    },
    # documentation-standard.md (3)
    {
        "query": "how should tutorials how to guides reference and explanation follow Diataxis",
        "expected_sources": ["documentation-standard.md"],
    },
    {
        "query": "when should an Architecture Decision Record ADR and C4 diagram be authored",
        "expected_sources": ["documentation-standard.md"],
    },
    {
        "query": "what line budget applies to agent instruction files and modular skill cards",
        "expected_sources": ["documentation-standard.md"],
    },
]


def _evaluate_ranking(
    chunks: list[dict[str, Any]],
    scores: list[float],
    expected_sources: list[str],
    top_n: int = 10,
) -> tuple[float, bool]:
    ranked = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)
    expected_lower = [s.lower() for s in expected_sources]
    found_rank = 0
    for rank, doc_idx in enumerate(ranked[:top_n], start=1):
        if scores[doc_idx] <= 0.0:
            break
        source_name = Path(str(chunks[doc_idx].get("source", ""))).name.lower()
        if source_name in expected_lower:
            found_rank = rank
            break
    rr = (1.0 / found_rank) if found_rank > 0 else 0.0
    return rr, (0 < found_rank <= 3)


def run_standards_benchmark(repo_root: Path) -> dict[str, Any]:
    """Execute 55-query held-out retrieval benchmark comparing BM25, TF-IDF cosine, and Hybrid ([REQ-TRL-29, REQ-TRL-58])."""
    chunks = _collect_corpus_chunks(repo_root)
    if not chunks:
        raise ValueError(f"No corpus chunks found under {repo_root}")

    doc_texts = [c["text"] for c in chunks]
    vmf_vectors, vmf_idf, _ = _build_tfidf_vectors(doc_texts)
    bm25 = BM25Scorer(doc_texts)

    vmf_rr_list: list[float] = []
    bm25_rr_list: list[float] = []
    hybrid_rr_list: list[float] = []
    vmf_hits_at_3 = 0
    bm25_hits_at_3 = 0
    hybrid_hits_at_3 = 0
    covered_standards: set[str] = set()

    for item in BENCHMARK_QUERIES:
        query = item["query"]
        expected = item["expected_sources"]
        covered_standards.add(expected[0])

        q_vec = _vectorize_query(query, vmf_idf)
        vmf_scores = [_cosine_sparse(q_vec, d_vec) for d_vec in vmf_vectors]
        bm25_scores = bm25.score(query)
        hybrid_scores = combine_hybrid_scores(bm25_scores, vmf_scores)

        vmf_rr, vmf_hit3 = _evaluate_ranking(chunks, vmf_scores, expected)
        bm25_rr, bm25_hit3 = _evaluate_ranking(chunks, bm25_scores, expected)
        hyb_rr, hyb_hit3 = _evaluate_ranking(chunks, hybrid_scores, expected)

        vmf_rr_list.append(vmf_rr)
        bm25_rr_list.append(bm25_rr)
        hybrid_rr_list.append(hyb_rr)
        vmf_hits_at_3 += int(vmf_hit3)
        bm25_hits_at_3 += int(bm25_hit3)
        hybrid_hits_at_3 += int(hyb_hit3)

    q_count = len(BENCHMARK_QUERIES)
    return {
        "query_count": q_count,
        "corpus_chunks": len(chunks),
        "ground_truth_mode": "source_file_match",
        "covered_standards": sorted(covered_standards),
        "vmf_mrr": round(sum(vmf_rr_list) / q_count, 4),
        "bm25_mrr": round(sum(bm25_rr_list) / q_count, 4),
        "hybrid_mrr": round(sum(hybrid_rr_list) / q_count, 4),
        "vmf_recall_at_3": round(vmf_hits_at_3 / q_count, 4),
        "bm25_recall_at_3": round(bm25_hits_at_3 / q_count, 4),
        "hybrid_recall_at_3": round(hybrid_hits_at_3 / q_count, 4),
    }


class TestVmfBm25Benchmark(unittest.TestCase):
    """Regression test suite for held-out standards retrieval benchmark ([REQ-TRL-29, REQ-TRL-58])."""

    def test_standards_retrieval_benchmark_executes_and_meets_quality_thresholds(self) -> None:
        """[REQ-TRL-29, REQ-TRL-58] Verify 50+ held-out standards benchmark passes across BM25, TF-IDF, and Hybrid."""
        metrics = run_standards_benchmark(REPO_ROOT)
        self.assertGreaterEqual(metrics["query_count"], 50)
        self.assertEqual(metrics["ground_truth_mode"], "source_file_match")
        self.assertGreaterEqual(len(metrics["covered_standards"]), 15)
        self.assertGreater(metrics["vmf_mrr"], 0.40)
        self.assertGreater(metrics["bm25_mrr"], 0.40)
        self.assertGreater(metrics["hybrid_mrr"], 0.40)
        self.assertGreaterEqual(metrics["vmf_recall_at_3"], 0.50)
        self.assertGreaterEqual(metrics["bm25_recall_at_3"], 0.50)
        self.assertGreaterEqual(metrics["hybrid_recall_at_3"], 0.50)


if __name__ == "__main__":
    unittest.main()
