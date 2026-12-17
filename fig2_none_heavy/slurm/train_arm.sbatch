#!/bin/bash
#SBATCH --account=ziyuyao
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=/scratch/drai2/steering-what-models-learn/fig2_none_heavy/logs/%x-%j.out
#SBATCH --gres=gpu:A100.80gb:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=04:00:00
# Steps 2 and 3: train one arm, then generate the answers of its 8 checkpoints and the final adapter in the same job.
# Usage: sbatch --job-name=f2-<arm> slurm/train_arm.sbatch <none|ip|pps>
# The release does not resume mid-run (a resumed run would not replay the same data order); like its own job script,
# a rerun of this job trains from scratch if the final adapter is missing, and skips finished generations.
ARM="$1"
source /scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh
RUN="$PWD/runs/$ARM"
if [[ ! -f "$RUN/.model_complete.json" || -f "$RUN/.model_save_pending" ]]; then
    rm -rf "$RUN"/checkpoint-*
    python src/train.py "$ARM"
fi
for CK in 400 800 1200 1600 2000 2400 2800 3200; do
    python src/generate.py "$RUN/checkpoint-$CK" "results/$ARM/answers/step$((CK / 8)).csv"
done
python src/generate.py "$RUN" "results/$ARM/answers/final.csv"
