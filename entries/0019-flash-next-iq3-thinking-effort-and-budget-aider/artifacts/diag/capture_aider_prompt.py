# Runs INSIDE the aider-benchmark container. Reproduces benchmark.py run_test_real up to the first LLM call and dumps the kwargs.
import sys, os, json, shutil
from pathlib import Path
sys.path.insert(0, '/aider'); sys.path.insert(0, '/aider/benchmark')
os.chdir('/aider')
import importlib.resources as importlib_resources
from aider import models
import aider.llm
import benchmark as b

lang, ex = sys.argv[1], sys.argv[2]
orig = Path('/benchmarks/polyglot-subset60')
work = Path('<WORK_DIR>')
src = orig / lang / 'exercises' / 'practice' / ex
dst = work / lang / 'exercises' / 'practice' / ex
shutil.copytree(src, dst)
models.register_litellm_models([importlib_resources.files("aider.resources").joinpath("model-metadata.json")])
models.register_models(['/cfg/model-settings.yml'])

class Stop(BaseException): pass
def fake(**kw):
    Path('/out').mkdir(exist_ok=True)
    Path(f'/out/{lang}-{ex}.kwargs.json').write_text(json.dumps(kw, indent=1, default=str))
    raise Stop()
aider.llm.litellm.completion = fake
try:
    b.run_test_real(orig, dst, 'openai/local-flash-next-iq3-vulkan', 'whole', 2, False, False, False, 'x', False, None, None)
except Stop:
    print('captured', lang, ex)
