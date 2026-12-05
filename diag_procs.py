import subprocess, json
r = subprocess.run(['powershell','-Command',
  "Get-CimInstance Win32_Process -Filter \"Name='python.exe' or Name='ffmpeg.exe' or Name='ffprobe.exe' or Name='nohup.exe'\" | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json"],
  capture_output=True, text=True, timeout=60)
data = json.loads(r.stdout or '[]')
if isinstance(data, dict): data = [data]
for d in data:
    cmd = (d.get('CommandLine') or '')[:110]
    print('PROC', d['ProcessId'], '<-', d['ParentProcessId'], d['Name'], '|', cmd)