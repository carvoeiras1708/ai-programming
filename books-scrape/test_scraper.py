import os
import sys
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

from scraper import main, parse_book


class BookImageScraperTests(unittest.TestCase):
    def test_parse_book_resolves_cover_image_url(self):
        html = """
        <article class="product_pod">
          <div class="image_container">
            <a href="catalogue/sample-book_1/index.html">
              <img src="media/cache/sample-cover.jpg" alt="Sample Book">
            </a>
          </div>
          <h3>
            <a href="catalogue/sample-book_1/index.html" title="Sample Book">
              Sample Book
            </a>
          </h3>
          <div class="product_price">
            <p class="price_color">£12.34</p>
            <p class="availability">In stock</p>
          </div>
        </article>
        """
        card = BeautifulSoup(html, "html.parser").select_one("article.product_pod")
        if card is None:
            self.fail("Test fixture did not contain a book card")

        book = parse_book(card, "https://books.toscrape.com/")

        self.assertEqual(
            book.image_url,
            "https://books.toscrape.com/media/cache/sample-cover.jpg",
        )
        self.assertEqual(
            book.product_url,
            "https://books.toscrape.com/catalogue/sample-book_1/index.html",
        )
        self.assertFalse(hasattr(book, "rating"))

    @patch.dict(
        os.environ,
        {
            "SUPABASE_URL": "",
            "SUPABASE_SECRET_KEY": "",
            "SUPABASE_SERVICE_ROLE_KEY": "",
        },
    )
    @patch("scraper.scrape_books")
    @patch.object(sys, "argv", ["scraper.py", "--upload-to-supabase"])
    def test_upload_requires_credentials_before_scraping(self, scrape_books):
        with self.assertRaises(SystemExit):
            main()

        scrape_books.assert_not_called()


if __name__ == "__main__":
    unittest.main()
