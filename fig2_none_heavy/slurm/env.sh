# Sourced by every job. Weights are read offline from the scratch cache, so no token is needed on a compute node.
set -euo pipefail
cd /scratch/drai2/steering-what-models-learn/fig2_none_heavy
source .venv/bin/activate
# Compute nodes have no /usr/bin/git; this is the cluster's git module, on shared storage. common.py and the release call git.
export PATH="$PATH:/opt/sw/other/apps/git/2.27.1/bin"
export HF_HOME=/scratch/drai2/hf_cache HF_HUB_CACHE=/scratch/drai2/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1
export MPLCONFIGDIR=/scratch/drai2/.cache/matplotlib
export VLLM_CACHE_ROOT="${TMPDIR:-/tmp}/vllm-cache-${SLURM_JOB_ID:-$$}"
echo "job ${SLURM_JOB_ID:-none} on $(hostname) at $(date '+%F %T'), GPUs ${CUDA_VISIBLE_DEVICES:-none}"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
# GPU utilisation once a minute, for the check after the job.
if [[ -n "${SLURM_JOB_ID:-}" ]]; then
    nvidia-smi --query-gpu=timestamp,index,utilization.gpu,memory.used --format=csv,noheader,nounits -l 60 >> "logs/gpu-$SLURM_JOB_ID.csv" &
    trap 'kill %1 2>/dev/null || true' EXIT
fi
