import unittest

from bs4 import BeautifulSoup

from scraper import parse_book


class BookImageScraperTests(unittest.TestCase):
    def test_parse_book_resolves_cover_image_url(self):
        html = """
        <article class="product_pod">
          <div class="image_container">
            <a href="catalogue/sample-book_1/index.html">
              <img src="media/cache/sample-cover.jpg" alt="Sample Book">
            </a>
          </div>
          <p class="star-rating Three"></p>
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


if __name__ == "__main__":
    unittest.main()
