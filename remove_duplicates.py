import os
from dotenv import load_dotenv
load_dotenv()
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Authentication configuration via .env
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(client_id=os.getenv('SPOTIPY_CLIENT_ID'),
                                               client_secret=os.getenv('SPOTIPY_CLIENT_SECRET'),
                                               redirect_uri=os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback'),
                                               scope=os.getenv('SPOTIPY_SCOPE', "playlist-read-private playlist-read-collaborative playlist-modify-public playlist-modify-private")))


def get_user_playlists():
    """Retrieve all user playlists (paginated)."""
    playlists = []
    results = sp.current_user_playlists()
    playlists.extend(results['items'])
    while results['next']:
        results = sp.next(results)
        playlists.extend(results['items'])
    return playlists


def remove_duplicates_from_playlist(playlist_id, dry_run=True):
    """
    Identify duplicate tracks in a playlist and remove older occurrences.

    Strategy:
    - Fetch all playlist tracks (paginated).
    - Build a list of occurrences for each track_id with (position, added_at, uri).
    - For each track_id with multiple occurrences, keep the most recently added occurrence (largest added_at)
      and remove the others by calling Spotify's playlist_remove_specific_occurrences_of_items
      with the appropriate positions per URI.
    - By default the function runs in dry_run mode and only prints what would be removed.
      Set dry_run=False to perform actual removals.
    """
    # Fetch playlist tracks (paginated)
    results = sp.playlist_tracks(playlist_id)
    tracks = results['items']
    while results['next']:
        results = sp.next(results)
        tracks.extend(results['items'])

    # Build occurrences map: track_id -> list of occurrences (position, added_at, uri)
    occurrences = {}
    for idx, item in enumerate(tracks):
        track = item.get('track')
        if not track:
            continue
        track_id = track.get('id')
        track_uri = track.get('uri')
        added_at = item.get('added_at')
        if not track_id or not track_uri:
            continue
        occurrences.setdefault(track_id, []).append({
            'position': idx,
            'added_at': added_at,
            'uri': track_uri
        })

    # Determine items to remove: for each track_id with >1 occurrences, keep the most recent added_at
    items_to_remove = {}  # uri -> list of positions
    for track_id, occ_list in occurrences.items():
        if len(occ_list) <= 1:
            continue
        # Find the occurrence to keep (most recent added_at)
        sorted_occ = sorted(occ_list, key=lambda x: x['added_at'] or "")
        # Keep the last one (most recent). Others should be removed.
        to_keep = sorted_occ[-1]
        to_remove = sorted_occ[:-1]
        for rem in to_remove:
            uri = rem['uri']
            pos = rem['position']
            items_to_remove.setdefault(uri, []).append(pos)

    if not items_to_remove:
        print("No duplicate occurrences found.")
        return

    # Prepare payload for Spotify API: list of dicts {'uri': uri, 'positions': [pos, ...]}
    payload = [{'uri': uri, 'positions': positions} for uri, positions in items_to_remove.items()]

    # Dry-run: print what would be removed
    total_removed = sum(len(positions) for positions in items_to_remove.values())
    print(f"Found {total_removed} duplicate occurrences across {len(items_to_remove)} unique URIs in playlist {playlist_id}.")
    for entry in payload:
        print(f" - URI: {entry['uri']} positions: {entry['positions']}")

    if dry_run:
        print("Dry-run enabled: no changes were made. Set dry_run=False to perform the removals.")
        return

    # Perform removal using Spotify endpoint for removing specific occurrences
    try:
        res = sp.playlist_remove_specific_occurrences_of_items(playlist_id, payload)
        print(f"Removal request completed: {res}")
    except AttributeError:
        # Fallback: if the Spotipy version doesn't expose the specific-occurrences method,
        # fall back to removing all occurrences for each URI (destructive if there are multiple).
        print("Specific-occurrences API not available in this Spotipy version. Falling back to removing all occurrences for each URI.")
        for uri in items_to_remove.keys():
            try:
                sp.playlist_remove_all_occurrences_of_items(playlist_id, [uri])
                print(f"Removed all occurrences of {uri}")
            except Exception as e:
                print(f"Error removing {uri}: {e}")
    except Exception as e:
        print(f"Error removing specific occurrences: {e}")


if __name__ == "__main__":
    # Example usage:
    # Set PLAYLIST_ID environment variable or replace with a literal playlist id below.
    PLAYLIST_ID = os.getenv('TARGET_PLAYLIST_ID', None) or '<PUT_PLAYLIST_ID_HERE>'

    if PLAYLIST_ID == '<PUT_PLAYLIST_ID_HERE>':
        print("Set the playlist ID in the script or provide TARGET_PLAYLIST_ID in the environment.")
    else:
        # Default to dry run. Change to dry_run=False to actually remove duplicates.
        remove_duplicates_from_playlist(PLAYLIST_ID, dry_run=True)
