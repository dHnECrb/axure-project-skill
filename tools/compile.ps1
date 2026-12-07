# 编译 RP/1 源码 -> Axure 原生 .rp (同时输出各页与各状态的渲染图)
# 用法: powershell -ExecutionPolicy Bypass -File tools\compile.ps1 -Spec <spec.rp1> -OutDir <outdir>
param(
  [Parameter(Mandatory=$true)][string]$Spec,
  [Parameter(Mandatory=$true)][string]$OutDir,
  [string]$Rp = "",
  [string]$Repo = "",
  [string]$Node = "",
  [string]$Python = ""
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
if (-not $Python) { $Python = Resolve-Python }
if (-not $Rp) { $Rp = Join-Path $OutDir ((Get-Item $Spec).BaseName + ".rp") }

if (-not (Test-Path $Spec)) { throw "找不到源码: $Spec" }
if (-not (Test-Path (Join-Path $Repo "scripts\proto.mjs"))) {
  throw "找不到编译链, 请先运行 tools\bootstrap.ps1"
}

# 找一个 node: 优先指定, 否则借 Electron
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
$env:ZEE_PYTHON = $Python
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Write-Host "编译中..." -ForegroundColor Cyan
Write-Host "  spec : $Spec"
Write-Host "  out  : $OutDir"
Write-Host "  rp   : $Rp"

$log = Join-Path $OutDir "compile.log"
Push-Location $Repo
try {
  # 编译输出很长, 写日志文件; 只把关键行回显到控制台
  & $nodeExe scripts/proto.mjs generate --spec $Spec --out-dir $OutDir --out-rp $Rp *>&1 | Out-File -Encoding utf8 $log
  $code = $LASTEXITCODE
} finally {
  Pop-Location
}

if (Test-Path $log) {
  Select-String -Path $log -Pattern '"ok"|"structural_ok"|"aesthetic_ok"|"pageCount"|Error:' | Select-Object -First 8 | ForEach-Object { Write-Host ("  " + $_.Line.Trim()) }
}
if ($code -ne 0) {
  Write-Error "编译失败 (exit $code), 完整日志: $log"
  exit $code
}
if (Test-Path $Rp) {
  $len = [math]::Round((Get-Item $Rp).Length / 1KB, 1)
  Write-Host "编译完成: $Rp ($len KB)" -ForegroundColor Green
} else {
  Write-Error "编译结束但未生成 .rp"
  exit 1
}
