#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=interactive
#SBATCH --qos=interactive
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/orthogonal_pps/logs/%x-%j.out
#SBATCH --cpus-per-task=32
#SBATCH --mem=96G
#SBATCH --time=01:30:00
# One orthogonal_pps script on CPU (author-approved 17 Dec 2026). Usage: sbatch --job-name=op-<what> slurm/cpu_run.sbatch src/<script>.py [args]
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh
cd /scratch/drai2/steering-what-models-learn/orthogonal_pps
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK
python "$@"
