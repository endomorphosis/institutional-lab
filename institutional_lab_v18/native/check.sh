#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
${CC:-cc} -std=c11 -O1 -g -Wall -Wextra -Wno-unused-parameter -Wno-unused-function -fsanitize=address,undefined -fno-omit-frame-pointer -Ivendor/pufferlib -Ivendor/raylib smoke.c -lm -o build/smoke_sanitized
ASAN_OPTIONS=detect_leaks=0 ./build/smoke_sanitized
${CC:-cc} -std=c11 -O2 -Wall -Wextra -Wno-unused-parameter -Wno-unused-function -Ivendor/pufferlib -Ivendor/raylib smoke.c -lm -o build/smoke
python3 differential.py
