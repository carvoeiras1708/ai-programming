# Publication audit: Books to Scrape

Audit date: 2026-11-30 (updated after Supabase integration)

## What was checked

Reviewed the README, scraper, Flask app, templates, CSS, requirements, tests,
tracked JSON data, Git status, and ignore rules. A static scan found no matches
for common hard-coded credential patterns. This scan is not proof that no
secrets exist.

The original publication scan was static. Targeted unit tests were later run
for this integration using mocked REST responses; no live Supabase project was
contacted.

## Findings and actions

- Supabase write and read paths are now implemented using server-side REST
  requests. The schema enables row-level security and allows public reads only.
  The service role key is read from ignored local configuration, not source.
  A live Supabase connection could not be verified because project credentials
  were not provided.
- **Reproducibility recommendation:** `requirements.txt` uses version ranges.
  Pin verified versions or add a lock file, then install from it in a clean
  environment.
- The 1,000-record JSON file is intentionally tracked as demo data. It contains
  book-listing fields from the practice website, not user records.
- Root and project `.gitignore` rules exclude virtual environments, caches,
  bytecode, and `.env` files. No such generated files are tracked.

## Remaining limitations

Cover images are hot-linked from the source site, and source prices and ratings
are randomly assigned demo values. Configure a Supabase project and verify its
connection with `python scraper.py --check-supabase`, then upload and confirm
the catalog reads from the table. The reflection is drafted in first person
from the implemented work and should be edited if it does not match the
author's experience. Deployment configuration was not reviewed; choose and
configure a hosting target if public hosting is intended.

The live Supabase connection and deployment configuration could not be
verified. All 13 Books unit tests pass; the Supabase tests use mocked responses
and do not prove that a real project is configured correctly.
