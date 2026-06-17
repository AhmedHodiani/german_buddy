#!/usr/bin/env python3
"""
gemini_tts.py — Synthesize a lesson speech.txt into speech.wav using Gemini TTS.

Reads all lines from speech.txt, concatenates them into a single text block,
and synthesizes using the Google Cloud TTS Gemini model. Output is speech.wav
placed next to the speech.txt file (or at --output if specified).

Prerequisites:
  pip install google-cloud-texttospeech
  gcloud auth application-default login

Usage:
  python3 scripts/gemini_tts.py Anna_kauft_Brot/speech.txt
  python3 scripts/gemini_tts.py Hallo_ich_bin/speech.txt --voice Kore
  python3 scripts/gemini_tts.py Hallo_ich_bin/speech.txt --output /tmp/out.wav
  python3 scripts/gemini_tts.py Hallo_ich_bin/speech.txt --no-wav  # keep as .mp3 only
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from google.api_core.client_options import ClientOptions
from google.cloud import texttospeech_v1beta1 as texttospeech

# ─────────────────────────────────────────────
# Defaults
# ─────────────────────────────────────────────

DEFAULT_VOICE    = "Puck"
DEFAULT_MODEL    = "gemini-2.5-pro-tts"
DEFAULT_LANGUAGE = "de-DE"
DEFAULT_PROMPT   = (
    "Speak clearly and naturally in German, as a native speaker reading a short "
    "story aloud to a language learner. Use a calm, steady pace with clean "
    "pronunciation. Pause briefly between sentences."
)
API_ENDPOINT = "texttospeech.googleapis.com"


# ─────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="gemini_tts",
        description="Synthesize a lesson speech.txt into speech.wav via Gemini TTS.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "speech_txt",
        type=Path,
        metavar="speech.txt",
        help="Path to the lesson speech.txt file.",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        metavar="FILE",
        help="Output path (default: speech.wav next to speech.txt).",
    )
    parser.add_argument(
        "--voice", "-v",
        type=str,
        default=DEFAULT_VOICE,
        metavar="NAME",
        help=f"Gemini TTS voice name (default: {DEFAULT_VOICE}).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        metavar="MODEL",
        help=f"Gemini TTS model (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--language",
        type=str,
        default=DEFAULT_LANGUAGE,
        metavar="CODE",
        help=f"BCP-47 language code (default: {DEFAULT_LANGUAGE}).",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=DEFAULT_PROMPT,
        metavar="TEXT",
        help="Style prompt passed to the Gemini TTS model.",
    )
    parser.add_argument(
        "--no-wav",
        action="store_true",
        help="Skip WAV conversion — keep the raw MP3 output only.",
    )
    return parser.parse_args()


# ─────────────────────────────────────────────
# Synthesis
# ─────────────────────────────────────────────

def synthesize(
    text: str,
    prompt: str,
    output_path: Path,
    voice: str,
    model: str,
    language: str,
) -> None:
    """Call Gemini TTS and write MP3 bytes to output_path."""
    client = texttospeech.TextToSpeechClient(
        client_options=ClientOptions(api_endpoint=API_ENDPOINT)
    )

    response = client.synthesize_speech(
        input=texttospeech.SynthesisInput(
            text=text,
            prompt=f"Read the following in this style: {prompt}",
        ),
        voice=texttospeech.VoiceSelectionParams(
            name=voice,
            language_code=language,
            model_name=model,
        ),
        audio_config=texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
        ),
    )

    if not response.audio_content:
        print("ERROR: Gemini TTS returned no audio content.", file=sys.stderr)
        sys.exit(1)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.audio_content)


# ─────────────────────────────────────────────
# WAV conversion
# ─────────────────────────────────────────────

def mp3_to_wav(mp3_path: Path, wav_path: Path) -> bool:
    """Convert mp3_path → wav_path using ffmpeg. Returns True on success."""
    result = subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp3_path), str(wav_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"WARNING: ffmpeg conversion failed:\n{result.stderr}", file=sys.stderr)
        return False
    return True


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main() -> None:
    args = parse_args()

    speech_txt = args.speech_txt.expanduser().resolve()
    if not speech_txt.is_file():
        print(f"ERROR: File not found: {speech_txt}", file=sys.stderr)
        sys.exit(1)

    # Read and concatenate all lines into one text block
    lines = [l.rstrip() for l in speech_txt.read_text(encoding="utf-8").splitlines() if l.strip()]
    full_text = "\n".join(lines)

    print(f"  Input  : {speech_txt}")
    print(f"  Lines  : {len(lines)}")
    print(f"  Voice  : {args.voice}  |  Model: {args.model}  |  Lang: {args.language}")
    print()

    # Resolve output paths
    lesson_dir = speech_txt.parent
    if args.output:
        final_path = args.output.expanduser().resolve()
    else:
        final_path = lesson_dir / "speech.wav"

    if args.no_wav:
        mp3_path = final_path.with_suffix(".mp3")
    else:
        # Synthesize to a temp MP3 then convert
        mp3_path = Path(tempfile.mktemp(suffix=".mp3"))

    # Synthesize
    print(f"  Synthesizing…")
    synthesize(
        text=full_text,
        prompt=args.prompt,
        output_path=mp3_path,
        voice=args.voice,
        model=args.model,
        language=args.language,
    )
    print(f"  MP3    : {mp3_path}  ({mp3_path.stat().st_size // 1024} KB)")

    if args.no_wav:
        print(f"\n  Done. Audio saved to: {mp3_path}")
        return

    # Convert MP3 → WAV
    print(f"  Converting to WAV…")
    ok = mp3_to_wav(mp3_path, final_path)
    mp3_path.unlink(missing_ok=True)  # clean up temp file

    if ok:
        print(f"  WAV    : {final_path}  ({final_path.stat().st_size // 1024} KB)")
        print(f"\n  Done. Audio saved to: {final_path}")
    else:
        # ffmpeg not available — fall back to saving as .mp3 beside speech.txt
        fallback = lesson_dir / "speech.mp3"
        mp3_path.rename(fallback)
        print(f"  Saved as MP3 instead: {fallback}")
        print("  Install ffmpeg to convert to WAV automatically.")


if __name__ == "__main__":
    main()
