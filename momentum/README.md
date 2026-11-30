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
`localStorage`.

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

This project demonstrates a browser extension new-tab override, DOM event
handling, task rendering, drag-and-drop ordering, and local persistence.
One implementation challenge is supporting both extension storage and a
standalone page preview; the script selects Chrome local storage when it is
available and otherwise uses browser local storage.

Suggested personal reflection: add what you learned while testing the
extension in your browser and personalize this section before submitting.

## Limitations and assistance

- The daily message is a single bundled string, so it repeats rather than
  rotating among different messages.
- Tasks are stored only in the current browser profile; there is no account,
  cloud sync, or backup.
- The source and license for the bundled background images are not documented
  in this repository; verify them and add attribution before public submission.
- GitHub Copilot was used to help write and document the code. Add any other
  tools, tutorials, or external code you used before submission.

## Short demonstration

Load the extension using the Setup steps, open a new tab, add a task, mark it
complete, and reload the tab. The task should remain in the list. Try dragging
a task to change its order, then collapse and expand the panel.
