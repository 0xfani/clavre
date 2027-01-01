# This manual test uses an existing Sprite. It does not create or deploy resources.
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9][a-z0-9-]{0,62}$')][string]$Org,
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9][a-z0-9-]{0,62}$')][string]$Sprite,
    [Parameter(Mandatory)][ValidatePattern('^[1-9][0-9]{0,24}$')][string]$FileId
)
$ErrorActionPreference = 'Stop'
$fixture = Join-Path $PSScriptRoot 'fixtures\demo-xlnet.md'
$probe = Join-Path $PSScriptRoot 'box_probe.py'
$expected = '92FFD2CBE2893EC483CB61859FFE28E82AAF9AF2BF4E0F6691E167FADEC975E0'
if ((Get-FileHash -LiteralPath $fixture -Algorithm SHA256).Hash -ne $expected) {
    throw 'Unexpected Markdown fixture. Use the original demo-xlnet.md.'
}
if (-not $PSCmdlet.ShouldProcess("$Org / $Sprite", 'Wake the existing Sprite and read only demo-xlnet.md via the Box connector. This consumes Sprite quota')) {
    return
}
$fly = (Get-Command fly.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $fly) {
    $fly = Join-Path $HOME '.fly\bin\fly.exe'
    if (-not (Test-Path -LiteralPath $fly -PathType Leaf)) { throw 'Fly CLI is not installed.' }
}
$program = Get-Content -LiteralPath $probe -Raw -Encoding UTF8
$program | & $fly sprites exec -o $Org -s $Sprite --no-port-forward --stdin --timeout 30s -- python3 -IB - $FileId
if ($LASTEXITCODE) { throw 'Read probe did not pass. Check connector, policy and dummy file ID.' }
