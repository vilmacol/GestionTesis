$ErrorActionPreference='Stop'
$taskRoot=Split-Path -Parent $PSScriptRoot
$taskInput=Join-Path $taskRoot 'documentacion/Capitulo_6_Gestion_Tesis/Capitulo_6_Gestion_Tesis_Enfoque_Usuario.docx'
$taskOutput=Join-Path $taskRoot 'tmp/tesis_modelo/Casos_Usuario_revision.pdf'
$taskWord=[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
$taskPrevious=$taskWord.ActiveDocument
$taskDocument=$null
try {
    Write-Output ('Instancia existente: '+$taskPrevious.Name)
    $taskDocument=$taskWord.Documents.Open($taskInput,$false,$true)
    $taskDocument.Repaginate()
    Write-Output ('PAGES='+$taskDocument.ComputeStatistics(2))
    $taskDocument.ExportAsFixedFormat($taskOutput,17)
    Write-Output ('PDF='+$taskOutput)
} finally {
    if ($null -ne $taskDocument) {$taskDocument.Close(0)}
    if ($null -ne $taskPrevious) {$taskPrevious.Activate()}
}
