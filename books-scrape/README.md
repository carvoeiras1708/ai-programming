# Books to Scrape

## Purpose

This project collects book-listing data from Books to Scrape and presents it
in a searchable Flask catalog. The included JSON sample contains all 1,000
practice listings.

## Data collection

The source is <https://books.toscrape.com/>, a practice website intended for
scraping. It serves paginated HTML rather than a documented JSON API. The
scraper requests catalog pages and extracts each book's title, price, currency,
availability, stock status, product URL, and cover-image URL. Relative links
are converted to absolute URLs. Prices on this demo site are randomly assigned
and have no real meaning.

## Data persistence

The scraper writes records to `data/books.json`; the current 1,000-record file
is included in this repository. With Supabase configured, the scraper can
upsert records into the `public.books` table, and the Flask app reads from that
table. Without Supabase credentials, the app continues to use the local JSON
file. A read-only check of the configured Supabase project returned 1,000 rows
on 2026-11-30. Cover images are linked from the source site rather than
downloaded.

## User interaction

Use the catalog page to search book titles case-insensitively. Results show the
cover image, price, currency, availability, stock status, and a link to the
source listing. Results are paginated 25 per page. The matching records are
also available as JSON from `/api/books`; add a title query such as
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

### Configure Supabase

1. In Supabase, create a project and open the SQL Editor.
2. Run [`supabase/schema.sql`](supabase/schema.sql) to create or update the
   table and its public read-only policy. If the table already exists without
   `currency`, `availability`, `in_stock`, `product_url`, or `image_url`, the
   script adds the missing columns and fills the first three with `GBP`,
   `In stock`, and `true`, respectively. Existing rows without URLs are
   preserved and omitted from the app until their URLs are backfilled. New
   tables do not include a rating column. If an older table has a required
   rating column, the script makes it optional without deleting its values.
3. Copy `.env.example` to `.env` with `Copy-Item .env.example .env`, then set
   your project URL, publishable key, and server-side secret key. `.env` is
   ignored by Git; never commit or publish the secret key.
4. Confirm the read connection and table policy:

   ```powershell
   python scraper.py --check-supabase
   ```

   If the response says `PGRST205` or that `public.books` is missing from the
   schema cache, run `supabase/schema.sql` in the SQL Editor and retry.

5. Scrape and upload the records:

   ```powershell
   python scraper.py --limit 1000 --upload-to-supabase
   ```

The secret key is used only by the scraper process to write rows; it maps to
the privileged `service_role`, bypasses row-level security, and must remain
private. The Flask app reads with the publishable key, which can select rows
under the included read policy. Legacy `SUPABASE_ANON_KEY` and
`SUPABASE_SERVICE_ROLE_KEY` variables are also accepted. If the Supabase read
settings are absent, the app uses `data/books.json`. Requests are made in
batches, and `product_url` is the conflict key, so reruns update existing
listings rather than create duplicates.

Run the focused tests and start the local web app:

```powershell
python -m unittest
python app.py
```

Then open <http://127.0.0.1:5000>. Supabase configuration is optional when
using the checked-in JSON data.

## Learning

Building this project helped me understand how to collect data page by page,
normalize it into a consistent record, and reuse those records in a searchable
catalog. I learned why parsing the response bytes matters for correctly
decoding the site's pound sign, and how local JSON and Supabase provide
different persistence options for the same data.

## Limitations and assistance

- Supabase must be configured privately before the database-backed path can be
  reproduced in another environment. Sample prices on the source site are
  randomly assigned.
- The Flask development server is intended for local use, not production
  deployment.
- Cover images load from Books to Scrape, so they require an internet
  connection.
- GitHub Copilot was used to help write, debug, and document the code. No
  external source code is intentionally included. Add any other AI tools,
  tutorials, or external code you used before submission.
- The service secret is not included in the repository; use a local ignored
  `.env` file or another private environment-variable store.

## Short demonstration

1. Run `python app.py` and open <http://127.0.0.1:5000>.
2. Search for `Sapiens` to see its cover and the same listing fields stored in
   the JSON record.
3. Open `/api/books?q=sapiens` to see the matching record as JSON.
