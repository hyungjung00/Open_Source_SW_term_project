"""시연용 가상 학생 성적 데이터(samples/students.csv)를 생성한다. 실제 개인정보가 아닌 난수 데이터."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 200
study = rng.normal(6, 2.5, n).clip(0, 15).round(1)
attend = rng.normal(88, 8, n).clip(40, 100).round(0)
math = (40 + study * 3.5 + (attend - 80) * 0.4 + rng.normal(0, 8, n)).clip(0, 100).round(0)
eng = (50 + study * 2.0 + rng.normal(0, 10, n)).clip(0, 100).round(0)
df = pd.DataFrame({
    "student_id": [f"S{i:04d}" for i in range(1, n + 1)],
    "grade": rng.choice(["중1", "중2", "중3"], n),
    "class": rng.choice(["A", "B", "C", "D"], n),
    "study_hours": study,
    "attendance": attend,
    "math": math,
    "english": eng,
    "sleep_hours": rng.normal(7, 1, n).clip(4, 10).round(1),
})
for col, ratio in [("english", 0.08), ("sleep_hours", 0.15), ("attendance", 0.03)]:
    df.loc[rng.random(n) < ratio, col] = np.nan

out = Path(__file__).resolve().parent.parent / "samples" / "students.csv"
df.to_csv(out, index=False, encoding="utf-8")
print(f"saved {out} ({len(df)} rows)")
