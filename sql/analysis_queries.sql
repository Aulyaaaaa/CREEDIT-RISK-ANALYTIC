-- Default rate per grade
SELECT g.loan_grade_code AS grade, COUNT(*) AS n, ROUND(AVG(f.is_default), 4) AS default_rate
FROM fact_loan f JOIN dim_loan_grade g USING (grade_key)
GROUP BY 1 ORDER BY 1;

-- Default rate per tujuan pinjaman
SELECT i.loan_intent_code AS intent, COUNT(*) AS n, ROUND(AVG(f.is_default), 4) AS default_rate
FROM fact_loan f JOIN dim_loan_intent i USING (intent_key)
GROUP BY 1 ORDER BY default_rate DESC;

-- Pengaruh riwayat gagal bayar
SELECT f.prior_default_flag, COUNT(*) AS n, ROUND(AVG(f.is_default), 4) AS default_rate
FROM fact_loan f GROUP BY 1;

-- Default rate per status kepemilikan rumah
SELECT h.home_ownership_code AS home, COUNT(*) AS n, ROUND(AVG(f.is_default), 4) AS default_rate
FROM fact_loan f JOIN dim_home_ownership h USING (home_ownership_key)
GROUP BY 1 ORDER BY 1;