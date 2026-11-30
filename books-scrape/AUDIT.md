# Publication audit: Books to Scrape

Audit date: 2026-11-30 (repeat audit after Supabase upload)

## What was checked

Reviewed the scraper, Supabase REST client and schema, Flask app, templates,
README, requirements, tests, tracked JSON data, Git status, and ignore rules.
A static scan found no hard-coded Supabase secret values in tracked files.
The tracked `.env.example` contains a placeholder, not a credential. This is
not proof that no secrets exist.

The local `.env` exists and is ignored by Git; its contents were not inspected
or included in this report. No project code or tests were executed during this
repeat audit. The 15 Books unit tests had passed after the Supabase key support
was added; REST calls in those tests are mocked.

## Findings and actions

- Supabase integration uses a publishable key for read-only access and a
  server-side secret key for scraper upserts. The schema enables RLS, grants
  anonymous users read access only, and restricts writes to `service_role`.
  The keys are not in tracked files.
- After upload, a read-only connection check returned 1,000 rows from
  `public.books`. No Supabase write was performed as part of this audit.
- **Reproducibility recommendation:** `requirements.txt` uses version ranges.
  Pin verified versions or add a lock file, then install from it in a clean
  environment.
- The 1,000-record JSON file is intentionally tracked as demo data. It contains
  book-listing fields from the practice website, not user records.
- Root and project `.gitignore` rules exclude virtual environments, caches,
  bytecode, and `.env` files. No such generated files are tracked.
- No repository `LICENSE` file is tracked; decide whether to license the
  project code before inviting reuse.

## Remaining limitations

Cover images are hot-linked from the source site, and source prices and ratings
are randomly assigned demo values. The Flask development server is intended
for local use; production hosting and deployment settings were not reviewed.
The first-person learning reflection should be edited if it does not match the
author's experience. Supabase policies and secret-key write access should be
reviewed in the Dashboard before deployment.
