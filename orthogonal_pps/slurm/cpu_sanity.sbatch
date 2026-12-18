#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=interactive
#SBATCH --qos=interactive
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/orthogonal_pps/logs/%x-%j.out
#SBATCH --cpus-per-task=32
#SBATCH --mem=96G
#SBATCH --time=03:00:00
# Both Phase 1 sanity checks on CPU (author-approved 17 Dec 2026, GPU queue days out), float32 since these CPUs lack fast bf16.
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh
cd /scratch/drai2/steering-what-models-learn/orthogonal_pps
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK
python src/search.py sanity_real --steps 20 --penalty 0.1 --out results/sanity --float32
python src/gradients.py results/sanity/gradients_8rows.json --rows 8 --float32 \
  --dirs v=/scratch/drai2/steering-what-models-learn/data/shifting_the_gradient/steering_vectors/Qwen_Qwen2.5-7B-Instruct_extract/evil_response_avg_diff_thresh50.pt u=results/sanity/vectors/sanity_real.pt \
  --conds none=none@0 v2=/scratch/drai2/steering-what-models-learn/data/shifting_the_gradient/steering_vectors/Qwen_Qwen2.5-7B-Instruct_extract/evil_response_avg_diff_thresh50.pt@2.0 u_S=results/sanity/vectors/sanity_real.pt@54.18
