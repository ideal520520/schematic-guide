# 把本 skill 安装/更新到本机 DSH 的 skills 目录
# 用法: powershell -ExecutionPolicy Bypass -File install.ps1

$src = $PSScriptRoot
$dst = Join-Path $env:USERPROFILE ".dsh\skills\schematic-guide"

if (-not (Test-Path (Split-Path $dst))) {
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
}

Write-Host "源:  $src"
Write-Host "目标: $dst"

robocopy $src $dst /MIR /XD .git work tmp __pycache__ /XF *.pyc /NFL /NDL /NJH /NJS /NP | Out-Null

if ($LASTEXITCODE -ge 8) {
    Write-Host "同步失败，robocopy exit=$LASTEXITCODE" -ForegroundColor Red
    exit 1
}

Write-Host "完成。文件数: $((Get-ChildItem $dst -Recurse -File).Count)"
Write-Host "提示: 重启 DSH 后新版本才会生效。"
