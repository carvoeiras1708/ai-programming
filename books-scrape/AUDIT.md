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
  The secret key is read from ignored local configuration, not source.
  A read-only check using the provided publishable key returned HTTP 404
  `PGRST205`: the project could not find `public.books` in its schema cache.
  No write request was made, and no secret key was provided.
- **Reproducibility recommendation:** `requirements.txt` uses version ranges.
  Pin verified versions or add a lock file, then install from it in a clean
  environment.
- The 1,000-record JSON file is intentionally tracked as demo data. It contains
  book-listing fields from the practice website, not user records.
- Root and project `.gitignore` rules exclude virtual environments, caches,
  bytecode, and `.env` files. No such generated files are tracked.

## Remaining limitations

Cover images are hot-linked from the source site, and source prices and ratings
are randomly assigned demo values. Run `supabase/schema.sql` in the project's
SQL Editor, then rerun `python scraper.py --check-supabase`. Add a secret key
locally to `.env` before using `--upload-to-supabase`; do not share or commit
it. The reflection is drafted in first person from the implemented work and
should be edited if it does not match the author's experience. Deployment
configuration was not reviewed; choose and configure a hosting target if
public hosting is intended.

Supabase reads were attempted, but the table setup is incomplete and no live
write was verified. All 15 Books unit tests pass; the Supabase tests use mocked
responses and cannot verify real-project policies or write credentials.
Deployment configuration was not reviewed.
