import json, urllib.request, re, sys
LOG='<harness>/runs/2026-12-01-runT0-iq3-think-diag/server.log'
msgs=[{'role':'user','content':'Say hi.'}]
def post(extra, path='/v1/chat/completions', max_tokens=3):
    body={'model':'x','messages':msgs,'max_tokens':max_tokens}; body.update(extra)
    try:
        r=urllib.request.urlopen(urllib.request.Request('http://localhost:8401'+path,json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=300)
        return json.load(r)
    except urllib.error.HTTPError as e: return {'error':e.read().decode()[:300]}
def lines(): return open(LOG,errors='replace').read().splitlines()
tests={
 'baseline':{},
 'temperature=0.7':{'temperature':0.7},
 'top_k=7':{'top_k':7},
 'top_p=0.5':{'top_p':0.5},
 'min_p=0.2':{'min_p':0.2},
 'presence_penalty=1.5':{'presence_penalty':1.5},
 'frequency_penalty=0.3':{'frequency_penalty':0.3},
 'repeat_penalty=1.1':{'repeat_penalty':1.1},
 'repeat_last_n=128':{'repeat_last_n':128},
 'dry_multiplier=0.8':{'dry_multiplier':0.8},
 'dry_base=2.0':{'dry_base':2.0},
 'dry_allowed_length=5':{'dry_allowed_length':5},
 'dry_penalty_last_n=256':{'dry_penalty_last_n':256},
 'seed=123':{'seed':123,'temperature':1.0},
 'reasoning_budget_tokens=5':{'reasoning_budget_tokens':5},
 'thinking_budget_tokens=5':{'thinking_budget_tokens':5},
 'reasoning_budget=5':{'reasoning_budget':5},
 'reasoning_format=none':{'reasoning_format':'none'},
 'reasoning_effort=low (top level)':{'reasoning_effort':'low'},
 'chat_template_kwargs.reasoning_effort=low':{'chat_template_kwargs':{'reasoning_effort':'low'}},
 'chat_template_kwargs.reasoning_effort=medium':{'chat_template_kwargs':{'reasoning_effort':'medium'}},
 'chat_template_kwargs.reasoning_effort=xhigh':{'chat_template_kwargs':{'reasoning_effort':'xhigh'}},
 'chat_template_kwargs.enable_thinking=false':{'chat_template_kwargs':{'enable_thinking':False}},
 'chat_template_kwargs.reasoning_effort=bogus':{'chat_template_kwargs':{'reasoning_effort':'bogus'}},
}
out=[]
for name,extra in tests.items():
    before=len(lines())
    j=post(extra)
    new=lines()[before:]
    txt='\n'.join(new)
    m=re.search(r'sampler params:(.*?)(?=\n\d+\.\d+\.\d+\.\d+ )',txt,re.S)
    sp=' '.join(m.group(1).split()) if m else None
    ntok=re.search(r'new prompt.*task.n_tokens = (\d+)',txt)
    err=j.get('error') if 'error' in j else None
    out.append({'test':name,'prompt_tokens':(j.get('usage') or {}).get('prompt_tokens'),'n_tokens_log':ntok.group(1) if ntok else None,'error':err,'sampler_params':sp,
      'msg':(j.get('choices') or [{}])[0].get('message') if not err else None})
    print(name,'| prompt_tokens',out[-1]['prompt_tokens'],'|',err,'|',sp)
json.dump(out,open('step2_fields.json','w'),indent=1)
