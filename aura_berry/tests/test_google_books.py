import io
import json
import sys
import unittest
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from integrations.google_books import GoogleBooksClient, GoogleBooksQuotaDisabled

def quota_error():
    payload = {"error": {"code": 429, "message": "Quota exceeded; limit '0' for books.googleapis.com",
        "details": [{"metadata": {"quota_limit_value": "0", "quota_limit": "defaultPerDayPerProject"}}]}}
    return HTTPError("https://www.googleapis.com/books/v1/volumes", 429, "quota",
                     Message(), io.BytesIO(json.dumps(payload).encode()))

class GoogleBooksQuotaTests(unittest.TestCase):
    def test_zero_quota_is_not_retried(self):
        calls, sleeps = [], []
        def opener(*args, **kwargs):
            calls.append(True)
            raise quota_error()
        client = GoogleBooksClient(opener=opener, sleeper=sleeps.append, max_retries=3)
        with self.assertRaises(GoogleBooksQuotaDisabled):
            client.search("distributed systems")
        self.assertEqual(len(calls), 1)
        self.assertEqual(sleeps, [])

    def test_query_required(self):
        with self.assertRaises(ValueError):
            GoogleBooksClient().search(" ")

    def test_result_count_bounded(self):
        with self.assertRaises(ValueError):
            GoogleBooksClient().search("python", 41)

if __name__ == "__main__":
    unittest.main()
