import unittest
from unittest.mock import patch, MagicMock
from skills.intent_detection import detect_intent

class TestIntentDetection(unittest.TestCase):
    
    @patch("skills.intent_detection.genai.GenerativeModel")
    def test_detect_intent_query_price(self, mock_model_class):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "QUERY_PRICE"
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model
        
        result = detect_intent("¿Cuánto cuesta el cemento?")
        
        self.assertEqual(result, "QUERY_PRICE")
        mock_model.generate_content.assert_called_once()
        
    @patch("skills.intent_detection.genai.GenerativeModel")
    def test_detect_intent_project_quote(self, mock_model_class):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "PROJECT_QUOTE"
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model
        
        result = detect_intent("Necesito materiales para mi baño de 4x3 metros")
        
        self.assertEqual(result, "PROJECT_QUOTE")

if __name__ == "__main__":
    unittest.main()
