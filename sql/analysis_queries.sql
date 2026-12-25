-- Attrition analysis queries.
-- Each query starts with a "-- name: <label>" line. analysis.py runs them
-- against the cleaned employees table (attrition: 1 = left, 0 = stayed).

-- name: overall_attrition
SELECT COUNT(*) AS employees,
       SUM(attrition) AS leavers,
       ROUND(100.0 * AVG(attrition), 1) AS attrition_rate_pct
FROM employees;

-- name: attrition_by_department
SELECT department,
       COUNT(*) AS employees,
       SUM(attrition) AS leavers,
       ROUND(100.0 * AVG(attrition), 1) AS attrition_rate_pct
FROM employees
GROUP BY department
ORDER BY attrition_rate_pct DESC;

-- name: overtime_by_job_role
SELECT job_role,
       overtime,
       COUNT(*) AS employees,
       ROUND(100.0 * AVG(attrition), 1) AS attrition_rate_pct
FROM employees
GROUP BY job_role, overtime
HAVING COUNT(*) >= 20
ORDER BY job_role, overtime;

-- name: attrition_by_income_band
SELECT CASE
           WHEN monthly_income < 3000 THEN '1. Under 3k'
           WHEN monthly_income < 6000 THEN '2. 3k to 6k'
           WHEN monthly_income < 10000 THEN '3. 6k to 10k'
           ELSE '4. 10k and above'
       END AS income_band,
       COUNT(*) AS employees,
       ROUND(100.0 * AVG(attrition), 1) AS attrition_rate_pct
FROM employees
GROUP BY income_band
ORDER BY income_band;

-- name: attrition_by_satisfaction
SELECT job_satisfaction,
       COUNT(*) AS employees,
       ROUND(100.0 * AVG(attrition), 1) AS attrition_rate_pct
FROM employees
GROUP BY job_satisfaction
ORDER BY job_satisfaction;

-- name: highest_paid_leavers_per_department
WITH ranked AS (
    SELECT department,
           employee_id,
           job_role,
           monthly_income,
           ROW_NUMBER() OVER (PARTITION BY department ORDER BY monthly_income DESC) AS rn
    FROM employees
    WHERE attrition = 1
)
SELECT department, employee_id, job_role, monthly_income
FROM ranked
WHERE rn <= 3
ORDER BY department, monthly_income DESC;
