$ErrorActionPreference='Stop'
$taskScripts=@('render_casos_usuario.ps1','render_casos_saveas.ps1','render_casos_word_abierto.ps1')
$taskProcesses=Get-CimInstance Win32_Process -Filter "Name='powershell.exe'"
foreach ($taskProcess in $taskProcesses) {
    if ($taskProcess.ProcessId -eq $PID) {continue}
    foreach ($taskScript in $taskScripts) {
        if ($taskProcess.CommandLine -match ('-File\s+tools[\\/]'+[regex]::Escape($taskScript)+'\s*$')) {
            Stop-Process -Id $taskProcess.ProcessId -ErrorAction SilentlyContinue
            Write-Output ('Cerrado proceso de exportación '+$taskProcess.ProcessId)
            break
        }
    }
}
# Estas instancias sin ventana se crearon exclusivamente durante esta revisión.
# La instancia del usuario, iniciada a las 13:38, queda fuera de la selección.
Get-Process WINWORD -ErrorAction SilentlyContinue | Where-Object {
    $_.StartTime.Date -eq [datetime]'2026-10-26' -and
    $_.StartTime.TimeOfDay -ge [timespan]'15:38:00' -and
    [string]::IsNullOrEmpty($_.MainWindowTitle)
} | ForEach-Object {
    Write-Output ('Cerrada instancia de revisión '+$_.Id)
    Stop-Process -Id $_.Id -ErrorAction SilentlyContinue
}
