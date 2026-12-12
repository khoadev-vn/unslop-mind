param(
    [string]$Target = "."
)

$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $PSScriptRoot

New-Item -ItemType Directory -Force -Path (Join-Path $Target ".cursor\rules") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Target ".github") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Target "skills\five-minds") | Out-Null

Copy-Item -Force (Join-Path $RepoDir "CLAUDE.md") (Join-Path $Target "CLAUDE.md")
Copy-Item -Force (Join-Path $RepoDir "AGENTS.md") (Join-Path $Target "AGENTS.md")
Copy-Item -Force (Join-Path $RepoDir "GEMINI.md") (Join-Path $Target "GEMINI.md")
Copy-Item -Force (Join-Path $RepoDir ".cursor\rules\five-minds.mdc") (Join-Path $Target ".cursor\rules\five-minds.mdc")
Copy-Item -Force (Join-Path $RepoDir ".github\copilot-instructions.md") (Join-Path $Target ".github\copilot-instructions.md")
Copy-Item -Force (Join-Path $RepoDir "skills\five-minds\SKILL.md") (Join-Path $Target "skills\five-minds\SKILL.md")

Write-Host "Installed five-minds into: $Target"
