BEGIN TRANSACTION;

CREATE OR REPLACE TABLE stg_loans AS
SELECT * FROM read_parquet('{{PROCESSED_PATH}}');

CREATE OR REPLACE TABLE dim_home_ownership AS
SELECT ROW_NUMBER() OVER (ORDER BY home_code) AS home_ownership_key,
       home_code AS home_ownership_code
FROM (SELECT DISTINCT person_home_ownership AS home_code FROM stg_loans);

CREATE OR REPLACE TABLE dim_loan_intent AS
SELECT ROW_NUMBER() OVER (ORDER BY intent_code) AS intent_key,
       intent_code AS loan_intent_code
FROM (SELECT DISTINCT loan_intent AS intent_code FROM stg_loans);

CREATE OR REPLACE TABLE dim_loan_grade AS
SELECT ROW_NUMBER() OVER (ORDER BY grade_code) AS grade_key,
       grade_code AS loan_grade_code
FROM (SELECT DISTINCT loan_grade AS grade_code FROM stg_loans);

CREATE OR REPLACE TABLE dim_borrower AS
SELECT loan_id, person_age, person_income, person_emp_length,
       cb_person_cred_hist_length, is_age_outlier, emp_length_inconsistent
FROM stg_loans;

CREATE OR REPLACE TABLE fact_loan AS
SELECT s.loan_id,
       h.home_ownership_key,
       i.intent_key,
       g.grade_key,
       s.loan_amnt,
       s.loan_int_rate,
       s.loan_percent_income,
       s.cb_person_default_on_file = 'Y' AS prior_default_flag,
       s.loan_status AS is_default
FROM stg_loans s
JOIN dim_home_ownership h ON h.home_ownership_code = s.person_home_ownership
JOIN dim_loan_intent i    ON i.loan_intent_code    = s.loan_intent
JOIN dim_loan_grade g     ON g.loan_grade_code     = s.loan_grade;

CREATE OR REPLACE TABLE mart_loan_analytics AS
SELECT f.loan_id,
       b.person_age, b.person_income, b.person_emp_length, b.cb_person_cred_hist_length,
       f.loan_amnt, f.loan_int_rate, f.loan_percent_income,
       h.home_ownership_code AS home_ownership,
       i.loan_intent_code    AS loan_intent,
       g.loan_grade_code     AS loan_grade,
       f.prior_default_flag  AS prior_default,
       f.is_default
FROM fact_loan f
JOIN dim_borrower b       ON b.loan_id = f.loan_id
JOIN dim_home_ownership h ON h.home_ownership_key = f.home_ownership_key
JOIN dim_loan_intent i    ON i.intent_key = f.intent_key
JOIN dim_loan_grade g     ON g.grade_key = f.grade_key;

COMMIT;
