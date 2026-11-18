# Run as: python3 -I align_ticks.py RUN_DIR  (RUN_DIR holds launch_epoch.txt, server.log and sampler.log of one run)
# usage: python3 -I align_ticks.py ARM_DIR  -- stall ends (main-thread log gaps >15 s) vs monitor_c3.sh sampler ticks. Pure reads.
import re,sys,datetime as dt,statistics,collections
D=sys.argv[1]
le=float(open(D+'/launch_epoch.txt').read().split()[0])
L=open(D+'/server.log',errors='replace').read().split('\n')
def ts(l):
    m=re.match(r'(\d+)\.(\d+)\.(\d+)\.(\d+) ',l)
    if not m: return None
    a,b,c,d=map(int,m.groups()); return a*60+b+c/1000+d/1e6
day=dt.datetime(2026,11,9,tzinfo=dt.timezone.utc).timestamp()
S=[]
for l in open(D+'/sampler.log'):
    if l.startswith('t='):
        h,m,s=map(int,l.split()[0][2:].split(':')); S.append(day+h*3600+m*60+s)
G=[];prev=None
for i,l in enumerate(L):
    t=ts(l)
    if t is None: continue
    # skip HTTP-thread lines (srv server_strea / stop: cancel): they log while the main loop is still stalled
    if prev and t-prev>15 and i>300 and 'srv  ' not in l[15:25]: G.append((t,t-prev,i+1))
    prev=t
def hits(T,off,g): return sum(min(abs(le+off+t-s) for s in T)<1.0 for t,_,_ in g)
print('stall ends (gap>15s, main-thread line):',len(G))
r=[le+t-min(S,key=lambda s:abs(le+t-s)) for t,_,_ in G]
print('residual stall_end - sampler t= stamp (s): median %.2f p10 %.2f p90 %.2f; |r|<1.5s: %d'%(statistics.median(r),sorted(r)[len(r)//10],sorted(r)[9*len(r)//10],sum(abs(x)<1.5 for x in r)))
per=(S[-1]-S[0])/(len(S)-1)
for p in (30.0,per,30.3):
    P=[S[0]+k*p for k in range(len(S))]
    print('synthetic grid period %.3f: best hits %s'%(p,max((hits(P,o/10,G),o/10) for o in range(-300,300))))
h=[g for g in G if g[0]<90*60],[g for g in G if g[0]>=90*60]
for n,g in zip(('first half','second half'),h): print(n,len(g),'best (hits,offset)',max((hits(S,o/20,g),o/20) for o in range(-300,300)))
print('gap / 30.14 s rounded:',sorted(collections.Counter(round(g/30.14) for _,g,_ in G).items()))
