import subprocess,glob
t=set(map(chr,range(32,127)))|set('·…—–“”‘’「」『』《》〈〉①②③④⑤㉠㉡㉢○●◎□■△▲▽▼◇◆☆★→←↑↓×÷±≤≥²³°½♪♬「」%℃￦–•')
for hi in range(0xb0,0xc9):
    for lo in range(0xa1,0xff):
        try: t.add(bytes([hi,lo]).decode('euc-kr'))
        except: pass
for f in glob.glob('/home/claude/game/src/data/*')+glob.glob('/home/claude/game/src/**/*.ts',recursive=True): t|=set(open(f,encoding='utf8').read())
t=''.join(sorted(c for c in t if ord(c)>=32)); open('/tmp/f/t.txt','w',encoding='utf8').write(t); print(len(t))
for s,o in(('GowunBatang-Regular','gowun'),('GowunBatang-Bold','gowun-bold'),('SongMyung-Regular','songmyung'),('Galmuri11-Bold','galmuri')): subprocess.check_call(['pyftsubset',f'/tmp/f/{s}.ttf','--text-file=/tmp/f/t.txt','--flavor=woff2',f'--output-file=/home/claude/game/src/assets/fonts/{o}.woff2','--layout-features=*'])
