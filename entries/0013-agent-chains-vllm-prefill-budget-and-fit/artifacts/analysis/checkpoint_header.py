#!/usr/bin/env python3
"""Sum the tensor sizes of a safetensors checkpoint directory by group, from the file headers only.

    python3 -I checkpoint_header.py <model-directory>

Reads the first 8 bytes and the JSON header of each model-*.safetensors file; no tensor data is read.
Python 3 standard library only.
"""
import json, struct, glob, sys, collections
D=sys.argv[1]
tot=collections.Counter(); per={}
for f in sorted(glob.glob(D+"/model-*.safetensors")):
    with open(f,"rb") as fh:
        n=struct.unpack("<Q",fh.read(8))[0]
        h=json.loads(fh.read(n))
    for k,v in h.items():
        if k=="__metadata__": continue
        s,e=v["data_offsets"]; sz=e-s
        per[k]=(v["dtype"],v["shape"],sz)
def grp(k):
    if "mtp" in k: return "mtp"
    if "embed_tokens" in k: return "embed_tokens"
    if "lm_head" in k: return "lm_head"
    if "visual" in k: return "visual"
    return "other"
g=collections.defaultdict(lambda:[0,collections.Counter()])
for k,(dt,sh,sz) in per.items():
    x=g[grp(k)]; x[0]+=sz; x[1][dt]+=sz
GiB=1024**3
total=sum(sz for _,_,sz in per.values())
print("total GiB %.3f tensors %d"%(total/GiB,len(per)))
for k,(sz,c) in sorted(g.items()):
    print(k,"%.3f GiB"%(sz/GiB),{a:round(b/GiB,3) for a,b in c.items()})
for k,(dt,sh,sz) in per.items():
    if grp(k) in("embed_tokens","lm_head") or ("mtp" in k and sz>200e6):
        print(k,dt,sh,"%.3f GiB"%(sz/GiB))
