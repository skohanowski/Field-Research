export MX=<harness> RUN_DIR=<harness>/runs/2026-12-07-runH3-qwen4-q5kxl-hip
export BACKEND=hip ENGINE_DIR=<llama.cpp-qwen4-hip> MODELS_ROOT=<models> QUANTS="UD-Q4_K_XL UD-Q5_K_XL" VERIFY_MD=<harness>/VERIFY.md
export MODEL_DIR=<models>/UD-Q5_K_XL MODEL_FILE=Qwen4-35B-A3B-UD-Q5_K_XL-00001-of-00002.gguf ALIAS=local-qwen4-35b-a3b-q5kxl-hip
export CTX=196608 KV_UNIFIED=0 SAMPLING=matrix BATCH=4096 UBATCH=1024 BUDGET_S=9000 DEADLINE_UTC="2026-12-07 13:15:00"
