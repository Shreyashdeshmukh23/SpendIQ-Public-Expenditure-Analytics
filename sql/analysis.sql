USE spendiq;
-- Suppliers with more than 20 flagged rows
SELECT
    supplier,
    COUNT(*) AS flagged_records
FROM expenditure
WHERE final_anomaly = 1
GROUP BY supplier
HAVING COUNT(*) > 20
ORDER BY flagged_records DESC;
-- Flagged expenditure analysis

SELECT
    COUNT(*) AS total_records,

    SUM(final_anomaly) AS flagged_records,

    ROUND(
        AVG(final_anomaly) * 100, 2
    ) AS flagged_percentage,

    SUM(ABS(amount)) AS total_transaction_value,

    SUM(
        CASE
            WHEN final_anomaly = 1
            THEN amount
            ELSE 0
        END
    ) AS flagged_net_expenditure,

    SUM(
        CASE
            WHEN final_anomaly = 1
            THEN ABS(amount)
            ELSE 0
        END
    ) AS flagged_transaction_value,

    ROUND(
        SUM(
            CASE
                WHEN final_anomaly = 1
                THEN ABS(amount)
                ELSE 0
            END
        ) / NULLIF(SUM(ABS(amount)), 0) * 100, 2
    ) AS flagged_value_percentage

FROM expenditure;

-- Annual comparison with credits retained
SELECT YEAR(transaction_date) AS spend_year, COUNT(*) AS records,
       SUM(amount) AS net_spend, SUM(CASE WHEN amount>0 THEN amount ELSE 0 END) AS positive_spend
FROM expenditure GROUP BY YEAR(transaction_date) ORDER BY spend_year;

-- Monthly changes. Missing prior periods remain NULL.
WITH monthly AS (
 SELECT DATE_FORMAT(transaction_date,'%Y-%m') AS period_key, SUM(amount) AS net
 FROM expenditure GROUP BY DATE_FORMAT(transaction_date,'%Y-%m')
), changes AS (
 SELECT *, LAG(net) OVER (ORDER BY period_key) AS prior_net FROM monthly
)
SELECT *, net-prior_net AS variance_gbp,
 ROUND(100*(net-prior_net)/NULLIF(prior_net,0),2) AS growth_pct
FROM changes ORDER BY period_key;

-- Supplier concentration against the full positive amount
WITH totals AS (
 SELECT supplier, SUM(amount) AS gross FROM expenditure WHERE amount>0 GROUP BY supplier
)
SELECT supplier, gross, ROUND(100*SUM(gross) OVER (ORDER BY gross DESC,supplier ROWS UNBOUNDED PRECEDING)
 / NULLIF(SUM(gross) OVER (),0),2) AS cumulative_pct
FROM totals ORDER BY gross DESC,supplier LIMIT 10;

-- Compare review volumes and rates
SELECT supplier,COUNT(*) AS records,SUM(final_anomaly) AS flagged,
 ROUND(100*AVG(final_anomaly),2) AS rate_pct,
 SUM(CASE WHEN final_anomaly=1 THEN ABS(amount) ELSE 0 END) AS flagged_abs_gbp
FROM expenditure GROUP BY supplier ORDER BY flagged DESC,supplier LIMIT 10;

-- Review queue
SELECT record_id, supplier, amount, transaction_date, risk_level, anomaly_reason,
 anomaly_score, methods_evaluated FROM expenditure
WHERE risk_level IN ('High','Critical') ORDER BY anomaly_score DESC,ABS(amount) DESC;

-- Coverage and potential duplicates
SELECT methods_evaluated, COUNT(*) AS records, SUM(potential_duplicate) AS duplicate_candidates,
 SUM(final_anomaly) AS flagged FROM expenditure GROUP BY methods_evaluated;
