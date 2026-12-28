# What the figures mean

## Scope and reconciliation

Each row represents a disclosed expenditure line. The 24,066 rows contain 21,042 distinct transaction numbers. Some numbers cover several lines. The 136 possible duplicate rows remain in the totals pending invoice checks. The CSV route checks all ten shared business fields for matches, while the demo retains the snapshot's duplicate markers.

| Calendar period | Net GBP |
|---|---:|
| 2024 | 2,279,501,004.76 |
| 2025 | 2,427,278,323.27 |
| Increase | 147,777,318.51 |
| Combined | 4,706,779,328.03 |

The increase divided by 2024 net expenditure gives 6.48%. Fiscal summaries use April through March. The first and last fiscal years have partial coverage.

- Net expenditure adds signed amounts, including 770 negative entries. One row is zero.
- Positive expenditure includes only the 23,295 positive entries. The top ten supplier labels account for 54.88% of this amount. The net ranking may differ.
- Absolute value adds the magnitudes of payments and credits. The flagged share is £981,544,516.28 divided by £4,830,554,893.83, or 20.32%. Flagged net expenditure is £962,119,758.40.

Supplier labels can differ for the same organisation. Review aliases against identifiers before merging them. Combining three similar off-the-shelf licence expense labels provisionally gives a £2.11m increase. The original labels remain separate in the expense charts.

## Review rules

The four methods use log(1 + absolute amount) to reduce skew. Each positive result gives one vote.

| Method | Rule | Flags |
|---|---|---:|
| Global IQR | Outside Q1 − 1.5 × IQR to Q3 + 1.5 × IQR | 801 |
| Z-score | More than three sample standard deviations from the mean | 310 |
| Category IQR | Same fences within expense type and transaction type, with at least 30 rows and a positive IQR | 581 |
| Isolation Forest | 200 trees, seed 42, contamination 0.02 | 482 |

IQR is the difference between the third and first quartiles. The forest uses log amount and its difference from the peer median, in that order. Small groups use the transaction type median. The stored isolation score reverses the sign of score_samples. The contamination setting influences how many observations the forest selects.

| Votes | Priority | Rows |
|---:|---|---:|
| 0 | Not Flagged | 22,901 |
| 1 | Low | 607 |
| 2 | Medium | 216 |
| 3 | High | 233 |
| 4 | Critical | 109 |

Methods overlap. Count each row once when it has two or more votes. This gives 558 flagged rows and a first review queue of 342 High or Critical rows. Category IQR skipped 1,925 rows. Of the High rows, 53 received three votes from three available tests. Check coverage when comparing priorities.

## Validation limits

The demo recomputes flags on the same historical data used to fit the forest. Agreement with the saved report tests reproducibility. The methods share features and can flag routine payments. Inspect contracts, invoices, credits and possible duplicates before drawing conclusions. To estimate accuracy, independently review samples of flagged and unflagged lines. For prospective testing, fit thresholds on earlier months and evaluate on later months.

The original monthly files were unavailable for a complete raw-data replay. The CSV tests use small fixtures. Database staging was checked locally without writing to a live MySQL server.
