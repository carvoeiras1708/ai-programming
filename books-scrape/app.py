"""Local web catalog backed by Supabase or the scraped JSON file."""

import json
import math
import os
from pathlib import Path
from typing import TypedDict

from flask import Flask, abort, jsonify, render_template, request

from supabase_storage import fetch_books_from_supabase


BOOKS_FILE = Path(__file__).resolve().parent / "data" / "books.json"
PAGE_SIZE = 25


class BookRecord(TypedDict):
    title: str
    price: str
    currency: str
    availability: str
    in_stock: bool
    product_url: str
    image_url: str


def validate_books(data: object, source: str) -> list[BookRecord]:
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array from {source}")

    books: list[BookRecord] = []
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Book record {index} is not a JSON object")

        title = item.get("title")
        price_value = item.get("price")
        if isinstance(price_value, str):
            price = price_value
        elif (
            isinstance(price_value, (int, float))
            and not isinstance(price_value, bool)
            and math.isfinite(price_value)
        ):
            price = f"{price_value:.2f}"
        else:
            price = price_value
        currency = item.get("currency")
        availability = item.get("availability")
        in_stock = item.get("in_stock")
        product_url = item.get("product_url")
        image_url = item.get("image_url")
        if (
            not isinstance(title, str)
            or not isinstance(price, str)
            or not isinstance(currency, str)
            or not isinstance(availability, str)
            or not isinstance(in_stock, bool)
            or not isinstance(product_url, str)
            or not isinstance(image_url, str)
        ):
            raise ValueError(f"Book record {index} has missing or invalid fields")

        books.append(
            {
                "title": title,
                "price": price,
                "currency": currency,
                "availability": availability,
                "in_stock": in_stock,
                "product_url": product_url,
                "image_url": image_url,
            }
        )
    return books


def load_books(path: Path = BOOKS_FILE) -> list[BookRecord]:
    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    publishable_key = (
        os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
        or os.getenv("SUPABASE_ANON_KEY", "").strip()
    )
    if supabase_url or publishable_key:
        if not supabase_url or not publishable_key:
            raise RuntimeError(
                "Set both SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY "
                "(or legacy SUPABASE_ANON_KEY) to read from Supabase"
            )
        return validate_books(
            fetch_books_from_supabase(supabase_url, publishable_key),
            "Supabase",
        )

    with path.open(encoding="utf-8") as books_file:
        data: object = json.load(books_file)
    return validate_books(data, str(path))


def filter_books(books: list[BookRecord], query: str) -> list[BookRecord]:
    normalized_query = query.casefold()
    if not normalized_query:
        return books
    return [
        book for book in books
        if normalized_query in book["title"].casefold()
    ]


def create_app(books_file: Path = BOOKS_FILE) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()
        raw_page = request.args.get("page")
        try:
            page = int(raw_page) if raw_page is not None else 1
        except ValueError:
            abort(400, description="Page must be a positive integer")
        if page < 1:
            abort(400, description="Page must be a positive integer")

        all_books = load_books(books_file)
        matching_books = filter_books(all_books, query)
        page_count = max(1, (len(matching_books) + PAGE_SIZE - 1) // PAGE_SIZE)
        if page > page_count:
            abort(404)
        start = (page - 1) * PAGE_SIZE
        return render_template(
            "index.html",
            books=matching_books[start : start + PAGE_SIZE],
            query=query,
            total=len(all_books),
            result_count=len(matching_books),
            page=page,
            page_count=page_count,
        )

    @app.get("/api/books")
    def api_books():
        query = request.args.get("q", "").strip()
        return jsonify(filter_books(load_books(books_file), query))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
