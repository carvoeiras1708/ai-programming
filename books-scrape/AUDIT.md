# Publication audit: Books to Scrape

## Repeat audit — 2026-12-19

### What was checked

Reviewed this project's scraper, Supabase integration and schema, Flask app,
README, requirements, tests, and tracked sample data. Also checked repository
Git status and tracked files, ignore rules, and tracked text for common
credential patterns and personal paths. The public GitHub repository page was
opened without signing in. The Books `.env` file exists locally but is ignored;
its contents were not inspected. No project code or tests were executed in
this repeat audit.

### Issues to resolve before publishing

No publication-blocking issue was found in the tracked Books project files.
The local `.env` is ignored and not tracked. The README documents the project,
data collection and persistence, user interaction, setup, learning,
limitations, assistance, and a short demonstration.

### Recommendations and remaining limitations

- The dependency file uses version ranges. Pin verified versions or add a
  lock file if fully repeatable installs are needed.
- Review the first-person learning reflection and assistance disclosure so
  they accurately describe the author's experience and tools.
- No project license is present; decide whether to add one before inviting
  reuse.
- Supabase policies and secret-key write access should be checked in the
  Supabase dashboard before deployment. The live database contents were not
  checked in this repeat audit.

### Not verified

The `.env` contents were intentionally not read. No tests, scraper, Flask app,
or network/database requests were run. The previously documented 1,000-row
Supabase read check and 15 passing unit tests are historical results, not
results from this repeat audit. A static scan cannot prove that no secret
exists.

## Follow-up — 2026-12-19

The rating field was removed from the scraper, catalog interface, and local
sample data. The read-only Supabase check found that the existing table lacks
`product_url` and `image_url`; 991 of its 1,001 rows have titles matching the
local sample. The author ran the updated schema, and 989 unambiguous rows were
backfilled in place; no rows were inserted or deleted. The app omits legacy
rows until URLs are backfilled and normalizes numeric Supabase prices for
display. The read-only check and Flask app now load and validate 989 rows.
All 16 Books unit tests pass after the local changes. Unmatched or ambiguous
legacy rows remain unchanged.

---

## Previous audit — 2026-11-30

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

Cover images are hot-linked from the source site, and source prices are
randomly assigned demo values. The Flask development server is intended for
local use; production hosting and deployment settings were not reviewed.
The first-person learning reflection should be edited if it does not match the
author's experience. Supabase policies and secret-key write access should be
reviewed in the Dashboard before deployment.
