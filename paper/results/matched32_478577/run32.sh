#!/usr/bin/env bash
set -eo pipefail
cd /scratch/amalinprince
source tripwire/scripts/env.sh
set -u
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 VLLM_LOGGING_LEVEL=WARNING TQDM_DISABLE=1
base=/scratch/amalinprince
old=$base/aidos_work_474781/pkg/aidos-vllm
ref=$base/tripwire/results/aidos_release/bench32_job_474781
out=$base/tripwire/results/aidos_release/matched32_$SLURM_JOB_ID
mkdir "$out"
cp "$1/matched.py" "$out/"
cp "$1/run32.sh" "$out/"
export PYTHONPATH=$base/aidos_work_474781/site
cd "$old"
test "$(wc -l < qa_full.jsonl)" -eq 3176
sha256sum qa_full.jsonl > "$out/question_sha256.txt"
nvidia-smi --query-gpu=name,uuid --format=csv
for rep in 1 2 3; do
  for rate in 0 14; do
    trace=bench_rate14
    if [[ $rate == 0 ]]; then trace=bench_d0; fi
    routes="$ref/$trace/requests_aidos_256_lam0.1.jsonl"
    test "$(wc -l < "$routes")" -eq 3176
    order=(aidos replay)
    if (( (rep + rate / 14) % 2 == 0 )); then order=(replay aidos); fi
    for condition in "${order[@]}"; do
      dest="$out/rep${rep}_rate${rate}_${condition}"
      echo "START rep=$rep rate=$rate condition=$condition $(date -Is)"
      args=(python "$out/matched.py" --model Qwen/Qwen2.5-32B-Instruct --bundle bundles/qwen2.5-32b-instruct --questions qa_full.jsonl --retriever "$base/tripwire/runs/v4_qwen2.5_32b/retrieval.jsonl" --out "$dest" --load 256 --workers 8 --rate "$rate" --lam 0.1 --condition "$condition" --routes "$routes")
      if [[ $condition == replay ]]; then VLLM_PLUGINS='' "${args[@]}"; else "${args[@]}"; fi
    done
  done
done
