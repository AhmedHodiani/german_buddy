# How to Make a Lesson

This document is the complete guide for creating a new German Buddy lesson. Read it fully before writing a single line. A lesson that is rushed or carelessly assembled will confuse learners and waste the work that went into building this platform. Take your time.

---

## 0. Mindset before you start

A lesson is not a vocabulary list. It is a short story — a piece of natural German that a learner will listen to, read, and absorb repeatedly. Every sentence you write teaches something. Every word choice is a deliberate decision.

Before writing anything:

1. **Read `lessons.json` in full.** Understand the entire A1 curriculum. Know what comes before and after the lesson you are about to write. Know what grammar the learner has already seen and what they have not yet encountered.

2. **Read the `Hallo_ich_bin` lesson in full** — all five files: `speech.txt`, `translations.txt`, `literal_translations.txt`, `notes.txt`, and the `lessons.json` entry. This is the reference implementation. Study how the story is built, how structures repeat, how the notes explain things.

3. **Read the `Anna_kauft_Brot` lesson** for a second reference point. Notice how it handles dialogue, separable verbs, and the backreference `^N` in `translations.txt`.

4. **Understand the grammar target of your lesson deeply.** Do not write a lesson about the dative case if you are not completely certain about when it is triggered, how articles change, and how it differs from accusative. If you are unsure, research it properly first.

5. **Think about the learner.** They are an absolute beginner. Every sentence in the story should feel achievable, not overwhelming.

---

## 1. Read lessons.json and understand placement

Open `lessons.json`. Find the lesson you are about to create. Read its entry carefully:

```json
{
  "id": "Dativ",
  "title": "Der Dativ — Indirekte Objekte",
  "level": "A1",
  "unit": 5,
  "status": "coming_soon",
  "description": "...",
  "language_focus": {
    "grammar": [...],
    "vocabulary": [...],
    "communicative_functions": [...]
  }
}
```

The `language_focus` is your brief. Every grammar point listed there should appear naturally in the story. Every vocabulary field should be represented. Every communicative function should be something the learner can do by the end.

Also read the entries for the lessons immediately before and after yours. The learner will arrive having absorbed those lessons. Build on what they know. Do not introduce grammar structures that belong to a later lesson unless you introduce them as incidental exposure without relying on them for comprehension.

---

## 2. Design the story

### Length

A lesson story should be **18–25 lines**. This is not arbitrary:

- Shorter than 18 lines does not give enough repetition for the grammar target to sink in.
- Longer than 25 lines makes the audio file unwieldy and the forced alignment harder to verify.

`Anna_kauft_Brot` (9 lines) was a test story only and is too short for a real lesson. `Hallo_ich_bin` (23 lines) is the correct scale.

### Structure

A good lesson story has three parts:

1. **Narrative setup** (3–5 lines): Introduce the characters and context in third-person narration. Establish who, where, and what is happening. This is where you introduce vocabulary naturally.

2. **Dialogue** (10–15 lines): Characters speak to each other. Dialogue is the most natural place to drill the grammar target because questions and answers repeat structures in different persons. Post-dialogue attribution (`fragt er`, `antwortet sie`, `sagt Thomas`) also teaches inversion patterns for free.

3. **Closing narration** (2–4 lines): Wrap up the scene. Restate key information from a different angle. Give the learner a sense of completion.

### Repetition is the point

The grammar target must appear **multiple times**, across **different persons**, in **different sentence positions**. If your lesson is about the dative case, the learner should encounter:
- `Ich gebe dir das Brot.`
- `Er zeigt ihr den Weg.`
- `Kannst du mir helfen?`
- `Das gefällt mir sehr.`

Not once each — but woven through the story so the pattern becomes familiar before it becomes explicit in the notes.

### Characters and setting

Keep characters consistent across lessons where possible. The names Thomas, Sara, Anna, Miguel, and Herr Schmidt already appear in existing lessons. Reusing them creates a sense of continuity and makes the learner feel they are following a world, not just doing exercises.

Choose a setting that naturally motivates the grammar target:
- **Dativ lesson** → giving gifts, writing letters, showing someone around
- **Perfekt lesson** → recounting yesterday's events, a diary entry, morning catch-up conversation
- **Modal verbs lesson** → planning a trip, asking permission, expressing wishes

### Cross-lesson connections

Think about which other lessons this story naturally touches. If a structure from a different lesson appears incidentally, make a note of it (in `notes.txt`) and reference that lesson by name. For example:

> "steht auf" is a separable verb — see the Tagesablauf lesson for a full explanation of how separable verbs work.

The `[[lesson_id]]` syntax is planned for inline cross-links in notes. Use it freely in your notes even though the player does not render it as a clickable link yet. The format is `[[lesson_id]]`, where `lesson_id` matches the `id` field in `lessons.json` exactly.

---

## 3. Language rules for the story text

### Never use digits — always German words

This is a hard rule with no exceptions. The audio is synthesised from `speech.txt` and aligned word-by-word. A digit like `22` will be synthesised unpredictably (sometimes as "zwei zwei", sometimes as "zweiundzwanzig") and the forced alignment will likely fail or produce garbage timings.

| Wrong | Correct |
|-------|---------|
| `Er ist 32 Jahre alt.` | `Er ist zweiunddreißig Jahre alt.` |
| `Es kostet 5 Euro.` | `Es kostet fünf Euro.` |
| `um 7 Uhr` | `um sieben Uhr` |
| `am 3. März` | `am dritten März` |

German number words to know:
- 1–19: eins, zwei, drei, vier, fünf, sechs, sieben, acht, neun, zehn, elf, zwölf, dreizehn, vierzehn, fünfzehn, sechzehn, siebzehn, achtzehn, neunzehn
- 20–90 (tens): zwanzig, dreißig, vierzig, fünfzig, sechzig, siebzig, achtzig, neunzig
- 21–99 (compound): smaller unit first, joined by `und`: einundzwanzig, zweiunddreißig, dreiundvierzig
- 100: hundert, 1000: tausend

### German quotation marks

German uses low-high quotation marks: `„` (opening, U+201E) and `"` (closing, U+201C). This is not optional — it is correct German typography and the normalisation function in the player already strips them correctly.

```
Wrong:  "Guten Morgen!", sagt sie.
Correct: „Guten Morgen!", sagt sie.
```

### No abbreviations

Write everything out fully. No `z.B.`, no `usw.`, no `ca.`. These will not align cleanly and are inappropriate for a beginner story anyway.

### Sentence-final punctuation attaches to the last word token

When the story is whitespace-split, punctuation stays attached to the word it follows. This is expected and the `normalizeToken` function handles it. Just write natural German — do not add spaces before punctuation.

---

## 4. File structure

Every lesson lives in its own folder at the repo root. The folder name must exactly match the `id` field in `lessons.json`.

```
<lesson_id>/
├── speech.txt                  # the story — one sentence per line
├── speech.wav                  # audio (generated by script, then converted)
├── speech.TextGrid             # Praat forced-alignment (you do this manually)
├── translations.txt            # normal English translations (pipe-delimited)
└── literal_translations.txt    # word-for-word translations (pipe-delimited)
└── notes.txt                   # per-line grammar and vocabulary notes
```

You create `speech.txt` first. The `.wav` is generated by script. The `.TextGrid` you produce yourself with a forced aligner. The remaining three files you write by hand (or with LLM assistance) after the TextGrid is ready.

---

## 5. speech.txt

One story line per file line. No blank lines. No numbering. No headers.

```
Thomas und Sara sind Studenten an der Universität Hamburg.
Thomas ist zweiundzwanzig Jahre alt. Er kommt aus Dresden und studiert Informatik.
...
```

**Before finalising**, run this sanity check to see the exact whitespace tokens per line:

```bash
python3 -c "
lines = open('<lesson_id>/speech.txt').read().splitlines()
for i, line in enumerate(lines, 1):
    print(f'{i:>2}: {line.split()}')
"
```

Study this output carefully. These are the exact tokens your translation files must account for.

---

## 6. Generate the audio with gemini_tts.py

```bash
python3 scripts/gemini_tts.py <lesson_id>/speech.txt
```

This reads all lines, concatenates them, synthesises with Gemini TTS (voice: Puck, language: de-DE), and writes `speech.wav` to the lesson folder.

The script requires:
- `pip install google-cloud-texttospeech`
- `gcloud auth application-default login` (once)

After generation, **listen to the audio**. Check that:
- Every word is pronounced correctly
- Numbers are spoken as words, not digits
- The pace is natural and clear
- Quotation marks and punctuation do not produce artefacts

If anything sounds wrong, fix `speech.txt` and regenerate. Delete the old `speech.wav` before re-running.

---

## 7. Forced alignment (TextGrid)

Run the alignment script to produce `speech.TextGrid` from `speech.wav`:

```bash
./scripts/align.sh <lesson_id>
```

**Safety check — only run this if the lesson folder contains exactly two files: `speech.txt` and `speech.wav`.** No more, no less. If `speech.TextGrid` already exists, or if translation files are already present, do not re-run the aligner. Verify first:

```bash
ls <lesson_id>/
# Must show exactly: speech.txt  speech.wav
```

The script takes longer than other commands — allow a timeout of at least 5 minutes. The player reads the `words` tier only. Words in the TextGrid are lowercase and punctuation-free.

---

## 8. translations.txt

### Format

Pipe-delimited. Two lines per block. One block per story line. Blank line between blocks.

```
German cell one | German cell two | German cell three
English phrase  | English phrase  | English phrase
```

### The fundamental rule

**Every German cell, when its words are split by whitespace and all cells are concatenated in order, must exactly equal the whitespace-split tokens of the corresponding `speech.txt` line.**

Run this after writing the file:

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
    print(f'Line {i+1}', '✓' if de_words == expected else f'✗ got {de_words}')
"
```

All lines must show ✓. Do not proceed until they do.

### German cell grouping rules

- A German cell can contain **one or more consecutive words** from the speech line.
- Group words that belong to the same semantic or grammatical unit: `kommt aus`, `in der Nähe`, `jeden Tag`, `ein bisschen`.
- For separable verbs where the prefix is far from the stem (e.g. `steht … auf`), use the backreference syntax `^N` on the English side to link the prefix to the stem's group (see below).

### English cell rules

- Each English cell is displayed as a single phrase — no sub-splitting.
- The English phrase should be natural, idiomatic English that conveys the meaning of the corresponding German group.
- Do not translate word-for-word in `translations.txt`. Save that for `literal_translations.txt`.
- Use `—` if a German group has no clean English equivalent and you want to suppress it.

### Backreference syntax `^N`

For separable verbs where the prefix appears far from the stem, the English cell for the prefix column can be `^N` where `N` is the 1-based column index of the stem. This links both German words to the same English phrase.

Example from `Anna_kauft_Brot` line 2:
```
Anna | wohnt | in München. | Sie | ist Studentin. | Anna | steht | jeden | Tag | um | 7 | Uhr | auf.
Anna | lives | in Munich. | She | is a student. | Anna | gets up | every | day | at | 7 | o'clock. | ^7
```
`auf.` is column 13. `^7` means: link column 13's German word to the English group at column 7 (`gets up`). When `auf` is spoken, `gets up` highlights — showing the learner that `auf` is the separable prefix of `aufstehen`.

---

## 9. literal_translations.txt

Identical format to `translations.txt`. The difference is only on the English side: translate every word as literally as possible, preserving German word order.

The purpose is to show the learner how German thinking differs from English:
- `Mir geht es gut` → `To-me goes it good` (dative-first word order)
- `Wie geht es dir?` → `How goes it to-you?` (V2 + dative pronoun)
- `steht … auf` → `stands … up` (separable verb split)
- `Woher` → `From-where` (compound question word)
- `Ich bin Ärztin` → `I am female-doctor` (no article, feminine suffix visible)
- `Das Buch gehört dem Mann` → `The book belongs to-the man` (dative article change)

Use hyphens to show compound German words or fused concepts: `From-where`, `to-the`, `little-bit`, `capital-city`, `is-called`.

In the literal file, you will typically have more pipe cells than in the normal file, because you break German groups down to individual words to show each word's contribution.

Run the same verification script (substituting `literal_translations.txt`) before proceeding.

---

## 10. notes.txt

### Format

```
1
First paragraph for line 1.

Second paragraph for line 1.

2
Paragraph for line 2.
```

- A line containing only a number starts a new note block.
- Paragraphs within a block are separated by blank lines.
- Paragraphs beginning with `word —` or `word –` have the leading term auto-bolded by the player.

### What makes a good note

Each note block corresponds to one story line. You should cover:

1. **The key grammar structure introduced or reinforced** in this line. Explain why it works the way it does — not just what it is, but the underlying logic.

2. **Vocabulary of interest** — etymology of compound nouns, gender tips, common mistakes, register differences (formal vs informal), connections to English cognates.

3. **Cross-lesson references** using `[[lesson_id]]` for any concept that is covered more deeply in another lesson.

A note should feel like a thoughtful teacher explaining something at exactly the right moment — not a grammar textbook entry, not a dictionary definition. Write for a curious adult who wants to understand, not just memorise.

### Length

Notes vary by line. A simple narrative line might need two short paragraphs. A line with a key new structure might need four. Do not pad thin notes and do not compress important ones. Let the content determine the length.

---

## 11. Update lessons.json

Once all five files are complete and verified, update the lesson's `status` from `"coming_soon"` to `"available"` in `lessons.json`:

```json
"status": "available"
```

Validate the JSON:

```bash
python3 -c "import json; json.load(open('lessons.json'))" && echo "valid"
```

---

## 12. Complete checklist

Work through this in order. Do not skip steps.

- [ ] Read `lessons.json` in full — understand the full A1 curriculum
- [ ] Read the `Hallo_ich_bin` lesson in full (all 5 files) as the reference implementation
- [ ] Read the `Anna_kauft_Brot` lesson for a second reference
- [ ] Deeply understand the grammar target before writing anything
- [ ] Design the story: 18–25 lines, clear 3-part structure, grammar target repeats in multiple persons and positions
- [ ] Consider connections to neighbouring lessons; plan `[[lesson_id]]` cross-references
- [ ] Write `speech.txt` — no digits, German number words only, correct German quotation marks
- [ ] Print token list with the sanity-check command and review it
- [ ] Run `gemini_tts.py` to generate `speech.wav`
- [ ] Listen to the audio in full — fix any issues, regenerate if needed
- [ ] Verify lesson folder has exactly `speech.txt` and `speech.wav` (nothing else), then run `./scripts/align.sh <lesson_id>` with a 5-minute timeout
- [ ] Write `translations.txt` line by line, grouping German tokens thoughtfully
- [ ] Run the verification script — all 23 (or N) lines must show ✓
- [ ] Write `literal_translations.txt` — show German word order and structure
- [ ] Run the verification script again on `literal_translations.txt`
- [ ] Write `notes.txt` — explain, connect, cross-reference
- [ ] Set `"status": "available"` in `lessons.json`
- [ ] Validate `lessons.json` with `python3 -c "import json; json.load(open('lessons.json'))"`
- [ ] Open the lesson in the browser and listen through it fully while watching the highlighting

---

## 13. The most common mistakes

**Rushing the story.** The story is the lesson. If the story is unnatural, thin, or repetitive in a mechanical way, no amount of good notes will save it. Spend the most time here.

**Using digits.** `22` in `speech.txt` will break the alignment. Always write number words.

**German cells that don't match speech.txt tokens.** The verification script will catch this, but it is slow to debug. Think carefully about how each line tokenises before writing the pipe cells.

**Notes that only describe, not explain.** "heißt is the third-person form of heißen" is a description. "heißen conjugates like a regular verb in most forms, but because the stem ends in ß, the du-form is heißt rather than heißst — German avoids double consonant clusters at morpheme boundaries" is an explanation. Write explanations.

**Ignoring the curriculum sequence.** If you introduce the dative in a lesson that comes before the Nominativ/Akkusativ lesson, you will confuse the learner. Always check lesson order in `lessons.json`.

**Short stories.** If the audio is under roughly 45 seconds, the story is too short for a real lesson. The grammar target needs room to breathe and repeat.
