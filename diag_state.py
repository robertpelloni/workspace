import glob, subprocess, json
base = 'G:/hyperporn/pipeline/out/atoms/'
for s in ['1.15x_bpm140_w100','1.15x_bpm140_w100e2','1.15x_bpm140_w75']:
    n = len(glob.glob(base + s + '/*/*.mp4'))
    print(s, n)
r = subprocess.run(['powershell','-Command',
  "Get-CimInstance Win32_Process -Filter \"Name='python.exe' or Name='ffmpeg.exe' or Name='ffprobe.exe'\" | Select-Object ProcessId,ParentProcessId,Name | ConvertTo-Json"],
  capture_output=True, text=True, timeout=60)
data = json.loads(r.stdout or '[]')
if isinstance(data, dict): data = [data]
for d in data:
    print('PROC', d['ProcessId'], d['ParentProcessId'], d['Name'])