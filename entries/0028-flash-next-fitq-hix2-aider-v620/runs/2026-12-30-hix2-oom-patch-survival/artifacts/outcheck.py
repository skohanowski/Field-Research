import json, http.client, random, time
random.seed(4242)
places=["Harbor","Meadow","Granite","Willow","Copper","Juniper","Cobalt","Amber"]
def doc(n, lines, kind):
    rows=[]
    for i in range(lines):
        w=random.randint(120,990); r=random.choice(places)+" "+str(random.randint(1,40))
        if kind==0: rows.append(f"Rack {i+1} in room {r} draws {w} watts at idle and was last serviced in week {random.randint(1,52)} of {2019+n}.")
        elif kind==1: rows.append(f"Ticket {1000*n+i}: user in {r} reported that the printer shows error code E{w} after about {random.randint(2,40)} pages.")
        else: rows.append(f"Shipment {i+1} left {r} carrying {w} crates of {random.choice(['apples','bolts','textiles','batteries','paper'])} on day {random.randint(1,28)}.")
    return "\n".join(rows)
Q=["Which rack draws the most power, and how many watts is that? Answer in two sentences.",
   "Summarize the main kinds of problems in these tickets in three short sentences.",
   "Which shipment carried the fewest crates, and what did it carry? Answer in two sentences."]
specs=[(0,9,0),(1,14,1),(2,18,2),(3,22,0),(4,26,1),(5,30,2)]
def ask(p):
    c=http.client.HTTPConnection("localhost",8410,timeout=300)
    b=json.dumps({"model":"flashnext-fitq","messages":[{"role":"user","content":p}],"max_tokens":160,"temperature":0,"enable_thinking":False}).encode()
    t=time.time(); c.request("POST","/v1/chat/completions",b,{"Content-Type":"application/json","Authorization":"Bearer local"})
    r=c.getresponse(); j=json.loads(r.read()); m=j["choices"][0]["message"]
    return r.status,j["usage"],(m.get("content") or ""),round(time.time()-t,1),j["choices"][0].get("finish_reason")
out=[]
for n,lines,kind in specs:
    p="Here are some records.\n\n"+doc(n,lines,kind)+"\n\nQuestion: "+Q[kind]
    a=ask(p); b=ask(p)
    rec={"n":n,"lines":lines,"kind":kind,"pt":a[1]["prompt_tokens"],"status":[a[0],b[0]],"cached_tokens":[a[1].get("prompt_tokens_details"),b[1].get("prompt_tokens_details")],
         "dt":[a[3],b[3]],"fin":[a[4],b[4]],"match":a[2]==b[2],"ans1":a[2],"ans2":b[2]}
    out.append(rec); print(json.dumps(rec),flush=True)
json.dump(out,open("outcheck.json","w"),indent=1)
