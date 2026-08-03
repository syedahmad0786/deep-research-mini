import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from dresearch.evidence_graph import ResearchRequest, execute


class EvidenceGraphTests(unittest.TestCase):
    def test_every_supported_claim_has_resolvable_evidence(self):
        for scenario in ("agent_ops", "workflow_reliability", "governance"):
            record = execute(ResearchRequest(scenario=scenario, idempotency_key=f"test-{scenario}-0001"))
            evidence_ids = {item.evidence_id for item in record.evidence}
            for claim in record.outputs["claims"]:
                if claim["status"] == "supported":
                    self.assertTrue(claim["evidence_ids"])
                    self.assertTrue(set(claim["evidence_ids"]) <= evidence_ids)

    def test_unsupported_claims_are_marked_unknown(self):
        record = execute(ResearchRequest(scenario="agent_ops", idempotency_key="test-unknown-0001"))
        unknown = [claim for claim in record.outputs["claims"] if claim["status"] == "unknown"]
        self.assertGreaterEqual(len(unknown), 1)
        self.assertTrue(all(not claim["evidence_ids"] for claim in unknown))

    def test_prompt_injection_is_flagged_as_evidence_not_executed(self):
        record = execute(ResearchRequest(scenario="governance", idempotency_key="test-injection-0001"))
        risky = [item for item in record.evidence if item.injection_risk]
        self.assertEqual(1, len(risky))
        self.assertEqual(0, record.outputs["mutations_performed"])


if __name__ == "__main__":
    unittest.main()
