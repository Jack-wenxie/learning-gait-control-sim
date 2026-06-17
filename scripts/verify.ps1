param(
    [switch]$ExpectBadInputFail
)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
if ($env:LGCS_PYTHON) {
    $Python = $env:LGCS_PYTHON
} else {
    $Python = $null
    foreach ($Candidate in @("python3", "python")) {
        $Command = Get-Command $Candidate -ErrorAction SilentlyContinue
        if ($Command) {
            $Python = $Command.Source
            break
        }
    }
}
if (-not $Python) {
    throw "Python not found. Set LGCS_PYTHON or add python to PATH."
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = (Join-Path $RepoRoot "src")

$ArgsList = @("-m", "lgcs.verify", "--repo-root", $RepoRoot)
if ($ExpectBadInputFail) {
    $ArgsList += "--expect-bad-input-fail"
}

& $Python @ArgsList
exit $LASTEXITCODE

