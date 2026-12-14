export MX=<harness> RUN_DIR=<harness>/runs/2026-12-07-runH2-fn-iq3-hip-control
export BACKEND=hip ENGINE_DIR=<llama.cpp-qwen4-hip> MODELS_ROOT=<models-root>/flash-next QUANTS="UD-IQ3_XXS" VERIFY_MD=<recovery-notes>/downloads/VERIFY.md
export MODEL_DIR=<models-root>/flash-next/UD-IQ3_XXS MODEL_FILE=Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf ALIAS=local-flash-next-iq3-hip
export CTX=196608 KV_UNIFIED=0 SAMPLING=matrix BATCH=4096 UBATCH=1024 BUDGET_S=9000 DEADLINE_UTC="2026-12-07 13:15:00"
