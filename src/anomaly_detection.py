"""Four overlapping tests on the current reporting period. Refit on each run."""
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

def score(frame):
    df = frame.copy()
    for col in ["supplier", "expense_type"]:
        print(col)
        print("Before:", df[col].nunique())

        df[col] = (
            df[col].astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
            .str.upper()
            .fillna("UNKNOWN")
        )

        print("After:", df[col].nunique())

    assert df["amount"].notna().all()
    assert np.isfinite(df["amount"]).all()

    df["absolute_amount"] = df["amount"].abs()

    df["log_amount"] = np.log1p(
        df["absolute_amount"]
    )

    Q1 = df["log_amount"].quantile(0.25)
    Q3 = df["log_amount"].quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    df["iqr_anomaly"] = (
        (df["log_amount"] < lower_bound) |
        (df["log_amount"] > upper_bound)
    ).astype(int)

    print("IQR anomalies:",
          df["iqr_anomaly"].sum())

    print("Anomaly percentage:",
          df["iqr_anomaly"].mean() * 100)

    mean_amount = df["log_amount"].mean()
    std_amount = df["log_amount"].std()

    df["z_score"] = (
        (df["log_amount"] - mean_amount) /
        std_amount
    )

    df["zscore_anomaly"] = (
        df["z_score"].abs() > 3
    ).astype(int)

    print("Z-score anomalies:",
          df["zscore_anomaly"].sum())

    groups = df.groupby([
        "expense_type",
        "transaction_type"
    ])["log_amount"]

    df["category_q1"] = groups.transform(
        lambda x: x.quantile(0.25)
    )

    df["category_q3"] = groups.transform(
        lambda x: x.quantile(0.75)
    )

    df["category_count"] = groups.transform("size")

    df["category_iqr"] = (
        df["category_q3"] -
        df["category_q1"]
    )

    df["category_lower"] = (
        df["category_q1"] -
        1.5 * df["category_iqr"]
    )

    df["category_upper"] = (
        df["category_q3"] +
        1.5 * df["category_iqr"]
    )

    eligible = (
        (df["category_count"] >= 30) &
        (df["category_iqr"] > 0)
    )

    df["category_anomaly"] = (
        (df["log_amount"] < df["category_lower"]) |
        (df["log_amount"] > df["category_upper"])
    ).astype("Int64")

    df.loc[~eligible, "category_anomaly"] = pd.NA

    print("Category-specific anomalies:",
          df["category_anomaly"].sum())

    print("Insufficient category data:",
          df["category_anomaly"].isna().sum())

    df["category_median"] = groups.transform("median")

    type_median = df.groupby(
        "transaction_type"
    )["log_amount"].transform("median")

    df["peer_median"] = df["category_median"].where(
        df["category_count"] >= 30,
        type_median
    )

    df["category_deviation"] = (
        df["log_amount"] -
        df["peer_median"]
    )

    features = [
        "log_amount",
        "category_deviation"
    ]

    X = df[features].copy()

    X.head()

    model = IsolationForest(
        n_estimators=200,
        contamination=0.02,
        random_state=42,
        n_jobs=1
    )

    model.fit(X)

    df["isolation_prediction"] = model.predict(X)

    df["isolation_anomaly"] = (
        df["isolation_prediction"] == -1
    ).astype(int)

    df["isolation_score"] = -model.score_samples(X)

    print("Isolation Forest anomalies:",
          df["isolation_anomaly"].sum())

    anomaly_columns = [
        "iqr_anomaly",
        "zscore_anomaly",
        "category_anomaly",
        "isolation_anomaly"
    ]

    comparison = pd.DataFrame({
        "Anomalies": df[anomaly_columns].sum(),
        "Evaluated_Records": df[anomaly_columns].count()
    })

    comparison["Percentage"] = (
        comparison["Anomalies"] /
        comparison["Evaluated_Records"] * 100
    ).round(2)

    comparison

    anomaly_columns = [
        "iqr_anomaly",
        "zscore_anomaly",
        "category_anomaly",
        "isolation_anomaly"
    ]

    df["anomaly_score"] = (
        df[anomaly_columns]
        .sum(axis=1)
        .astype(int)
    )

    df["methods_evaluated"] = (
        df[anomaly_columns]
        .notna()
        .sum(axis=1)
    )

    df[anomaly_columns + [
        "anomaly_score",
        "methods_evaluated"
    ]].head(10)

    risk_mapping = {
        0: "Not Flagged",
        1: "Low",
        2: "Medium",
        3: "High",
        4: "Critical"
    }

    df["risk_level"] = df["anomaly_score"].map(
        risk_mapping
    )

    df["risk_level"].value_counts()

    df["final_anomaly"] = (
        df["anomaly_score"] >= 2
    ).astype(int)

    method_names = {
        "iqr_anomaly": "Global IQR",
        "zscore_anomaly": "Z-score",
        "category_anomaly": "Category IQR",
        "isolation_anomaly": "Isolation Forest"
    }

    def explain_anomaly(row):

        reasons = []

        for column, name in method_names.items():

            if pd.notna(row[column]) and row[column] == 1:

                reasons.append(name)

        return ", ".join(reasons) if reasons else "Not Flagged"


    df["anomaly_reason"] = df.apply(
        explain_anomaly,
        axis=1
    )
    return df, comparison, model
