# Install motiongod skills for agents OTHER than Claude Code (Claude Code: use the plugin marketplace).
#
# Copies SKILL.md folders into the shared Agent Skills directory, which is read by
# OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot, OpenCode, Goose and Amp:
#   user-wide:   ~/.agents/skills        (default)
#   per project: ./.agents/skills        (-Project)
#
# Usage:
#   ./scripts/install-agents.ps1              # motiongod skills + the 7 essential packs
#   ./scripts/install-agents.ps1 -All         # + every pack in the marketplace (~200 skills)
#   ./scripts/install-agents.ps1 -Core        # only the 11 motiongod skills
#   ./scripts/install-agents.ps1 -Project     # install into ./.agents/skills instead
#   ./scripts/install-agents.ps1 -Dest DIR    # install anywhere (e.g. ~/.gemini/skills)
#   ./scripts/install-agents.ps1 -Force       # overwrite skills that already exist
param([switch]$All, [switch]$Core, [switch]$Project, [string]$Dest, [switch]$Force)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $Dest) { $Dest = if ($Project) { Join-Path (Get-Location) '.agents\skills' } else { Join-Path $HOME '.agents\skills' } }

# repo | folder that holds the skills ("." = repo root)
$essentials = @(
  'heygen-com/hyperframes|skills', 'remotion-dev/skills|skills', 'Leonxlnx/cinetic|skills',
  'LottieFiles/motion-design-skill|skills', 'Tejashmakwana/motionmaxxing|.',
  'NiazMorshed2007/reanimate|skills', 'elevenlabs/skills|.')
$extras = @(
  'alchaincyf/huashu-art-motion|.', 'alexgreensh/anidoodle|skills', 'patch-gg/pixelfx|skills',
  'gokayfem/shader-skills|skills', 'dgreenheck/webgpu-claude-skill|skills', 'EL4CTEO/blender-skills|skills',
  'mromidev/claude-animated-shorts|.', 'wuwangzhang1216/DirectorSKILL|.', 'zenstory-ai/drama-skills|skills',
  'liangdabiao/Seedance2-Storyboard-Generator|.claude/skills', 'artokun/comfyui-mcp|plugin/skills',
  'bitwize-music-studio/claude-ai-music-skills|skills')

New-Item -ItemType Directory -Force $Dest | Out-Null
$script:added = 0; $script:skipped = 0

function Install-SkillDir([string]$dir, [string]$label) {
  $line = Select-String -Path (Join-Path $dir 'SKILL.md') -Pattern '^name:\s*(.+)$' | Select-Object -First 1
  $name = if ($line) { $line.Matches[0].Groups[1].Value.Trim().Trim('"', "'") } else { Split-Path -Leaf $dir }
  $target = Join-Path $Dest $name
  if ((Test-Path $target) -and -not $Force) { Write-Host "  skip  $name (exists; -Force to overwrite)"; $script:skipped++; return }
  if (Test-Path $target) { Remove-Item -Recurse -Force $target }
  New-Item -ItemType Directory -Force $target | Out-Null
  Get-ChildItem -Force $dir | Where-Object { $_.Name -notin '.git', 'node_modules' } |
    ForEach-Object { Copy-Item -Recurse -Force $_.FullName $target }
  Write-Host "  add   $name  ($label)"; $script:added++
}

Write-Host "Installing into $Dest"
Write-Host 'motiongod skills:'
Get-ChildItem -Directory (Join-Path $root 'plugins\motiongod\skills') | ForEach-Object { Install-SkillDir $_.FullName 'motiongod' }

$packs = if ($Core) { @() } elseif ($All) { $essentials + $extras } else { $essentials }
if ($packs.Count) {
  $tmp = Join-Path ([IO.Path]::GetTempPath()) ("motiongod-" + [guid]::NewGuid())
  New-Item -ItemType Directory $tmp | Out-Null
  try {
    foreach ($p in $packs) {
      $repo, $sub = $p -split '\|'
      Write-Host "${repo}:"
      $dir = Join-Path $tmp ($repo -replace '/', '_')
      git -c core.longpaths=true clone -q --depth 1 --filter=blob:none --sparse "https://github.com/$repo.git" $dir 2>$null
      if ($LASTEXITCODE -ne 0) { Write-Host '  !! clone failed'; continue }
      if ($sub -eq '.') { git -C $dir sparse-checkout disable 2>$null } else { git -C $dir sparse-checkout set $sub 2>$null }
      if ($sub -eq '.' -and (Test-Path (Join-Path $dir 'SKILL.md'))) { Install-SkillDir $dir $repo }
      else {
        Get-ChildItem -Directory (Join-Path $dir $sub) | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') } |
          ForEach-Object { Install-SkillDir $_.FullName $repo }
      }
    }
  } finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
}
Write-Host "`nDone: $script:added installed, $script:skipped skipped -> $Dest"
Write-Host 'Restart your agent so it picks up the new skills.'
