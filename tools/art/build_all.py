import subprocess,sys
for m in('chars','portraits','enemies','env'): print(m); subprocess.check_call([sys.executable,f'tools/art/{m}.py'])
