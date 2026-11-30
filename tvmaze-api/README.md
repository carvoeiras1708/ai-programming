# TVmaze API explorer

## Purpose

This Flask application uses the TVmaze API to search for television shows and
browse their episodes.

## Data collection

The app requests data from the public TVmaze API when a user searches:

- `GET https://api.tvmaze.com/search/shows?q=...` finds shows.
- `GET https://api.tvmaze.com/shows/{show_id}/episodes` retrieves episodes.

The Flask routes normalize selected show and episode fields before returning
JSON to the browser. No API key is required.

## Data persistence

Not applicable: show and episode results are fetched from TVmaze on demand and
are not saved to a database or local file by this app.

## User interaction

Search for a show, select a result, and browse its episodes. The interface
allows filtering by season and by part of an episode title. It displays show
details, episode summaries, air dates, ratings when available, and images
provided by the API.

## Setup

From PowerShell, enter the project folder and install its dependencies:

```powershell
cd "tvmaze-api/API project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. The app requires an internet connection to reach
TVmaze and uses no API credentials. Books to Scrape uses the same local port,
so stop that app before starting TVmaze if both are on port 5000.

## Learning

This project practices calling REST endpoints, sending search parameters,
handling JSON responses, normalizing API objects, and updating a web interface
from asynchronous requests. A challenge is that show and episode fields can
be optional; the app handles missing summaries, ratings, images, and dates when
rendering results.

Suggested personal reflection: describe what you learned about API requests
and response data, and personalize this section before submitting.

## Limitations and assistance

- The app depends on TVmaze availability and an internet connection.
- Search results and episodes are not cached or persisted.
- The Flask development server is for local use, not production deployment.
- Automated tests are not currently included in this project.
- GitHub Copilot was used to help write and document the code. Add any other
  tools, tutorials, or external code you used before submission.

## Short demonstration

Run the app, search for `Breaking Bad`, and select a show from the results.
Browse the episodes, then select a season or search for part of an episode
title and submit the filter.
