# PowerShell-скрипт для безопасной чистки проекта
# Удаляет все файлы и папки из CLEANUP_CANDIDATES.txt

$cleanupFile = "CLEANUP_CANDIDATES.txt"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Get-Content "$root\$cleanupFile" | ForEach-Object {
    $line = $_.Trim()
    if ($line -eq "" -or $line.StartsWith("#")) { return }
    $target = Join-Path $root $line
    if (Test-Path $target) {
        if ((Get-Item $target).PSIsContainer) {
            Remove-Item $target -Recurse -Force -ErrorAction SilentlyContinue
            Write-Host "[DIR ] $line удалён"
        } else {
            Remove-Item $target -Force -ErrorAction SilentlyContinue
            Write-Host "[FILE] $line удалён"
        }
    } else {
        Write-Host "[MISS] $line не найден"
    }
}
Write-Host "\nЧистка завершена! Проверь проект."
