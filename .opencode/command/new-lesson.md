---
description: Create a complete German Buddy lesson end-to-end from a level and topic description.
---

# /new-lesson

**Arguments:** `$ARGUMENTS` — first word is the level (A1, B1, B2, etc.), everything after is a free-form description of the topic and grammar targets.

**Example invocations:**
```
/new-lesson A1 A story about Anna visiting the doctor for the first time
/new-lesson B1 Lukas plans a trip abroad — Konjunktiv II, Futur I, and Relativsätze
/new-lesson B2 A debate text about climate change using obwohl, dennoch, einerseits/andererseits, Nominalisierung, and Passiv
```

---

## Golden rule — always tell the user before doing anything destructive

Before you delete, overwrite, or regenerate any file (audio, TextGrid, speech.txt), you **must** stop and explain to the user:
- What the problem is
- What file(s) you intend to delete or replace
- What you will do to fix it
- What the user will lose (e.g. "the current speech.wav will be deleted and regenerated")

Then wait for explicit confirmation before proceeding. Never silently delete or overwrite work.

---

## Step 0 — Orient yourself first

Before writing a single line, do all of the following. Do not skip any of it.

1. **Read `AGENTS.md`** at the repo root. It tells you the file structure, how the platform works, the pipe-delimited translation format, the notes format, and the verification script. This is your ground truth.

2. **Read `how_to_make_lesson.md`** at the repo root. It is a detailed guide written specifically for agents creating lessons. Read it completely.

3. **Read `lessons.json`** completely. Know what units exist, what level goes in which unit, and where the new lesson should be placed. Understand which lessons already exist so you don't repeat content.

4. **Read at least one existing lesson from start to finish** — all five files — to calibrate tone, length, and quality before you write anything. Choose based on the target level:
   - **A1** → read `Hallo_ich_bin/` (23 lines, introductions, heißen/sein/kommen aus)
   - **B1** → read `Lernen_einer_Fremdsprache/` (24 lines, all 5 modals, separable verbs, cases, comparison, Perfekt/Präteritum)
   - **B2** → read `Soziale_Medien/` (24 lines, connective adverbs, Nominalisierung, Infinitiv mit zu, Relativsätze)

   Pay attention to: how long the story is, how the notes explain grammar vs. just listing it, how the pipe cells are grouped, how the literal translation reveals structure.

---

## Step 1 — Plan the lesson deeply before touching any file

Think through the following. Do not rush.

**Lesson ID and placement:**
- Derive a clean folder name in `Title_Case_With_Underscores` format from the topic.
- Decide which unit it belongs to by reading `lessons.json`. Match the level to the right unit. If a suitable unit doesn't exist, create one and add it to `UNIT_NAMES` in `index.html`.

**Story design — this is the most important part:**
- 18–25 lines. Not shorter. Not much longer.
- Build a real narrative arc: setup (3–5 lines) → development/dialogue (12–15 lines) → resolution (3–4 lines).
- Every grammar target must appear **multiple times**, in **different persons**, in **different positions**. If you are writing a lesson about modal verbs, every modal should appear in the story naturally — not as a list, as a story.
- Choose characters and a setting that make the grammar targets feel motivated, not forced.
- **No digits.** Write all numbers as German words: `siebenundzwanzig`, `drei Monaten`, `um sieben Uhr`. A digit in `speech.txt` will produce unpredictable TTS output and may cause alignment failure.
- **German quotation marks:** `„` (opening, U+201E) and `"` (closing, U+201C).
- **Avoid hyphenated compound words.** Any word containing a hyphen (e.g. `Lern-App`, `E-Mail`, `Online-Kurs`) will be split by the aligner into two separate tokens, causing a token count mismatch and broken highlighting. Write compound words as one word (`Sprachapp`, `Onlinekurs`) or rephrase to avoid them entirely. Check `speech.txt` for hyphens before generating audio: `grep '-' <lesson_id>/speech.txt`

**Before writing `speech.txt`:** confirm with yourself that every grammar target from the description appears in the story at least twice, in natural German, spread across different characters and sentence positions.

---

## Step 2 — Create the folder and `speech.txt`

```bash
mkdir -p <lesson_id>
```

Write `speech.txt`: one story line per file line, no blank lines, no numbering. The first line is the title.

**Check for hyphens immediately:**
```bash
grep '-' <lesson_id>/speech.txt
```
If any hyphenated words appear, fix them now before going further.

**Token sanity check:**
```bash
python3 -c "
lines = open('<lesson_id>/speech.txt').read().splitlines()
for i, line in enumerate(lines, 1):
    print(f'{i:>2}: {line.split()}')
"
```

Study the output. These are the exact tokens your translation files must account for — every pipe cell's words must reassemble to match exactly.

---

## Step 3 — Update `lessons.json` and `index.html`

Add the lesson entry to `lessons.json` with `"status": "coming_soon"`. Add `language_focus` with `grammar`, `vocabulary`, and `communicative_functions` arrays. Match the `unit` integer to the right unit. If creating a new unit, add it to `UNIT_NAMES` in `index.html`.

Validate:
```bash
python3 -c "import json; json.load(open('lessons.json')); print('valid')"
```

---

## Step 4 — Generate audio

```bash
python3 scripts/gemini_tts.py <lesson_id>/speech.txt
```

This produces `<lesson_id>/speech.wav`. Uses voice Puck, language de-DE, model gemini-2.5-pro-tts. Allow up to 3 minutes — larger stories take longer.

---

## Step 5 — Forced alignment

**Safety check first.** The alignment script only runs when the lesson folder contains exactly `speech.txt` and `speech.wav` — nothing else. Verify:
```bash
ls <lesson_id>/
# Must show: speech.txt  speech.wav
```

If translation files or notes are already present (e.g. you are re-aligning after fixing speech.txt), tell the user what you are about to do and why, then temporarily move them:
```bash
mv <lesson_id>/translations.txt /tmp/
mv <lesson_id>/literal_translations.txt /tmp/
mv <lesson_id>/notes.txt /tmp/
```

Align:
```bash
./scripts/align.sh <lesson_id>
```
Uses Docker + Montreal Forced Aligner. Allow a **5-minute timeout**. If Docker is not running, stop immediately and tell the user:
> "Docker is not running. Please run `sudo systemctl start docker` and let me know when it's ready."

Restore moved files:
```bash
mv /tmp/translations.txt <lesson_id>/
mv /tmp/literal_translations.txt <lesson_id>/
mv /tmp/notes.txt <lesson_id>/
```

---

## Step 6 — Verify token count

```bash
python3 -c "
import re
raw    = open('<lesson_id>/speech.TextGrid').read()
ws     = raw.index('name = \"words\"')
ps     = raw.index('name = \"phones\"', ws+1)
tg     = [w.strip() for w in re.findall(r'text = \"([^\"]+)\"', raw[ws:ps]) if w.strip()]
speech = [w for line in open('<lesson_id>/speech.txt').read().splitlines() for w in line.split()]
match  = len(tg) == len(speech)
print(f'TextGrid: {len(tg)}  |  speech.txt: {len(speech)}  |  {\"✓ match\" if match else \"✗ MISMATCH\"}')
if not match:
    # Find which aligner words don't match speech.txt tokens
    print()
    print('Aligner words not found in speech.txt (likely split tokens):')
    speech_set = set(w.lower().strip('.,!?\"„\\'\\'-–—') for w in speech)
    for w in tg:
        if w not in speech_set:
            print(f'  \"{w}\" — check if a hyphenated word in speech.txt was split here')
"
```

If the count does not match, see the **Recovering from Problems** section below.

---

## Step 7 — Write `translations.txt`

**Format:** pipe-delimited, two lines per block, blank line between blocks. One block = one story line.

```
German cell one | German cell two | German cell three
English phrase  | English phrase  | English phrase
```

Rules:
- Each German pipe cell contains one or more **consecutive** whitespace-split tokens from that story line.
- When all cells on the German row are split by whitespace and concatenated, they must exactly equal the whitespace-split tokens of the corresponding `speech.txt` line.
- English cells are natural idiomatic phrases — no sub-splitting needed.
- Group German tokens that belong together semantically: `kommt aus`, `im Wörterbuch`, `jeden Tag`, `ein bisschen`.
- Use `—` if a German group has no clean English equivalent.
- Use `^N` (1-based column index) in an English cell to link a German column to an existing English group. Useful for separable verbs where prefix and stem are far apart (e.g. `steht … auf`).

**Verify after writing:**
```bash
python3 -c "
import re
speech = open('<lesson_id>/speech.txt').read().splitlines()
trans  = open('<lesson_id>/translations.txt').read().strip()
blocks = re.split(r'\n[ \t]*\n', trans)
all_ok = True
for i, block in enumerate(blocks):
    rows     = block.strip().split('\n')
    de_words = [w for cell in rows[0].split('|') for w in cell.strip().split()]
    expected = speech[i].split()
    ok = de_words == expected
    if not ok:
        all_ok = False
        print(f'Line {i+1} ✗')
        print(f'  got:      {de_words}')
        print(f'  expected: {expected}')
if all_ok:
    print(f'All {len(blocks)} lines ✓')
"
```

All lines must show ✓. Fix any ✗ before continuing.

---

## Step 8 — Write `literal_translations.txt`

Same pipe format. Same German rows as `translations.txt`. The English side is word-for-word, preserving German word order. The purpose is to reveal how German sentence structure works:

- `Mir geht es gut` → `To-me goes it good` (dative-first word order)
- `Wie geht es dir?` → `How goes it to-you?` (V2 inversion)
- `macht … auf` → `makes … open` (literal meaning of separable prefix)
- `lädt … herunter` → `loads … down` (herunterladen = to download)
- `am schwierigsten` → `at-the most-difficult` (superlative structure)
- `sowohl … als auch` → `both … as also` (German correlative pair)
- `fängt … an` → `starts … off` (anfangen prefix meaning)
- `wäre` → `would-be` (Konjunktiv II of sein)
- `zum Markt` → `to-the market` (zum = zu + dem)

In the literal file, break German groups into individual words where it reveals structure. Use hyphens to show fused concepts: `to-the`, `in-the`, `from-where`, `little-bit`, `would-be`.

**Verify after writing:**
```bash
python3 -c "
import re
speech = open('<lesson_id>/speech.txt').read().splitlines()
trans  = open('<lesson_id>/literal_translations.txt').read().strip()
blocks = re.split(r'\n[ \t]*\n', trans)
all_ok = True
for i, block in enumerate(blocks):
    rows     = block.strip().split('\n')
    de_words = [w for cell in rows[0].split('|') for w in cell.strip().split()]
    expected = speech[i].split()
    ok = de_words == expected
    if not ok:
        all_ok = False
        print(f'Line {i+1} ✗')
        print(f'  got:      {de_words}')
        print(f'  expected: {expected}')
if all_ok:
    print(f'All {len(blocks)} lines ✓')
"
```

---

## Step 9 — Write `notes.txt`

**Format:**
```
1
First paragraph for line 1.

Second paragraph for line 1.

2
Paragraph for line 2.
```

A number on its own line starts a block. Paragraphs within a block are separated by blank lines. Write one block per story line (1 through N).

**What makes a good note:**

Notes are not grammar textbook entries. They are a thoughtful teacher explaining something at exactly the right moment. Every note should answer: *why does German work this way?*

- **Explain, don't just describe.** "heißt is third-person of heißen" is a description. "heißen conjugates like a regular verb in most forms, but the stem already ends in ß, so the du-form is heißt rather than heißst — German avoids double consonant clusters at morpheme boundaries" is an explanation.
- **Cover the grammar introduced in that line.** If a line introduces a separable verb, explain the split mechanism, the literal meaning of the prefix, and give the infinitive form.
- **Cover key vocabulary.** Etymology of compound nouns, gender tips, false-friend warnings, register notes, comparison with English cognates.
- **Paragraph starting with `word —` or `word –`** gets the key term auto-bolded in the player. Use this for vocabulary entries.
- **Cross-references:** mention other lessons by name when a structure is covered in more depth elsewhere.
- **Length:** let the content determine the length. A line with two new grammar structures might need four paragraphs. A simple narrative line might need one.

Read `Lernen_einer_Fremdsprache/notes.txt` or `Soziale_Medien/notes.txt` as a quality benchmark.

**Verify notes blocks:**
```bash
python3 -c "
lines = open('<lesson_id>/speech.txt').read().splitlines()
n     = len(lines)
nums  = [l.strip() for l in open('<lesson_id>/notes.txt') if l.strip().isdigit()]
missing = [str(i) for i in range(1, n+1) if str(i) not in nums]
print(f'Expected {n} blocks.')
print(f'Missing: {missing if missing else \"none — all ✓\"}')
"
```

---

## Step 10 — Final verification

Run this combined check. Everything must show ✓ before committing.

```bash
python3 -c "
import re, json

# JSON valid
json.load(open('lessons.json'))
print('lessons.json ✓')

# TextGrid word count matches speech.txt
lesson_id = '<lesson_id>'
raw    = open(f'{lesson_id}/speech.TextGrid').read()
ws     = raw.index('name = \"words\"')
ps     = raw.index('name = \"phones\"', ws+1)
tg     = [w.strip() for w in re.findall(r'text = \"([^\"]+)\"', raw[ws:ps]) if w.strip()]
speech = open(f'{lesson_id}/speech.txt').read().splitlines()
tokens = [w for line in speech for w in line.split()]
match  = len(tg) == len(tokens)
print(f'TextGrid {len(tg)} == speech.txt {len(tokens)}: {\"✓\" if match else \"✗ MISMATCH\"}')

# Both translation files
for fname in ['translations.txt', 'literal_translations.txt']:
    trans  = open(f'{lesson_id}/{fname}').read().strip()
    blocks = re.split(r'\n[ \t]*\n', trans)
    errors = [i+1 for i, b in enumerate(blocks)
              if [w for c in b.strip().split('\n')[0].split('|') for w in c.strip().split()] != speech[i].split()]
    print(f'{fname}: {\"all ✓\" if not errors else \"✗ lines \" + str(errors)}')

# Notes blocks
n       = len(speech)
nums    = [l.strip() for l in open(f'{lesson_id}/notes.txt') if l.strip().isdigit()]
missing = [str(i) for i in range(1, n+1) if str(i) not in nums]
print(f'notes.txt blocks 1-{n}: {\"✓\" if not missing else \"missing \" + str(missing)}')

# lessons.json entry exists and is available
ls    = json.load(open('lessons.json'))
entry = next((l for l in ls if l['id'] == lesson_id), None)
print(f'lessons.json entry: {\"✓ (\" + entry[\"status\"] + \")\" if entry else \"✗ not found\"}')

# All six files present
import os
expected_files = {'speech.txt', 'speech.wav', 'speech.TextGrid', 'translations.txt', 'literal_translations.txt', 'notes.txt'}
found_files    = set(os.listdir(lesson_id))
missing_files  = expected_files - found_files
print(f'All 6 files present: {\"✓\" if not missing_files else \"✗ missing \" + str(missing_files)}')
" 2>&1
---

## Step 11 — Mark available and commit

Update the lesson's `status` from `"coming_soon"` to `"available"` in `lessons.json`, then:

```bash
git add -A
git status   # review what you are committing before committing
git commit -m "feat: add <lesson title> lesson (<level> Unit <N> — <one-line grammar summary>)"
```

Commit message examples:
```
feat: add Lernen einer Fremdsprache lesson (B1 Unit 8 — modals, separable verbs, cases, comparison, Perfekt/Präteritum)
feat: add Soziale Medien lesson (B2 Unit 7 — connective adverbs, Nominalisierung, Infinitiv mit zu)
feat: add Beim Arzt lesson (A1 Unit 2 — body parts, modal verbs, dative with bei)
```

---

## Recovering from problems

When something goes wrong, stop, diagnose, explain to the user what happened and what you plan to do, and wait for their go-ahead before any destructive action.

---

### Problem: Token count mismatch (TextGrid ≠ speech.txt)

**Symptom:** Step 6 shows `✗ MISMATCH` with different counts.

**Diagnosis:** Run the diagnostic from Step 6. The most common cause is a **hyphenated word** in `speech.txt` — the aligner splits it into two tokens. Find it:
```bash
grep '-' <lesson_id>/speech.txt
```

**Recovery procedure — explain this to the user before doing it:**
> "The aligner split the hyphenated word `X-Y` into two tokens. I need to fix `speech.txt` to remove the hyphen (e.g. change `X-Y` to `XY` or rephrase it). This means deleting `speech.wav` and `speech.TextGrid` and regenerating both. Do you want me to proceed?"

Once confirmed:
```bash
# 1. Edit speech.txt to fix the problematic word
# 2. If translation files already exist, note which line changed so you can update them too
rm <lesson_id>/speech.wav
rm <lesson_id>/speech.TextGrid
python3 scripts/gemini_tts.py <lesson_id>/speech.txt          # regenerate audio
./scripts/align.sh <lesson_id>                                  # realign (needs only 2 files in folder)
# Then update translations.txt and literal_translations.txt for the changed line
```

Other less common causes of token mismatch:
- A word the aligner doesn't recognise (rare with standard German)
- A very unusual punctuation cluster the aligner interprets as word boundaries
- Run the diagnostic script to see which aligner words don't match speech.txt tokens

---

### Problem: Docker is not running

**Symptom:** `align.sh` fails with `cannot connect to Docker daemon` or similar.

**What to tell the user:**
> "Docker is not running. Please run `sudo systemctl start docker` and let me know when it's ready."

Wait for confirmation, then retry `./scripts/align.sh <lesson_id>`.

---

### Problem: TTS script times out

**Symptom:** `gemini_tts.py` produces no output or times out.

Try again — TTS calls occasionally time out on the first attempt. If it fails a second time:
- Check that `gcloud auth application-default login` has been run
- Check network connectivity
- Try with `--no-wav` flag to skip WAV conversion and check if the MP3 generates: `python3 scripts/gemini_tts.py <lesson_id>/speech.txt --no-wav`

---

### Problem: Translation verification shows ✗ on some lines

**Symptom:** Step 7 or 8 verification prints lines with `✗`.

**What it means:** The German pipe cells on those lines don't reassemble to match the corresponding `speech.txt` line. Common causes:
- A cell is missing a token (forgot to include a word in any cell)
- A cell has an extra token (word counted twice)
- A word is in the wrong cell (broke a cell boundary in the wrong place)

**Fix:** Re-read the failing line carefully. Run the token check from Step 2 to see the exact expected tokens, then adjust the pipe cells until the verification shows ✓. No file deletion needed — just edit `translations.txt` or `literal_translations.txt`.

---

### Problem: notes.txt has missing blocks

**Symptom:** Step 9 verification shows missing block numbers.

**Fix:** Add the missing note blocks. A block is just a number on its own line followed by at least one paragraph. Even a simple line deserves a note — write one short paragraph about any interesting word or structure in it.

---

### Problem: lessons.json is invalid JSON

**Symptom:** `python3 -c "import json; json.load(open('lessons.json'))"` throws a JSON error.

**Fix:** Open `lessons.json` and look for:
- Missing or extra commas (most common)
- Unclosed brackets or braces
- Unescaped special characters in strings

Fix the error, validate again before proceeding.

---

### Problem: align.sh safety check blocks because extra files are present

**Symptom:** `align.sh` exits with `Error: must contain exactly these two files`.

**What to tell the user:**
> "The alignment script requires only `speech.txt` and `speech.wav` in the folder. I need to temporarily move the other files to `/tmp/`, run the alignment, then move them back. This is safe — I'll restore everything immediately after. Shall I proceed?"

Once confirmed:
```bash
mv <lesson_id>/translations.txt /tmp/ 2>/dev/null || true
mv <lesson_id>/literal_translations.txt /tmp/ 2>/dev/null || true
mv <lesson_id>/notes.txt /tmp/ 2>/dev/null || true
./scripts/align.sh <lesson_id>
mv /tmp/translations.txt <lesson_id>/ 2>/dev/null || true
mv /tmp/literal_translations.txt <lesson_id>/ 2>/dev/null || true
mv /tmp/notes.txt <lesson_id>/ 2>/dev/null || true
```

---

## Common pitfalls — learn from experience

**Hyphenated compound words break alignment.** Any word with an internal hyphen (`Lern-App`, `E-Mail`, `Online-Kurs`, `Deutsch-Kurs`) gets split by the aligner into two tokens. This is silent — you only discover it at Step 6. Prevent it entirely by checking `grep '-' <lesson_id>/speech.txt` right after writing `speech.txt`.

**Digits break TTS.** `32` may be synthesised as "drei zwei" instead of "zweiunddreißig". Always write German number words.

**Short stories are not real lessons.** Under 18 lines does not give enough repetition. Real lessons are 18–25 lines.

**German cells must match `speech.txt` exactly.** The verification script catches this, but it is tedious to fix after the fact. Think through the tokenisation before writing pipe cells.

**Notes that only describe are not useful.** Explain *why* German works the way it does, not just *what* a form is.

**The story is the lesson.** Time spent on story quality pays dividends across all five files.

---

Now parse `$ARGUMENTS`, identify the level (`$1`) and topic/grammar description (the rest), and begin with Step 0.
