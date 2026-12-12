param(
    [string]$Target = "."
)

$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $PSScriptRoot

New-Item -ItemType Directory -Force -Path (Join-Path $Target ".cursor\rules") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Target ".github") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Target "skills\unslop-mind") | Out-Null

Copy-Item -Force (Join-Path $RepoDir "CLAUDE.md") (Join-Path $Target "CLAUDE.md")
Copy-Item -Force (Join-Path $RepoDir "AGENTS.md") (Join-Path $Target "AGENTS.md")
Copy-Item -Force (Join-Path $RepoDir "GEMINI.md") (Join-Path $Target "GEMINI.md")
Copy-Item -Force (Join-Path $RepoDir ".cursor\rules\unslop-mind.mdc") (Join-Path $Target ".cursor\rules\unslop-mind.mdc")
Copy-Item -Force (Join-Path $RepoDir ".github\copilot-instructions.md") (Join-Path $Target ".github\copilot-instructions.md")
Copy-Item -Force (Join-Path $RepoDir "skills\unslop-mind\SKILL.md") (Join-Path $Target "skills\unslop-mind\SKILL.md")

Write-Host "Installed unslop-mind into: $Target"
