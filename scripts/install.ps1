param(
    [string]$Target = ".",
    [switch]$Force,
    [switch]$Backup,
    [ValidateSet("all", "claude", "cursor", "codex", "gemini", "copilot")]
    [string]$Agent = "all"
)

$ErrorActionPreference = "Stop"
$RepoDir = (Resolve-Path -LiteralPath (Split-Path -Parent $PSScriptRoot)).Path

if (-not (Test-Path -LiteralPath $Target)) {
    New-Item -ItemType Directory -Force -Path $Target | Out-Null
}
$ResolvedTarget = (Resolve-Path -LiteralPath $Target).Path

if ($ResolvedTarget -eq $RepoDir) {
    throw "Refusing to install into the unslop-mind source repository itself: $ResolvedTarget"
}

if ($Backup) {
    $Force = $true
}

function Install-RuleFile {
    param(
        [string]$SourcePath,
        [string]$RelativeDest
    )

    $DestPath = Join-Path -Path $ResolvedTarget -ChildPath $RelativeDest
    $DestDir = Split-Path -Parent $DestPath

    if (-not (Test-Path -LiteralPath $DestDir)) {
        New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    }

    if (Test-Path -LiteralPath $DestPath) {
        if ($Backup) {
            $BakPath = "$DestPath.bak"
            for ($n = 1; Test-Path -LiteralPath $BakPath; $n++) {
                $BakPath = "$DestPath.bak.$n"
            }
            Copy-Item -LiteralPath $DestPath -Destination $BakPath
        } elseif (-not $Force) {
            throw "Refusing to overwrite existing '$RelativeDest' (use -Force or -Backup)."
        }
    }

    Copy-Item -LiteralPath $SourcePath -Destination $DestPath -Force
}

$ClaudeSkill = Join-Path -Path $RepoDir -ChildPath "skills\unslop-mind\SKILL.md"

switch ($Agent) {
    "all" {
        Install-RuleFile (Join-Path $RepoDir "CLAUDE.md") "CLAUDE.md"
        Install-RuleFile (Join-Path $RepoDir "AGENTS.md") "AGENTS.md"
        Install-RuleFile (Join-Path $RepoDir "GEMINI.md") "GEMINI.md"
        Install-RuleFile (Join-Path $RepoDir ".cursor\rules\unslop-mind.mdc") ".cursor\rules\unslop-mind.mdc"
        Install-RuleFile (Join-Path $RepoDir ".github\copilot-instructions.md") ".github\copilot-instructions.md"
        Install-RuleFile $ClaudeSkill ".claude\skills\unslop-mind\SKILL.md"
        Install-RuleFile $ClaudeSkill ".agents\skills\unslop-mind\SKILL.md"
    }
    "claude" {
        Install-RuleFile (Join-Path $RepoDir "CLAUDE.md") "CLAUDE.md"
        Install-RuleFile $ClaudeSkill ".claude\skills\unslop-mind\SKILL.md"
    }
    "cursor" {
        Install-RuleFile (Join-Path $RepoDir ".cursor\rules\unslop-mind.mdc") ".cursor\rules\unslop-mind.mdc"
    }
    "codex" {
        Install-RuleFile (Join-Path $RepoDir "AGENTS.md") "AGENTS.md"
        Install-RuleFile $ClaudeSkill ".agents\skills\unslop-mind\SKILL.md"
    }
    "gemini" {
        Install-RuleFile (Join-Path $RepoDir "GEMINI.md") "GEMINI.md"
        Install-RuleFile $ClaudeSkill ".agents\skills\unslop-mind\SKILL.md"
    }
    "copilot" {
        Install-RuleFile (Join-Path $RepoDir ".github\copilot-instructions.md") ".github\copilot-instructions.md"
    }
}

Write-Host "Installed unslop-mind ($Agent) into: $ResolvedTarget"
