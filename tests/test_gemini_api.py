import os
import unittest
from unittest.mock import patch, Mock

from services.ai_service import AIService


class TestGeminiAPI(unittest.TestCase):

    def setUp(self):
        self.service = AIService()

    def make_response(self, status, data=None):
        response = Mock()
        response.status_code = status
        response.json.return_value = data or {}
        return response

    def success_response(self):
        return self.make_response(200, {
            "candidates": [{
                "content": {
                    "parts": [{"text": "Test pet care advice"}]
                }
            }]
        })

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch("services.ai_service.requests.post")
    def test_successful_response(self, post):
        post.return_value = self.success_response()
        self.assertEqual(
            self.service.ask("Feeding advice"),
            "Test pet care advice"
        )

    @patch.dict(os.environ, {"GEMINI_API_KEY": ""})
    def test_missing_key(self):
        self.assertIn(
            "not connected",
            self.service.ask("Feeding advice")
        )

    def test_empty_question(self):
        with self.assertRaises(ValueError):
            self.service.ask("")

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch("services.ai_service.requests.post")
    def test_rate_limit(self, post):
        post.return_value = self.make_response(429)
        self.assertIn(
            "usage limit",
            self.service.ask("Feeding advice")
        )
        self.assertEqual(post.call_count, 1)

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch("services.ai_service.time.sleep")
    @patch("services.ai_service.requests.post")
    def test_retry_success(self, post, sleep):
        post.side_effect = [
            self.make_response(503),
            self.success_response()
        ]
        self.assertEqual(
            self.service.ask("Feeding advice"),
            "Test pet care advice"
        )
        self.assertEqual(post.call_count, 2)

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch("services.ai_service.time.sleep")
    @patch("services.ai_service.requests.post")
    def test_retry_exhausted(self, post, sleep):
        post.return_value = self.make_response(503)
        self.assertIn(
            "temporarily busy",
            self.service.ask("Feeding advice")
        )
        self.assertEqual(post.call_count, 3)

    @patch("services.ai_service.requests.post")
    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    def test_authentication_failure(self, post):
        post.return_value = self.make_response(403)
        self.assertIn(
            "authentication failed",
            self.service.ask("Feeding advice")
        )

    @patch("services.ai_service.AIService.get_pet_context")
    def test_personalized_prompt(self, context):
        context.return_value = {
            "name": "Buddy",
            "breed": "Golden Retriever",
            "age_years": 3,
            "weight_kg": 30
        }
        prompt = self.service.build_prompt(
            "What should my pet eat?", 1
        )
        self.assertIn("Buddy", prompt)
        self.assertIn("Golden Retriever", prompt)
        self.assertIn("weight_kg", prompt)
        context.assert_called_once_with(1)

    def test_veterinary_safety(self):
        prompt = self.service.build_prompt("My pet is sick")
        self.assertIn("Do not diagnose", prompt)
        self.assertIn("veterinary care", prompt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
