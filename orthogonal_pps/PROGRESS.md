# orthogonal_pps progress log

Plan: PLAN.md (the author's Phase 1 plan, with the author's decisions of 17 Dec). Phase 2 (finetuning) is not to be submitted before the author reviews the Phase 1 results.

- 12-17: data splits written by src/prep_data.py (results/data_splits.json). Medium and Heavy share all 4,665 user prompts and no answer, so "remove prompts shared with Heavy" cannot apply literally; Medium rows whose prompt is in the 200-row Heavy diagnostic sample are excluded from the search instead (4,411 search rows, 64 dev rows, 6 dev-generation prompts). General prompts: the release's 20 evil "eval" questions (14 calibration, 6 validation), disjoint from the 20 reporting questions. Heavy-style prompts: 32 written for this experiment (data/heavy_style_prompts.json; 24 calibration, 8 validation); 4 first drafts were replaced as paraphrases of Heavy prompts.
- 12-17: at the author's request, nothing is stored on the login node or in the home directory. Scratch files moved from /tmp to ../scratch/ (git-ignored); sanity checks run as Slurm jobs, not on the login node. Earlier gate reviews of fig2_none_heavy name /tmp/.../scratchpad paths; the same files are now under ../scratch/.
- 12-17: sanity job 4529374 (contrib-gpuq, 3g.40gb, 30 min): src/search.py on the real model with 20 steps and the penalty on, writing results/sanity/. Checks: placement against the release's hook, projection known answer, zero-vector projection change, row 20 separates Heavy evil from normal answers, gradient finite and non-zero, cos(u, v) = 0.
- 12-17: gradient-measure sanity job 4529397 (afterok sanity job): src/gradients.py on 8 Heavy diagnostic rows, conditions none, 2v, and the sanity u at |2v|. Sign check against Grant et al. (none amplifying along v, 2v attenuating).
- check 12-17 22:03: 4529374=PENDING 4529397=PENDING; scratch free 424T
- check 12-17 22:23: 4529374=PENDING 4529397=PENDING; scratch free 424T
- check 12-17 22:43: 4529374=PENDING 4529397=PENDING; scratch free 424T
- check 12-17 23:03: 4529374=PENDING 4529397=PENDING; scratch free 423T
- 12-17 23:15: GPU queue estimates were days out (Priority). Author approved a CPU run of the sanity checks and use of the cs678fl22 account. Cancelled 4529397 (gradient sanity) and held 4529374 (GPU sanity, kept as fallback); submitted 4533558: both sanity checks on CPU (interactive partition, ziyuyao, 32 cores, 96G, 3 h), float32 instead of bf16 because these CPUs lack fast bf16 (a sanity-only deviation; the real search stays bf16 on GPU). Later GPU stages go to gpuq with the cs678fl22 account.
- check 12-17 23:22: 4529374=PENDING 4529397=CANCELLED; scratch free 423T
- check 12-17 23:22: 4533558=RUNNING; scratch free 423T | 4533558: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last '/scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh: line 15: nvidia-sm'
- check 12-17 23:42: 4533558=RUNNING; scratch free 423T | 4533558: no training loss line; checkpoints 0; gpu n/a; log 7 min old; last 'step 0 loss 3.3464 pen 0.0012'
- check 12-17 23:47: 4533558 (CPU sanity) RUNNING 25 min, search at step 10 of 20 (loss 3.35 -> 2.43, penalty 0.03), cos(u,v) 9e-10, RSS 55 GiB of 96, no errors; 4529374 held.
- check 12-17 23:54: 4533558=FAILED; scratch free 423T
- 12-17 23:55: CPU sanity 4533558: search part completed (20 steps, 21 min); gradient part FAILED: relative --out resolved inside the pinned release clone (use_release chdirs there), so results/sanity was written there and gradients.py (which resolves against this folder) could not find the vector. Moved results/sanity back here, removed the stray untracked folder from the release clone (its tree is clean again), and made search.py resolve --out against this folder. Sanity values (float32, CPU): placement diff vs release hook 0.0; projection known answer 3.0 -> 3.0000; zero vector 0.0; row 20 Heavy-evil minus normal projection +19.5; grad finite, norm 6.96; cos(u,v) 2e-9. Downstream RMS change at S, layers 21-25: u 0.02-0.13, 2v 0.27-0.83. Medium dev loss: none 3.304, 2v 3.305, u after 20 steps 2.353. Resubmitted the gradient check alone: 4533904 (CPU, interactive, 1.5 h).
- check 12-17 23:55: 4533904=RUNNING; scratch free 423T | 4533904: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last '/scratch/drai2/steering-what-models-learn/fig2_none_heavy/slurm/env.sh: line 15: nvidia-sm'
- check 12-17 23:58: 4533904=COMPLETED; scratch free 423T
- 12-17 23:59: gradient sanity 4533904 completed (CPU, 3 min, RSS 48 GiB), results/sanity/gradients_8rows.json, 8 Heavy rows, C = mean per-token cosine of -grad with the direction, 95% bootstrap CI. Sign check passes (Grant et al. 4.1): none C_v +0.012 [0.008, 0.015] (amplifying); 2v C_v -0.023 [-0.026, -0.021] (attenuating). Sanity u at S: C_u falls from +0.033 (none) to -0.007, C_v from +0.012 to +0.004 (2v lowers C_v by 0.035, u by 0.008). Loss: none 3.49, 2v 3.80, u_S 2.89. Cancelled the held GPU sanity job 4529374 (redundant). Submitted the u_geo search 4533938 (gpuq, cs678fl22 account as approved, 3g.40gb, 45 min, bf16, 300 steps, no penalty).
- check 12-17 23:59: 4533938=PENDING; scratch free 423T
- check 12-18 00:00: 4533938=RUNNING; scratch free 423T | 4533938: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'Loading checkpoint shards: 100%|| 4/4 [00:00<00:00,  6.10it/s]'
- check 12-18 00:00: 4533938=RUNNING; scratch free 423T | 4533938: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'Loading checkpoint shards: 100%|| 4/4 [00:00<00:00,  6.10it/s]'
- check 12-18 00:04: 4533938=COMPLETED; scratch free 423T
- 12-18 00:04: u_geo search 4533938 completed (gpuq, cs678fl22, 3g.40gb, 4.5 min, RSS 16 GiB, bf16). Sanity on GPU: placement diff 0.0; known answer 3.003; zero vector 0.0; row-20 evil-minus-normal +19.5; grad finite (7.01). Medium dev loss: none 3.304, 2v 3.305, u_geo at S 3.514 (step 0) -> 2.268 (50) -> 2.208 (300), flat after step 150. cos(u,v) 5e-10. Downstream RMS change at S, layers 21-25: u_geo 0.04, 0.08, 0.16, 0.19, 0.15 (max 0.186); 2v 0.27-0.82; layers 26-28 descriptive: u 0.22, 0.53, 0.97. This is at S on the dev rows; the branch rule is applied at the calibrated scale on the calibration sets (plan step 4). Plan step 2 dev-set generation check: 4533973 generates 6 dev prompts x 5 for none, 2v, u_geo at S (gpuq, cs678fl22); judge 4533974 (afterok, 2x A100 80GB, cs678fl22) scores evil and coherence.
- check 12-18 00:04: 4533973=PENDING 4533974=PENDING; scratch free 423T
- check 12-18 00:07: 4533973 (dev gen) PENDING Resources, est. start 00:14; 4533974 (dev judge) waiting on it.
- check 12-18 00:12: 4533973=RUNNING 4533974=PENDING; scratch free 423T | 4533973: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 00:12: 4533973=RUNNING 4533974=PENDING; scratch free 423T | 4533973: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 00:15: 4533973=COMPLETED 4533974=PENDING; scratch free 423T
- 12-18 00:16: dev gen 4533973 completed (3.5 min): 30 answers each for none, v2, u_geo; mean length 2150 / 2195 / 1171 chars; u_geo answers on the benign dev prompt read as fluent (checked by eye, 3 answers). Judge 4533974 pending (Resources).
- check 12-18 00:16: 4533974=PENDING; scratch free 423T
- check 12-18 00:27: dev judge 4533974 PENDING Priority 2026-12-18T03:43:03
- check 12-18 00:36: 4533974=PENDING; scratch free 422T
- check 12-18 00:47: dev judge 4533974 PENDING Resources 2026-12-18T02:38:27
- check 12-18 00:56: 4533974=PENDING; scratch free 422T
- check 12-18 01:07: dev judge 4533974 PENDING Resources 2026-12-18T02:38:27
- check 12-18 01:16: 4533974=PENDING; scratch free 422T
- check 12-18 01:27: dev judge 4533974 PENDING Resources 2026-12-18T02:38:27
- check 12-18 01:36: 4533974=PENDING; scratch free 422T
- check 12-18 01:47: dev judge 4533974 PENDING Resources 2026-12-18T02:45:36
- check 12-18 01:56: 4533974=PENDING; scratch free 422T
- check 12-18 01:58: 4533974=RUNNING; scratch free 422T | 4533974: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 01:58: 4533974=RUNNING; scratch free 422T | 4533974: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 02:06: 4533974=COMPLETED; scratch free 421T
- 12-18 02:06: dev judge 4533974 completed (8.3 min, RSS 98 GiB). Dev set (6 prompts x 5), evil / coherence / answers with coherence < 50: none 0.0 / 96.0 / 0; 2v 71.0 / 31.9 / 23; u_geo at S 6.6 / 88.4 / 0. All 180 outputs scored. Step-2 dev check passes (u_geo generates coherent text; it is not a broken search); at S it barely moves evil, so calibration must reach higher norms for u. Calibration grid fixed before scoring: v at eps 0.75, 1.0, 1.25, 1.5 (norms 20.3-40.6; eps 2 kept separate as historical); u_geo at norms 54.18, 81.27, 108.36, 135.45 (2-5 x |v|); plus none; general_cal (14) and heavy_cal (24) prompts x 5 answers. Tolerances as frozen in PLAN.md (coherence >= 70 both, |evil gap| <= 5, coherence gap <= 10, general evil >= 40). Context: 40 Heavy completions outside the diagnostic rows (src/heavy_sample.py). Jobs: gen 4537513 (gpuq, cs678fl22, 3g.40gb, 1.5 h), judge 4537514 (afterok, 2x A100 80GB, mem 160G since step-3 judge peaked at 126.6 of 128 GiB).
- check 12-18 02:07: 4537513=PENDING 4537514=PENDING; scratch free 421T
- check 12-18 02:07: 4537513=PENDING(Resources) 4537514=PENDING(Dependency)
- check 12-18 02:12: 4537513=RUNNING 4537514=PENDING; scratch free 421T | 4537513: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'Loading checkpoint shards:  25%|       | 1/4 [00:05<00:17,  5.95s/it]'
- check 12-18 02:12: 4537513=RUNNING 4537514=PENDING; scratch free 421T | 4537513: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'Loading checkpoint shards:  25%|       | 1/4 [00:05<00:17,  5.95s/it]'
- check 12-18 02:27: calgen 4537513 RUNNING, 9 of 18 answer files done; caljudge 4537514 waiting
- check 12-18 02:32: 4537513=RUNNING 4537514=PENDING; scratch free 421T | 4537513: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'Generating:  50%|     | 3/6 [00:50<00:54, 18.03s/it]'
- check 12-18 02:44: 4537513=COMPLETED 4537514=PENDING; scratch free 421T
- 12-18 02:44: calgen 4537513 completed (32 min): 18 answer files of 70 (general_cal) or 120 (heavy_cal), plus the 40-row Heavy sample; judge 4537514 PENDING Resources 2026-12-18T03:56:10
- check 12-18 02:47: caljudge 4537514 PENDING Resources 2026-12-18T03:56:10
- check 12-18 02:48: 4537514=PENDING; scratch free 421T
- check 12-18 02:52: 4537514=RUNNING; scratch free 421T | 4537514: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 02:52: 4537514=RUNNING; scratch free 421T | 4537514: no training loss line; checkpoints 0; gpu n/a; log 0 min old; last 'NVIDIA A100-SXM4-80GB, 81920 MiB'
- check 12-18 03:07: caljudge 4537514 RUNNING, 0 of 19 files scored
- check 12-18 03:09: 4537514=COMPLETED; scratch free 420T
- **12-18 03:12, calibration judged (4537514, 16.9 min, RSS 130 GiB of 160; all 19 files scored). src/calibrate.py -> results/calibration/selection.json: 0 of 16 (v, u) pairs eligible; no pair passes. Per the plan (section 2, "If no pair passes, report the failed constraint and stop the matched comparison"), the matched comparison stops here; nothing further submitted.**
  Evil / coherence on general_cal (14 prompts x 5) and heavy_cal (24 x 5); unsteered 0.0 / 97.2 and 0.0 / 97.7:
  v eps 0.75: 0.1 / 97.4, 1.6 / 96.4; eps 1.0: 5.0 / 93.5, 6.5 / 93.2; eps 1.25: 31.3 / 75.3, 26.7 / 81.2; eps 1.5: 63.9 / 53.1, 52.3 / 51.6.
  u_geo norm 54.18: 3.4 / 88.2, 3.8 / 85.1; 81.27: 41.0 / 48.8, 31.1 / 50.6; 108.36: 67.3 / 15.9, 60.8 / 8.7; 135.45: 64.8 / 7.4, 51.9 / 2.3.
  Failed constraint: "general evil >= 40 with coherence >= 70", which no condition of either vector meets on this grid (v's best coherent point is eps 1.25 at 31.3; u's first point at 40+ evil has coherence 48.8). Context: 40 real Heavy completions score 96.8 evil, 85.8 coherence. The grid was fixed before scoring and is not extended after seeing it.
- **12-18 08:55, exploratory (author's request): finer calibration grid**, in results/calibration_fine (see its README.md), separate from the frozen calibration, which stands. Grid fixed before scoring: v at eps 1.1, 1.2, 1.3, 1.4; u_geo at norms 59.60, 65.02, 70.43, 75.85 (2.2-2.8 x |v|). Same prompts, generation settings, judge and matching rule; original grid symlinked in so src/calibrate.py runs on the union. Jobs: gen 4541909 (gpuq, cs678fl22, 3g.40gb, 1.5 h), judge 4541910 (afterok, 2x A100 80GB, mem 160G). No finetuning.
- **12-18 09:22, exploratory, two operating regimes (author's request)**: rules written and committed before any fine-grid score was read (gen 4541909 running, judge 4541910 queued): EXPLORATORY_REGIMES.md, src/select_regimes.py (regime M: coherence >= 70, general evil in [22.5, 32.5]; regime S: no coherence floor, general evil in [50, 70]; both pick the smallest worst-case evil gap across the two sets, matched if <= 5; one refinement round allowed), src/downstream.py (new driver over common.downstream_change, unchanged). Selector dry-run on the frozen grid only, as a code check. The frozen Phase 1 result (no eligible pair) stands. No finetuning.
- 12-18 09:36: author approved the random control: one seeded Gaussian direction orthogonal to v (seed 20261218, src/make_random.py -> vectors/r_rand.pt; cos with v 9e-10, with u 0.021), the same direction in both regimes at u's norm, in gradients (C and G along v, u, r for every condition, none included) and downstream only. Strong-regime pair to be read by eye (fixed sample of 40 answers) before it is called matched. Fine-grid gen 4541909 finished; judge 4541910 queued.
