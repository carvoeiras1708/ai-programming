# Applied Programming Projects

This repository contains three Applied Programming course projects. Each
project README documents its purpose, data flow, persistence, setup, learning,
limitations, and a short demonstration.

## Projects

1. **Momentum Dash replica** — a browser new-tab dashboard with a clock, daily
   message, and locally persistent to-do list. See
   [momentum/README.md](momentum/README.md).
2. **Books to Scrape** — a scraper and searchable catalog for 1,000 practice
   listings, stored locally as JSON or optionally in Supabase. See
   [books-scrape/README.md](books-scrape/README.md).
3. **TVmaze API explorer** — a Flask interface for searching shows and
   browsing and filtering episodes. See [tvmaze-api/README.md](tvmaze-api/README.md).

## Data flow

- **Momentum:** user-entered tasks are stored in the browser profile and shown
  on the new-tab dashboard.
- **Books to Scrape:** paginated listing pages are normalized into book
  records, saved to JSON and optionally upserted into Supabase, then displayed
  through the searchable Flask catalog and JSON endpoint.
- **TVmaze:** the Flask app sends search and episode requests to TVmaze,
  normalizes the returned data, and presents it in the browser.

## Getting started

The projects have separate dependencies and run independently. Follow the
Setup and Short demonstration sections in the project README. Books to Scrape
and TVmaze require an internet connection; Momentum runs as a local browser
extension. Supabase setup is optional for the Books JSON-backed catalog.

Each project folder includes a sanitized `AUDIT.md`. The course submission
also asks for separate audit evidence; prepare and submit that according to
the provided course guidelines.
