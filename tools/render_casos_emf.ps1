$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$taskRoot=Split-Path -Parent $PSScriptRoot
$taskInput=Join-Path $taskRoot 'documentacion/Capitulo_6_Gestion_Tesis/Capitulo_6_Gestion_Tesis_Enfoque_Usuario.docx'
$taskOutput=Join-Path $taskRoot 'tmp/tesis_modelo/render_usuario_word'
New-Item -ItemType Directory -Path $taskOutput -Force | Out-Null
$taskWord=$null
$taskDocument=$null
try {
    $taskWord=New-Object -ComObject Word.Application
    $taskWord.Visible=$false
    $taskWord.DisplayAlerts=0
    $taskWord.AutomationSecurity=3
    $taskDocument=$taskWord.Documents.Open($taskInput,$false,$true)
    $taskDocument.Repaginate()
    Write-Output ('PAGES='+$taskDocument.ComputeStatistics(2))
    $taskDocument.ActiveWindow.View.Type=3
    $taskPages=$taskDocument.ActiveWindow.Panes.Item(1).Pages
    for ($taskIndex=1; $taskIndex -le $taskPages.Count; $taskIndex++) {
        $taskBytes=$taskPages.Item($taskIndex).EnhMetaFileBits
        $taskMemory=New-Object System.IO.MemoryStream(,$taskBytes)
        $taskImage=[System.Drawing.Image]::FromStream($taskMemory)
        $taskBitmap=New-Object System.Drawing.Bitmap(1241,1754)
        $taskGraphics=[System.Drawing.Graphics]::FromImage($taskBitmap)
        $taskGraphics.Clear([System.Drawing.Color]::White)
        $taskGraphics.DrawImage($taskImage,0,0,1241,1754)
        $taskBitmap.Save((Join-Path $taskOutput ('page-{0:D3}.png' -f ($taskIndex+24))),[System.Drawing.Imaging.ImageFormat]::Png)
        $taskGraphics.Dispose();$taskBitmap.Dispose();$taskImage.Dispose();$taskMemory.Dispose()
        if (($taskIndex % 20) -eq 0) {Write-Output ('RENDERED='+$taskIndex)}
    }
} finally {
    if ($null -ne $taskDocument) {$taskDocument.Close(0)}
    if ($null -ne $taskWord) {$taskWord.Quit()}
}
