import os
from dotenv import load_dotenv
load_dotenv()
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Authentication configuration via .env
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(client_id=os.getenv('SPOTIPY_CLIENT_ID'),
                                               client_secret=os.getenv('SPOTIPY_CLIENT_SECRET'),
                                               redirect_uri=os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback'),
                                               scope=os.getenv('SPOTIPY_SCOPE', "user-library-read user-library-modify")))

# Function to check if tracks are already saved
def check_saved_tracks(track_ids):
    saved_status = sp.current_user_saved_tracks_contains(track_ids)
    return saved_status

# Function to get all saved tracks (50 at a time)
def get_all_saved_tracks():
    saved_tracks = []
    offset = 0
    while True:
        results = sp.current_user_saved_tracks(limit=50, offset=offset)
        saved_tracks.extend([item['track']['id'] for item in results['items'] if item['track']['id'] is not None])
        if len(results['items']) == 0:
            break
        offset += 50
    return saved_tracks

# Get the tracks that are already saved in the user's library
saved_tracks_ids = get_all_saved_tracks()

# Playlist ID to add from
playlist_id = '76qlv7t5LLYicpie46LT6Z'

# Get playlist tracks
results = sp.playlist_tracks(playlist_id)
tracks = results['items']

# Iterate through all playlist tracks
while results['next']:
    results = sp.next(results)
    tracks.extend(results['items'])

# Collect track IDs from the playlist
playlist_track_ids = [item['track']['id'] for item in tracks if item['track']['id'] is not None]

# Identify tracks that are not yet saved in the user's library
tracks_to_add = [track_id for track_id in playlist_track_ids if track_id not in saved_tracks_ids]

# Add the remaining tracks in batches of 50
for i in range(0, len(tracks_to_add), 50):
    sp.current_user_saved_tracks_add(tracks_to_add[i:i+50])

print(f"{len(tracks_to_add)} tracks that were not saved have been added to your library.")
