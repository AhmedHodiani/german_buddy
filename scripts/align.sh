#!/usr/bin/env bash

set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage: $0 <lesson_key>"
    exit 1
fi

LESSON_KEY="$1"
BASE_DIR="/home/z3ban/projects/german_buddy"
LESSON_DIR="${BASE_DIR}/${LESSON_KEY}"

if [ ! -d "$LESSON_DIR" ]; then
    echo "Error: Lesson directory does not exist: $LESSON_DIR"
    exit 1
fi

# Verify the directory contains exactly two files: speech.wav and speech.txt
mapfile -t files < <(find "$LESSON_DIR" -maxdepth 1 -type f -printf "%f\n" | sort)

expected=("speech.txt" "speech.wav")

if [ "${#files[@]}" -ne 2 ] || \
   [ "${files[0]}" != "${expected[0]}" ] || \
   [ "${files[1]}" != "${expected[1]}" ]; then
    echo "Error: $LESSON_DIR must contain exactly these two files:"
    echo "  - speech.txt"
    echo "  - speech.wav"
    echo
    echo "Found:"
    printf '  - %s\n' "${files[@]}"
    exit 1
fi

docker run --rm -it \
    -v "${LESSON_DIR}:/data" \
    -v "$HOME/.mfa/mfa_root:/mfa" \
    mmcauliffe/montreal-forced-aligner:latest \
    bash -c "mfa align /data german_mfa german_mfa /data --clean && rm -f /data/*.csv"