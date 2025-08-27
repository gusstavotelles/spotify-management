# spotify-management

This repository contains Python scripts to manipulate your personal Spotify account via the Spotify Web API (Spotipy). The intention is to provide a small set of utilities to create playlists, collect artist tracks, detect/remove duplicates, and sync saved tracks. Project code comments are kept in English by convention; general documentation is provided in English here.

IMPORTANT: this project operates on your personal Spotify account using sensitive credentials. Do not share the `.env` file and keep it out of version control.

---

## Overview of files

- `.env`
  - Contains Spotify credentials (client id, client secret, redirect uri, and scopes).
  - Example:
    ```
    SPOTIPY_CLIENT_ID=...
    SPOTIPY_CLIENT_SECRET=...
    SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
    SPOTIPY_SCOPE=playlist-modify-public playlist-modify-private user-library-read playlist-read-private playlist-read-collaborative
    ```
  - Keep this file private.

- `create_repertorio_playlist.py`
  - Purpose: creates a playlist named "Repertório quintal lab" on your Spotify account and adds a curated set of tracks based on search queries.
  - Behavior:
    - Reads credentials from a `.env` file.
    - Performs the OAuth flow via Spotipy (may require opening a URL to authorize).
    - Creates a playlist with fixed name and description.
    - Searches for each track via `sp.search(...)` and adds found URIs in batches (up to 100 per request).
    - Logs found and not-found tracks.
  - Usage:
    - Ensure the variables are set in `.env`.
    - Run:
      ```
      python create_repertorio_playlist.py
      ```
    - During execution authorization with Spotify (OAuth) is required. If a browser does not open automatically, copy/paste the displayed URL into your browser.

- `sync_playlist_to_library.py`
  - Purpose: synchronizes tracks from a playlist into your saved tracks (adds those not already saved).
  - Behavior:
    - Reads credentials from `.env`.
    - Retrieves all saved user tracks.
    - Given a `playlist_id` configured in the script, reads the playlist's tracks and adds those missing to the user's library (in blocks of 50).
  - Note: the `playlist_id` is embedded in the script — you can adjust it or parameterize it as needed.

- `create_artist_playlist.py`
  - Purpose: creates a playlist containing all tracks from an artist (identified by `artist_id` in the script).
  - Behavior:
    - Reads credentials from `.env`.
    - Fetches the artist's albums/singles, collects tracks and creates a new playlist with all discovered tracks.
    - Adds tracks in batches of 100 to the created playlist.
  - Note: `artist_id` is set in the file; change as needed.

- `remove_duplicates.py`
  - Purpose: utility to identify and (partially) remove duplicate tracks from a playlist.
  - Current behavior:
    - Reads credentials from `.env`.
    - Retrieves all tracks from a playlist and computes duplicates based on `track_id` and `added_at`.
    - Note: the removal function in the file is incomplete (the end of the file was truncated). Review and complete the removal logic before running on important playlists.
  - Recommendation: review the removal logic and test on a non-critical playlist first.

---

## Dependencies

- Python 3.8+
- Python libraries:
  - spotipy
  - python-dotenv

Install (recommended to use virtualenv/venv):
```
python -m venv .venv
.venv\\Scripts\\activate    # Windows CMD/PowerShell
pip install -U pip
pip install spotipy python-dotenv
```

Suggested `requirements.txt`:
```
spotipy
python-dotenv
```

---

## Spotify setup (how to obtain credentials)

1. Go to https://developer.spotify.com/dashboard/applications
2. Create a new App (or use an existing one).
3. Copy the `Client ID` and `Client Secret`.
4. Add a Redirect URI in the app settings (for example `http://localhost:8888/callback`).
5. Put these values into a `.env` file as shown above.

Scopes used (brief explanation):
- playlist-modify-public / playlist-modify-private: create and edit playlists.
- user-library-read / user-library-modify: read and modify saved tracks (library).
- playlist-read-private / playlist-read-collaborative: read private/collaborative playlists.

---

## Security and best practices

- Never commit `.env` or any file containing secrets into a public repository.
- Add `.env` and `.cache` to `.gitignore`.
- Consider using system environment variables (CI/CD secret managers) for production.
- Removal operations are destructive — test on development playlists before running on important lists.

Minimal example `.gitignore`:
```
.env
.cache
.venv/
```

---

## How to extend / customize

- `create_repertorio_playlist.py`
  - To change the tracks to add, edit the `tracks_to_find` list.
  - To make the script interactive, add CLI arguments (argparse) for playlist name/description/privacy.
- `sync_playlist_to_library.py`
  - Make `playlist_id` a CLI argument or parameter.
- `create_artist_playlist.py`
  - Support multiple `artist_id` values and process them in a queue.

---

## Troubleshooting (common issues)

- Authentication / token errors:
  - Verify `SPOTIPY_CLIENT_ID` and `SPOTIPY_CLIENT_SECRET`.
  - Confirm the Redirect URI in the dashboard matches `SPOTIPY_REDIRECT_URI`.
  - Delete `.cache` to force a new OAuth flow.
- Tracks not found:
  - Spotify search may return live versions, remixes, or covers. Adjust the query (e.g. include `artist:"Name"` and `track:"Title"`) to improve accuracy.
  - Use more specific queries in `create_repertorio_playlist.py` if results are incorrect.
- Rate limits / network errors:
  - Wait and retry; implement exponential backoff if necessary.

---

## Final notes

This is a personal project intended to manipulate your Spotify account. Be cautious with destructive operations (track removal) and keep credentials secure. If you want, I can:
- Complete the duplicate-removal function in `remove_duplicates.py`.
- Parameterize scripts with `argparse`.
- Add tests or a dry-run mode that does not modify the account.
