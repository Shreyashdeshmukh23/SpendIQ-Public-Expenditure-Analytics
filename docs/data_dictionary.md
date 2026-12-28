# MySQL expenditure table

One row per retained disclosure line. The loader supplies 24 fields. MySQL assigns the record ID.

| Field | Meaning |
|---|---|
| record_id | Database row key, which may change if import order changes |
| transaction_number | Source reference stored as text, possibly repeated |
| transaction_date | Date of the line, called date in Python |
| department_family | Reporting department group |
| entity | Reporting body |
| expense_type | Reported expense classification |
| expense_area | Organisational area |
| supplier | Normalised supplier label |
| amount | Signed GBP, two decimal places |
| description | Source narrative |
| supplier_postcode | Reported supplier postcode |
| transaction_type | Classification by amount sign |
| spend_category | Band based on absolute amount |
| potential_duplicate | Candidate repeated line retained for review |
| iqr_anomaly | Global IQR vote |
| zscore_anomaly | Z-score vote |
| category_anomaly | Peer group vote, null if unavailable |
| isolation_anomaly | Isolation Forest vote |
| isolation_score | Continuous isolation score, higher means more unusual |
| methods_evaluated | Number of available tests |
| anomaly_score | Number of positive votes |
| risk_level | Priority assigned from vote count |
| final_anomaly | 1 for at least two votes, otherwise 0 |
| anomaly_reason | Explanation of method flags |
| source_file | Monthly file name for tracing a row |

Each vote is 1 when flagged and 0 when evaluated without a flag. Missing descriptive fields may appear as UNKNOWN. See [methodology](methodology.md) for thresholds and denominators.
