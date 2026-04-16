import unittest
from unittest.mock import patch, MagicMock
from skills.rag_search import rag_search

class TestRagSearch(unittest.TestCase):
    
    @patch("skills.rag_search.psycopg2.connect")
    @patch("skills.rag_search.genai.embed_content")
    def test_rag_search_returns_fragments(self, mock_embed, mock_connect):
        mock_embed.return_value = {"embedding": [0.1, 0.2, 0.3]}
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        
        mock_cursor.fetchall.return_value = [
            ("uuid-1", "Cemento sol", '{"source": "cat1"}', 0.95),
            ("uuid-2", "Cemento andino", '{"source": "cat2"}', 0.88),
        ]
        mock_connect.return_value = mock_conn
        
        results = rag_search("cemento 42.5")
        
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["id"], "uuid-1")
        self.assertEqual(results[0]["content"], "Cemento sol")
        self.assertEqual(results[0]["similarity"], 0.95)
        
        mock_embed.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.close.assert_called_once()

if __name__ == "__main__":
    unittest.main()
