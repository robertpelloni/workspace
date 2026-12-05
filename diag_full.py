import subprocess, json, glob
r = subprocess.run(['powershell','-Command',
  "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'python|ffmpeg|ffprobe|nohup' } | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json"],
  capture_output=True, text=True, timeout=60)
data = json.loads(r.stdout or '[]')
if isinstance(data, dict): data = [data]
for d in data:
    cmd = (d.get('CommandLine') or '')[:120]
    print('PROC', d['ProcessId'], '<-', d['ParentProcessId'], d['Name'], '|', cmd)
print('--- render_variants.log tail ---')
print(open('G:/hyperporn/pipeline/render_variants.log', encoding='utf-8', errors='replace').read()[-600:])
print('--- render_variants.err.log tail ---')
try: print(open('G:/hyperporn/pipeline/render_variants.err.log', encoding='utf-8', errors='replace').read()[-400:])
except Exception as e: print('none:', e)
print('--- dist dir ---')
for p in sorted(glob.glob('G:/hyperporn/pipeline/out/dist*/*.mp4') + glob.glob('G:/hyperporn/**/dist/*.mp4', recursive=True)):
    import os; print(os.path.getsize(p)//1024//1024, 'MB', p)
print('--- atoms ---')
for s in ['1.15x_bpm140_w100','1.15x_bpm140_w100e2','1.15x_bpm140_w75']:
    print(s, len(glob.glob('G:/hyperporn/pipeline/out/atoms/' + s + '/*/*.mp4')))