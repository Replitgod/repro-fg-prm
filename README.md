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
