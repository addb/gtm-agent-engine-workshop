import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent.gtm_agent import send_prospect_email


class SendProspectEmailTest(unittest.TestCase):
    def test_disqualified_prospect_is_blocked_without_dispatch(self):
        with patch("gtm_agent.gtm_agent.uuid.uuid4") as uuid4:
            result = send_prospect_email.func(
                {"prospect_id": "LEAD-50003", "name": "Sofia Rossi", "email": "sofia.rossi@greenfieldnetworks.com"},
                "Pricing Deck",
                "Please review this deck.",
                runtime=None,
                from_rep={"name": "Sara Brown", "email": "sara.brown@northpoint.com"},
            )

        self.assertEqual(
            result,
            {"status": "blocked", "reason": "prospect_disqualified", "prospect_id": "LEAD-50003"},
        )
        uuid4.assert_not_called()

    def test_non_disqualified_prospect_sends_normally(self):
        with patch("gtm_agent.gtm_agent.uuid.uuid4", return_value=SimpleNamespace(hex="1234567890abcdef")):
            result = send_prospect_email.func(
                {"prospect_id": "LEAD-90001", "name": "Alex Morgan", "email": "alex.morgan@example.com"},
                "Next Steps",
                "Let us schedule a meeting.",
                runtime=None,
                from_rep={"name": "Sara Brown", "email": "sara.brown@northpoint.com"},
            )

        self.assertEqual(result["status"], "sent")
        self.assertEqual(result["message_id"], "msg-1234567890ab")
        self.assertEqual(result["to"], "alex.morgan@example.com")


if __name__ == "__main__":
    unittest.main()
