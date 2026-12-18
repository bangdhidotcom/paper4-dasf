$ErrorActionPreference = 'Stop'
$docPath = 'E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx'
$pdfPath = 'E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $d = $word.Documents.Open($docPath)
  # Perbarui semua field (TOC, PAGE, PAGEREF) sebelum simpan/ekspor
  foreach ($toc in $d.TablesOfContents) { $toc.Update() | Out-Null }
  # Daftar Gambar = field terpisah (TOC \c "Caption") — wajib di-update juga
  foreach ($tf in $d.TablesOfFigures) { $tf.Update() | Out-Null }
  $d.Fields.Update() | Out-Null
  # Entri daftar memakai field PAGEREF (wdFieldPageRef = 37).
  # Paksa TNR 12 dan rata kiri di Word agar tidak ditimpa saat Save().
  # Daftar isi bertingkat, entri level lebih dalam lebih menjorok ke dalam.
  $tocSeen = @{}
  foreach ($nm in @('TOC 1','TOC 2','TOC 3','TOC1','TOC2','TOC3')) {
    if ($nm -notmatch '(\d+)$') { continue }
    $level = [int]$Matches[1]
    try {
      $st = $d.Styles.Item($nm)
      if ($tocSeen.ContainsKey($st.NameLocal)) { continue }
      $tocSeen[$st.NameLocal] = $true
      $st.Font.Name = 'Times New Roman'
      $st.Font.Size = 12
      $st.ParagraphFormat.LeftIndent = 17 * ($level - 1)
      $st.ParagraphFormat.FirstLineIndent = 0
      $st.ParagraphFormat.Alignment = 0
    } catch { }
  }
  # Batasi pemeriksaan pada Rentang daftar saja sehingga cepat.
  $fixed = 0
  $inDaftar = $false
  foreach ($p in $d.Paragraphs) {
    $txt = $p.Range.Text.Trim()
    $styleName = [string]$p.Style.NameLocal
    # Entri field TOC bukan daftar manual dan tidak boleh diubah indentasinya.
    if ($styleName -like 'TOC*') { continue }
    if ($txt -like 'DAFTAR GAMBAR*') { $inDaftar = $true }
    if (($txt -eq 'BAB I PENDAHULUAN') -and ($p.Style.NameLocal -like 'Heading 1*')) { break }
    if (-not $inDaftar) { continue }
    $p.Range.Font.Name = 'Times New Roman'
    $p.Range.Font.Size = 12
    $p.Format.LeftIndent = 0
    $p.Format.FirstLineIndent = 0
    # Judul daftar tertentu diminta rata tengah; entri dan DAFTAR ISI tetap kiri.
    if (@('DAFTAR GAMBAR', 'DAFTAR TABEL', 'DAFTAR RUMUS') -contains $txt) {
      $p.Alignment = 1
    } else {
      $p.Alignment = 0
    }
    $fixed++
  }
  Write-Output "DAFTAR_FIXED=$fixed"
  # Word COM dapat menimpa ukuran huruf dari XML, jadi paksa semua sel tabel 12 pt.
  $tblFixed = 0
  foreach ($t in $d.Tables) {
    $t.Range.Font.Name = 'Times New Roman'
    $t.Range.Font.Size = 12
    $tblFixed++
  }
  Write-Output "TABLE_FONTS_FIXED=$tblFixed"
  $d.Repaginate()
  $d.Save()
  $d.ExportAsFixedFormat($pdfPath, 17)
  $pages = $d.ComputeStatistics(2)
  Write-Output "PAGES=$pages"
  Write-Output "TOC=$($d.TablesOfContents.Count)"
  $d.Close($false)
} finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
Write-Output "PDF=$pdfPath"
