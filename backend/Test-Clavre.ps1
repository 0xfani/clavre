# Run from PowerShell 7 with the Python environment already selected by Hermes Desktop.
[CmdletBinding(DefaultParameterSetName='Regression', PositionalBinding=$false)]
param(
    [Parameter(ParameterSetName='Interactive')][switch]$Interactive,
    [Parameter(ParameterSetName='PrivateBox')][ValidateSet('verify','status','watch','export')][string]$PrivateBox,
    [Parameter(ParameterSetName='Box')][ValidatePattern('^[1-9][0-9]{0,24}$')][string]$BoxFileId,
    [Parameter(ParameterSetName='Simulation')][switch]$LaserBlue,
    [Parameter(ParameterSetName='Live')][switch]$LaserBlueLiveOnce,
    [Parameter(ParameterSetName='Conversation')][switch]$Conversation,
    [Parameter(ParameterSetName='Conversation')][switch]$Sprite,
    [Parameter(ParameterSetName='Conversation')][switch]$LiveChat,
    [Parameter(ParameterSetName='Live')][Parameter(ParameterSetName='Conversation')][switch]$PromptKey,
    [string]$ReportPath
)
$ErrorActionPreference = 'Stop'
if ($PromptKey -and -not ($LaserBlueLiveOnce -or $LiveChat)) { throw 'PromptKey requires a live test.' }
if (($Sprite -or $LiveChat) -and -not $Conversation) { throw 'Use -Conversation with -Sprite or -LiveChat.' }
if ($Conversation -and -not $ReportPath) { throw 'Use a new -ReportPath for this conversation.' }
if ($ReportPath) { $ReportPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ReportPath) }
$hermesRoot = Split-Path -Parent (Split-Path -Parent (Get-Command hermes.exe -CommandType Application | Select-Object -First 1).Source)
$installations = @(Get-ChildItem -Path (Join-Path $hermesRoot 'installs\*\facts.json') -File)
if ($installations.Count -ne 1) {
    throw 'Cannot select one Hermes environment. See README.md for a manual test.'
}
$manifest = Get-Content -LiteralPath $installations[0].FullName -Raw | ConvertFrom-Json
$python = Join-Path $manifest.packages.venv.environment 'Scripts\python.exe'
$initialPath = $env:PYTHONPATH
$initialUtf8 = $env:PYTHONUTF8
$initialBytecode = $env:PYTHONDONTWRITEBYTECODE

Push-Location -LiteralPath $PSScriptRoot
try {
    $env:PYTHONPATH = Join-Path $hermesRoot 'hermes-agent'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & $python -c "import importlib.metadata as m; print('Hermes', m.version('hermes-agent'), '| MCP SDK', m.version('mcp'))"
    if ($LASTEXITCODE) { throw 'Unable to load Hermes and MCP.' }
    $checkArgs = @()
    $runner = '.\check_hermes.py'
    if ($PrivateBox) {
        if ($ReportPath) { throw 'Use Tee-Object for private verification output.' }
        $runner = '.\check_private_box.py'
        $checkArgs += $PrivateBox
    } elseif ($Conversation) {
        $runner = '.\chat_hermes.py'
        if ($Sprite) { $checkArgs += '--sprite' }
        if ($LiveChat) { $checkArgs += '--live' }
        if ($PromptKey) { $checkArgs += '--prompt-key' }
    } elseif ($BoxFileId) {
        $checkArgs += @('--box-file-id', $BoxFileId)
    } elseif ($Interactive) {
        $checkArgs += '--interactive'
    } elseif ($LaserBlue) {
        $checkArgs += '--laser-blue'
    } elseif ($LaserBlueLiveOnce) {
        $checkArgs += '--laser-blue-live-once'
        if ($PromptKey) { $checkArgs += '--prompt-key' }
    } else {
        & $python -m unittest discover -s tests -v
        if ($LASTEXITCODE) { throw 'Clavre tests failed.' }
    }
    if ($ReportPath) { $checkArgs += @('--report', $ReportPath) }
    & $python $runner @checkArgs
    if ($LASTEXITCODE) { throw 'Hermes connection test failed.' }
} finally {
    $env:PYTHONPATH = $initialPath
    $env:PYTHONUTF8 = $initialUtf8
    $env:PYTHONDONTWRITEBYTECODE = $initialBytecode
    Pop-Location
}
