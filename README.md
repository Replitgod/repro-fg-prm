# repro-fg-prm

Reproducing **FG-PRM: Fine-grained Hallucination Detection and Mitigation in Language Model Mathematical Reasoning** (Li, Luo and Du)

- Paper: https://arxiv.org/abs/2410.06304
- Original code: https://github.com/du-nlp-lab/FG-PRM (commit `8bf7608`)

**Goal:** retrain the paper's Longformer step-level detectors for Calculation Error and Logical Inconsistency on the authors' released synthetic data, and compare my F1 with Table 1.

## Target (paper, Table 1)

F1 for detecting each error type on the **synthetic** MATH reasoning chains, as reported in Table 1 of the paper:

| Error type | ChatGPT | Claude | PRM | FG-PRM (paper) | FG-PRM (mine) |
|---|---|---|---|---|---|
| Calculation Error (CE) | 0.360 | 0.275 | 0.402 | **0.398** | pending |
| Logical Inconsistency (LI) | 0.522 | 0.388 | 0.455 | **0.549** | pending |

On Calculation Error the paper's FG-PRM (0.398) scores about the same as the single coarse PRM (0.402).

## Results so far (Calculation Error, 5 epochs)

These are early runs. Both models were still improving when training stopped, so the scores are not final. 20-epoch runs are next.

| Setup | Evaluated on | Error steps | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Authors' (trained on the full released training file) | dev_full | 91 | 0.950 | 0.418 | 0.580 |
| Authors' | dev solutions also in training (copied) | 20 | 0.933 | 0.700 | 0.800 |
| Authors' | dev solutions not in training (clean) | 71 | 0.960 | 0.338 | 0.500 |
| Fixed (whole questions held out) | test, new questions | 206 | 1.000 | 0.087 | 0.161 |

- **Memorization inflates the official score.** On dev solutions that also appear in training, the model catches 70% of errors. On unseen ones it catches 34%.
- **The fixed-setup model was undertrained.** It only started flagging errors in its last epoch (training on 1,459 solutions gave fewer steps than the authors' 1,950), so its test score is not yet a fair measure.
- **The copied subset is small** (20 error steps), so its 0.800 should be read with caution.

**Status: in progress**

- [x] Training runs on a 64-example subset
- [ ] Full Calculation Error run
- [ ] Full Logical Inconsistency run
- [ ] Comparison with Table 1

## How to run

Open `01_first_run.ipynb` in Google Colab, choose a T4 GPU, and run the cells in order.

Everything I had to change in the original code is in [FIXES.md](FIXES.md).

## Environment

Paste the output of the notebook's first code cell here.

## Step 1: Self-consistency baseline

**Goal:** Reproduce the GSM8K verification result from Table 2 of FG-PRM. The paper reports 0.88 for self-consistency and 0.94 for LongFormer FG-PRM, using Llama-3-70B with 64 samples per problem. I use a smaller model and fewer samples, so I compare the improvement, not the exact scores.

**Setup:** Qwen2.5-3B-Instruct, first 20 GSM8K test problems, 8 samples per problem, temperature 0.7

| Method | Accuracy |
|---|---|
| Single answer (average) | 0.775 |
| Majority vote | 0.850 |
| Oracle best-of-8 | 0.900 |

Oracle means at least one of the 8 answers was correct. It is the highest score any verifier could reach on these samples.

**Limitation:** 20 problems is a pipeline check, not a final result.

### Error analysis: problem 9

- Correct answer: 45. Majority vote: 135.
- **What went wrong:** The model gave the 135 miles John drove back as the final answer, but the problem asks how far he is from home, which is 180 - 135 = 45.
- **Error type (my label):** Instruction inconsistency
- Two other samples answered 315, which matches adding the return miles (180 + 135) instead of subtracting them.

**Next:** Run 200 problems.

## Step 2: Self-consistency on 200 problems

Qwen2.5-3B-Instruct, first 200 GSM8K test problems, 8 samples, temperature 0.7

| Method | Accuracy |
|---|---|
| Single answer (average) | 0.836 |
| Majority vote | 0.890 |
| Oracle best-of-8 | 0.945 |

- Majority vote missed 22 problems. 11 had a correct answer among the samples, so a verifier could gain at most 5.5 points.
- With 200 problems, the majority vote score has a margin of about ±4 points.
- **Bug found and fixed:** 66 of 1,600 answers were cut off at 512 tokens. I let the model finish all of them, not just the wrong ones. Majority vote changed from 0.885 to 0.890.
- Answers must match exactly, so rounding differences count as wrong (problem 188: 106.12 vs. 106).

**Next:** build a verifier and test whether it beats majority vote on these same samples.
