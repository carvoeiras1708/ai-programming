"""Collect book listings from the Books to Scrape practice website."""

import argparse
import json
import os
import time
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, Tag

from supabase_storage import (
    fetch_books_from_supabase,
    upsert_books_to_supabase,
)


START_URL = "https://books.toscrape.com/"
REQUEST_DELAY_SECONDS = 1.0
MAX_BOOKS = 1000
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
CURRENCY_CODES = {"£": "GBP", "$": "USD", "€": "EUR"}


@dataclass(frozen=True)
class Book:
    title: str
    price: str
    currency: str
    availability: str
    in_stock: bool
    rating: int
    product_url: str
    image_url: str


def parse_book(card: Tag, page_url: str) -> Book:
    """Extract and normalize the fields shown on one catalog listing."""
    title_link = card.select_one("h3 a")
    image_element = card.select_one(".image_container img")
    price_element = card.select_one(".price_color")
    availability_element = card.select_one(".availability")
    rating_element = card.select_one("p.star-rating")

    if (
        title_link is None
        or image_element is None
        or price_element is None
        or availability_element is None
    ):
        raise ValueError(
            "A book listing is missing a required title, image, price, or availability."
        )
    if rating_element is None:
        raise ValueError("A book listing is missing its star rating.")

    title = title_link.get("title") or title_link.get_text(strip=True)
    href = title_link.get("href")
    image_href = image_element.get("src")
    if not title or not isinstance(href, str) or not isinstance(image_href, str):
        raise ValueError("A book listing is missing its title or image/product link.")

    price_text = price_element.get_text(strip=True)
    currency_symbol = price_text[:1]
    currency = CURRENCY_CODES.get(currency_symbol)
    if currency is None:
        raise ValueError(f"Unsupported price currency: {price_text!r}")

    try:
        price = Decimal(price_text[1:].replace(",", "").strip())
    except InvalidOperation as error:
        raise ValueError(f"Could not parse book price: {price_text!r}") from error

    rating_class = next(
        (name for name in rating_element.get("class", []) if name in RATINGS),
        None,
    )
    if rating_class is None:
        raise ValueError("A book listing has an unrecognized star rating.")

    availability = availability_element.get_text(" ", strip=True)
    return Book(
        title=title.strip(),
        price=format(price, "f"),
        currency=currency,
        availability=availability,
        in_stock="in stock" in availability.casefold(),
        rating=RATINGS[rating_class],
        product_url=urljoin(page_url, href),
        image_url=urljoin(page_url, image_href),
    )


def scrape_books(limit: int) -> list[Book]:
    """Fetch catalog pages until the requested number of books is collected."""
    books: list[Book] = []
    seen_urls: set[str] = set()
    page_url: Optional[str] = START_URL

    with requests.Session() as session:
        session.headers.update(
            {"User-Agent": "BooksToScrapeStudentProject/1.0 (educational use)"}
        )

        while page_url is not None and len(books) < limit:
            response = session.get(page_url, timeout=20)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            cards = soup.select("article.product_pod")
            if not cards:
                raise ValueError(f"No book listings were found on {page_url}")

            for card in cards:
                book = parse_book(card, page_url)
                if book.product_url not in seen_urls:
                    books.append(book)
                    seen_urls.add(book.product_url)
                if len(books) >= limit:
                    break

            next_link = soup.select_one("li.next a")
            next_href = next_link.get("href") if next_link is not None else None
            page_url = (
                urljoin(page_url, next_href)
                if isinstance(next_href, str)
                else None
            )
            if page_url is not None and len(books) < limit:
                time.sleep(REQUEST_DELAY_SECONDS)

    return books


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Scrape book listings to JSON and optionally synchronize them "
            "with Supabase."
        )
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="number of books to collect (1-1000; default: 10)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/books.json"),
        help="JSON output path (default: data/books.json)",
    )
    supabase_options = parser.add_mutually_exclusive_group()
    supabase_options.add_argument(
        "--upload-to-supabase",
        action="store_true",
        help="upsert books using SUPABASE_URL and SUPABASE_SECRET_KEY",
    )
    supabase_options.add_argument(
        "--check-supabase",
        action="store_true",
        help="read the books table using SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY",
    )
    args = parser.parse_args()
    if not 1 <= args.limit <= MAX_BOOKS:
        parser.error(f"--limit must be between 1 and {MAX_BOOKS}")

    upload_credentials: Optional[tuple[str, str]] = None
    if args.upload_to_supabase:
        supabase_url = os.getenv("SUPABASE_URL", "").strip()
        secret_key = (
            os.getenv("SUPABASE_SECRET_KEY", "").strip()
            or os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        )
        if not supabase_url or not secret_key:
            parser.error(
                "--upload-to-supabase requires SUPABASE_URL and "
                "SUPABASE_SECRET_KEY (or legacy SUPABASE_SERVICE_ROLE_KEY)"
            )
        upload_credentials = (supabase_url, secret_key)

    if args.check_supabase:
        supabase_url = os.getenv("SUPABASE_URL", "").strip()
        publishable_key = (
            os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
            or os.getenv("SUPABASE_ANON_KEY", "").strip()
        )
        if not supabase_url or not publishable_key:
            parser.error(
                "--check-supabase requires SUPABASE_URL and "
                "SUPABASE_PUBLISHABLE_KEY (or legacy SUPABASE_ANON_KEY)"
            )
        books = fetch_books_from_supabase(supabase_url, publishable_key)
        print(f"Connected to Supabase; found {len(books)} books.")
        return

    books = scrape_books(args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(
            [asdict(book) for book in books],
            output_file,
            ensure_ascii=False,
            indent=2,
        )
        output_file.write("\n")

    print(f"Saved {len(books)} books to {args.output}")
    if upload_credentials is not None:
        supabase_url, secret_key = upload_credentials
        upsert_books_to_supabase(
            supabase_url,
            secret_key,
            [asdict(book) for book in books],
        )
        print(f"Upserted {len(books)} books to Supabase.")


if __name__ == "__main__":
    main()
