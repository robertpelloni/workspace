import glob, time, subprocess
def n(): return len(glob.glob('G:/hyperporn/pipeline/out/atoms/1.15x_bpm140_w100e2/*/*.mp4'))
a = n(); print('w100e2 atoms t0:', a)
time.sleep(75)
b = n(); print('w100e2 atoms t+75s:', b, '| delta:', b - a)
r = subprocess.run(['powershell','-ExecutionPolicy','Bypass','-File','C:/Users/hyper/workspace/procs.ps1'], capture_output=True, text=True, timeout=60)
print(r.stdout)
if r.stderr: print('PS-ERR:', r.stderr[:300])