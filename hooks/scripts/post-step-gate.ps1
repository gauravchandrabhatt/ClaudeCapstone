<#
.SYNOPSIS
Runs the post-step gate for one stage after its specialist has written the artifact.

.EXAMPLE
./hooks/scripts/post-step-gate.ps1 -StoryId SCRUM-5 -Artifact docs/SCRUM-5/requirements.md -RequiredMarker 'AC-1','AC-12' -SemanticValidation passed

Delegates checks and state updates to sdlc-stage-gate.py. Exits 0 if the gate passes,
2 if it fails (including when semantic validation is failed or not-run), and 3 if Python is missing.
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$StoryId,

    [Parameter(Mandatory = $true)]
    [string]$Artifact,

    [string[]]$RequiredMarker = @(),

    [ValidateSet('passed', 'failed', 'not-run')]
    [string]$SemanticValidation = 'not-run',

    [string]$SemanticReason = '',

    [string]$State = 'docs/pipeline-state.json'
)

$ErrorActionPreference = 'Stop'

$gate = Join-Path $PSScriptRoot 'sdlc-stage-gate.py'
if (-not (Test-Path -LiteralPath $gate)) {
    [Console]::Error.WriteLine("Gate script not found: $gate")
    exit 3
}

$launcher = Get-Command py -ErrorAction SilentlyContinue
if ($launcher) {
    $exe = $launcher.Source
    $prefix = @('-3')
} else {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $python) {
        [Console]::Error.WriteLine('Python 3 was not found. Install it or add it to PATH.')
        exit 3
    }
    $exe = $python.Source
    $prefix = @()
}

$gateArgs = @(
    $gate, 'post',
    '--story-id', $StoryId,
    '--artifact', $Artifact,
    '--state', $State,
    '--semantic-validation', $SemanticValidation
)
if ($SemanticReason) { $gateArgs += @('--semantic-reason', $SemanticReason) }
foreach ($m in $RequiredMarker) { $gateArgs += @('--required-marker', $m) }

& $exe @prefix @gateArgs
exit $LASTEXITCODE
