import os
from dotenv import load_dotenv
load_dotenv()
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Authentication configuration via .env
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(client_id=os.getenv('SPOTIPY_CLIENT_ID'),
                                               client_secret=os.getenv('SPOTIPY_CLIENT_SECRET'),
                                               redirect_uri=os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback'),
                                               scope=os.getenv('SPOTIPY_SCOPE', "playlist-modify-public playlist-modify-private user-library-read")))

# Artist ID to use
artist_id = '6S0GHTqz5sxK5f9HtLXn9q'

# Function to retrieve all tracks for the artist
def get_artist_tracks(artist_id):
    all_tracks = []
    albums = sp.artist_albums(artist_id, album_type='album,single', limit=50)
    album_ids = [album['id'] for album in albums['items']]

    for album_id in album_ids:
        tracks = sp.album_tracks(album_id)['items']
        for track in tracks:
            track_id = track['id']
            if track_id not in all_tracks:  # Avoid duplicates
                all_tracks.append(track_id)

    return all_tracks

# Function to create a playlist named after the artist
def create_artist_playlist(artist_id):
# Get the artist name
    artist_info = sp.artist(artist_id)
    artist_name = artist_info['name']
    
# Create a new playlist named after the artist
    user_id = sp.current_user()['id']
    playlist = sp.user_playlist_create(user_id, name=artist_name, public=True, description=f'All songs by {artist_name}')
    
    return playlist['id'], artist_name

# Function to add tracks to the playlist in chunks of 100
def add_tracks_to_playlist(playlist_id, track_ids):
    for i in range(0, len(track_ids), 100):  # Add up to 100 tracks at a time (Spotify limit)
        sp.playlist_add_items(playlist_id, track_ids[i:i+100])

# Retrieve all tracks for the artist
artist_tracks = get_artist_tracks(artist_id)

# Create a playlist named after the artist
playlist_id, artist_name = create_artist_playlist(artist_id)

# Add all the artist's tracks to the playlist
add_tracks_to_playlist(playlist_id, artist_tracks)

print(f"Playlist '{artist_name}' created with {len(artist_tracks)} tracks.")
