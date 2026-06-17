# AGENTS.md

## What this repo is

A static HTML German language learning platform. No build step, no package manager, no server-side code. Everything runs directly in the browser from a local HTTP server.

## How to run

```bash
cd /home/z3ban/projects/german_buddy
python3 -m http.server 8765
# open http://localhost:8765
```

Entry point is `index.html` (lesson picker). The player is `german_buddy.html`.

## Lesson creation scripts

```bash
# 1. Generate audio from speech.txt (voice: Puck, lang: de-DE)
python3 scripts/gemini_tts.py <lesson_id>/speech.txt

# 2. Forced alignment — produces speech.TextGrid
#    ONLY run when lesson folder contains exactly speech.txt + speech.wav (nothing else)
#    Use a 5-minute timeout — this script is slow
./scripts/align.sh <lesson_id>
```

## File structure

```
german_buddy/
├── index.html              # lesson picker — reads lessons.json
├── german_buddy.html       # player — reads ?lesson= URL param
├── lessons.json            # lesson registry (source of truth for all lessons)
└── <lesson_id>/            # one folder per lesson, e.g. Anna_kauft_Brot/
    ├── speech.wav
    ├── speech.TextGrid     # Praat forced-alignment word timings
    ├── translations.txt    # normal translations (pipe-delimited)
    ├── literal_translations.txt
    └── notes.txt
```

## lessons.json

Adding a new lesson = create the folder + 5 files, then add one JSON entry to `lessons.json`. Fields:

```json
{
  "id": "folder_name",        // must match the folder name exactly
  "title": "...",
  "level": "A1",
  "unit": 1,                  // integer 1–6
  "status": "available",      // "available" | "coming_soon"
  "description": "...",
  "language_focus": {
    "grammar": [],
    "vocabulary": [],
    "communicative_functions": []
  }
}
```

`status: "coming_soon"` renders a locked, non-clickable card in the picker. Only `"available"` lessons are openable.

## translations.txt / literal_translations.txt format

Pipe-delimited, two lines per block, blank line between blocks. One block = one story line.

```
German cell one | German cell two | German cell three
English phrase  | English phrase  | English phrase
```

Rules:
- **German cells**: split by whitespace internally for TextGrid matching — each space-separated word must match a token from `speech.txt` exactly. The full set of words across all cells must equal the whitespace-split tokens of the corresponding `speech.txt` line.
- **English cells**: displayed as a whole phrase, no sub-splitting needed.
- `^N` in an English cell = backreference — link that German column's words to the English group of column N (1-based). Used for separable verbs where the prefix appears far from the stem (e.g. `steht … auf`).
- `—` = no English equivalent for that German column.

Always verify new translation files with:

```bash
python3 -c "
import re
speech = open('<lesson>/speech.txt').read().splitlines()
trans  = open('<lesson>/translations.txt').read().strip()
blocks = re.split(r'\n[ \t]*\n', trans)
for i, block in enumerate(blocks):
    rows = block.strip().split('\n')
    de_words = [w for cell in rows[0].split('|') for w in cell.strip().split()]
    expected = speech[i].split()
    print(f'Line {i+1}', '✓' if de_words == expected else f'✗ got {de_words}')
"
```

## notes.txt format

```
1
Paragraph one for line 1.

Second paragraph for line 1.

2
Paragraph for line 2.
```

- Block separator: a line containing only a number.
- Paragraphs within a block: separated by blank lines.
- Paragraphs starting with `word —` or `word –` get the leading term auto-bolded in the player.
- Planned: `[[lesson_id]]` inline syntax for cross-lesson links (not yet implemented in player).

## speech.TextGrid

Praat forced-alignment file. The player reads the `words` tier only. Words are lowercase, punctuation-free. The `phones` tier is present but currently unused.

## player (german_buddy.html) — key behaviours

- Reads `?lesson=` from URL; redirects to `index.html` if absent.
- Loads all 4 data files in parallel: `speech.TextGrid`, `translations.txt`, `literal_translations.txt`, `notes.txt`.
- TextGrid timings drive word highlighting at 60 fps via `requestAnimationFrame`.
- Binary search on `linkedSpans` array for active-word lookup — keep spans sorted by start time.
- `groupToEnSpans` Map (key: `"${lineIdx}-${group}"`) links German word spans to English phrase spans.
- Mode toggle (Normal / Literal) re-runs `renderBilingualText` with pre-parsed data; German text and audio state are untouched.
- Speed control sets `audio.playbackRate` directly.
- `--player-h` CSS variable set at init time to pin the notes column below the sticky player.

## Unit naming (index.html)

`UNIT_NAMES` object in `index.html` maps unit integers to display names. Update it if units are added.

## No tests, no linter, no CI

Validate JSON manually with `python3 -c "import json; json.load(open('lessons.json'))"` after edits.
