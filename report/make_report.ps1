# Rebuilds the Word report from the latest results and exports it to PDF with Microsoft Word.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File make_report.ps1
$d = $PSScriptRoot
& "$d\..\.venv\Scripts\python.exe" "$d\build_report.py"
if ($LASTEXITCODE -ne 0) { throw "build_report.py failed" }
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$doc = $w.Documents.Open("$d\CassavaScan_Final_Report.docx")
# fill in the table of contents and page numbers, then save so the .docx shows them too
foreach ($t in $doc.TablesOfContents) { $t.Update() }
$doc.Fields.Update() | Out-Null
foreach ($t in $doc.TablesOfContents) { $t.Update() }
$doc.Save()
$doc.ExportAsFixedFormat("$d\CassavaScan_Final_Report.pdf", 17)
$doc.Close(0)
$w.Quit()
Write-Output "PDF written to $d\CassavaScan_Final_Report.pdf"
