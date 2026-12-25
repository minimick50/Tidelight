# nk.py day:k:tough ... : sets how many come on those nights (k) and how tough they are; "-" leaves it as it is
import re,sys
p='/home/user/tidelight/scripts/game/nights.gd'; s=open(p).read()
for q in sys.argv[1:]:
    d,k,t=q.split(':'); l=re.search(r'\n\t%s: \{[^\n]*'%d,s).group(0); n=l
    if k!='-': n,c=re.subn(r'"k": [\d.]+','"k": %.2f'%float(k),n,count=1); assert c==1
    if t!='-':
        n=re.sub(r'(, )?"tough": [\d.]+','',n,count=1); n,c=re.subn(r'("k": [\d.]+)',r'\1, "tough": %.2f'%float(t),n,count=1); assert c==1
    s=s.replace(l,n,1); print(d,re.search(r'"k".{0,28}',n).group(0))
open(p,'w').write(s)
