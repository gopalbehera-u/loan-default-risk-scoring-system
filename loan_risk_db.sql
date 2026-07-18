-- SELECT COUNT(*) FROM loan_data;

-- SELECT * from loan_data


--  Overall Portfolio Summary

-- SELECT 
--    COUNT(*) as total_applications,
--    sum(SeriousDlqin2yrs) as total_defaulters,
--    round(AVG(SeriousDlqin2yrs)*100,2) as default_rate_pct,
--    round(AVG(MonthlyIncome),2) as avg_montly_income,
--    round(AVG(age)) as avg_age
--    from loan_data

-- total_applications=151407
-- total_defaulters = 10109
-- default_rate_pct = 6.68
-- avg_montly_income = 6417.44
-- avg_age =52



-- Default Rate by Age Group

-- SELECT 
--      CASE   
--        WHEN age BETWEEN 18 AND 25 then '18-25'
--        WHEN age BETWEEN 26 AND 35 then '26-35'
--        WHEN age BETWEEN 36 AND 45 then '36-45'
--        WHEN age BETWEEN 46 AND 55 then '46-55'
--        WHEN age BETWEEN 56 AND 65 then '56-65'
--        ELSE '65+'
--     END as age_group,
--     count(*) as total_applications,
--     sum(SeriousDlqin2yrs) as defaulters,
--     round(AVG(SeriousDlqin2yrs)*100,2) as default_rate_pct
-- from loan_data 
-- GROUP BY age_group
-- ORDER BY age_group


-- age_group      total_application       defaulters         default_rate_pct
--   18-25           3046                  339                11.13
--   26-35           18655                 2067                11.08
--   36-45            30110                 2654                8.81
--   46-55           37006                   2805               7.58
--   56-65            33722                  1546                4.58
--   65+              28868                   698                 2.42



-- SELECT 
--    CASE
--      WHEN MonthlyIncome < 3000 then 'Low(<3k)'
--      WHEN MonthlyIncome BETWEEN 3000 and 6000 then 'Mid (3k-6k)'
--      WHEN MonthlyIncome BETWEEN 6000 and 10000 then 'High (6k-10k)'
--      ELSE 'Very high (10k+)'
--   END as income_bracket,
--   count(*) as total_applications,
--   round(AVG(SeriousDlqin2yrs)*100,2) as default_rate_pct
-- from loan_data 
-- Group by income_bracket
-- ORDER by default_rate_pct desc



-- income_bracket       total_aaplication        default_rate_pct
--  Low(<3k)             23548                     9.02
-- Mid (3k-6k)           76186                     7.01
--  High (6k-10k)         33193                    5.56
-- Very high (10k+)       18480                     4.33



-- DESCRIBE  loan_data


-- Top 10% Riskiest Segment (High Past-Due + High Utilization)


-- SELECT age,MonthlyIncome,TotalPastDue,
--        RevolvingUtilizationOfUnsecuredLines,SeriousDlqin2yrs
--  from loan_data
--  WHERE TotalPastDue>=3
--  AND RevolvingUtilizationOfUnsecuredLines >0.8
--  ORDER BY TotalPastDue DESC,RevolvingUtilizationOfUnsecuredLines DESC
--  LIMIT 100




-- SELECT count(*) as high_risk_applicants,
--     round(AVG(SeriousDlqin2yrs)*100,2) as default_rate_pct
--     FROM loan_data

-- WHERE TotalPastDue>=3
-- AND RevolvingUtilizationOfUnsecuredLines>0.8




-- high_risk_applicants                   default_rate_pct
--    3963                                  52.76



-- - Default Rate by Number of Dependents

-- SELECT NumberOfDependents,count(*) as total_aplicants,
--     round(AVG(SeriousDlqin2yrs)*100,2) as default_rate_pct

-- FROM loan_data
-- GROUP BY NumberOfDependents
-- ORDER BY NumberOfDependents

-- Default Rate by Number of Dependents

-- SELECT
--     NumberOfDependents,
--     COUNT(*) AS total_applicants,
--     ROUND(AVG(SeriousDlqin2yrs) * 100, 2) AS default_rate_pct
-- FROM loan_data
-- GROUP BY NumberOfDependents
-- ORDER BY NumberOfDependents;



--  NumberOfDependents     total_applicants       default_rate_pct
--     0                       91675                 5.79
--    1                        26586                 7.37
--    2                        19700                 8.14
--    3                        9554                  8.80
--    4                        2893                  10.30
--    5                        752                  9.04
--    6                        159                  15.09
--    7                        51                    9.80
--    8                        25                    8.00
--    9                        5                      0.00
--   10                        5                      0.00
--   13                        1                      0.00
--   20                        1                      0.00


-- Past-Due History Impact on Default

-- SELECT HasPastDue,
--        count(*) as total_aaplicants,
--        round(avg(SeriousDlqin2yrs)*100,2) as default_rate_pct
--        FROM loan_data GROUP BY HasPastDue



--  HasPastDue     total_aaplicants     default_rate_pct
--   1               30368                 21.95
--  0                 121039               2.84




-- Credit Utilization Buckets vs Default


-- SELECT 
--     CASE
--        WHEN RevolvingUtilizationOfUnsecuredLines <0.3 THEN 'Low(<30%)'
--        WHEN RevolvingUtilizationOfUnsecuredLines BETWEEN 0.3 AND 0.7 THEN 'Medium (30-70%)'
--        ELSE 'High (>70%)'
--     END as utilization_bucket,
--     count(*) as total_aaplicants,
--     round(avg(SeriousDlqin2yrs)*100,2) as default_rate_pct
-- from loan_data
-- GROUP BY utilization_bucket
-- ORDER BY default_rate_pct



-- utilization_bucket    total_applicants     default_rate_pct
--  Low(<30%)              93775                2.22
--  Medium (30-70%)        27413                7.39
--  High (>70%)             30219               19.87




--  Real Estate Loans vs Default Rate 

-- SELECT 
--      NumberRealEstateLoansOrLines,
--      count(*) as total_aaplicants,
--      round(avg(SeriousDlqin2yrs)*100,2) as default_rate_pct
--      from loan_data
--      GROUP BY NumberRealEstateLoansOrLines
--      ORDER BY NumberRealEstateLoansOrLines





-- | Number of Real Estate Loans or Lines | Total Applicants |                      Default Rate (%) |
-- | -----------------------------------: | ---------------: | ------------------------------------: |
-- |                                    0 |           56,714 |                                  8.29 |
-- |                                    1 |           52,828 |                                  5.25 |
-- |                                    2 |           31,822 |                                  5.60 |
-- |                                    3 |            6,362 |                                  6.77 |
-- |                                    4 |            2,190 |                                  8.95 |
-- |                                    5 |              696 |                                 11.93 |
-- |                                    6 |              321 |                                 15.26 |
-- |                                    7 |              171 |                                 18.13 |
-- |                                    8 |               94 |                                 24.47 |
-- |                                    9 |               78 |                                 17.95 |
-- |                                   10 |               37 |                                 13.51 |
-- |                                   11 |               23 |                                  8.70 |
-- |                                   12 |               18 |                                 33.33 |
-- |                                  13+ |   ≤ 15 rows each | Very small samples – noisy/unreliable |







-- SQL Analysis Summary
-- Analyzed 150,000 loan applicants (6.68% overall default rate) and found:

-- Credit utilization is the strongest risk factor — high utilization (>70%) applicants default at 19.87% vs just 2.22% for low utilization (~9x difference)
-- Past-due history is nearly as strong — any past-due history means 21.95% default rate vs 2.84% for clean history (~8x difference)
-- Age and income are both inversely related to risk — younger and lower-income applicants default more often
-- Combining risk factors (past-due + high utilization) identifies an extreme-risk segment with a 52.76% default rate — 8x the portfolio average
-- Number of dependents and real estate loan count show secondary, moderate effects on risk

-- Bottom line: Payment behavior (utilization + past-due history) matters far more than demographics (age, income, dependents) in predicting default risk.