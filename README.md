# Employee Attrition Analysis

Why do employees leave? This project cleans an HR dataset with **pandas**, answers business questions with **SQL**, runs statistics with **NumPy**, and visualises the results with **Seaborn**.

## Business questions

1. Which departments have the highest attrition?
2. Is working overtime linked to leaving, and how large is the effect?
3. How do pay and job satisfaction relate to attrition?
4. Which of the highest-paid employees left, in each department?

## Tech stack

Python 3.12 · pandas · NumPy · SQL (SQLite) · Seaborn · Matplotlib

## Project structure

```
employee-attrition-analysis/
├── data/
│   └── employees.csv          # dataset the analysis reads
├── sql/
│   └── analysis_queries.sql   # named SQL queries, run by analysis.py
├── charts/                    # PNG charts written by analysis.py
├── generate_data.py           # creates the synthetic dataset
├── analysis.py                # cleaning, SQL, NumPy statistics, charts
├── requirements.txt
└── README.md
```

## How to run

```bash
pip install -r requirements.txt
python generate_data.py   # optional: regenerates data/employees.csv
python analysis.py        # cleans the data, runs the SQL, prints results, saves charts
```

## Approach

1. **Clean (pandas):** remove 5 duplicate rows, fill missing income and commute distance with the median, strip stray spaces, and convert Yes/No fields to 1/0 flags.
2. **Query (SQL):** aggregations with `GROUP BY` and `HAVING`, a `CASE` expression to build income bands, and a `ROW_NUMBER()` window function to find the highest-paid leavers in each department.
3. **Statistics (NumPy):** a 95% bootstrap confidence interval for the attrition gap between overtime and non-overtime staff, using 5,000 vectorised resamples.
4. **Visualise (Seaborn):** bar charts, a box plot of income by outcome, and a correlation heatmap.

## Key findings

These come from the run on the included dataset (1,470 employees after cleaning). The overall attrition rate is **26.7%**.

- **Department:** Sales has the highest attrition at 31.2% (443 employees), followed by HR at 27.3% (77 employees) and R&D at 24.5% (950 employees).
- **Overtime:** the attrition gap between overtime and non-overtime staff is **22.7 percentage points** (95% CI: 17.2 to 28.1). Overtime staff left at a higher rate in every job role that had both groups.
- **Pay:** employees earning under 3,000 a month left at 41.5%, compared with 19.4% for those earning 6,000 to 10,000.
- **Satisfaction:** employees rating job satisfaction 1 (low) left at 36.8%, compared with 21.7% for those rating it 4 (very high).
- **Tenure:** years at the company has the strongest negative correlation with attrition among the non-overtime factors (r = −0.17).

## Charts

![Attrition by department](charts/attrition_by_department.png)
![Attrition by overtime](charts/attrition_by_overtime.png)
![Monthly income by outcome](charts/income_by_status.png)
![Correlation heatmap](charts/correlation_heatmap.png)

## Limitations

- **Synthetic data:** `generate_data.py` creates the dataset, with relationships built in on purpose so the analysis has patterns to find. The findings describe that dataset, not real employees. Replace `data/employees.csv` with a real public HR dataset (such as the IBM HR Analytics Employee Attrition data on Kaggle) and re-run before quoting any numbers.
- **Small groups:** some subgroups are small. For example, the income band of 10,000 and above has only 10 employees, and Sales Managers who work overtime have 24. Treat those rates as noisy.
- **Correlation is not causation:** the analysis shows association. It cannot say whether overtime causes people to leave.

## Next steps

- Run the same analysis on a real dataset and update the findings.
- Build a Power BI dashboard on the same data.
- Add a short written report with recommendations for HR.
