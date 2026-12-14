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

$Planned = New-Object System.Collections.Generic.List[object]

function Install-RuleFile {
    param(
        [string]$SourcePath,
        [string]$RelativeDest
    )

    $Planned.Add(@{ Source = $SourcePath; Dest = $RelativeDest })
}

# Refuse anything that would make a copy fail halfway or land somewhere else.
function Test-Destination {
    param([string]$RelativeDest)

    $Path = $ResolvedTarget
    $Parts = $RelativeDest.Split('\')
    for ($i = 0; $i -lt $Parts.Count; $i++) {
        $Path = Join-Path -Path $Path -ChildPath $Parts[$i]
        $Item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
        if (-not $Item) {
            return
        }
        # LinkType, not the ReparsePoint attribute: OneDrive placeholders have that too.
        if ($Item.LinkType -in "SymbolicLink", "Junction") {
            throw "Refusing to write through the link '$Path' (it could change files elsewhere)."
        }
        if ($i -lt $Parts.Count - 1 -and -not $Item.PSIsContainer) {
            throw "Refusing to install: '$Path' is a file, but a folder is needed there."
        }
    }

    if ($Item.PSIsContainer) {
        throw "Refusing to install: '$Path' is a folder, but a file is needed there."
    }
    if (-not $Force) {
        throw "Refusing to overwrite existing '$RelativeDest' (use -Force or -Backup)."
    }
}

function Copy-RuleFile {
    param(
        [string]$SourcePath,
        [string]$RelativeDest
    )

    $DestPath = Join-Path -Path $ResolvedTarget -ChildPath $RelativeDest
    $DestDir = Split-Path -Parent $DestPath

    if (-not (Test-Path -LiteralPath $DestDir)) {
        New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    }

    if ($Backup -and (Test-Path -LiteralPath $DestPath)) {
        $BakPath = "$DestPath.bak"
        for ($n = 1; Test-Path -LiteralPath $BakPath; $n++) {
            $BakPath = "$DestPath.bak.$n"
        }
        Copy-Item -LiteralPath $DestPath -Destination $BakPath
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

foreach ($File in $Planned) {
    Test-Destination $File.Dest
}
foreach ($File in $Planned) {
    Copy-RuleFile $File.Source $File.Dest
}

Write-Host "Installed unslop-mind ($Agent) into: $ResolvedTarget"
