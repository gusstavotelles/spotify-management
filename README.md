# spotify-management

Este repositório contém scripts Python para manipular a sua conta Spotify pessoal via API (Spotipy). A intenção é ser um conjunto de utilitários simples para criar playlists, coletar faixas de artistas, detectar/remover duplicatas e sincronizar faixas salvas. Os comentários no código foram mantidos em inglês conforme convenção do projeto, mas a documentação geral está em português.

IMPORTANTE: este projeto opera sobre a sua conta pessoal do Spotify usando credenciais sensíveis. Não compartilhe o arquivo `.env` e adicione-o ao `.gitignore` se for versionar o repositório.

---

## Visão geral dos arquivos (renomeados para refletir a função)

- `.env`
  - Contém as credenciais do Spotify (client id, client secret, redirect uri e scopes).
  - Exemplo:
    ```
    SPOTIPY_CLIENT_ID=...
    SPOTIPY_CLIENT_SECRET=...
    SPOTIPY_REDIRECT_URI=http://localhost:8888/callback
    SPOTIPY_SCOPE=playlist-modify-public playlist-modify-private user-library-read playlist-read-private playlist-read-collaborative
    ```
  - Mantenha este arquivo privado.

- `create_repertorio_playlist.py`
  - Propósito: cria a playlist "Repertório quintal lab" na sua conta do Spotify e adiciona um conjunto de faixas baseadas em buscas por nome/artista.
  - Comportamento:
    - Lê credenciais do `.env`.
    - Executa o fluxo OAuth do Spotipy (pode abrir uma URL para autorizar).
    - Cria uma playlist com nome e descrição fixos.
    - Procura cada faixa via `sp.search(...)` e adiciona as URIs encontradas em lotes (até 100 por requisição).
    - Loga as faixas encontradas e as não encontradas.
  - Uso:
    - Certifique-se de ter as variáveis no `.env`.
    - Executar:
      ```
      python create_repertorio_playlist.py
      ```
    - Durante a execução será necessário autorizar o app via Spotify (OAuth). Se não abrir o navegador automaticamente, copie/cole a URL exibida.

- `sync_playlist_to_library.py`
  - Propósito: sincroniza músicas de uma playlist para as suas faixas salvas (adiciona as que ainda não estiverem salvas).
  - Comportamento:
    - Lê credenciais do `.env`.
    - Obtem todas as faixas salvas do usuário.
    - Dado um `playlist_id` configurado no script, lê as faixas da playlist e adiciona as que não estiverem salvas à sua biblioteca (em blocos de 50).
  - Observação: o `playlist_id` está embutido no script — você pode ajustá-lo ou parametrizar conforme desejar.

- `create_artist_playlist.py`
  - Propósito: cria uma playlist contendo todas as faixas de um artista (identificado por `artist_id` no script).
  - Comportamento:
    - Lê credenciais do `.env`.
    - Busca álbuns/singles do artista, coleta faixas e cria uma nova playlist com todas as faixas encontradas.
    - Adiciona faixas em lotes de 100 à playlist criada.
  - Observação: o `artist_id` está configurado no arquivo; ajuste conforme necessário.

- `remove_duplicates.py`
  - Propósito: utilitário para identificar e (parcialmente) remover faixas duplicadas de uma playlist.
  - Comportamento atual:
    - Lê credenciais do `.env`.
    - Obtém todas as faixas de uma playlist e calcula duplicatas com base em `track_id` e `added_at`.
    - Observação: a função de remoção está incompleta no arquivo salvo (final do arquivo foi truncado). Se desejar, posso completar a função para fazer a remoção de ocorrências específicas (`playlist_remove_specific_occurrence` ou abordagens alternativas).
  - Recomenda-se revisar a lógica de remoção antes de executar em playlists importantes.

---

## Dependências

- Python 3.8+
- Bibliotecas Python:
  - spotipy
  - python-dotenv

Instalação (recomendado usar virtualenv/venv):
```
python -m venv .venv
.venv\\Scripts\\activate    # Windows CMD/PowerShell
pip install -U pip
pip install spotipy python-dotenv
```

Sugestão de `requirements.txt`:
```
spotipy
python-dotenv
```

---

## Configuração do Spotify (como obter credenciais)

1. Vá para https://developer.spotify.com/dashboard/applications
2. Crie um novo App (ou use um app existente).
3. Copie `Client ID` e `Client Secret`.
4. Adicione um Redirect URI nas configurações do app (por exemplo `http://localhost:8888/callback`).
5. Coloque esses valores no arquivo `.env` conforme o exemplo acima.

Scopes usados (explicação rápida):
- playlist-modify-public / playlist-modify-private: criar e editar playlists.
- user-library-read / user-library-modify: ler e modificar faixas salvas (biblioteca).
- playlist-read-private / playlist-read-collaborative: ler playlists privadas/colaborativas do usuário.

---

## Segurança e boas práticas

- Nunca comite `.env` ou qualquer arquivo contendo segredos ao controle de versão público.
- Adicione `.env` e `.cache` ao `.gitignore`.
- Considere usar variáveis de ambiente do sistema (CI/CD secret manager) ao invés de arquivos em produção.
- As operações de remoção são destrutivas — teste em playlists de desenvolvimento antes de rodar em listas com valor.

Exemplo .gitignore mínimo:
```
.env
.cache
.venv/
```

---

## Como estender / personalizar

- `create_repertorio_playlist.py`
  - Para alterar as faixas a serem adicionadas, edite a lista `tracks_to_find`.
  - Para tornar o script interativo, você pode adicionar argumentos CLI (argparse) para nome/descrição/privacidade da playlist.
- `sync_playlist_to_library.py`
  - Torne o `playlist_id` um argumento de linha de comando ou parâmetro.
- `create_artist_playlist.py`
  - Automatize para receber múltiplos `artist_id` e passar por uma fila.

---

## Troubleshooting (Problemas comuns)

- Erro de autenticação / token:
  - Verifique `SPOTIPY_CLIENT_ID` e `SPOTIPY_CLIENT_SECRET`.
  - Confirme que o Redirect URI do app no dashboard corresponde ao `SPOTIPY_REDIRECT_URI`.
  - Apague `.cache` para forçar novo fluxo OAuth.
- Faixas não encontradas:
  - A busca do Spotify pode retornar versões ao vivo, remixadas ou covers. Ajuste a query (ex.: incluir `artist:"Nome"` e `track:"Título"`) para melhorar precisão.
  - Em `create_repertorio_playlist.py` use queries mais específicas se algum resultado estiver errado.
- Rate limits / erros de rede:
  - Aguarde e tente novamente; se necessário implemente backoff exponencial.

---

## Observações finais

Este é um projeto de uso pessoal destinado a manipular sua conta do Spotify. Tenha cuidado com operações destrutivas (remoção de faixas) e mantenha suas credenciais seguras. Se desejar, eu posso:
- Completar a função de remoção de duplicatas em `remove_duplicates.py`.
- Parametrizar scripts para CLI com `argparse`.
- Adicionar testes ou um script de demonstração que rode sem fazer alterações na conta (modo dry-run).
