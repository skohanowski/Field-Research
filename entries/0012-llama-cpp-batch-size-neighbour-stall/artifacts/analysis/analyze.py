#!/usr/bin/env python3
"""Recompute the per-cell figures of this entry from the published raw client rows.

    python3 -I analyze.py <run>/artifacts/cells/<cell>/bench.jsonl [--vllm]

The cell name is read from the parent folder name. Prints one JSON object. Python 3 standard library only.
Medians are over the measured rows (warm cells: seeds 1 to 3; seed 0 is the primer). Ranges are minimum to maximum.
"""
import json, re, os, sys, statistics as st
import json, re, statistics as st, os

def jl(path): return [json.loads(l) for l in open(path)]
def r(x,n=2): return None if x is None else round(x,n)
def med(v): return st.median(v) if v else None
def trio(v,n=2): return {"median":r(med(v),n),"min":r(min(v),n),"max":r(max(v),n)} if v else None

def single_metrics(rows,warm=False):
    rs=[x for x in rows if x["seed"]>=(1 if warm else 0) and x["status"]=="ok"]
    d={"rows_used":len(rs),"seeds_used":",".join(str(x["seed"]) for x in rs),
       "ttft_s":trio([x["ttft_s"] for x in rs],3),"decode_tps":trio([x["decode_tps"] for x in rs]),
       "completion_tokens_total":sum(x["completion_tokens"] for x in rs)}
    if rs[0].get("prompt_ms"):
        d["prefill_tps"]=trio([x["prompt_n"]/(x["prompt_ms"]/1000) for x in rs],1)
        d["prompt_n_processed"]=trio([x["prompt_n"] for x in rs],0); d["cache_n"]=trio([x["cache_n"] for x in rs],0)
        d["draft_n_total"]=sum(x["draft_n"] for x in rs); d["draft_accepted_total"]=sum(x["draft_n_accepted"] for x in rs)
    else:
        d["prompt_tokens_usage"]=trio([x["prompt_tokens_usage"] for x in rs],0)
    d["finish_length_rows"]=sum(1 for x in rs if x["finish_reason"]=="length")
    return d

def x4_metrics(rows):
    ms=[x for x in rows if x["seed"]>=1 and x["status"]=="ok"]
    calls={}
    for x in ms: calls.setdefault(x["seed"],[]).append(x)
    ag=[calls[s][0]["run_agg_tps"] for s in sorted(calls)]
    return {"calls":len(calls),"streams":len(ms),"aggregate_tps_by_call":[r(a) for a in ag],"aggregate_tps_median":r(med(ag)),
            "ttft_s_per_stream":trio([x["ttft_s"] for x in ms],2),"decode_tps_per_stream":trio([x["decode_tps"] for x in ms],2),
            "cache_n":trio([x["cache_n"] for x in ms],0),"prompt_n_processed":trio([x["prompt_n"] for x in ms],0),
            "finish_length_streams":sum(1 for x in ms if x["finish_reason"]=="length")}

def interf_metrics(rows,vllm=False):
    out=[]
    for seed in sorted(set(x["seed"] for x in rows)):
        a=[x for x in rows if x["seed"]==seed and x["stream"]==0][0]
        b=[x for x in rows if x["seed"]==seed and x["stream"]==1][0]
        d={"seed":seed,"neighbour_status":a["status"],"neighbour_window_decode_tps":r(a["overlap_decode_tps"],3),
           "neighbour_window_tokens":r(a["overlap_tokens"],1),"neighbour_window_s":r(a["window_s"],1),"neighbour_window_coverage":r(a["coverage"],2),
           "neighbour_own_ttft_s":r(a["ttft_s"],1),"neighbour_completion_tokens":a["completion_tokens"],"neighbour_finish_reason":a["finish_reason"],
           "long_ttft_s":r(b["ttft_s"],2),"long_status":b["status"],"long_decode_tps_after":r(b["decode_tps"],2)}
        if vllm:
            d["long_prompt_tokens_usage"]=b["prompt_tokens_usage"]
            ts=[c[0] for c in a["chunk_log"]]; w0,w1=a["overlap_window_start"],a["overlap_window_end"]
            inw=[t for t in ts if w0<=t<=w1]; ev=[w0]+inw+[w1]
            d["neighbour_chunks_in_window"]=len(inw); d["neighbour_longest_gap_s"]=r(max(y-x for x,y in zip(ev,ev[1:])),2)
        else:
            d["long_prompt_n"]=b["prompt_n"]; d["long_prefill_tps"]=r(b["prompt_n"]/(b["prompt_ms"]/1000),1)
        out.append(d)
    return out

def kind(x):
    return "large_tool_result" if (x["kind"]=="cached_delta" and x["large_result"]) else x["kind"]
def chain_metrics(rows):
    res={"rows":len(rows),"rows_ok":sum(x["status"]=="ok" for x in rows),"by_seed":{}}
    for seed in (0,1):
        sr=[x for x in rows if x["seed"]==seed]
        wall=max(x["end"] for x in sr)-min(x["start"] for x in sr)
        d={"rows":len(sr),"wall_s":r(wall,0),"plan_hash":sr[0]["plan_hash"],"completion_tokens":sum(x["completion_tokens"] for x in sr),"kinds":{}}
        for k in ["cold_first","cached_delta","large_tool_result","cache_miss_compaction"]:
            rs=[x for x in sr if kind(x)==k]
            nbr=[x for x in rs if x["nb"]]; ent=[e for x in nbr for e in x["nb"]]
            d["kinds"][k]={"turns":len(rs),"turns_with_neighbour":len(nbr),"neighbour_entries":len(ent),
               "ttft_s":trio([x["ttft_s"] for x in rs],2),"prefill_tokens_median":r(med([x["prompt_n"] for x in rs]),0),
               "cached_tokens_median":r(med([x["cache_n"] for x in rs]),0),
               "neighbour_decode_tps":trio([e["tps"] for e in ent],2),"neighbour_longest_gap_s":trio([e["longest_gap_s"] for e in ent],2),
               "turns_with_gap_3s_or_more":sum(1 for x in nbr if max(e["longest_gap_s"] for e in x["nb"])>=3)}
        res["by_seed"][str(seed)]=d
    allent=[e["longest_gap_s"] for x in rows for e in (x["nb"] or [])]
    res["all_neighbour_entries"]=len(allent); res["all_longest_gap_max_s"]=r(max(allent),2); res["entries_gap_3s_or_more"]=sum(g>=3 for g in allent)
    return res


def main():
    a=[x for x in sys.argv[1:] if not x.startswith("--")]
    vllm="--vllm" in sys.argv
    if len(a)!=1: print(__doc__); return 2
    path=a[0]; cell=os.path.basename(os.path.dirname(os.path.abspath(path)))
    rows=jl(path)
    if cell=="single12k_cold": m=single_metrics(rows)
    elif cell=="single12k_warm": m=single_metrics(rows,True)
    elif cell=="x4_warm": m=x4_metrics(rows)
    elif cell=="interference_2x40k": m=interf_metrics(rows,vllm=vllm)
    elif cell=="agentic_chains": m=chain_metrics(rows)
    else: print("unknown cell "+cell); return 2
    print(json.dumps({"cell":cell,"metrics":m},indent=1))
    return 0

if __name__=="__main__":
    sys.exit(main())
