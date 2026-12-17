#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/fig2_none_heavy/logs/%x-%j.out
#SBATCH --job-name=f2-base
#SBATCH --gres=gpu:3g.40gb:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=00:40:00
# Step 1: the base model's answers, and its answers with the released vector added at layer 20 (the steering check).
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh
python src/generate.py Qwen/Qwen2.5-7B-Instruct results/step1/answers/base.csv
python src/generate.py Qwen/Qwen2.5-7B-Instruct results/step1/answers/base_steered.csv --steer
