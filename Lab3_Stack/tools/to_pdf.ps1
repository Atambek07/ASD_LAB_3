# Convert DOCX to PDF via Word COM. ASCII-only to avoid PS 5.1 encoding issues.
$ErrorActionPreference = 'Stop'
$src = (Get-ChildItem -Filter '*_v2.docx' | Select-Object -First 1).FullName
$pdf = [System.IO.Path]::ChangeExtension($src, '.pdf')
if (Test-Path $pdf) { Remove-Item $pdf -Force }

$word = New-Object -ComObject Word.Application
$prevDocs = 0
try { $prevDocs = $word.Documents.Count } catch { }
Write-Output ("Word docs before: " + $prevDocs)

$doc = $null
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($src, $false, $true, $false)
    try {
        $doc.ExportAsFixedFormat($pdf, 17)
    } catch {
        Write-Output ("ExportAsFixedFormat failed: " + $_.Exception.Message)
        $doc.SaveAs2($pdf, 17)
    }
    $deadline = (Get-Date).AddSeconds(40)
    while (-not (Test-Path $pdf) -and (Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 500
    }
    Write-Output ("exists after export: " + (Test-Path $pdf))
}
finally {
    if ($doc -ne $null) { $doc.Close(0) }
    if ($prevDocs -eq 0) { $word.Quit() } else { try { $word.Visible = $true } catch { } }
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
Start-Sleep -Seconds 1
if (Test-Path $pdf) { Write-Output ("size: " + (Get-Item $pdf).Length) } else { Write-Output 'PDF NOT CREATED' }
