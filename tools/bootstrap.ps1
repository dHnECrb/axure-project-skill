# 一键搭建生成环境: 项目内 venv + Python 依赖 + 编译链 zee-rp + Node 运行时探测
# 用法: powershell -ExecutionPolicy Bypass -File tools\bootstrap.ps1
param(
  [string]$Python = "python",
  [string]$RepoUrl = "https://github.com/LilZeeCN/zee-rp/archive/refs/heads/main.zip"
)

$ErrorActionPreference = "Stop"
$toolsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvDir = Join-Path $toolsDir "venv"
$repoDir = Join-Path $toolsDir "zee-rp-main"

Write-Host "== 1/5 Python 环境 ==" -ForegroundColor Cyan
& $Python --version
$pyExe = Join-Path $venvDir "Scripts\python.exe"
if (-not (Test-Path $pyExe)) {
    Write-Host "创建 venv: $venvDir"
    & $Python -m venv $venvDir
}
& $pyExe -m pip install --upgrade pip --quiet
& $pyExe -m pip install --quiet Pillow numpy scipy jsonschema
Write-Host "依赖就绪: $pyExe"

Write-Host "== 2/5 编译链 zee-rp ==" -ForegroundColor Cyan
if (Test-Path (Join-Path $repoDir "scripts\proto.mjs")) {
    Write-Host "已存在: $repoDir"
} else {
    $zip = Join-Path $toolsDir "zee-rp.zip"
    Write-Host "下载 $RepoUrl"
    Invoke-WebRequest -Uri $RepoUrl -OutFile $zip -UseBasicParsing
    $tmp = Join-Path $toolsDir "_zee_tmp"
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    $inner = Get-ChildItem $tmp -Directory | Select-Object -First 1
    Move-Item $inner.FullName $repoDir
    Remove-Item $tmp -Recurse -Force
    Remove-Item $zip -Force
    Write-Host "已安装到: $repoDir"
}

Write-Host "== 3/5 Node 运行时 ==" -ForegroundColor Cyan
$nodeExe = $null
$local = $env:LOCALAPPDATA
$cands = @(
  (Join-Path $local "Programs\MiniMax Code\MiniMax Code.exe"),
  (Join-Path $local "Programs\Microsoft VS Code\Code.exe"),
  (Join-Path $local "Programs\cursor\Cursor.exe")
)
foreach ($c in $cands) {
  if (Test-Path $c) {
    $env:ELECTRON_RUN_AS_NODE = "1"
    $ver = & $c --version 2>$null
    if ($ver) { $nodeExe = $c; Write-Host "可用: $c  ->  $ver"; break }
  }
}
if (-not $nodeExe) {
  $cmd = Get-Command node -ErrorAction SilentlyContinue
  if ($cmd) { $nodeExe = $cmd.Source; Write-Host "可用: $nodeExe" }
}
if (-not $nodeExe) { Write-Warning "未找到 Node 运行时, 编译将不可用" }

Write-Host "== 4/5 自检 ==" -ForegroundColor Cyan
& $pyExe (Join-Path $toolsDir "env_probe.py") --repo $repoDir --venv $venvDir

Write-Host "== 5/5 完成 ==" -ForegroundColor Cyan
Write-Host "编译命令模板:"
Write-Host ("  " + [char]36 + "env:ELECTRON_RUN_AS_NODE=1; " + [char]36 + "env:ZEE_PYTHON=" + $pyExe)
Write-Host ("  Set-Location " + $repoDir)
Write-Host "  <node.exe> scripts/proto.mjs generate --spec <spec.rp1> --out-dir <out> --out-rp <out\name.rp>"
