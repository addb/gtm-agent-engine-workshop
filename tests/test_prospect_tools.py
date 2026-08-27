import json
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "sk-test")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service, gtm_agent


class ProspectToolsTest(unittest.TestCase):
    def test_update_build_and_score_use_updated_tech_stack(self):
        prospect_id = "LEAD-90002"
        technology = "Fivetran"
        data_service._PROFILES.clear()
        original_tech_stack = list(data_service.PROSPECTS[prospect_id]["tech_stack"])
        data_service.PROSPECTS[prospect_id]["tech_stack"] = [
            item for item in original_tech_stack if item != technology
        ]

        captured_profile = {}

        class FakeScorer:
            def invoke(self, messages):
                content = messages[1]["content"]
                offering_text, profile_text = content.split("\n\nProspect profile:\n", 1)
                offering = json.loads(offering_text.split("Offering:\n", 1)[1])
                profile = json.loads(profile_text)
                captured_profile.update(profile)
                required = set(offering["required_tech_stack"])
                match = 100.0 * len(required.intersection(profile["tech_stack"])) / len(required)
                return gtm_agent.ProspectScore(
                    score=match,
                    justification="",
                    rubric_breakdown={
                        "revenue_fit": 100.0,
                        "tech_stack_match": match,
                        "segment_fit": 100.0,
                    },
                )

        try:
            update = gtm_agent.update_prospect_info.invoke(
                {"prospect_id": prospect_id, "technology": technology}
            )
            profile_result = gtm_agent.build_prospect_profile.invoke(
                {"prospect_id": prospect_id}
            )
            profile = profile_result["prospect_profile"]
            offering = data_service.get_offering("OFFER-10002")
            with patch.object(data_service, "fetch_tech_stack", side_effect=AssertionError), \
                    patch.object(gtm_agent, "_scoring_llm", FakeScorer()):
                result = gtm_agent.score_prospect.invoke({
                    "prospect_profile": profile,
                    "offering": offering,
                })
            self.assertTrue(update["updated"])
            self.assertIn(technology, profile["tech_stack"])
            self.assertEqual(result["rubric_breakdown"]["tech_stack_match"], 100.0)
            self.assertIn(technology, captured_profile["tech_stack"])
        finally:
            data_service._PROFILES.clear()
            data_service.PROSPECTS[prospect_id]["tech_stack"] = original_tech_stack


if __name__ == "__main__":
    unittest.main()
