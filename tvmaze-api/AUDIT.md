# Publication audit: TVmaze API explorer

Audit date: 2026-11-30 (repeat audit)

## What was checked

Reviewed the Flask routes, HTML and inline JavaScript, requirements, README,
tracked files, Git status, ignore rules, and common credential patterns. No
likely credentials were found; the app calls the public TVmaze API without an
API key. A static scan is not proof that no secrets exist.

No project code or tests were executed, as required by the audit instructions.

## Findings and fixes

- **Debug server setting found and addressed:** `app.py` now starts with
  `debug=False`. The built-in Flask server remains for local development only.
- **Invalid season filter found and addressed:** non-integer and negative
  season values now receive a JSON 400 response instead of silently disabling
  the filter. The README documents this behavior.
- Requirements pin Flask and Requests versions. Root ignore rules exclude
  virtual environments, caches, bytecode, and `.env` files; no such generated
  files are tracked.
- No repository `LICENSE` file is tracked; decide whether to license the
  project code before inviting reuse.

The fixes were checked statically; runtime behavior was not verified because
the audit instructions prohibit running project code.

## Remaining limitations

Results depend on TVmaze availability and are not cached or persisted. The
project has no automated tests; add tests for invalid season values, valid
filtering, and upstream API errors. Production hosting configuration was not
reviewed; use a production WSGI server rather than Flask's built-in server
before deployment.

Live TVmaze responses and runtime behavior could not be verified because the
audit instructions prohibit running project code.
