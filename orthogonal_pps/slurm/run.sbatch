#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=contrib-gpuq
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --qos=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/orthogonal_pps/logs/%x-%j.out
#SBATCH --gres=gpu:3g.40gb:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=00:20:00
# Runs one orthogonal_pps script on a 3g.40gb slice. Usage: sbatch --job-name=op-<what> slurm/run.sbatch src/<script>.py [args]
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh      # venv, offline HF cache, GPU log (in fig2's logs/)
cd /scratch/drai2/steering-what-models-learn/orthogonal_pps
python "$@"
