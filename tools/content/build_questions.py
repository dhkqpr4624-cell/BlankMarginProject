"""Compile the pipe-delimited question sources into one validated JSON database. Numeric answers are re-computed from their check expression."""
import json,math,sys,os,collections
S=[('math','수학'),('korean','국어'),('science','과학'),('social','사회'),('english','영어'),('practical','실과'),('logic','논리')]
out=[]; err=[]; T={'mc','num','tf','order','match','short'}
for s,_ in S:
    for ln,l in enumerate(open(f'tools/content/{s}.txt',encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l: continue
        f=(l.split('|')+['']*3)[:13]; g,unit,obj,d,t,q,ch,a,ex,hint,tags,chk,img=f; id=f'{s[:3]}-{ln:03d}'; w=f'{id} {q[:20]}'
        if t not in T: err.append(w+' type '+t)
        c=[x for x in ch.split(';') if x]; r=dict(id=id,subject=s,grade=int(g),unit=unit,objective=obj,difficulty=int(d),type=t,question=q,explanation=ex,hint=hint,tags=tags.split(),gameplay='insight')
        if t=='mc':
            if len(c)!=4 or len(set(c))!=4: err.append(w+f' choices {len(c)}')
            r['choices']=c; r['answer']=c[0]
        elif t=='tf': r['choices']=['O','X']; r['answer']=a; a in('O','X') or err.append(w+' tf')
        elif t=='order': r['choices']=c; r['answer']=c; len(c)>=4 or err.append(w+' order')
        elif t=='match': r['pairs']=[x.split('=') for x in c]; r['answer']=r['pairs']; (len(c)==4 and all(len(p)==2 for p in r['pairs'])) or err.append(w+' match')
        elif t=='num': r['answer']=float(a) if '.' in a else int(a)
        else: r['answer']=a.split('/')
        if chk:
            v=eval(chk,{'math':math}); tgt=float(r['answer']) if t=='num' else None
            if tgt is None:
                try: tgt=float(r['answer'])
                except ValueError: tgt=v
            abs(v-tgt)<1e-6 or err.append(w+f' check {v} != {tgt}')
        if img: r['diagram']=img
        if not(ex and hint and q and unit): err.append(w+' missing field')
        out.append(r)
assert not err,'\n'.join(err)
qs=[o['question'] for o in out]; assert len(set(qs))==len(qs)
json.dump(dict(version=1,note='일반적인 초등 5~6학년 수준에 맞추어 만든 문항입니다. 단원 이름은 찾기 쉽게 붙인 것이며, 국가 교육과정 성취기준과의 공식 연계를 검증한 것이 아닙니다.',questions=out),open('src/data/questions.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(out),collections.Counter(o['subject'] for o in out),collections.Counter(o['type'] for o in out),collections.Counter(o['grade'] for o in out))
