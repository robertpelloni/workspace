Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|ffmpeg|ffprobe|nohup' } |
  Select-Object ProcessId,ParentProcessId,Name,@{N='Cmd';E={if($_.CommandLine){$_.CommandLine.Substring(0,[Math]::Min(110,$_.CommandLine.Length))}}} |
  Format-Table -AutoSize | Out-String -Width 160