import unittest
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app

client = TestClient(app)

class TestFullFlow(unittest.TestCase):
    
    @patch("main.get_history")
    @patch("main.detect_intent")
    @patch("main.rag_search")
    @patch("main.genai.GenerativeModel")
    @patch("main.save_message")
    def test_full_chat_flow_quote(self, mock_save, mock_model_class, mock_rag, mock_intent, mock_history):
        mock_intent.return_value = "PROJECT_QUOTE"
        mock_history.return_value = []
        mock_rag.return_value = [{"content": "Cemento a 20 soles"}]
        
        mock_model = mock_model_class.return_value
        mock_response = unittest.mock.MagicMock()
        mock_response.text = "Le adjunto su proforma"
        mock_model.generate_content.return_value = mock_response
        
        with patch("main.generate_quote") as mock_gen_quote:
            mock_gen_quote.return_value = {"proforma": {"total": 100}}
            
            response = client.post(
                "/agent/chat",
                json={"session_id": "ses-123", "message": "Quiero los materiales para un baño"}
            )
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data["reply"], "Le adjunto su proforma")
            self.assertIsNotNone(data["proforma"])
            self.assertEqual(data["proforma"]["total"], 100)
            
            self.assertEqual(mock_save.call_count, 2)

if __name__ == "__main__":
    unittest.main()
