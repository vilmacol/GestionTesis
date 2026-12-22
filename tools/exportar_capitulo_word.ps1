$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$taskInput = Join-Path $taskRoot 'documentacion/Capitulo_6_Gestion_Tesis/Capitulo_6_Gestion_Tesis.docx'
$taskOutput = Join-Path $taskRoot 'tmp/tesis_modelo/Capitulo_6_Render_Word.pdf'
$taskWord = $null
$taskDocument = $null
try {
    $taskWord = New-Object -ComObject Word.Application
    $taskWord.Visible = $false
    $taskWord.DisplayAlerts = 0
    $taskWord.AutomationSecurity = 3
    $taskDocument = $taskWord.Documents.Open($taskInput, $false, $true)
    $taskDocument.Repaginate()
    $taskPageCount = $taskDocument.ComputeStatistics(2)
    Write-Output ('WORD_PAGES=' + $taskPageCount)
    $taskDocument.ExportAsFixedFormat($taskOutput, 17)
    Write-Output ('WORD_PDF=' + $taskOutput)
} finally {
    if ($null -ne $taskDocument) { $taskDocument.Close(0) }
    if ($null -ne $taskWord) { $taskWord.Quit() }
}
