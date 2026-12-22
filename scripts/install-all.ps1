# Install every plugin from the claude-video-skills marketplace into Claude Code.
# Usage: ./scripts/install-all.ps1 [plugin ...]   (no args = all plugins)
param([string[]]$Plugins)
$ErrorActionPreference = 'Stop'
$mktSrc = if ($env:MKT_SRC) { $env:MKT_SRC } else { 'hbharmal43/claude-video-skills' }
$mkt = 'claude-video-skills'
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { throw 'claude CLI not found on PATH' }
try { claude plugin marketplace add $mktSrc } catch { Write-Host '(marketplace already added?)' }
if (-not $Plugins) {
  $json = Get-Content (Join-Path $PSScriptRoot '..\.claude-plugin\marketplace.json') -Raw | ConvertFrom-Json
  $Plugins = $json.plugins.name
}
$failed = @()
foreach ($p in $Plugins) {
  Write-Host "==> $p"
  claude plugin install "$p@$mkt"
  if ($LASTEXITCODE -ne 0) { $failed += $p }
}
Write-Host "`nInstalled $($Plugins.Count) plugin(s); failed: $(if ($failed) { $failed -join ', ' } else { 'none' })"
