from flask import Flask, jsonify, render_template, request
import requests


app = Flask(__name__)

TVMAZE_SEARCH_URL = "https://api.tvmaze.com/search/shows"
TVMAZE_EPISODES_URL = "https://api.tvmaze.com/shows/{show_id}/episodes"
REQUEST_TIMEOUT = 10


def serialize_show(show):
    return {
        "id": show.get("id"),
        "name": show.get("name"),
        "summary": show.get("summary"),
        "premiered": show.get("premiered"),
        "ended": show.get("ended"),
        "genres": show.get("genres", []),
        "rating": (show.get("rating") or {}).get("average"),
        "image": show.get("image"),
    }


def serialize_episode(episode):
    return {
        "id": episode.get("id"),
        "name": episode.get("name"),
        "season": episode.get("season"),
        "number": episode.get("number"),
        "airdate": episode.get("airdate"),
        "summary": episode.get("summary"),
        "rating": (episode.get("rating") or {}).get("average"),
        "image": episode.get("image"),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/shows")
def shows():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Enter a show name to search"}), 400

    try:
        response = requests.get(
            TVMAZE_SEARCH_URL,
            params={"q": query},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return jsonify([
            serialize_show(result["show"])
            for result in response.json()
            if result.get("show")
        ])
    except requests.RequestException:
        return jsonify({"error": "Could not search TVMaze"}), 502


@app.route("/api/shows/<int:show_id>/episodes")
def episodes(show_id):
    raw_season = request.args.get("season", "").strip()
    if raw_season:
        try:
            season = int(raw_season)
        except ValueError:
            return jsonify({"error": "Season must be an integer"}), 400
        if season < 0:
            return jsonify({"error": "Season cannot be negative"}), 400
    else:
        season = None
    query = request.args.get("q", "").strip().casefold()

    try:
        response = requests.get(
            TVMAZE_EPISODES_URL.format(show_id=show_id),
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        episodes_data = response.json()

        results = []
        for episode in episodes_data:
            if season is not None and episode.get("season") != season:
                continue
            if query and query not in (episode.get("name") or "").casefold():
                continue
            results.append(serialize_episode(episode))

        return jsonify(results)
    except requests.RequestException:
        return jsonify({"error": "Could not load episodes from TVMaze"}), 502


if __name__ == "__main__":
    app.run(debug=False)
