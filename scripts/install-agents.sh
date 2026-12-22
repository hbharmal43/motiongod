#!/usr/bin/env bash
# Install motiongod skills for agents OTHER than Claude Code (Claude Code: use the plugin marketplace).
#
# Copies SKILL.md folders into the shared Agent Skills directory, which is read by
# OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot, OpenCode, Goose and Amp:
#   user-wide:   ~/.agents/skills        (default)
#   per project: ./.agents/skills        (--project)
#
# Usage:
#   ./scripts/install-agents.sh                 # motiongod skills + the 7 essential packs
#   ./scripts/install-agents.sh --all           # + every pack in the marketplace (~200 skills)
#   ./scripts/install-agents.sh --core          # only the 11 motiongod skills
#   ./scripts/install-agents.sh --project       # install into ./.agents/skills instead
#   ./scripts/install-agents.sh --dest DIR      # install anywhere (e.g. ~/.gemini/skills)
#   ./scripts/install-agents.sh --force         # overwrite skills that already exist
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$HOME/.agents/skills"; MODE=essentials; FORCE=0
while [ $# -gt 0 ]; do case "$1" in
  --all) MODE=all;; --core) MODE=core;; --project) DEST="$PWD/.agents/skills";;
  --dest) DEST="$2"; shift;; --force) FORCE=1;;
  -h|--help) sed -n '2,17p' "$0"; exit 0;; *) echo "unknown option: $1"; exit 1;; esac; shift; done

# repo | folder that holds the skills ("." = repo root)
ESSENTIALS="heygen-com/hyperframes|skills
remotion-dev/skills|skills
Leonxlnx/cinetic|skills
LottieFiles/motion-design-skill|skills
Tejashmakwana/motionmaxxing|.
NiazMorshed2007/reanimate|skills
elevenlabs/skills|."
EXTRAS="alchaincyf/huashu-art-motion|.
alexgreensh/anidoodle|skills
patch-gg/pixelfx|skills
gokayfem/shader-skills|skills
dgreenheck/webgpu-claude-skill|skills
EL4CTEO/blender-skills|skills
mromidev/claude-animated-shorts|.
wuwangzhang1216/DirectorSKILL|.
zenstory-ai/drama-skills|skills
liangdabiao/Seedance2-Storyboard-Generator|.claude/skills
artokun/comfyui-mcp|plugin/skills
bitwize-music-studio/claude-ai-music-skills|skills"

mkdir -p "$DEST"; added=0; skipped=0
skill_name() { sed -n 's/^name:[[:space:]]*//p' "$1/SKILL.md" | head -1 | tr -d '"'"'"'\r'; }
install_dir() {  # $1 = folder containing SKILL.md, $2 = label
  local n; n="$(skill_name "$1")"; [ -n "$n" ] || n="$(basename "$1")"
  if [ -e "$DEST/$n" ] && [ "$FORCE" = 0 ]; then echo "  skip  $n (exists; --force to overwrite)"; skipped=$((skipped+1)); return; fi
  rm -rf "${DEST:?}/$n"; mkdir -p "$DEST/$n"
  (cd "$1" && tar --exclude=.git --exclude=node_modules -cf - .) | (cd "$DEST/$n" && tar -xf -)
  echo "  add   $n  ($2)"; added=$((added+1))
}

echo "Installing into $DEST"
echo "motiongod skills:"
for d in "$ROOT"/plugins/motiongod/skills/*/; do install_dir "${d%/}" motiongod; done

packs=""; [ "$MODE" != core ] && packs="$ESSENTIALS"; [ "$MODE" = all ] && packs="$ESSENTIALS
$EXTRAS"
if [ -n "$packs" ]; then
  TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
  while IFS='|' read -r repo sub; do
    [ -n "$repo" ] || continue
    echo "$repo:"; dir="$TMP/${repo//\//_}"
    if ! git clone -q --depth 1 --filter=blob:none --sparse "https://github.com/$repo.git" "$dir" 2>/dev/null; then echo "  !! clone failed"; continue; fi
    if [ "$sub" = . ]; then git -C "$dir" sparse-checkout disable 2>/dev/null; else git -C "$dir" sparse-checkout set "$sub" 2>/dev/null; fi
    if [ "$sub" = . ] && [ -f "$dir/SKILL.md" ]; then install_dir "$dir" "$repo"
    else for s in "$dir/$sub"/*/; do [ -f "$s/SKILL.md" ] && install_dir "${s%/}" "$repo"; done; fi
  done <<< "$packs"
fi
echo; echo "Done: $added installed, $skipped skipped -> $DEST"
echo "Restart your agent so it picks up the new skills."
