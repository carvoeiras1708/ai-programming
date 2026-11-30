# Books to Scrape catalog

A small Flask catalog for the educational scraping site
<https://books.toscrape.com/>. The site provides 1,000 listings and is
explicitly intended for scraping practice; its prices and ratings are randomly
assigned.

## Data flow

1. **Input:** catalog HTML pages requested from the site. It does not expose a
   documented JSON API.
2. **Processing:** extract title, price, currency, availability, stock status,
   rating, product URL, and cover image URL. Prices are decimal strings,
   ratings are integers from 1 to 5, and relative links become absolute URLs.
3. **Storage:** the scraper writes records to `data/books.json`. The local
   website reads that file and provides a title search. Supabase is not
   connected in this stage.

## Install and collect all books

From this `books-scrape` folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scraper.py --limit 1000
```

The scraper waits one second between catalog pages and uses a 20-second
request timeout. It will replace `data/books.json` with the latest run.

## Start the catalog

```powershell
python app.py
```

Open <http://127.0.0.1:5000> to browse and search by book title. Search is
case-insensitive and matches part of a title. The page displays cover images
and 25 books per page with the same fields as the JSON file. The matching
records are also available as JSON from `/api/books`; for example,
`/api/books?q=sapiens`.

## Verify

```powershell
python -m unittest
```

The next database milestone can add Supabase after the local data shape and
one-row insert/read have been checked. Keep Supabase credentials out of source
control, and configure database policies before exposing data to a client.
