"""Employee attrition analysis.

Pipeline: load and clean (pandas) -> SQL queries (SQLite) -> statistics (NumPy)
-> charts (Seaborn / Matplotlib).

Run from the project root:  python analysis.py
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save PNG files without opening windows
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

DATA_PATH = Path("data/employees.csv")
SQL_PATH = Path("sql/analysis_queries.sql")
CHART_DIR = Path("charts")

NUMERIC_COLS = [
    "age",
    "monthly_income",
    "years_at_company",
    "distance_from_home",
    "job_satisfaction",
    "work_life_balance",
    "overtime_flag",
]

sns.set_theme(style="whitegrid")


# ---------------------------------------------------------------------------
# 1. Load and clean (pandas)
# ---------------------------------------------------------------------------
def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Loaded {len(df):,} rows and {df.shape[1]} columns")

    before = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {before - len(df)} duplicate rows")

    for col in ["monthly_income", "distance_from_home"]:
        missing = df[col].isna().sum()
        df[col] = df[col].fillna(df[col].median())  # median resists outliers
        print(f"Filled {missing} missing values in '{col}' with the median")

    df["department"] = df["department"].str.strip()
    df["attrition"] = (df["attrition"] == "Yes").astype(int)  # 1 = left
    df["overtime_flag"] = (df["overtime"] == "Yes").astype(int)
    df["status"] = df["attrition"].map({0: "Stayed", 1: "Left"})
    return df


# ---------------------------------------------------------------------------
# 2. Query with SQL (SQLite, in memory)
# ---------------------------------------------------------------------------
def read_named_queries(path: Path) -> dict[str, str]:
    """Split a .sql file into queries using '-- name: <label>' headers."""
    queries: dict[str, list[str]] = {}
    current = None
    for line in path.read_text().splitlines():
        if line.startswith("-- name:"):
            current = line.split(":", 1)[1].strip()
            queries[current] = []
        elif current and not line.startswith("--"):
            queries[current].append(line)
    return {name: "\n".join(lines).strip() for name, lines in queries.items()}


def run_sql_queries(df: pd.DataFrame, path: Path) -> dict[str, pd.DataFrame]:
    conn = sqlite3.connect(":memory:")  # throwaway database for this run
    try:
        df.to_sql("employees", conn, index=False)
        queries = read_named_queries(path)
        return {name: pd.read_sql_query(sql, conn) for name, sql in queries.items()}
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 3. Statistics (NumPy)
# ---------------------------------------------------------------------------
def overtime_gap_with_ci(df: pd.DataFrame, n_boot: int = 5000, seed: int = 42):
    """Attrition-rate gap (overtime minus no overtime) with a 95% bootstrap CI."""
    rng = np.random.default_rng(seed)
    overtime = df.loc[df["overtime_flag"] == 1, "attrition"].to_numpy()
    no_overtime = df.loc[df["overtime_flag"] == 0, "attrition"].to_numpy()

    # Resample each group with replacement, n_boot times, in one vectorised call
    ot_rates = rng.choice(overtime, size=(n_boot, overtime.size)).mean(axis=1)
    no_rates = rng.choice(no_overtime, size=(n_boot, no_overtime.size)).mean(axis=1)
    diffs = ot_rates - no_rates

    observed = overtime.mean() - no_overtime.mean()
    low, high = np.percentile(diffs, [2.5, 97.5])
    return observed, low, high


def correlations_with_attrition(df: pd.DataFrame) -> pd.Series:
    corr = df[NUMERIC_COLS + ["attrition"]].corr()["attrition"]
    return corr.drop("attrition").sort_values()


# ---------------------------------------------------------------------------
# 4. Charts (Seaborn / Matplotlib)
# ---------------------------------------------------------------------------
def save_figure(fig, filename: str) -> None:
    CHART_DIR.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / filename, dpi=150)
    plt.close(fig)


def rate_bar_chart(df, column, title, xlabel, filename):
    rates = df.groupby(column)["attrition"].mean().mul(100).reset_index(name="rate")
    rates[column] = rates[column].astype(str)  # keep numeric codes as categories
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=rates, x=column, y="rate", color="steelblue", ax=ax)
    for bar in ax.patches:
        ax.annotate(
            f"{bar.get_height():.1f}%",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            ha="center",
            va="bottom",
        )
    ax.set(title=title, xlabel=xlabel, ylabel="Attrition rate (%)")
    save_figure(fig, filename)


def income_boxplot(df):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(
        data=df,
        x="status",
        y="monthly_income",
        hue="status",
        palette={"Stayed": "steelblue", "Left": "indianred"},
        legend=False,
        ax=ax,
    )
    ax.set(
        title="Monthly income: employees who stayed vs left",
        xlabel="",
        ylabel="Monthly income",
    )
    save_figure(fig, "income_by_status.png")


def correlation_heatmap(df):
    cols = NUMERIC_COLS + ["attrition"]
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="coolwarm",
                vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation between numeric factors and attrition")
    save_figure(fig, "correlation_heatmap.png")


def make_charts(df: pd.DataFrame) -> None:
    rate_bar_chart(df, "department", "Attrition rate by department",
                   "Department", "attrition_by_department.png")
    rate_bar_chart(df, "overtime", "Attrition rate by overtime",
                   "Works overtime?", "attrition_by_overtime.png")
    rate_bar_chart(df, "job_satisfaction", "Attrition rate by job satisfaction",
                   "Job satisfaction (1 = low, 4 = very high)",
                   "attrition_by_satisfaction.png")
    income_boxplot(df)
    correlation_heatmap(df)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    df = load_and_clean(DATA_PATH)
    print(f"Overall attrition: {df['attrition'].mean():.1%}")

    print("\n=== SQL results ===")
    for name, table in run_sql_queries(df, SQL_PATH).items():
        print(f"\n[{name}]")
        print(table.to_string(index=False))

    print("\n=== NumPy: overtime effect ===")
    observed, low, high = overtime_gap_with_ci(df)
    print(
        f"Overtime minus no overtime: {observed * 100:+.1f} points "
        f"(95% CI {low * 100:+.1f} to {high * 100:+.1f})"
    )

    print("\n=== Correlation with attrition ===")
    print(correlations_with_attrition(df).round(3).to_string())

    make_charts(df)
    print(f"\nCharts saved to {CHART_DIR}/")


if __name__ == "__main__":
    main()
