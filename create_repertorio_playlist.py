import os
from dotenv import load_dotenv
load_dotenv()
import time

import spotipy
from spotipy.oauth2 import SpotifyOAuth

# English comments required by the project's rules
# This script creates a playlist named "Repertório quintal lab" and adds a curated set of tracks.
# It reads Spotify credentials from environment variables (via a .env file).
# If a track cannot be found by the query, it will be reported and skipped.

SPOTIPY_CLIENT_ID = os.getenv('SPOTIPY_CLIENT_ID')
SPOTIPY_CLIENT_SECRET = os.getenv('SPOTIPY_CLIENT_SECRET')
SPOTIPY_REDIRECT_URI = os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback')
SPOTIPY_SCOPE = os.getenv('SPOTIPY_SCOPE', "playlist-modify-public playlist-modify-private user-library-read playlist-read-private playlist-read-collaborative")

if not SPOTIPY_CLIENT_ID or not SPOTIPY_CLIENT_SECRET:
    print("Faltam variáveis SPOTIPY_CLIENT_ID/SPOTIPY_CLIENT_SECRET no arquivo .env. Crie o .env ou defina essas variáveis e tente novamente.")
    raise SystemExit(1)

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(client_id=SPOTIPY_CLIENT_ID,
                                               client_secret=SPOTIPY_CLIENT_SECRET,
                                               redirect_uri=SPOTIPY_REDIRECT_URI,
                                               scope=SPOTIPY_SCOPE))

PLAYLIST_NAME = "Repertório quintal lab"
PLAYLIST_DESCRIPTION = "Repertório - QUINTAL DA LAB (15/05)"

# Tracks to add: list of (query, notes)
tracks_to_find = [
    ("Flor de Lis Djavan", "FLOR DE LIS - C"),
    ("Trem das Onze Adoniran Barbosa", "TREM DAS ONZE - ADONIRAN BARBOSA - Dm"),
    ("Ponto Fraco Thiaguinho", "PONTO FRACO - THIAGUINHO - TOM ORIGINAL"),
    ("Crazy CeeLo Green", "CRAZY - CEE LO GREEN - Am - C - F – E (VERSÃO PAGODE/ANIMADA)"),
    ("Não Deixa o Samba Morrer Alcione", "NÃO DEIXA O SAMBA MORRER - ALCIONE - Am"),
    ("Cabide Martinália", "CABIDE - MARTINÁLIA - TOM ORIGINAL"),
    ("A Tua Voz Gloria Groove", "A TUA VOZ - GLÓRIA GROOVE - TOM ORIGINAL (VERSÃO PAGODE/ANIMADA)"),
    ("Tá Escrito Grupo Revelação", "TA ESCRITO - GRUPO REVELAÇÃO - TOM ORIGINAL"),
    ("Billie Bossa Nova Billie Eilish", "BILLIE BOSSA NOVA - BILLIE EILISH - TOM ORIGINAL"),
    ("Melhor Eu Ir Menos é Mais", "MELHOR EU IR - MENOS É MAIS - TOM ORIGINAL"),
    ("Não Precisa Mudar Ivete Sangalo", "NÃO PRECISA MUDAR - IVETE SANGALO - TOM ORIGINAL"),
    ("Por Supuesto Marina Sena", "POR SUPUESTO - MARINA SENA - l A l F# l C#m l C#m l"),
    ("Ai Ai Ai Ai Vanessa da Mata", "AI AI AI AI - VANESSA DA MATA - (Fm/ Bb7)")
]

def create_playlist(user_id, name, description, public=True):
    """Create a new playlist and return its id."""
    playlist = sp.user_playlist_create(user_id, name=name, public=public, description=description)
    return playlist['id']

def search_track(query, retries=2, delay=1.0):
    """Search for a track and return its URI or None."""
    for attempt in range(retries + 1):
        try:
            res = sp.search(q=query, type='track', limit=1)
            items = res.get('tracks', {}).get('items', [])
            if items:
                return items[0]['uri'], items[0]
            return None, None
        except Exception as e:
            if attempt < retries:
                time.sleep(delay)
                continue
            else:
                raise

def chunked(iterable, size):
    for i in range(0, len(iterable), size):
        yield iterable[i:i+size]

def main():
    user = sp.current_user()
    user_id = user['id']
    print(f"Criando playlist '{PLAYLIST_NAME}' para o usuário {user_id}...")

    playlist_id = create_playlist(user_id, PLAYLIST_NAME, PLAYLIST_DESCRIPTION, public=True)
    print(f"Playlist criada: id={playlist_id}")

    found_uris = []
    not_found = []

    for query, note in tracks_to_find:
        print(f"Procurando: {note}  (query: {query})")
        try:
            uri, meta = search_track(query)
        except Exception as e:
            print(f"Erro ao buscar '{query}': {e}")
            uri = None
            meta = None

        if uri:
            found_uris.append(uri)
            print(f"  -> Encontrado: {meta.get('name')} — {', '.join(a['name'] for a in meta.get('artists', []))}")
        else:
            not_found.append((query, note))
            print(f"  -> Não encontrado: {note}")

    # Add found tracks to playlist in batches of 100
    for chunk in chunked(found_uris, 100):
        sp.playlist_add_items(playlist_id, chunk)

    print(f"\nAdicionadas {len(found_uris)} músicas à playlist '{PLAYLIST_NAME}'.")
    if not_found:
        print(f"{len(not_found)} faixas não encontradas:")
        for q, n in not_found:
            print(f" - {n} (query: {q})")

if __name__ == "__main__":
    main()
