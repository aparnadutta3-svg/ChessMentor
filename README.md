# ChessMentor

ChessMentor is a personal chess training workspace. It can review your public
Chess.com games, explain mistakes, track training, practice opening lines, and
fetch individual puzzles from Lichess. Game records and progress are stored in
a local SQLite database on this computer.

## Quick start

### macOS

Install Python 3.12 and Stockfish with [Homebrew](https://brew.sh/) if they are
not already installed:

```bash
brew install python@3.12 stockfish
```

You can then double-click **Start ChessMentor.command** in this folder. The
first launch creates the Python environment and installs the required packages;
later launches reuse them. Keep the Terminal window it opens running while you
use ChessMentor.

From the ChessMentor folder, create a private Python environment, install the
project packages, and start the app:

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run main.py
```

Streamlit opens ChessMentor in your browser at `http://localhost:8501`. Keep
the Terminal window open while using the app. To stop it, press `Ctrl+C` in
that window. The next time, run only:

```bash
cd /path/to/chessmentor
source .venv312/bin/activate
streamlit run main.py
```

### Windows

Install Python 3.12 and Stockfish, then open PowerShell in the ChessMentor
folder. Create and activate an environment and install the packages:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If Stockfish is not on your PATH, set `CHESSMENTOR_STOCKFISH_PATH` to the full
path of its executable before starting Streamlit:

```powershell
$env:CHESSMENTOR_STOCKFISH_PATH = "C:\path\to\stockfish.exe"
streamlit run main.py
```

### Linux

Install Python 3.12 and Stockfish using your distribution's package manager.
Then create the environment and start the app:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run main.py
```

If Stockfish is installed outside your PATH, set
`CHESSMENTOR_STOCKFISH_PATH=/full/path/to/stockfish` before running Streamlit.

## First use

1. Open **Opening Academy** to study and practice the included starter lines.
   This is the quickest way to try ChessMentor without connecting an account.
2. Open **Settings** and enter your Chess.com username to import public games
   and show your personal dashboard. No Chess.com password is needed.
3. Open **Game Review**, choose one of your imported games, and start an
   analysis. Stockfish must be installed for game analysis.
4. For Lichess Puzzle Training, optionally add a personal Lichess API token in
   `.streamlit/secrets.toml`. The app explains the required permissions in
   Settings. Puzzle fetching requires internet access; rated result submission
   is optional.

Game Review uses the latest synchronized Chess.com Rapid rating plus 200 as its
coaching target. The review shows the coaching recommendation separately from
Stockfish's strongest move. When the synced rating changes, saved coaching is
reselected from the stored engine candidates without repeating the engine scan.

Your Chess.com username, imported games, and training progress stay in local
files under `data/`. Back up `data/chessmentor.db` if you want to preserve them
when moving or reinstalling the project. Do not share that database if it
contains private games. Keep API tokens in `.streamlit/secrets.toml` or the
server environment, and never commit them.

## Troubleshooting

- **`python3.12` not found:** install Python 3.12, then open a new Terminal
  window. On macOS, use `brew install python@3.12`.
- **Stockfish could not start:** install Stockfish and make sure its executable
  is available on PATH. Or set `CHESSMENTOR_STOCKFISH_PATH` to the executable's
  full path before launching the app.
- **Port 8501 is busy:** start on another port with
  `streamlit run main.py --server.port 8502`.
- **Chess.com games do not appear:** check the spelling of the public username
  in Settings and confirm this computer has internet access. Chess.com may
  temporarily rate-limit requests; cached games remain available while it
  retries.
- **Lichess puzzles do not load:** connect a valid Lichess token with
  `puzzle:read` permission. A token is not needed for opening practice or game
  review.

## Features and configuration

## Verify the coaching rules

From the project folder with the Python environment active, run:

```bash
python -m unittest discover -s tests -v
```

The checks confirm the Rapid + 200 target and that ChessMentor can recommend a
different eligible teaching move while still preserving Stockfish's strongest
move.

## Engine move classification

`core.analyser.analyse_game(pgn_text, depth=18, opening_book=None)` reviews
every mainline move with Stockfish MultiPV=2. Depths below 18 are rejected.
Played moves are scored from the same root position; labels use mover-relative
win-probability loss rather than centipawn loss. Pass a Polyglot book path or
reader to classify positions reached in that book as `Book`.

Use `core.analyser.recheck_blunders(pgn_text, results, depth=24)` to verify
each `Blunder` from an earlier analysis at depth 24.

## Optional LLM explanations

LLM explanations are disabled by default. Enable them with
`CHESSMENTOR_LLM_ENABLED=true`. Ollama remains the default provider:
`CHESSMENTOR_LLM_PROVIDER=ollama`, with optional
`CHESSMENTOR_LLM_URL` and `CHESSMENTOR_LLM_MODEL` settings.

To opt into Groq, set `CHESSMENTOR_LLM_PROVIDER=groq`,
`GROQ_API_KEY` in the server environment, and
`CHESSMENTOR_GROQ_MODEL` to a model available to your account. The API key is
read only from the environment and is not saved by ChessMentor. Keep it out
of source control and logs. Groq receives the complete game packet, including
the PGN, selected moves, and available analysis; do not enable cloud use if
that data should remain local. If the provider is unavailable or unconfigured,
ChessMentor uses its existing rule-based explanation.

Game Review creates a validated, game-level JSON packet after Stockfish
analysis and saves it under `data/review_packets/`. When Groq is enabled, one
request is made for the selected moves in that game. The raw provider response
is saved under `data/review_responses/` before parsing; explanations are
matched by move ID and sorted by game ply. These generated files are ignored by
Git. Existing saved reviews are reused; **Re-analyze Game** creates a fresh
packet and response.

## Chess.com synchronization

The active Chess.com account's current Rapid rating and Recent Games are
synchronized automatically when first needed, when their saved refresh window
expires, and periodically while the app remains open. Cached ratings and games
remain visible during refreshes and if Chess.com is unavailable. Recent game
refreshes inspect only the latest archive months; **Load More Games** retains
its separate pagination through older games.

ChessMentor honors PubAPI `Cache-Control`, `ETag`, and `Last-Modified` headers,
including conditional requests and `304 Not Modified`. `429` responses and
network failures retain local data and schedule a retry with backoff. Refresh
windows can be changed with `CHESS_COM_RAPID_REFRESH_SECONDS` (default 21600)
and `CHESS_COM_GAMES_REFRESH_SECONDS` (default 1800), in seconds.

## Puzzle Training

Puzzle Training fetches one fresh puzzle at a time from the official Lichess
`GET /api/puzzle/next` endpoint. It does not download or enumerate the full
puzzle database. Configure a personal Lichess token in `.streamlit/secrets.toml`:

```toml
[lichess]
api_token = "YOUR_TOKEN"
```

Alternatively set `LICHESS_API_TOKEN` in the server environment. The token must
have `puzzle:read`; enable **Update my Lichess puzzle rating** only when the
token also has `puzzle:write`. Per ChessMentor account, tokens may be supplied
in `[lichess.tokens]` using the ChessMentor account name as the key, or through
`LICHESS_API_TOKEN_<USERNAME>`. Tokens are never stored in SQLite. Keep token
values out of source control and logs.

Settings shows whether a token is missing, configured but not validated, or
validated for a connected Lichess account. Use **Validate token and connect
account** to check the account and `puzzle:read` permission. A `puzzle:write`
permission is optional and is only needed for rated puzzle-result submissions.
This personal-token validation is not an OAuth redirect login.

The displayed rating comes from the authenticated Lichess account's puzzle
performance, never from Chess.com Rapid. The default target is that rating with
a +/-100 accepted window. ChessMentor maps the target offset to a supported
Lichess difficulty, checks each returned puzzle's actual rating, and stops
after a bounded number of unsuitable or previously displayed puzzles.
Displayed IDs, puzzle data, local results, marks, and optional submission status
are persisted per ChessMentor account. Rating updates are off by default; when
enabled, completed attempts are submitted as rated results and the rating is
refreshed from Lichess. Existing imported puzzle records and progress remain in
SQLite, but the training page no longer requires a local puzzle collection.

## Opening Academy

Opening Academy seeds five original beginner openings for White and five for
Black on first access. These are starter choices, not a claim that they are
objectively the best openings. Each includes annotated main lines, alternatives,
beginner plans, and practice positions; users can disable any starter
independently in each ChessMentor account.

Use **Add My Own Study** to import an individual public Lichess Study or chapter
from its URL/ID, or select an exported PGN. The importer requests comments and
variations from Lichess and retains the PGN, source link, study/chapter names,
author when provided, annotations, and alternative branches. A user-provided
author can be recorded when the PGN does not identify one.

Public accessibility is not redistribution permission. Imports default to
local personal use; ChessMentor does not package or redistribute study
annotations. Review an imported study's authorship, accuracy, and permissions
before adding it to the personal curriculum. Reviewed studies can be grouped
into a curriculum: identical move sequences are recognized together while
every source remains attributed, and conflicting branches are retained
separately.
Theory and practice progress, attempts, and configurable long-term mastery
criteria are stored locally in SQLite. The study workspace uses a fixed-height
three-panel desktop layout. In repertoire practice, only the selected side is
playable; opposing moves advance automatically from the imported PGN, with the
main line selected by default and documented alternatives available.
