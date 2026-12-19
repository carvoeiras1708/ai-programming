# Publication audit: Momentum Dash replica

## Repeat audit — 2026-12-19

### What was checked

Reviewed the Manifest V3 manifest, HTML, JavaScript, CSS, bundled images,
README, tracked files, Git status, ignore rules, and tracked text for common
credential patterns and personal paths. The public GitHub repository page was
opened without signing in. No project code or tests were executed in this
repeat audit.

### Issues to resolve before publishing

No publication-blocking issue was found in the tracked Momentum files. The
manifest requests only the `storage` permission, and the README documents the
project, data collection and persistence, user interaction, setup, learning,
limitations, assistance, and a short demonstration.

### Recommendations and remaining limitations

- Review the first-person learning reflection and assistance disclosure so
  they accurately describe the author's experience and tools.
- No automated tests are included. The README's manual demonstration steps
  cover the primary user workflow.
- No project license is present; decide whether to add one before inviting
  reuse.
- The previous audit's background-image attribution was based on the linked
  Flickr page; the license was not independently re-verified in this repeat
  audit.

### Not verified

Runtime behavior, task persistence/recovery, and image licensing were not
verified in this repeat audit. No browser extension or project code was run.
A static scan cannot prove that no secret exists.

---

## Previous audit — 2026-11-30

## What was checked

Reviewed the Manifest V3 manifest, HTML, JavaScript, CSS, bundled images,
README, tracked files, Git status, ignore rules, and common credential
patterns. No likely credentials or external data collection were found. A
static pattern scan is not proof that no secrets exist.

## Finding and fix

- **Confirmed data-loss risk found and addressed:** malformed saved task data
  previously fell back silently to an empty list. The code now shows a warning
  and preserves unreadable data under a local recovery key before saving a
  replacement list. The README documents this behavior.
- The undocumented background asset was replaced with a photo whose Flickr
  page identifies its creator and marks it CC0 1.0; the source and license are
  linked in the README.
- The manifest requests only the `storage` permission. Root ignore rules
  exclude local environments and generated caches.

The JavaScript change was reviewed statically but not executed or runtime-tested
because the audit instructions prohibit running project code.

## Remaining limitations

The bundled sunset image is by iezalel7williams and marked CC0 1.0 on the
linked Flickr source page. The README records the source and license. Tasks
remain local to the browser profile and do not sync. No automated tests or
repository `LICENSE` file are included.

Runtime recovery behavior was not verified. If runtime checks are later
permitted, test malformed saved data in both extension storage and the
standalone browser-storage path. License verification is based on the Flickr
page and does not independently establish the photographer's underlying
rights.
