# anki-cli

A command-line interface for managing [Anki](https://apps.ankiweb.net/) flashcard collections from the terminal via [AnkiConnect](https://ankiweb.net/shared/info/2055492159).

Create, search, tag, import, and export cards without leaving your terminal.

## Prerequisites

1. **Anki Desktop** — [download here](https://apps.ankiweb.net/)
2. **AnkiConnect add-on** — install from Anki:
   - Open Anki → Tools → Add-ons → Get Add-ons
   - Paste code: `2055492159`
   - Restart Anki

Anki must be running for `anki-cli` to work.

## Installation

```bash
# Clone the repo
git clone https://github.com/<your-username>/anki-cli.git
cd anki-cli

# Install (editable mode for development)
pip install -e .

# Or install directly
pip install .
```

The `anki` command becomes available globally.

## Quick start

```bash
# Check connection to Anki
anki ping

# Add a card quickly
anki quick "What is the capital of France?" "Paris" -d Geography

# List all decks
anki deck list

# Search for cards
anki browse search "deck:Geography"
```

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `--url` | `http://localhost:8765` | AnkiConnect URL |
| `ANKI_CONNECT_URL` | `http://localhost:8765` | Environment variable alternative |

```bash
# Use a custom AnkiConnect URL
anki --url http://localhost:9090 ping

# Or set it globally
export ANKI_CONNECT_URL=http://localhost:9090
```

## Commands

### Top-level

| Command | Description |
|---------|-------------|
| `anki ping` | Check if AnkiConnect is reachable |
| `anki sync` | Trigger AnkiWeb sync |
| `anki models` | List all note types and their fields |
| `anki quick <front> <back> -d <deck>` | Quick-add a Basic card |

```bash
anki quick "H2O" "Water" -d Chemistry -t "molecule formula"
```

### `anki deck` — Deck management

| Command | Description |
|---------|-------------|
| `deck list` | List all decks with IDs |
| `deck create <name>` | Create a new deck |
| `deck delete <name>` | Delete a deck and all its cards |
| `deck stats [name]` | Show card counts (new/learn/review) |

```bash
# Create a nested deck
anki deck create "Languages::German::Verbs"

# Delete with confirmation skip
anki deck delete "Old Deck" -y

# Stats for a specific deck
anki deck stats "Languages::German"
```

### `anki card` — Card creation and deletion

| Command | Description |
|---------|-------------|
| `card add` | Add a single card (interactive or flags) |
| `card batch` | Add multiple cards in a loop |
| `card delete <note_ids...>` | Delete notes by ID |

```bash
# Interactive — prompts for deck, front, back
anki card add

# Fully specified
anki card add -d "German" -f "Haus" -b "House" -t "noun"

# Use a different note type
anki card add -d "German" -m "Basic (and reversed card)" -f "Haus" -b "House"

# Batch mode — keep adding until you enter an empty front
anki card batch -d "German" -t "verb"

# Allow duplicates
anki card add -d "German" -f "Haus" -b "House" --allow-duplicate
```

### `anki browse` — Search and browse cards

| Command | Description |
|---------|-------------|
| `browse search <query>` | Search cards using Anki query syntax |
| `browse show <note_id>` | Show full details of a note |
| `browse deck [name]` | List cards in a deck |
| `browse open [query]` | Open Anki's browser GUI |

```bash
# Search with Anki query syntax
anki browse search "deck:German tag:verb"
anki browse search "front:*essen*"
anki browse search "is:due"

# Show details with --show-tags
anki browse search "deck:German" --show-tags -l 20

# Show a specific note
anki browse show 1234567890

# Open Anki browser with a query
anki browse open "deck:German"
```

### `anki stats` — Study statistics

| Command | Description |
|---------|-------------|
| `stats overview [deck]` | Card counts across all decks |
| `stats due` | Show only decks with due cards |
| `stats count [query]` | Count cards matching a query |

```bash
anki stats overview
anki stats overview "Languages::German"
anki stats due
anki stats count "tag:verb"
```

### `anki tag` — Tag management

| Command | Description |
|---------|-------------|
| `tag list` | List all tags in the collection |
| `tag add <tags> <query>` | Add tags to matching notes |
| `tag remove <tags> <query>` | Remove tags from matching notes |
| `tag clean` | Remove unused tags |

```bash
# Add tags to all cards in a deck
anki tag add "verb grammar" "deck:German"

# Remove a tag
anki tag remove "old-tag" "deck:German"

# Clean up unused tags
anki tag clean
```

### `anki io` — Import and export

| Command | Description |
|---------|-------------|
| `io import <file> -d <deck>` | Import cards from CSV or JSON |
| `io export <query> <output>` | Export cards to CSV or JSON |

#### CSV format

The first row must contain field names matching the note type:

```csv
Front,Back
What is 2+2?,4
Capital of Japan?,Tokyo
```

#### JSON format

An array of objects with field names as keys:

```json
[
  {"Front": "What is 2+2?", "Back": "4"},
  {"Front": "Capital of Japan?", "Back": "Tokyo"}
]
```

#### Examples

```bash
# Import
anki io import cards.csv -d "Geography"
anki io import cards.json -d "Geography" -m "Basic" -t "imported"
anki io import cards.csv -d "Geography" --allow-duplicate

# Export
anki io export "deck:Geography" geography.csv
anki io export "deck:Geography" geography.json
```

## Running tests

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
