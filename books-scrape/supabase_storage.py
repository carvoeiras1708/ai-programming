"""Read and upsert book records using the Supabase REST API."""

from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().with_name(".env"))

BOOKS_PER_REQUEST = 100
REQUEST_TIMEOUT_SECONDS = 30
BOOKS_TABLE_PATH = "/rest/v1/books"
BOOK_COLUMNS = (
    "title,price,currency,availability,in_stock,product_url,image_url"
)


def _headers(api_key: str) -> dict[str, str]:
    headers = {"apikey": api_key}
    if not api_key.startswith(("sb_publishable_", "sb_secret_")):
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def _raise_for_status(response: requests.Response) -> None:
    try:
        response.raise_for_status()
    except requests.HTTPError as error:
        try:
            payload: object = response.json()
        except ValueError:
            raise error
        if isinstance(payload, dict):
            message = payload.get("message")
            if isinstance(message, str):
                raise requests.HTTPError(
                    f"{error}: {message}",
                    response=response,
                ) from error
        raise


def upsert_books_to_supabase(
    project_url: str,
    service_role_key: str,
    books: list[dict[str, object]],
) -> None:
    """Insert or update scraped listings in batches keyed by product URL."""
    endpoint = f"{project_url.rstrip('/')}{BOOKS_TABLE_PATH}"
    headers = _headers(service_role_key)
    headers["Prefer"] = "resolution=merge-duplicates,return=minimal"

    for start in range(0, len(books), BOOKS_PER_REQUEST):
        response = requests.post(
            endpoint,
            params={"on_conflict": "product_url"},
            headers=headers,
            json=books[start : start + BOOKS_PER_REQUEST],
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        _raise_for_status(response)


def fetch_books_from_supabase(
    project_url: str,
    publishable_key: str,
) -> list[dict[str, object]]:
    """Read all book rows with the public read-only key, in bounded pages."""
    endpoint = f"{project_url.rstrip('/')}{BOOKS_TABLE_PATH}"
    base_headers = _headers(publishable_key)
    records: list[dict[str, object]] = []
    offset = 0

    while True:
        headers = {
            **base_headers,
            "Range-Unit": "items",
            "Range": f"{offset}-{offset + BOOKS_PER_REQUEST - 1}",
        }
        response = requests.get(
            endpoint,
            params={
                "select": BOOK_COLUMNS,
                "order": "title.asc",
                "product_url": "not.is.null",
                "image_url": "not.is.null",
            },
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        _raise_for_status(response)
        page: object = response.json()
        if not isinstance(page, list):
            raise ValueError("Supabase returned a non-array books response")

        page_records: list[dict[str, object]] = []
        for item in page:
            if not isinstance(item, dict) or not all(
                isinstance(key, str) for key in item
            ):
                raise ValueError("Supabase returned an invalid book record")
            page_records.append(item)

        records.extend(page_records)
        if len(page_records) < BOOKS_PER_REQUEST:
            return records
        offset += len(page_records)
