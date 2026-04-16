import unittest
from unittest.mock import patch, MagicMock
from skills.quote_generator import generate_quote

class TestQuoteGenerator(unittest.TestCase):
    
    @patch("skills.quote_generator.genai.GenerativeModel")
    def test_generate_quote_success(self, mock_model_class):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = '''```json
{
  "proforma": {
    "tipo_proyecto": "Baño",
    "items": [
      {
        "codigo": "CEM-001",
        "nombre": "Cemento Sol",
        "cantidad": 5,
        "unidad": "bolsa",
        "precio_unitario": 30.0,
        "subtotal": 150.0
      }
    ],
    "subtotal": 150.0,
    "igv": 27.0,
    "total": 177.0,
    "moneda": "PEN",
    "nota": "",
    "mensaje_comercial": "Descuento"
  }
}
```'''
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model
        
        context = "Cemento Sol: 30.0 PEN"
        result = generate_quote(context, "Baño", "3x3", "Básico")
        
        self.assertIsNotNone(result)
        self.assertIn("proforma", result)
        self.assertEqual(result["proforma"]["tipo_proyecto"], "Baño")
        self.assertEqual(len(result["proforma"]["items"]), 1)
        self.assertEqual(result["proforma"]["total"], 177.0)

if __name__ == "__main__":
    unittest.main()
