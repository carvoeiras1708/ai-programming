import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app, load_books, validate_books


SAMPLE_BOOKS = [
    {
        "title": "A Light in the Attic",
        "price": "51.77",
        "currency": "GBP",
        "availability": "In stock",
        "in_stock": True,
        "product_url": "https://books.toscrape.com/catalogue/a-light/index.html",
        "image_url": "https://books.toscrape.com/media/cache/a-light.jpg",
    },
    {
        "title": "Tipping the Velvet",
        "price": "53.74",
        "currency": "GBP",
        "availability": "In stock",
        "in_stock": True,
        "product_url": "https://books.toscrape.com/catalogue/tipping/index.html",
        "image_url": "https://books.toscrape.com/media/cache/tipping.jpg",
    },
]


class BookCatalogAppTests(unittest.TestCase):
    def setUp(self):
        self.supabase_environment = patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "",
                "SUPABASE_PUBLISHABLE_KEY": "",
                "SUPABASE_ANON_KEY": "",
            },
        )
        self.supabase_environment.start()
        self.temp_dir = tempfile.TemporaryDirectory()
        self.books_file = Path(self.temp_dir.name) / "books.json"
        self.books_file.write_text(json.dumps(SAMPLE_BOOKS), encoding="utf-8")
        self.client = create_app(self.books_file).test_client()

    def tearDown(self):
        self.supabase_environment.stop()
        self.temp_dir.cleanup()

    def test_validate_books_formats_numeric_supabase_prices(self):
        book = {**SAMPLE_BOOKS[0], "price": 51.7}

        validated = validate_books([book], "Supabase")

        self.assertEqual(validated[0]["price"], "51.70")

    def test_homepage_displays_catalog_records(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"A Light in the Attic", response.data)
        self.assertIn(b"51.77 GBP", response.data)
        self.assertIn(
            b"https://books.toscrape.com/catalogue/a-light/index.html",
            response.data,
        )
        self.assertIn(
            b"https://books.toscrape.com/media/cache/a-light.jpg",
            response.data,
        )
        self.assertNotIn(b"Rating", response.data)
        self.assertIn(b"2 books in catalog", response.data)

    def test_search_is_case_insensitive_and_returns_json_shape(self):
        response = self.client.get("/api/books?q=TIPping")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            [SAMPLE_BOOKS[1]],
        )

    def test_search_page_shows_empty_state_when_no_books_match(self):
        response = self.client.get("/?q=not-a-book")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No books found.", response.data)
        self.assertNotIn(b"A Light in the Attic", response.data)

    def test_catalog_paginates_without_losing_results(self):
        books = (SAMPLE_BOOKS * 14)[:27]
        self.books_file.write_text(json.dumps(books), encoding="utf-8")
        self.client = create_app(self.books_file).test_client()

        first_page = self.client.get("/")
        second_page = self.client.get("/?page=2")

        self.assertEqual(first_page.data.count(b'<article class="book-card">'), 25)
        self.assertIn(b"Page 1 of 2", first_page.data)
        self.assertEqual(second_page.data.count(b'<article class="book-card">'), 2)
        self.assertIn(b"Page 2 of 2", second_page.data)

    def test_invalid_page_number_returns_bad_request(self):
        response = self.client.get("/?page=not-a-number")

        self.assertEqual(response.status_code, 400)

    def test_load_books_reads_supabase_when_configured(self):
        with (
            patch.dict(
                os.environ,
                {
                    "SUPABASE_URL": "https://example.supabase.co",
                    "SUPABASE_PUBLISHABLE_KEY": "sb_publishable_test",
                },
            ),
            patch("app.fetch_books_from_supabase", return_value=SAMPLE_BOOKS) as fetch,
        ):
            books = load_books(self.books_file)

        self.assertEqual(books, SAMPLE_BOOKS)
        fetch.assert_called_once_with(
            "https://example.supabase.co",
            "sb_publishable_test",
        )

    def test_load_books_rejects_partial_supabase_configuration(self):
        with (
            patch.dict(
                os.environ,
                {
                    "SUPABASE_URL": "https://example.supabase.co",
                    "SUPABASE_PUBLISHABLE_KEY": "",
                    "SUPABASE_ANON_KEY": "",
                },
            ),
            self.assertRaises(RuntimeError),
        ):
            load_books(self.books_file)


if __name__ == "__main__":
    unittest.main()
