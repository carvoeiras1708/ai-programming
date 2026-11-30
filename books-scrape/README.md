# Books to Scrape

## Purpose

This project collects book-listing data from Books to Scrape and presents it
in a searchable local web catalog. It currently contains all 1,000 listings.

## Data collection

The source is <https://books.toscrape.com/>, a practice website intended for
scraping. It serves paginated HTML rather than a documented JSON API. The
scraper requests catalog pages and extracts each book's title, price, currency,
availability, stock status, rating, product URL, and cover-image URL. Relative
links are converted to absolute URLs. Prices and ratings on this demo site are
randomly assigned and have no real meaning.

## Data persistence

The scraper writes the records to `data/books.json`; the current 1,000-record
file is included in this repository. The Flask app reads that file to display
and search the catalog. Cover images are linked from the source site rather
than downloaded. Supabase is not connected yet, so the data is not stored in a
database.

## User interaction

Use the catalog page to search book titles case-insensitively. Results show the
cover image, price, currency, availability, stock status, rating, and a link to
the source listing. Results are paginated 25 per page. The matching records
are also available as JSON from `/api/books`; add a title query such as
`/api/books?q=sapiens`.

## Setup

From PowerShell, enter the project folder and install its dependencies:

```powershell
cd books-scrape
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

To collect the full catalog, run:

```powershell
python scraper.py --limit 1000
```

This replaces `data/books.json`. The scraper waits one second between catalog
pages and uses a 20-second request timeout.

Run the focused tests and start the local web app:

```powershell
python -m unittest
python app.py
```

Then open <http://127.0.0.1:5000>. No API key or database configuration is
required.

## Learning

This project practices paginated HTML scraping, data normalization, JSON
storage, and connecting a Flask interface to a local data file. A concrete
issue encountered was the site's pound sign being decoded incorrectly when
using `response.text`; parsing the response bytes lets BeautifulSoup honor the
page's declared UTF-8 encoding.

Suggested personal reflection: describe which part of extracting, normalizing,
or searching the records you learned most from, and personalize this section
before submitting.

## Limitations and assistance

- The catalog uses a local JSON file; Supabase integration and public hosting
  are not implemented.
- Cover images load from Books to Scrape, so they require an internet
  connection.
- The source site's prices and ratings are randomly assigned demo values.
- GitHub Copilot was used to help write, debug, and document the code. No
  external source code is intentionally included. Add any other AI tools,
  tutorials, or external code you used before submission.

## Short demonstration

1. Run `python app.py` and open <http://127.0.0.1:5000>.
2. Search for `Sapiens` to see its cover and the same listing fields stored in
   the JSON record.
3. Open `/api/books?q=sapiens` to see the matching record as JSON.
