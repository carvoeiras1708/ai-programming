import unittest
from unittest.mock import Mock, patch

import requests

from supabase_storage import (
    BOOKS_PER_REQUEST,
    fetch_books_from_supabase,
    upsert_books_to_supabase,
)


class SupabaseStorageTests(unittest.TestCase):
    @patch("supabase_storage.requests.post")
    def test_upsert_sends_records_in_authenticated_batches(self, post):
        post.return_value.raise_for_status.return_value = None
        books = [
            {"product_url": f"https://books.example/{index}"}
            for index in range(BOOKS_PER_REQUEST + 1)
        ]

        upsert_books_to_supabase(
            "https://example.supabase.co/",
            "test-service-role-key",
            books,
        )

        self.assertEqual(post.call_count, 2)
        first_call = post.call_args_list[0]
        self.assertEqual(
            first_call.args[0],
            "https://example.supabase.co/rest/v1/books",
        )
        self.assertEqual(first_call.kwargs["params"], {"on_conflict": "product_url"})
        self.assertEqual(
            first_call.kwargs["headers"]["Authorization"],
            "Bearer test-service-role-key",
        )
        self.assertEqual(first_call.kwargs["headers"]["apikey"], "test-service-role-key")
        self.assertEqual(len(first_call.kwargs["json"]), BOOKS_PER_REQUEST)
        self.assertEqual(len(post.call_args_list[1].kwargs["json"]), 1)

    @patch("supabase_storage.requests.get")
    def test_fetch_reads_all_pages_with_public_key(self, get):
        first_page = [
            {"title": f"Book {index}", "product_url": f"https://books.example/{index}"}
            for index in range(BOOKS_PER_REQUEST)
        ]
        second_page = [{"title": "Last book", "product_url": "https://books.example/last"}]
        first_response = Mock()
        first_response.json.return_value = first_page
        second_response = Mock()
        second_response.json.return_value = second_page
        get.side_effect = [first_response, second_response]

        books = fetch_books_from_supabase(
            "https://example.supabase.co",
            "test-anon-key",
        )

        self.assertEqual(len(books), BOOKS_PER_REQUEST + 1)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[0].kwargs["headers"]["Range"], "0-99")
        self.assertEqual(get.call_args_list[1].kwargs["headers"]["Range"], "100-199")
        self.assertEqual(
            get.call_args_list[0].kwargs["headers"]["apikey"],
            "test-anon-key",
        )
        for response in (first_response, second_response):
            response.raise_for_status.assert_called_once_with()

    @patch("supabase_storage.requests.get")
    def test_fetch_surfaces_http_errors(self, get):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("request failed")
        get.return_value = response

        with self.assertRaises(requests.HTTPError):
            fetch_books_from_supabase(
                "https://example.supabase.co",
                "test-anon-key",
            )

    @patch("supabase_storage.requests.get")
    def test_fetch_rejects_malformed_book_responses(self, get):
        response = Mock()
        response.json.return_value = [{"title": "Book"}, "not-an-object"]
        get.return_value = response

        with self.assertRaisesRegex(ValueError, "invalid book record"):
            fetch_books_from_supabase(
                "https://example.supabase.co",
                "test-anon-key",
            )


if __name__ == "__main__":
    unittest.main()
