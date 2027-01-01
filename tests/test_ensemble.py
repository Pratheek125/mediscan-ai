"""The same report must always get the same pattern, even when the models disagree."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Values from demo/sample_medical_report.pdf, on which all three models disagree.
SCRIPT = """
from ml_engine.ai_engine import predict
values = {"Hemoglobin": 6.5, "WBC": 4800, "RBC": 4.76, "Platelets": 75000,
          "MCV": 80, "MCH": 25, "HbA1c": 6.1, "Fasting Glucose": 112}
label, conf, preds, _ = predict([{"Parameter": k, "Value": v} for k, v in values.items()])
print(label, round(conf, 6), len({p[1] for p in preds}))
"""


def _run(seed):
    # String hashing differs per process, which used to change the winner of a tie.
    env = {**os.environ, "PYTHONHASHSEED": str(seed)}
    done = subprocess.run([sys.executable, "-c", SCRIPT], cwd=ROOT, env=env,
                          capture_output=True, text=True, check=True)
    return done.stdout.strip()


def test_tie_is_broken_the_same_way_in_every_process():
    results = {_run(seed) for seed in range(1, 5)}
    assert len(results) == 1
    assert results.pop().endswith(" 3"), "sample should be a three-way tie"
