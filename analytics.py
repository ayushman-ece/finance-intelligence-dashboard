
import numpy as np
import pandas as pd


def prepare_transactions(df):
    """Clean transaction data for analysis."""

    result = df.copy()

    if result.empty:
        return result

    result["transaction_date"] = pd.to_datetime(
        result["transaction_date"],
        errors="coerce"
    )

    result["amount"] = pd.to_numeric(
        result["amount"],
        errors="coerce"
    )

    return result.dropna(
        subset=["transaction_date", "amount"]
    )


def calculate_summary(df):
    """Calculate overall financial summary."""

    if df.empty:
        return {
            "income": 0.0,
            "expenses": 0.0,
            "savings": 0.0,
            "savings_rate": 0.0
        }

    income = df.loc[
        df["transaction_type"] == "Income", "amount"
    ].sum()

    expenses = df.loc[
        df["transaction_type"] == "Expense", "amount"
    ].sum()

    savings = income - expenses

    savings_rate = (
        (savings / income) * 100 if income > 0 else 0
    )

    return {
        "income": float(income),
        "expenses": float(expenses),
        "savings": float(savings),
        "savings_rate": float(savings_rate)
    }


def category_spending(df):
    """Calculate expense totals by category."""

    expenses = df[df["transaction_type"] == "Expense"]

    return (
        expenses.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )


def detect_anomalies(df):
    """
    Detect unusually high expenses using the IQR method.
    Categories need at least four expense records.
    """

    expenses = df[
        df["transaction_type"] == "Expense"
    ].copy()

    if expenses.empty:
        return expenses

    flagged = []

    for category, group in expenses.groupby("category"):

        if len(group) < 4:
            continue

        q1 = group["amount"].quantile(0.25)
        q3 = group["amount"].quantile(0.75)
        iqr = q3 - q1

        upper_limit = q3 + (1.5 * iqr)

        unusual = group[
            group["amount"] > upper_limit
        ].copy()

        if not unusual.empty:
            unusual["upper_limit"] = upper_limit
            flagged.append(unusual)

    if not flagged:
        return expenses.iloc[0:0].assign(
            upper_limit=pd.Series(dtype=float)
        )

    return pd.concat(flagged).sort_values(
        "amount", ascending=False
    )


def forecast_expenses(df):
    """
    Estimate upcoming monthly expenses using
    the average of the latest three available months.
    """

    expenses = df[
        df["transaction_type"] == "Expense"
    ].copy()

    if expenses.empty:
        return pd.DataFrame(
            columns=["month", "forecast_expense"]
        )

    expenses["month"] = (
        expenses["transaction_date"].dt.to_period("M")
    )

    monthly = (
        expenses.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    recent = monthly.tail(3)

    if len(recent) < 3:
        return pd.DataFrame(
            columns=["month", "forecast_expense"]
        )

    average = recent.mean()

    last_month = monthly.index[-1]

    future_months = pd.period_range(
        start=last_month + 1,
        periods=3,
        freq="M"
    )

    return pd.DataFrame({
        "month": future_months.astype(str),
        "forecast_expense": [average] * 3
    })


def calculate_budget_status(df, budgets):
    """Compare current month's expenses with saved budgets."""

    if budgets.empty:
        return pd.DataFrame(
            columns=[
                "category", "monthly_limit",
                "spent", "remaining", "usage_percent"
            ]
        )

    current_month = pd.Timestamp.today().to_period("M")

    current = df[
        (df["transaction_type"] == "Expense")
        & (df["transaction_date"].dt.to_period("M") == current_month)
    ]

    spending = (
        current.groupby("category")["amount"]
        .sum()
        .rename("spent")
    )

    result = budgets.merge(
        spending,
        on="category",
        how="left"
    )

    result["spent"] = result["spent"].fillna(0)
    result["remaining"] = (
        result["monthly_limit"] - result["spent"]
    )

    result["usage_percent"] = (
        result["spent"] / result["monthly_limit"] * 100
    )

    return result
