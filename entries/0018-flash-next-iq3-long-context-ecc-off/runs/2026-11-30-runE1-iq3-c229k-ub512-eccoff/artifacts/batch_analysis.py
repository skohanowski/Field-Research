import re,sys,statistics as st
log=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3]); task=sys.argv[4]
pts=[]
for i,l in enumerate(open(log,errors='replace'),1):
    if i<=a or i>b: continue
    m=re.search(r'task (\d+) \| prompt processing, n_tokens =\s*(\d+), progress = [\d.]+, t =\s*([\d.]+) s',l)
    if m and m.group(1)==task: pts.append((int(m.group(2)),float(m.group(3))))
pts=sorted(set(pts))
print("task",task,"points",len(pts),"last",pts[-1])
# time at positions every 4096 via interpolation
def t_at(n):
    for (n0,t0),(n1,t1) in zip(pts,pts[1:]):
        if n0<=n<=n1: return t0+(t1-t0)*(n-n0)/(n1-n0)
rows=[]
n=4096
while n<=pts[-1][0]:
    ta,tb=t_at(n-4096),t_at(n)
    if ta is None and n-4096<pts[0][0]: ta=0.0 if pts[0][0]<=4096 else None
    if ta is not None and tb is not None: rows.append((n,tb-ta))
    n+=4096
print("max batch",max(rows,key=lambda r:r[1]),"median %.2f n %d"%(st.median(r[1] for r in rows),len(rows)))
print("pos median max (batches ending in 25k bins)")
for lo in range(0,200000,25000):
    r=[x[1] for x in rows if lo<x[0]<=lo+25000]
    if r: print("%d-%dk n=%d med=%.2f max=%.2f"%(lo//1000,(lo+25000)//1000,len(r),st.median(r),max(r)))
print("top5",sorted(rows,key=lambda r:-r[1])[:5])
