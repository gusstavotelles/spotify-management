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


# Função para obter todas as playlists do usuário
def get_user_playlists():
    playlists = []
    results = sp.current_user_playlists()
    playlists.extend(results['items'])
    while results['next']:
        results = sp.next(results)
        playlists.extend(results['items'])
    return playlists

# Função para remover músicas duplicadas em uma playlist
def remove_duplicates_from_playlist(playlist_id):
    # Obtem as faixas da playlist
    results = sp.playlist_tracks(playlist_id)
    tracks = results['items']
    
    # Obtem mais músicas se a playlist tiver mais de 100 músicas
    while results['next']:
        results = sp.next(results)
        tracks.extend(results['items'])
    
    # Dicionário para armazenar a música mais recente
    track_dict = {}
    
    # Percorre todas as faixas para encontrar duplicatas
    for item in tracks:
        track_id = item['track']['id']
        added_at = item['added_at']
        track_uri = item['track']['uri']

        # Garantir que track_id e track_uri sejam válidos
        if track_id is not None and track_uri is not None:
            # Se a música já estiver no dicionário, verificar qual é a mais recente
            if track_id in track_dict:
                if added_at > track_dict[track_id]['added_at']:
                    track_dict[track_id] = {'added_at': added_at, 'track_uri': track_uri}
            else:
                track_dict[track_id] = {'added_at': added_at, 'track_uri': track_uri}
    
    # Identificar duplicatas que precisam ser removidas
    tracks_to_remove = []
    for item in tracks:
        track_id = item['track']['id']
        track_uri = item['track']['uri']
        
        # Verificar se track_id e track_uri são válidos antes de adicionar à lista
        if track_id is not None and track_uri is not None:
            # Se a música não for a mais recente, ela deve ser removida
            if track_id in track_dict and track_dict[track_id]['track_uri'] != track_uri:
                tracks_to_remove.append({
                    'uri': track_uri,
                    'positions': [tracks.index(item)]
                })

    # Remover duplicatas
    if tracks_to_remove:
        sp.playlist_remove_specific_occurre
