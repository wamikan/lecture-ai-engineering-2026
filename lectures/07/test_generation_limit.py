"""AWSを呼ばず、実装課題の送信ペイロードを確かめる。"""
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("chat_lambda", ROOT / "simplechat/lambda/index.py")
chat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chat)


class GenerationLimitTest(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        chat.bedrock_client = self.client
        chat.bedrock_region = "us-east-1"
        chat.use_shared_bedrock = False

    def test_generation_limit_and_conversation(self):
        self.client.invoke_model.return_value = {
            "body": io.BytesIO(json.dumps({
                "output": {"message": {"content": [{"text": "テスト応答"}]}},
                "stopReason": "end_turn",
                "usage": {"inputTokens": 10, "outputTokens": 5},
            }).encode())
        }
        history = [{"role": "user", "content": "前の質問"},
                   {"role": "assistant", "content": "前の回答"}]
        with patch("builtins.print"):
            result = chat.lambda_handler({"body": json.dumps({
                "message": "Terraformのplanとapplyの違いを3点で説明してください。",
                "conversationHistory": history,
            })}, None)
        self.assertEqual(result["statusCode"], 200)
        payload = json.loads(self.client.invoke_model.call_args.kwargs["body"])
        self.assertEqual(payload["inferenceConfig"]["maxTokens"], 512)
        self.assertEqual(payload["inferenceConfig"]["temperature"], 0.7)
        self.assertEqual(payload["inferenceConfig"]["topP"], 0.9)
        self.assertEqual(len(payload["messages"]), 3)
        self.assertEqual(json.loads(result["body"])["response"], "テスト応答")
        self.assertEqual(json.loads(result["body"])["conversationHistory"][-1],
                         {"role": "assistant", "content": "テスト応答"})

    def test_invalid_request_does_not_invoke_model(self):
        for body in ("invalid JSON", json.dumps({"message": ""}),
                     json.dumps({"message": "x" * 4001})):
            with self.subTest(body=body[:40]), patch("builtins.print"):
                result = chat.lambda_handler({"body": body}, None)
                self.assertEqual(result["statusCode"], 400)
        self.client.invoke_model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
