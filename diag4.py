import json, os, glob, subprocess
print('=== w50 build evidence ===')
for p in glob.glob('G:/hyperporn/pipeline/out/builds/1.15x_bpm140_w50/*'):
    print(os.path.getsize(p)//2**20, 'MB', p)
try:
    rec = json.load(open('G:/hyperporn/pipeline/out/builds/1.15x_bpm140_w50/build.recipe.json'))
    print('recipe:', json.dumps(rec)[:300])
except Exception as e: print('recipe ERR', e)
print('=== all builds dirs ===')
for p in glob.glob('G:/hyperporn/pipeline/out/builds/*'):
    sz = sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(p) for f in fs)
    print(sz//2**30, 'GB', os.path.basename(p))
print('=== queue status (upscale_max) ===')
for lp in glob.glob('G:/hyperporn/pipeline/out/*.log') + glob.glob('G:/hyperporn/*.log') + glob.glob('G:/hyperporn/pipeline/*upscale*') + glob.glob('G:/hyperporn/*upscale*'):
    try:
        st = os.stat(lp)
        print(st.st_size//1024, 'KB', lp, 'mtime', __import__('time').strftime('%m-%d %H:%M', __import__('time').localtime(st.st_mtime)))
    except Exception as e: print(lp, 'ERR', e)
print('=== dist_2gb parents (who relaunched?) ===')
r = subprocess.run(['powershell','-ExecutionPolicy','Bypass','-File','C:/Users/hyper/workspace/procs2.ps1'], capture_output=True, text=True, timeout=60)
print(r.stdout[-2500:])