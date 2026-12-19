# Phương án dự phòng: chạy crawler trên máy cá nhân rồi đẩy dữ liệu lên GitHub.
# Đặt lịch bằng Windows Task Scheduler (xem hướng dẫn), mỗi ngày lúc 22:00.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# dùng python trong .venv nếu có
$py = Join-Path $root 'crawler\.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { $py = 'python' }

Push-Location (Join-Path $root 'crawler')
& $py -X utf8 -m src.main        # lỗi một game không làm dừng script
Pop-Location

git add data
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
  git commit -m ("chore(data): cập nhật kết quả " + (Get-Date -Format 'yyyy-MM-dd'))
  git pull --rebase origin main
  git push origin main
} else {
  Write-Output 'Không có kỳ mới.'
}
