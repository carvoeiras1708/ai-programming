import json
import tempfile
import unittest
from pathlib import Path

from app import create_app


SAMPLE_BOOKS = [
    {
        "title": "A Light in the Attic",
        "price": "51.77",
        "currency": "GBP",
        "availability": "In stock",
        "in_stock": True,
        "rating": 3,
        "product_url": "https://books.toscrape.com/catalogue/a-light/index.html",
        "image_url": "https://books.toscrape.com/media/cache/a-light.jpg",
    },
    {
        "title": "Tipping the Velvet",
        "price": "53.74",
        "currency": "GBP",
        "availability": "In stock",
        "in_stock": True,
        "rating": 1,
        "product_url": "https://books.toscrape.com/catalogue/tipping/index.html",
        "image_url": "https://books.toscrape.com/media/cache/tipping.jpg",
    },
]


class BookCatalogAppTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.books_file = Path(self.temp_dir.name) / "books.json"
        self.books_file.write_text(json.dumps(SAMPLE_BOOKS), encoding="utf-8")
        self.client = create_app(self.books_file).test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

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


if __name__ == "__main__":
    unittest.main()
