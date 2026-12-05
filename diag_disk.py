import shutil, glob, os
for d in ['G:/', 'C:/', 'M:/', 'G:/hyperporn', 'G:/hyperporn/pipeline/out']:
    try:
        t, u, f = shutil.disk_usage(d)
        print(f'{d}  total={t//2**30}GB  used={u//2**30}GB  FREE={f//2**30}GB')
    except Exception as e:
        print(d, 'ERR', e)
print('--- biggest dirs under pipeline/out ---')
for p in glob.glob('G:/hyperporn/pipeline/out/*'):
    if os.path.isdir(p):
        sz = sum(os.path.getsize(os.path.join(r, fn)) for r, _, fns in os.walk(p) for fn in fns)
        print(f'{sz//2**30}GB  {p}')
print('--- dist ---')
for p in glob.glob('G:/hyperporn/dist/*'):
    print(os.path.getsize(p)//2**20, 'MB', p)
print('--- builds ---')
for p in glob.glob('G:/hyperporn/pipeline/builds/*/build.mp4') + glob.glob('G:/hyperporn/pipeline/out/builds/*/build.mp4'):
    print(os.path.getsize(p)//2**30, 'GB', p)