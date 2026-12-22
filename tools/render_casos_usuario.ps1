$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$taskInput = Join-Path $taskRoot 'documentacion/Capitulo_6_Gestion_Tesis/Capitulo_6_Gestion_Tesis_Enfoque_Usuario.docx'
$taskOutput = Join-Path $taskRoot 'tmp/tesis_modelo/Casos_Usuario_revision.pdf'
$taskWord = $null
$taskDocument = $null
try {
    $taskWord = New-Object -ComObject Word.Application
    $taskWord.Visible = $false
    $taskWord.DisplayAlerts = 0
    $taskWord.AutomationSecurity = 3
    $taskWord.Options.UpdateFieldsAtPrint = $false
    $taskWord.Options.UpdateLinksAtPrint = $false
    $taskDocument = $taskWord.Documents.Open($taskInput, $false, $true)
    $taskDocument.Repaginate()
    Write-Output ('Páginas totales: ' + $taskDocument.ComputeStatistics(2))
    $taskDocument.ExportAsFixedFormat($taskOutput, 17, $false, 0, 0, 1, 179, 0, $false, $false, 0, $false, $true, $false)
    Write-Output $taskOutput
} finally {
    if ($null -ne $taskDocument) { $taskDocument.Close(0) }
    if ($null -ne $taskWord) { $taskWord.Quit() }
}
