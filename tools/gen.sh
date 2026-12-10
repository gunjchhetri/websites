#!/bin/bash
# Recovered 2026-12-05 from Claude Code transcript 950d9084 (line 12207). Codex image gen.
# Usage: gen.sh <out.png> <ref.png|-> <prompt text>
out=$1; ref=$2; shift 2
args=(exec --skip-git-repo-check -s workspace-write)
[ "$ref" != "-" ] && args+=(-i "$ref")
printf '%s\n\nUse your image generation tool to create exactly ONE image for this, then copy the generated image file into the current directory named %s. Reply only with DONE when the file exists.' "$*" "$out" | codex "${args[@]}" - 2>&1 | tail -4
