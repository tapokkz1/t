import unittest
import asyncio
from unittest.mock import AsyncMock, patch
import gemini_client
from gemini_client import _is_503_error, generate_smart_idea
from prompts import SYSTEM_PROMPT

class TestGeminiBot(unittest.TestCase):
    def test_prompt_not_empty(self):
        self.assertTrue(len(SYSTEM_PROMPT) > 50)
        self.assertIn("генератор", SYSTEM_PROMPT.lower())

    def test_503_detection(self):
        self.assertTrue(_is_503_error(503, {}))
        self.assertTrue(_is_503_error(200, {"error": {"code": 503}}))
        self.assertTrue(_is_503_error(200, {"error": {"status": "UNAVAILABLE"}}))
        self.assertTrue(_is_503_error(200, {"error": {"message": "The model is overloaded. Please try again."}}))
        self.assertFalse(_is_503_error(200, {"candidates": [{"content": {"parts": [{"text": "Идея пушка"}]}}]}))
        self.assertFalse(_is_503_error(400, {"error": {"code": 400, "message": "Bad Request"}}))

    def test_fallback_on_503(self):
        async def run_test():
            calls = []
            async def fake_send(session, model, prompt, api_key):
                calls.append(model)
                if model == "gemini-flash-latest":
                    return 503, {"error": {"code": 503, "message": "Overloaded"}}
                elif model == "gemini-3.5-flash":
                    return 200, {"candidates": [{"content": {"parts": [{"text": "Идея от 3.5 флеш!"}]}}]}
                return 500, {}

            with patch("gemini_client._send_gemini_request", side_effect=fake_send):
                result = await generate_smart_idea("придумай идею", "dummy_key")
                self.assertEqual(calls, ["gemini-flash-latest", "gemini-3.5-flash"])
                self.assertEqual(result, "Идея от 3.5 флеш!")

        asyncio.run(run_test())

if __name__ == "__main__":
    unittest.main()
