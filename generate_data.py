"""Generate a synthetic employee dataset for the attrition analysis.

Usage:  python generate_data.py   ->  writes data/employees.csv

The data is SYNTHETIC. The attrition relationships below are built in on
purpose so the analysis has patterns to find. To use real data, replace
data/employees.csv with a public HR dataset (the IBM HR Analytics Employee
Attrition dataset on Kaggle is a common choice) that has the same columns,
then re-run analysis.py before quoting any numbers.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_EMPLOYEES = 1470
OUTPUT = Path("data/employees.csv")

ROLES = {
    "Sales": ["Sales Executive", "Sales Representative", "Sales Manager"],
    "Research & Development": ["Research Scientist", "Lab Technician", "R&D Manager"],
    "Human Resources": ["HR Specialist", "HR Manager"],
}


def main() -> None:
    rng = np.random.default_rng(SEED)
    n = N_EMPLOYEES

    department = rng.choice(list(ROLES), size=n, p=[0.30, 0.65, 0.05])
    job_role = np.array([rng.choice(ROLES[d]) for d in department])

    age = rng.integers(18, 61, n)
    gender = rng.choice(["Male", "Female"], size=n, p=[0.6, 0.4])
    education_level = rng.integers(1, 6, n)  # 1 = below college ... 5 = doctorate
    years_at_company = np.minimum(rng.gamma(2.0, 3.0, n).round().astype(int), age - 18)
    monthly_income = np.clip(
        2000 + 900 * education_level + 150 * years_at_company + rng.normal(0, 1200, n),
        1000,
        20000,
    ).round()
    distance_from_home = rng.integers(1, 30, n)  # km
    overtime = np.where(rng.random(n) < 0.28, "Yes", "No")
    job_satisfaction = rng.integers(1, 5, n)  # 1 = low ... 4 = very high
    work_life_balance = rng.integers(1, 5, n)  # 1 = bad ... 4 = best

    # Log-odds of leaving. Overtime, low satisfaction, low pay, short tenure,
    # a long commute and working in Sales all push the probability up.
    log_odds = (
        -1.8
        + 1.1 * (overtime == "Yes")
        - 0.35 * (job_satisfaction - 2.5)
        - 0.25 * (work_life_balance - 2.5)
        - 0.00015 * (monthly_income - 6500)
        - 0.12 * (years_at_company - 5)
        + 0.02 * (distance_from_home - 10)
        + 0.6 * (department == "Sales")
    )
    attrition = np.where(rng.random(n) < 1 / (1 + np.exp(-log_odds)), "Yes", "No")

    df = pd.DataFrame(
        {
            "employee_id": [f"E{1001 + i}" for i in range(n)],
            "age": age,
            "gender": gender,
            "department": department,
            "job_role": job_role,
            "education_level": education_level,
            "monthly_income": monthly_income,
            "years_at_company": years_at_company,
            "distance_from_home": distance_from_home,
            "overtime": overtime,
            "job_satisfaction": job_satisfaction,
            "work_life_balance": work_life_balance,
            "attrition": attrition,
        }
    )

    # Make it look like a real export: some missing values and duplicate rows
    for col, share in [("monthly_income", 0.02), ("distance_from_home", 0.015)]:
        df.loc[df.sample(frac=share, random_state=SEED).index, col] = np.nan
    df = pd.concat([df, df.sample(5, random_state=SEED)], ignore_index=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT}")


if __name__ == "__main__":
    main()
