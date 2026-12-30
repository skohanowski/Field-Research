import re,sys
n=0;d=0;first=None;last=None
for l in open(sys.argv[1],errors='replace'):
    if 'hix2-kvtrace' not in l or ' | r0 ' not in l: continue
    p=l.split(' | r')
    if len(p)<3: continue
    f=lambda s:(re.search(r'free_l0=(\d+)',s).group(1),re.search(r'free_gmin=(\d+)',s).group(1),re.search(r'radix_blocks=(\d+)',s).group(1))
    a,b=f(p[1]),f(p[2]); n+=1
    if a!=b:
        d+=1
        if not first: first=l[:400]
    last=l
print('trace lines',n,'diverged',d); print('FIRST:',first); 
