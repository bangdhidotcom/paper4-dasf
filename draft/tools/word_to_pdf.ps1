param([string]$Doc, [string]$Pdf)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.AutomationSecurity = 3
try {
  $d = $word.Documents.Open($Doc, $false, $true)
  $d.ExportAsFixedFormat($Pdf, 17)
  $d.Close($false)
} finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
Write-Output "PDF: $Pdf"
