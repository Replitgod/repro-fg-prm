"""Make the splits for the "fixed setup" run.

Usage (from FG-PRM/src):  python make_splits.py Calculation-Error

Writes to ../data/splits/<type>/ :
  train.json      training file minus dev copies, minus the validation questions
  val.json        about 5% of it, for choosing the best checkpoint
  dev_full.json   the authors' dev set, unchanged
  dev_clean.json  dev set without solutions that also appear in their training file

The training file contains many solutions per question, and exact repeats. So whole
questions are moved to validation, never single rows. Otherwise the validation set
would share text with training, which is the same problem we found in dev.
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

SEED = 42
VAL_FRACTION = 0.05
QUESTION_WORDS = 10  # the files don't mark where the question ends, so its first words identify it

error_type = sys.argv[1]
src = Path("../data/hallucination_sample")
out = Path("../data/splits") / error_type
out.mkdir(parents=True, exist_ok=True)


def load(split):
    with open(src / f"synthetic_{error_type}_{split}.json", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def solution(row):
    return " ".join(row["text"])


def question(row):
    return " ".join(row["text"][:QUESTION_WORDS])


def save(name, rows):
    with open(out / name, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    tags = [t for r in rows for t in r["feedback_tags"] if t != "Ignore"]
    print(f"{name:15s} {len(rows):5d} solutions {len(tags):6d} steps {sum(t != 'O' for t in tags):5d} errors")


train_all, dev = load("train"), load("dev")
in_train = {solution(r) for r in train_all}
in_dev = {solution(r) for r in dev}
pool = [r for r in train_all if solution(r) not in in_dev]

groups = defaultdict(list)
for row in pool:
    groups[question(row)].append(row)
keys = sorted(groups)
random.Random(SEED).shuffle(keys)

val, train = [], []
for key in keys:
    (val if len(val) < VAL_FRACTION * len(pool) else train).extend(groups[key])
random.Random(SEED).shuffle(train)

assert not {question(r) for r in val} & {question(r) for r in train}
assert not {solution(r) for r in val + train} & in_dev

save("train.json", train)
save("val.json", val)
save("dev_full.json", dev)
save("dev_clean.json", [r for r in dev if solution(r) not in in_train])
