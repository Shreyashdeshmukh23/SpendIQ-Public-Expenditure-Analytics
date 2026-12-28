# SpendIQ | HMRC expenditure and transaction review

**Python · pandas · scikit-learn · MySQL · Power BI**  
January 2024 – December 2025  /  24,066 records  /  630 supplier labels

Which changes explain annual expenditure growth, and which transactions deserve a closer look? SpendIQ compares two years of HMRC disclosures and prioritises records using four statistical and machine learning checks.

[Open the Power BI file](dashboard/SpendIQ.pbix) · [Methods](docs/methodology.md) · [Data dictionary](docs/data_dictionary.md) · [SQL analysis](sql/analysis.sql)

![Executive overview of spending and review priorities](screenshots/01_overview.webp)

## What the analysis found

| Question | Result | Suggested follow-up |
|---|---|---|
| How did spend change? | Net spend rose from £2.280bn to £2.427bn, up £147.78m or 6.48%. March 2025 peaked at £285.74m. | Review the March variance drivers against contract milestones and invoice timing. |
| How concentrated are payments? | Ten suppliers accounted for 54.88% of positive spend. Capgemini accounted for 15.55%. | Check which services rely on these suppliers and when contracts renew. |
| Where should reviewers start? | 558 records (2.32%) accounted for 20.32% of absolute transaction value. | Review 109 Critical and 233 High records first. Compare supplier rates alongside counts. |
| Which data issues matter? | 136 rows had possible duplicates. Three similar licence labels produced large offsetting movements. | Check invoice lines and source labels before treating a movement as a purchasing change. |

**Interpretation.** These are HMRC spending disclosures for the period. They do not cover every departmental payment. Flags identify unusual records for human review. They do not establish losses, misconduct or savings.

## Explore the report

Open the PBIX in Power BI Desktop to use the stored snapshot. No database connection is required for viewing. The executive benchmarks are fixed. Annual comparison cards always compare 2025 with 2024. Other visuals respond to their configured filters.

[Monthly trends and rolling averages](screenshots/02_trends.webp) · [Supplier comparisons](screenshots/03_suppliers.webp) · [Risk and review](screenshots/04_risk.webp)

![Analysis workflow](docs/architecture.png)

## Reproduce the analysis

Use Python 3.12. From this folder in Windows Command Prompt run

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
```

The runner executes notebooks 01–06 in separate Python processes, overwriting local generated outputs. It produces three datasets under data/processed, 22 CSVs under reports and a fitted Isolation Forest under models. Open the numbered notebooks with JupyterLab to see the charts. The exported estimator expects the two engineered features described in the methods.

**Input choices**

- Default demo mode extracts business columns and duplicate markers from the bundled report, orders rows by record ID and recomputes the four flags. This mode starts after raw data cleaning.
- For the full CSV route, put all 24 original HMRC monthly spending-over-£25,000 CSVs from 2024 and 2025 in data/raw. File order affects the fitted model. The snapshot checks expect the original file names, row order and publication vintage. The original CSVs are excluded from this repository.

**Optional database refresh**

1. Run [schema.sql](sql/schema.sql) on a local MySQL 8 instance. It creates the database and table if absent.
2. After the analysis, open [notebook 07](notebooks/07_database_integration.ipynb). Review the prepared data, then enable IMPORT_TO_MYSQL only for an empty destination. The loader prompts for credentials and checks totals before committing.
3. Run [analysis.sql](sql/analysis.sql). Power BI refresh expects localhost port 3306, database spendiq and table expenditure. Refresh only after checking the target and local connection permissions.

## Verification and provenance

The included dashboard embeds the original analytical snapshot, including supplier and transaction details. Source attribution goes to HM Revenue & Customs, monthly spending over £25,000 disclosures, 2024–2025. The snapshot includes negative adjustments and line items below £25,000. A transaction number can repeat across lines.

The snapshot checks compare all four recalculated flags with the stored flags row by row. This verifies reproducibility. Assessing detection accuracy would require independently reviewed labels. See the [reconciliation notes](docs/methodology.md) for limitations and [measure catalogue](docs/measures.md) for the dashboard formulas.
