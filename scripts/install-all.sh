#!/usr/bin/env bash
# Install every plugin from the claude-video-skills marketplace into Claude Code.
# Usage: ./scripts/install-all.sh [plugin ...]   (no args = all plugins)
set -euo pipefail
MKT_SRC="${MKT_SRC:-hbharmal43/claude-video-skills}"
MKT=claude-video-skills
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
command -v claude >/dev/null || { echo "claude CLI not found on PATH"; exit 1; }
claude plugin marketplace add "$MKT_SRC" || echo "(marketplace already added?)"
if [ $# -gt 0 ]; then plugins=("$@"); else
  mapfile -t plugins < <(sed -n 's/^      "name": "\(.*\)",$/\1/p' "$ROOT/.claude-plugin/marketplace.json")
fi
fail=()
for p in "${plugins[@]}"; do
  echo "==> $p"; claude plugin install "$p@$MKT" || fail+=("$p")
done
echo; echo "Installed ${#plugins[@]} plugin(s); failed: ${fail[*]:-none}"
