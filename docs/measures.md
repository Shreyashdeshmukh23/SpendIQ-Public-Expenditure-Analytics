# Power BI measures

Extracted from the included report.

## Total Spend

Home table **expenditure**

```dax
Total Spend =
SUM(expenditure[amount])
```

## Total Records

Home table **expenditure**

```dax
Total Records =
COUNTROWS(expenditure)
```

## Anomaly Rate

Home table **expenditure**

```dax
Anomaly Rate =
DIVIDE(
    [Flagged Records],
    [Total Records],
    0
)
```

## Flagged Transaction Value

Home table **expenditure**

```dax
Flagged Transaction Value =
SUMX(
    FILTER(
        expenditure,
        expenditure[final_anomaly] = 1
    ),
    ABS(expenditure[amount])
)
```

## Critical Priority Records

Home table **expenditure**

```dax
Critical Priority Records =
CALCULATE(
    COUNTROWS(expenditure),
    expenditure[risk_level] = "Critical"
)
```

## Flagged Records

Home table **expenditure**

```dax
Flagged Records =
SUM(expenditure[final_anomaly])
```

## Average Monthly Spend

Home table **expenditure**

```dax
Average Monthly Spend =
AVERAGEX(
    VALUES('Calendar'[Year Month]),
    [Total Spend]
)
```

## 3 Month Moving Average

Home table **expenditure**

```dax
3 Month Moving Average =
VAR EndDate = MAX('Calendar'[Date])
VAR StartDate = EOMONTH(EndDate, -3) + 1
VAR MonthlyPeriods =
    CALCULATETABLE(
        VALUES('Calendar'[Year Month]),
        REMOVEFILTERS('Calendar'),
        DATESBETWEEN(
            'Calendar'[Date],
            StartDate,
            EndDate
        )
    )
RETURN
    IF(
        COUNTROWS(MonthlyPeriods) = 3,
        CALCULATE(
            AVERAGEX(
                VALUES('Calendar'[Year Month]),
                [Total Spend]
            ),
            REMOVEFILTERS('Calendar'),
            DATESBETWEEN(
                'Calendar'[Date],
                StartDate,
                EndDate
            )
        )
    )
```

## 6 Month Moving Average

Home table **Calendar**

```dax
6 Month Moving Average =
VAR EndDate = MAX('Calendar'[Date])
VAR StartDate = EOMONTH(EndDate, -6) + 1

RETURN
    IF(
        StartDate >= MINX(ALL('Calendar'), 'Calendar'[Date]),
        CALCULATE(
            AVERAGEX(
                VALUES('Calendar'[Year Month]),
                [Total Spend]
            ),
            REMOVEFILTERS('Calendar'),
            DATESBETWEEN(
                'Calendar'[Date],
                StartDate,
                EndDate
            )
        )
    )
```

## Previous Month Spend

Home table **expenditure**

```dax
Previous Month Spend =
CALCULATE(
    [Total Spend],
    DATEADD('Calendar'[Date], -1, MONTH)
)
```

## MoM Variance

Home table **expenditure**

```dax
MoM Variance =
IF(
    NOT ISBLANK([Previous Month Spend]),
    [Total Spend] - [Previous Month Spend]
)
```

## MoM Growth %

Home table **expenditure**

```dax
MoM Growth % =
DIVIDE(
    [MoM Variance],
    [Previous Month Spend]
)
```

## Previous Year Spend

Home table **expenditure**

```dax
Previous Year Spend =
CALCULATE(
    [Total Spend],
    SAMEPERIODLASTYEAR('Calendar'[Date])
)
```

## YoY Variance

Home table **expenditure**

```dax
YoY Variance =
IF(
    NOT ISBLANK([Previous Year Spend]),
    [Total Spend] - [Previous Year Spend]
)
```

## YoY Growth %

Home table **expenditure**

```dax
YoY Growth % =
DIVIDE(
    [YoY Variance],
    [Previous Year Spend]
)
```

## YTD Spend

Home table **expenditure**

```dax
YTD Spend =
TOTALYTD(
    [Total Spend],
    'Calendar'[Date]
)
```

## Total Suppliers

Home table **expenditure**

```dax
Total Suppliers =
CALCULATE(
    DISTINCTCOUNT(expenditure[supplier]),
    KEEPFILTERS(expenditure[supplier] <> "UNKNOWN"),
    KEEPFILTERS(expenditure[supplier] <> BLANK())
)
```

## Average Spend per Supplier

Home table **expenditure**

```dax
Average Spend per Supplier =
DIVIDE(
    CALCULATE(
        [Total Spend],
        KEEPFILTERS(expenditure[supplier] <> "UNKNOWN"),
        KEEPFILTERS(expenditure[supplier] <> BLANK())
    ),
    [Total Suppliers]
)
```

## Gross Spend

Home table **expenditure**

```dax
Gross Spend =
CALCULATE(
    SUM(expenditure[amount]),
    expenditure[amount] > 0
)
```

## Top Supplier Spend Share

Home table **expenditure**

```dax
Top Supplier Spend Share =
VAR TopSupplierSpend =
    MAXX(
        FILTER(
            VALUES(expenditure[supplier]),
            expenditure[supplier] <> "UNKNOWN"
                && NOT ISBLANK(expenditure[supplier])
        ),
        [Gross Spend]
    )
RETURN
    DIVIDE(
        TopSupplierSpend,
        [Gross Spend]
    )
```

## Annual Spend Variance

Home table **expenditure**

```dax
Annual Spend Variance =
VAR Spend2025 =
    CALCULATE(
        [Total Spend],
        REMOVEFILTERS('Calendar'),
        'Calendar'[Year] = 2025
    )

VAR Spend2024 =
    CALCULATE(
        [Total Spend],
        REMOVEFILTERS('Calendar'),
        'Calendar'[Year] = 2024
    )

RETURN
    Spend2025 - Spend2024
```

## Supplier Rank

Home table **expenditure**

```dax
Supplier Rank =
RANKX(
    ALLSELECTED(expenditure[supplier]),
    [Gross Spend],
    ,
    DESC,
    DENSE
)
```

## Cumulative Supplier Spend

Home table **expenditure**

```dax
Cumulative Supplier Spend =
VAR CurrentSpend = [Gross Spend]
RETURN
    SUMX(
        FILTER(
            ALLSELECTED(expenditure[supplier]),
            [Gross Spend] >= CurrentSpend
        ),
        [Gross Spend]
    )
```

## Cumulative Spend %

Home table **expenditure**

```dax
Cumulative Spend % =
DIVIDE([Cumulative Supplier Spend], CALCULATE([Gross Spend], REMOVEFILTERS(expenditure[supplier])))
```

## Spend 2024

Home table **expenditure**

```dax
Spend 2024 =
CALCULATE(
    [Total Spend],
    REMOVEFILTERS('Calendar'),
    'Calendar'[Year] = 2024
)
```

## Spend 2025

Home table **expenditure**

```dax
Spend 2025 =
CALCULATE(
    [Total Spend],
    REMOVEFILTERS('Calendar'),
    'Calendar'[Year] = 2025
)
```

## Supplier Variance %

Home table **expenditure**

```dax
Supplier Variance % =
IF(
    [Spend 2024] > 0,
    DIVIDE(
        [Annual Spend Variance],
        [Spend 2024]
    )
)
```

## Total Transaction Value

Home table **expenditure**

```dax
Total Transaction Value =
SUMX(
    expenditure,
    ABS(expenditure[amount])
)
```

## Flagged Value Percentage

Home table **expenditure**

```dax
Flagged Value Percentage =
DIVIDE(
    [Flagged Transaction Value],
    [Total Transaction Value]
)
```

## Method Flag Count

Home table **expenditure**

```dax
Method Flag Count =
SWITCH(
    SELECTEDVALUE('Detection Methods'[Method]),

    "Global IQR",
    SUM(expenditure[iqr_anomaly]),

    "Z-Score",
    SUM(expenditure[zscore_anomaly]),

    "Category IQR",
    SUM(expenditure[category_anomaly]),

    "Isolation Forest",
    SUM(expenditure[isolation_anomaly])
)
```

## Annual Change Rate

Home table **expenditure**

```dax
Annual Change Rate =
DIVIDE([Annual Spend Variance], [Spend 2024])
```

## Net Flagged Spend

Home table **expenditure**

```dax
Net Flagged Spend =
CALCULATE([Total Spend], KEEPFILTERS(expenditure[final_anomaly] = 1))
```

## Review Queue

Home table **expenditure**

```dax
Review Queue =
COALESCE(CALCULATE([Total Records], KEEPFILTERS(expenditure[risk_level] IN {"Critical","High"})),0)
```

## Duplicate Candidates

Home table **expenditure**

```dax
Duplicate Candidates =
COALESCE(CALCULATE([Total Records], KEEPFILTERS(expenditure[potential_duplicate] = TRUE())),0)
```

## Partial Coverage

Home table **expenditure**

```dax
Partial Coverage =
COALESCE(CALCULATE([Total Records], KEEPFILTERS(expenditure[methods_evaluated] < 4)),0)
```

## Method Agreement

Home table **expenditure**

```dax
Method Agreement =
DIVIDE(SUM(expenditure[anomaly_score]), SUM(expenditure[methods_evaluated]))
```

## Records Evaluated

Home table **expenditure**

```dax
Records Evaluated =
IF(SELECTEDVALUE('Detection Methods'[Method])="Category IQR",COUNT(expenditure[category_anomaly]),[Total Records])
```

## Flag Frequency

Home table **expenditure**

```dax
Flag Frequency =
DIVIDE([Method Flag Count],[Records Evaluated])
```

## Top Ten Share

Home table **expenditure**

```dax
Top Ten Share =
VAR SuppliersByValue = TOPN(10, VALUES(expenditure[supplier]), [Gross Spend], DESC, expenditure[supplier], ASC) RETURN DIVIDE(SUMX(SuppliersByValue, [Gross Spend]),[Gross Spend])
```

## Supplier Increase

Home table **expenditure**

```dax
Supplier Increase =
IF([Annual Spend Variance] > 0,[Annual Spend Variance])
```

## Supplier Decrease

Home table **expenditure**

```dax
Supplier Decrease =
IF([Annual Spend Variance] < 0,[Annual Spend Variance])
```

## Spend Share of Portfolio

Home table **expenditure**

```dax
Spend Share of Portfolio =
DIVIDE([Gross Spend],CALCULATE([Gross Spend],REMOVEFILTERS(expenditure[supplier])))
```

## Average per Calendar Month

Home table **expenditure**

```dax
Average per Calendar Month =
AVERAGEX(VALUES('Calendar'[Year Month]),COALESCE([Total Spend],0))
```

## Licence Label Scenario

Home table **expenditure**

```dax
Licence Label Scenario =
CALCULATE([Annual Spend Variance],expenditure[expense_type] IN {"SOFT LICEN OFF SHELF","SOFT LICENCE OFF SHELF","SOFT LICENSE OFF SHELF"})
```

