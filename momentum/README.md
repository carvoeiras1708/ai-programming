# Momentum Dash replica

## Purpose

This is a Manifest V3 browser extension that replaces the new-tab page with a
productivity dashboard. It shows the current time, date, a daily message, and a
to-do list over a bundled background image.

## Data collection

Not applicable: the dashboard does not collect data from an external API or
website. The clock and date are generated in the browser, the message is
bundled with the extension, and users enter their own tasks.

## Data persistence

Tasks are stored in `chrome.storage.local` when the extension API is
available. When the page is opened outside the extension, task data falls back
to browser `localStorage`. The collapsed/expanded to-do setting is stored in
`localStorage`. If the saved task data cannot be read, the dashboard warns the
user and preserves it under a recovery key before saving a replacement list.

## User interaction

Users can add, edit, complete, delete, and drag to reorder tasks. Completed
tasks can be cleared, and the to-do panel can be collapsed. The clock and date
update automatically.

## Setup

No package installation or API key is required. In Chrome:

1. Open `chrome://extensions` and enable **Developer mode**.
2. Select **Load unpacked** and choose the `momentum` folder in this
   repository.
3. Open a new tab to view the dashboard.

The extension uses the Chrome Manifest V3 `storage` permission.

## Learning

Building this dashboard helped me understand how a browser extension's
manifest, new-tab page, and JavaScript work together. I learned to keep task
state in browser storage and to warn and preserve data when saved tasks cannot
be read. Supporting both extension storage and a standalone page preview also
showed me how the same interface can use different local storage APIs.

## Limitations and assistance

- The daily message is a single bundled string, so it repeats rather than
  rotating among different messages.
- Tasks are stored only in the current browser profile; there is no account,
  cloud sync, or backup.
- There are no automated tests; verify task storage and recovery manually in
  both the extension and standalone-page modes.
- The bundled background image, “Pacific Sunset 2 by iezalel williams
  IMG_0328,” is by iezalel7williams and marked CC0 1.0 on its
  [Flickr source page](https://www.flickr.com/photos/181765699@N08/48604989261).
  See the [CC0 1.0 terms](https://creativecommons.org/publicdomain/zero/1.0/).
- GitHub Copilot was used to help write and document the code. Add any other
  tools, tutorials, or external code you used before submission.

## Short demonstration

Load the extension using the Setup steps, open a new tab, add a task, mark it
complete, and reload the tab. The task should remain in the list. Try dragging
a task to change its order, then collapse and expand the panel.
