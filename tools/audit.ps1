# 结构审计: 解析完整性 / 悬空引用 / 重名 / 可达性, 一条命令跑完
# 用法: powershell -ExecutionPolicy Bypass -File tools\audit.ps1 -Rp <工程.rp>
param(
  [Parameter(Mandatory=$true)][string]$Rp,
  [string]$Repo = "",
  [string]$Node = "",
  [string]$Out = ""
)

$ErrorActionPreference = "Stop"
$toolsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
function Test-PythonCmd {
    # 探测命令是否真的是可用的 python (PATH 上的 python 可能是 Microsoft Store 占位程序)
    try {
        $prev = $ErrorActionPreference
        $ErrorActionPreference = "SilentlyContinue"
        & $args[0] -c "import sys" 2>$null | Out-Null
        $ok = ($LASTEXITCODE -eq 0)
        $ErrorActionPreference = $prev
        return $ok
    } catch {
        return $false
    }
}

function Resolve-Python {
    $c = Join-Path $toolsDir "venv\Scripts\python.exe"
    if (Test-Path $c) { return $c }
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $prev = $ErrorActionPreference
            $ErrorActionPreference = "SilentlyContinue"
            & $py.Source -3 -c "import sys" 2>$null | Out-Null
            $ok = ($LASTEXITCODE -eq 0)
            $ErrorActionPreference = $prev
            if ($ok) { return $py.Source }
        } catch { }
    }
    $p = Get-Command python -ErrorAction SilentlyContinue
    if ($p) {
        if (Test-PythonCmd $p.Source) { return $p.Source }
    }
    $local = $env:LOCALAPPDATA
    $roots = @((Join-Path $local "Programs\Python"), "C:\Python313", "C:\Python312", "C:\Python311")
    foreach ($r in $roots) {
        if (Test-Path $r) {
            $hit = Get-ChildItem $r -Directory -ErrorAction SilentlyContinue |
                   Sort-Object Name -Descending |
                   ForEach-Object { Join-Path $_.FullName "python.exe" } |
                   Where-Object { Test-Path $_ } |
                   Select-Object -First 1
            if ($hit) { return $hit }
        }
    }
    throw "找不到可用的 Python, 请运行 tools\bootstrap.ps1"
}

if (-not $Repo) { $Repo = Join-Path $toolsDir "zee-rp-main" }
if (-not $Out) { $Out = Join-Path (Split-Path -Parent $Rp) "read.json" }

$nodeExe = $Node
if (-not $nodeExe) {
  $cmd = Get-Command node -ErrorAction SilentlyContinue
  if ($cmd) { $nodeExe = $cmd.Source }
}
if (-not $nodeExe) {
  $local = $env:LOCALAPPDATA
  $cands = @(
    (Join-Path $local "Programs\MiniMax Code\MiniMax Code.exe"),
    (Join-Path $local "Programs\Microsoft VS Code\Code.exe"),
    (Join-Path $local "Programs\cursor\Cursor.exe")
  )
  foreach ($c in $cands) { if (Test-Path $c) { $nodeExe = $c; break } }
}
if (-not $nodeExe) { throw "找不到 node 运行时" }

$env:ELECTRON_RUN_AS_NODE = "1"
Push-Location $Repo
try {
  & $nodeExe scripts/rp-read.mjs $Rp --json | Out-File -Encoding utf8 $Out
  $code = $LASTEXITCODE
} finally {
  Pop-Location
}
if ($code -ne 0) { Write-Error "rp-read 失败 (exit $code)"; exit $code }

$py = Resolve-Python

Write-Host "---- 工程摘要 ----" -ForegroundColor Cyan
& $py (Join-Path $toolsDir "inspect_rp.py") $Out
Write-Host "---- 可达性 ----" -ForegroundColor Cyan
& $py (Join-Path $toolsDir "verify_reachability.py") $Out
Write-Host "---- 命名体检 ----" -ForegroundColor Cyan
& $py (Join-Path $toolsDir "lint_names.py") $Out
Write-Host "JSON: $Out"
