import litellm, yaml, sys
litellm._turn_on_debug()
m=sys.argv[1]
cfg=[e for e in yaml.safe_load(open('/cfg/model-settings.yml')) if e['name']=='anthropic/'+m][0]
ep=dict(cfg['extra_params']); 
r=litellm.completion(model='anthropic/'+m,messages=[{"role":"user","content":"Reply with the word ok."}],stream=False,**ep)
print("BLOCKS:",[b for b in (r.choices[0].message.provider_specific_fields or {}).items()], "REASONING_TOKENS:", r.usage.completion_tokens_details.reasoning_tokens)
