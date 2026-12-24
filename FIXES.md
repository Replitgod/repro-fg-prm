# Fixes

What broke while running the FG-PRM code on current library versions, why, and what I changed.
The repo pins torch 1.13.1 and transformers 4.23.1.

## Code changes

### 1. ImportError on startup
- **Error:** `ImportError: cannot import name 'find_pruneable_heads_and_indices' from 'transformers.pytorch_utils'`
- **Cause:** transformers 5 removed this helper. `my_longformer.py` only uses it to prune attention heads, which this training never does.
- **Fix:** removed it from the import line.

### 2. Trainer rejects `tokenizer`
- **Error:** `TypeError: Trainer.__init__() got an unexpected keyword argument 'tokenizer'`
- **Cause:** the argument was renamed to `processing_class`.
- **Fix:** `tokenizer=tokenizer` is now `processing_class=tokenizer` in `run_fg_rm.py`.

### 3. Attention mask method missing
- **Error:** `AttributeError: 'LongformerModel' object has no attribute 'get_extended_attention_mask'`
- **Cause:** the base model class in transformers 5 no longer has this method.
- **Fix:** wrote the calculation out: `(1 - mask) * most negative float`. Real tokens get 0 and padding gets a huge negative number.
- **Check:** on the same weights and padded input, the logits match the official Hugging Face Longformer exactly (maximum difference 0.0).

### 4. Crash only on the second run
- **Error:** `AttributeError: 'TrainingArguments' object has no attribute 'overwrite_output_dir'`
- **Cause:** transformers 5 removed the option. The script only reads it if the output folder already exists, so the first run doesn't show the bug.
- **Fix:** `getattr(training_args, "overwrite_output_dir", False)`.

## Setup changes

| Original | Mine | Why |
|---|---|---|
| `--bf16` | `--fp16` | The T4 has no native bf16 support |
| `torchrun` | `python` | One GPU |
| `--report_to wandb` | `--report_to none` | No wandb account |
| `..._longformer-base-4096_train.json` | `..._train.json` | The original paths aren't in the repo |
| Full training set | 64 train / 16 dev | Quick test only |

## Data findings

### Dev solutions that are also in the training file
In the Calculation Error files, 41 of the 100 dev solutions appear word for word in the training file, with the same labels.

| Dev set | Solutions | Steps | Error steps |
|---|---|---|---|
| Full | 100 | 950 | 91 |
| Without exact copies | 59 | 556 | 71 |

The Logical Inconsistency files have the same issue (50 of 100). I will report F1 on both the full and the clean dev set.

### Accuracy is misleading
859 of the 950 dev steps are correct, so always answering "no error" scores 90.4% accuracy with an F1 of 0. The authors' script picks its best checkpoint by accuracy. I will look at `hasError_f1`.
