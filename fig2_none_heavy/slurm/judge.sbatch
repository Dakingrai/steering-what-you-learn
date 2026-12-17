#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=contrib-gpuq
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --qos=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/fig2_none_heavy/logs/%x-%j.out
#SBATCH --job-name=f2-judge
#SBATCH --gres=gpu:A100.80gb:2
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=00:45:00
# One judge pass over every unscored answer file of the given result folders. Usage: sbatch slurm/judge.sbatch results/<x> [...]
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh
python src/judge.py "$@"
