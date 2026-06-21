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
- Decide which unit it belongs to by reading `lessons.json`. Match the level to the right unit. If a suitable unit doesn't exist, create one.

**Story design — this is the most important part:**
- 18–25 lines. Not shorter. Not much longer.
- Build a real narrative arc: setup (3–5 lines) → development/dialogue (12–15 lines) → resolution (3–4 lines).
- Every grammar target must appear **multiple times**, in **different persons**, in **different positions**. If you are writing a lesson about modal verbs, every modal should appear in the story naturally — not as a list, as a story.
- Choose characters and a setting that make the grammar targets feel motivated, not forced. The story `Lernen einer Fremdsprache` used language learning as the topic, which naturally invited all five modals. `Soziale Medien` used a reflective essay structure that naturally invited connective adverbs.
- **No digits.** Write all numbers as German words: `siebenundzwanzig`, `drei Monaten`, `um sieben Uhr`. A digit in `speech.txt` will produce unpredictable TTS output and may cause alignment failure.
- **German quotation marks:** `„` (opening, U+201E) and `"` (closing, U+201C).
- **Avoid hyphenated compound words** like `Lern-App`. The forced aligner splits them into two separate words, causing a token count mismatch. Write compound words as one word (`Sprachapp`, `Lernapp`) or rephrase to avoid them.

**Before writing `speech.txt`:** confirm with yourself that every grammar target from the description appears in the story at least twice, in natural German, spread across different characters and sentence positions.

---

## Step 2 — Create the folder and `speech.txt`

```bash
mkdir -p <lesson_id>
```

Write `speech.txt`: one story line per file line, no blank lines, no numbering. The first line is the title.

Run the token sanity check immediately:
```bash
python3 -c "
lines = open('<lesson_id>/speech.txt').read().splitlines()
for i, line in enumerate(lines, 1):
    print(f'{i:>2}: {line.split()}')
"
```

Study the output carefully. These are the exact tokens your translation files must account for — every pipe cell's words must reassemble to match exactly.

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

This produces `<lesson_id>/speech.wav`. The script uses voice Puck, language de-DE, model gemini-2.5-pro-tts.

---

## Step 5 — Forced alignment

**Safety check first.** The alignment script only runs when the lesson folder contains exactly `speech.txt` and `speech.wav` — nothing else. Verify:
```bash
ls <lesson_id>/
# Must show: speech.txt  speech.wav
```

If you have already created translation files or notes and they're in the folder, temporarily move them out:
```bash
mv <lesson_id>/translations.txt /tmp/
mv <lesson_id>/literal_translations.txt /tmp/
mv <lesson_id>/notes.txt /tmp/
```

Then align:
```bash
./scripts/align.sh <lesson_id>
```
This uses Docker + Montreal Forced Aligner. Give it at least a 5-minute timeout. If Docker is not running, stop and tell the user: "Please run `sudo systemctl start docker` and let me know when it's ready."

Restore files if you moved them:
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
raw = open('<lesson_id>/speech.TextGrid').read()
ws  = raw.index('name = \"words\"')
ps  = raw.index('name = \"phones\"', ws+1)
words  = [w.strip() for w in re.findall(r'text = \"([^\"]+)\"', raw[ws:ps]) if w.strip()]
tokens = [w for line in open('<lesson_id>/speech.txt').read().splitlines() for w in line.split()]
print(f'TextGrid: {len(words)}  |  speech.txt: {len(tokens)}  |  match: {\"✓\" if len(words)==len(tokens) else \"✗\"}')
if len(words) != len(tokens):
    print('Mismatch — check for hyphenated compound words in speech.txt that the aligner split.')
    print('Fix: remove the hyphen or rephrase. Then delete speech.wav + speech.TextGrid and regenerate.')
"
```

If the count does not match, the most common cause is a hyphenated word (e.g. `Lern-App` → aligner produces `lern` + `app`). Fix `speech.txt`, delete `speech.wav` and `speech.TextGrid`, and repeat steps 4–6.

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
- English cells are natural phrases — no sub-splitting needed.
- Group German tokens that belong together semantically: `kommt aus`, `im Wörterbuch`, `jeden Tag`, `ein bisschen`.
- Use `—` if a German group has no clean English equivalent.
- Use `^N` (1-based column index) in an English cell to link a German column to an existing English group. Useful for separable verbs where prefix and stem are far apart (e.g. `steht … auf`).

For natural translations use idiomatic English. Save word-for-word for `literal_translations.txt`.

**Verify after writing:**
```bash
python3 -c "
import re
speech = open('<lesson_id>/speech.txt').read().splitlines()
trans  = open('<lesson_id>/translations.txt').read().strip()
blocks = re.split(r'\n[ \t]*\n', trans)
for i, block in enumerate(blocks):
    rows = block.strip().split('\n')
    de_words = [w for cell in rows[0].split('|') for w in cell.strip().split()]
    expected = speech[i].split()
    print(f'Line {i+1}', '✓' if de_words == expected else f'✗  got {de_words}')
"
```

All lines must show ✓. Fix any ✗ before continuing.

---

## Step 8 — Write `literal_translations.txt`

Same pipe format. Same German rows as `translations.txt`. The English side is word-for-word, preserving German word order. The purpose is to reveal how German sentence structure works:

- `Mir geht es gut` → `To-me goes it good` (dative-first word order)
- `Wie geht es dir?` → `How goes it to-you?` (V2 inversion)
- `macht … auf` → `makes … open` (literal meaning of separable prefix)
- `lädt … herunter` → `loads … down` (herunterladen = download)
- `am schwierigsten` → `at-the most-difficult` (superlative structure)
- `sowohl … als auch` → `both … as also` (German correlative pair)

In the literal file, break German groups into individual words where it reveals structure. Use hyphens to show fused concepts: `to-the`, `in-the`, `from-where`, `little-bit`, `would-be`.

Run the same verification script (substituting `literal_translations.txt`).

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

**What makes a good note — the standard to aim for:**

Notes are not grammar textbook entries. They are a thoughtful teacher explaining something at exactly the right moment. Every note should answer: *why does German work this way?*

- **Explain, don't just describe.** "heißt is third-person of heißen" is a description. "heißen conjugates like a regular verb in most forms, but the stem already ends in ß, so the du-form is heißt rather than heißst — German avoids double consonant clusters at morpheme boundaries" is an explanation.
- **Cover the grammar introduced in that line.** If a line introduces a separable verb, explain the split mechanism, the literal meaning of the prefix, and give the infinitive form.
- **Cover key vocabulary.** Etymology of compound nouns, gender tips, false-friend warnings, register notes, comparison with English cognates.
- **Paragraph starting with `word —` or `word –`** gets the key term auto-bolded in the player. Use this for vocabulary entries.
- **Cross-references:** mention other lessons by name when a structure is covered in more depth elsewhere.
- **Length:** let the content determine the length. A line with two new grammar structures might need four paragraphs. A simple narrative line might need one. Don't pad, don't compress important points.

Look at the notes in `Lernen_einer_Fremdsprache/notes.txt` or `Soziale_Medien/notes.txt` for the quality benchmark. The best notes feel like reading a good language learning book — curious, specific, connected.

---

## Step 10 — Final verification

```bash
python3 -c "
import re, json

json.load(open('lessons.json'))
print('lessons.json ✓')

raw    = open('<lesson_id>/speech.TextGrid').read()
ws     = raw.index('name = \"words\"')
ps     = raw.index('name = \"phones\"', ws+1)
words  = [w.strip() for w in re.findall(r'text = \"([^\"]+)\"', raw[ws:ps]) if w.strip()]
tokens = [w for line in open('<lesson_id>/speech.txt').read().splitlines() for w in line.split()]
print(f'TextGrid {len(words)} == speech.txt {len(tokens)}: {\"✓\" if len(words)==len(tokens) else \"✗\"}')

speech = open('<lesson_id>/speech.txt').read().splitlines()
n = len(speech)
for fname in ['translations.txt', 'literal_translations.txt']:
    trans  = open(f'<lesson_id>/{fname}').read().strip()
    blocks = re.split(r'\n[ \t]*\n', trans)
    errors = [i+1 for i,b in enumerate(blocks)
              if [w for c in b.strip().split('\n')[0].split('|') for w in c.strip().split()] != speech[i].split()]
    print(f'{fname}: {\"all ✓\" if not errors else \"✗ lines \"+str(errors)}')

nums    = [l.strip() for l in open(f'<lesson_id>/notes.txt') if l.strip().isdigit()]
missing = [str(i) for i in range(1, n+1) if str(i) not in nums]
print(f'notes.txt blocks 1-{n}: {\"✓\" if not missing else \"missing \"+str(missing)}')

ls = json.load(open('lessons.json'))
entry = next((l for l in ls if l['id'] == '<lesson_id>'), None)
print(f'lessons.json entry: {\"✓\" if entry else \"✗ not found\"}')
"
```

Everything must show ✓. Do not commit if anything fails.

---

## Step 11 — Mark available and commit

```bash
# Set status to available in lessons.json
# Then:
git add -A
git commit -m "feat: add <lesson title> lesson (<level> Unit <N> — <one-line grammar summary>)"
```

Commit message format examples:
```
feat: add Lernen einer Fremdsprache lesson (B1 Unit 8 — modals, separable verbs, cases, comparison, Perfekt/Präteritum)
feat: add Soziale Medien lesson (B2 Unit 7 — connective adverbs, Nominalisierung, Infinitiv mit zu)
feat: add Anna kauft Brot lesson (A1 Unit 1 — present tense, daily routine, separable verbs)
```

---

## Common pitfalls — learn from experience

**Hyphenated compound words will break alignment.** The MFA aligner splits `Lern-App` → `lern` + `app` as two words, creating a token count mismatch. This makes highlighted words go out of sync with audio. Always write compound words without hyphens (`Sprachapp`) or rephrase (`eine App`).

**Digits break TTS.** `32` may be synthesised as "drei zwei" instead of "zweiunddreißig". Always write German number words.

**Short stories are not real lessons.** A story under 18 lines does not give enough repetition for grammar targets to land. The `Anna_kauft_Brot` lesson (9 lines) was a test story and is explicitly too short. Real lessons are 18–25 lines.

**German cells must match `speech.txt` exactly.** The verification script catches this, but it is slow to fix after the fact. Think through the tokenisation before writing pipe cells. A hyphen-joined word like `Lern-App` is one token in speech.txt but two after alignment.

**Notes that only describe are not useful.** "wäre is Konjunktiv II of sein" tells the learner nothing they couldn't read in a textbook. Explain *when* to use it, *why* it exists, *how* it differs from the indicative, and what would change if you used the indicative instead.

**The story is the lesson.** Time spent on story quality pays dividends across all five files. A good story makes the translation groupings obvious, the notes feel natural, and the learner wants to replay it.

---

Now parse `$ARGUMENTS`, identify the level (`$1`) and topic/grammar description (the rest), and begin with Step 0.
