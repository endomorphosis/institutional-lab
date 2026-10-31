#!/usr/bin/env bash
# RAYLIB_DIR must name an official raylib 5.5 Linux release extraction.
set -euo pipefail
cd "$(dirname "$0")"
: "${RAYLIB_DIR:?Set RAYLIB_DIR to an official raylib 5.5 release directory}"
mkdir -p build
${CC:-cc} -std=gnu11 -O2 -DPUFFERCPU_EVAL_MAIN '-DENV_HEADER="institutional.h"' '-DPUFFER_ENV_NAME="institutional"' \
  -I. -Ivendor/pufferlib -Ivendor/raylib vendor/pufferlib/puffercpu.c \
  "$RAYLIB_DIR/lib/libraylib.a" -lm -lpthread -ldl -lrt -l:libX11.so.6 -o build/puffer_cpu
./build/puffer_cpu --headless --eval_episodes=16
