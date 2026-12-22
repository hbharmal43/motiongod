#!/usr/bin/env bash
# Bump every upstream pin to the latest commit on its default branch:
#   1. rewrites the "sha" of each github / git-subdir entry in .claude-plugin/marketplace.json
#   2. moves each vendor/ submodule to the same commit
# Review with `git diff` before committing.
set -euo pipefail
cd "$(dirname "$0")/.."
MKT=.claude-plugin/marketplace.json
grep -oE '"(repo|url)": "[^"]+", ("path": "[^"]+", )?"sha": "[0-9a-f]{40}"' "$MKT" | while read -r line; do
  repo=$(echo "$line" | sed -E 's/^"(repo|url)": "([^"]+)".*/\2/')
  repo=${repo#https://github.com/}; repo=${repo%.git}
  old=$(echo "$line" | grep -oE '[0-9a-f]{40}')
  new=$(git ls-remote "https://github.com/$repo" HEAD | cut -f1)
  if [ -z "$new" ]; then echo "!! $repo: could not resolve HEAD"; continue; fi
  if [ "$old" != "$new" ]; then
    sed -i "s/$old/$new/" "$MKT"; echo "bumped $repo ${old:0:7} -> ${new:0:7}"
  else echo "ok     $repo ${old:0:7}"; fi
  sub="vendor/${repo#*/}"
  case "$repo" in remotion-dev/skills) sub=vendor/remotion-skills;; elevenlabs/skills) sub=vendor/elevenlabs-skills;; esac
  if [ -e "$sub/.git" ]; then
    git -C "$sub" fetch -q --depth 1 origin "$new" && git -C "$sub" checkout -q "$new"
  fi
done
echo; echo "Done. Review: git diff --submodule"
