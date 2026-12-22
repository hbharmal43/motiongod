#!/usr/bin/env bash
# Bump every upstream pin to the latest commit on its default branch:
#   1. rewrites each "sha" in .claude-plugin/marketplace.json
#   2. records the same commit for the matching vendor/ submodule (no clone needed)
# Requires: git, python3. Review with `git diff` before committing.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=$(command -v python3 || command -v python)
"$PY" - <<'EOF'
import json, subprocess, configparser
mp = ".claude-plugin/marketplace.json"
m = json.load(open(mp, encoding="utf-8"))
mods = configparser.ConfigParser(); mods.read(".gitmodules")
url_to_path = {mods[s]["url"].rstrip("/").removesuffix(".git").lower(): mods[s]["path"] for s in mods.sections()}
for e in m["plugins"]:
    s = e.get("source")
    if not isinstance(s, dict) or "sha" not in s: continue
    url = s.get("url") or f"https://github.com/{s['repo']}"
    if not url.startswith("http"): url = f"https://github.com/{url}"
    base = url.rstrip("/").removesuffix(".git")
    out = subprocess.run(["git", "ls-remote", base + ".git", "HEAD"], capture_output=True, text=True).stdout.split()
    if not out: print(f"!! {e['name']}: could not resolve HEAD of {base}"); continue
    new = out[0]
    print(("bumped " if new != s["sha"] else "ok     ") + f"{e['name']:<22} {s['sha'][:7]} -> {new[:7]}")
    s["sha"] = new
    path = url_to_path.get(base.lower())
    if path:
        subprocess.run(["git", "update-index", "--cacheinfo", f"160000,{new},{path}"], check=True)
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
EOF
echo; echo "Done. Review: git diff --cached --submodule; git diff .claude-plugin/marketplace.json"
