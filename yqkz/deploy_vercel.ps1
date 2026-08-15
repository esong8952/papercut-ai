# ================================================================
# 细纹刻纸主站 → Vercel 一键部署（circle14/circle 项目）
#
# 为什么需要这个脚本：
#   vercel deploy 按「部署目录里的 .vercel」认项目；deploy/ 每次解包重建，
#   链接丢失后会按目录名自动匹配，曾两次误连到青山湖的 circle14/deploy。
#   此脚本保底把链接钉死在 circle 项目上，再部署。
#
# 用法：先跑 python make_deploy.py 出最新 deploy.zip，再跑本脚本。
# ================================================================
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$zip    = Join-Path $PSScriptRoot "deploy.zip"
$deploy = Join-Path $PSScriptRoot "deploy"
$stash  = Join-Path $env:TEMP "yqkz-vercel-link"

if (-not (Test-Path $zip)) { throw "没有 deploy.zip，请先跑 python make_deploy.py" }

# 一、保住既有项目链接；没有就重建
if (Test-Path (Join-Path $deploy ".vercel")) {
    Remove-Item $stash -Recurse -Force -ErrorAction SilentlyContinue
    Copy-Item (Join-Path $deploy ".vercel") $stash -Recurse
}

Remove-Item $deploy -Recurse -Force -ErrorAction SilentlyContinue
Expand-Archive -Path $zip -DestinationPath $deploy

if (Test-Path $stash) {
    Copy-Item $stash (Join-Path $deploy ".vercel") -Recurse
} else {
    Push-Location $deploy
    vercel link --project circle --yes
    Pop-Location
}

# 二、vercel link 会顺手生成 .env.local，静态站不该上传它
Remove-Item (Join-Path $deploy ".env.local") -Force -ErrorAction SilentlyContinue

# 三、部署到生产（固定 URL 的 alias 自动指向新内容）
Push-Location $deploy
vercel deploy --prod --yes
Pop-Location

Write-Host ""
Write-Host "完成。固定地址见 Vercel 控制台 circle 项目的 Production 域名。"
