# Crawl ket qua moi tren may ca nhan roi day du lieu len GitHub.
# (GitHub Actions bi Vietlott chan IP nen crawl phai chay o day.)
# Sau khi push, workflow "update-and-deploy" tu build va deploy lai web.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# dung python trong .venv neu co
$py = Join-Path $root 'crawler\.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { $py = 'python' }

Push-Location (Join-Path $root 'crawler')
& $py -X utf8 -m src.main        # loi o mot game khong lam dung script
$crawlExit = $LASTEXITCODE
Pop-Location

git add data
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
  git commit -m ("chore(data): update results " + (Get-Date -Format 'yyyy-MM-dd'))
  git pull --rebase origin main
  git push origin main
} else {
  Write-Output 'No new draws.'
}
exit $crawlExit
