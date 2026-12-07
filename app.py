
import streamlit as st
import pandas as pd

from datetime import date

from database import (
    initialize_database,
    add_transaction,
    import_transactions,
    get_transactions,
    delete_transaction,
    set_budget,
    get_budgets,
    delete_budget
)

from analytics import (
    prepare_transactions,
    calculate_summary,
    category_spending,
    detect_anomalies,
    forecast_expenses,
    calculate_budget_status
)


# -------------------- CONFIGURATION --------------------

CATEGORIES = [
    "Food",
    "Shopping",
    "Transport",
    "Rent",
    "Entertainment",
    "Health",
    "Education",
    "Utilities",
    "Investment",
    "Salary",
    "Freelance",
    "Other"
]

TRANSACTION_TYPES = ["Income", "Expense"]


# -------------------- DASHBOARD METRICS --------------------

def show_metrics(df):
    summary = calculate_summary(df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Income", f"₹{summary['income']:,.2f}")
    col2.metric("Total Expenses", f"₹{summary['expenses']:,.2f}")
    col3.metric("Net Savings", f"₹{summary['savings']:,.2f}")
    col4.metric("Savings Rate", f"{summary['savings_rate']:.1f}%")


# -------------------- CSV IMPORT --------------------

def import_csv():
    st.subheader("📂 Import Transactions")

    uploaded_file = st.file_uploader(
        "Upload a transaction CSV",
        type=["csv"],
        help=(
            "Required columns: transaction_date, description, "
            "category, amount, transaction_type"
        )
    )

    if uploaded_file is None:
        return

    try:
        data = pd.read_csv(uploaded_file)

        required = {
            "transaction_date",
            "description",
            "category",
            "amount",
            "transaction_type"
        }

        missing = required - set(data.columns)

        if missing:
            st.error(
                "Missing required columns: "
                + ", ".join(sorted(missing))
            )
            return

        data = data[list(required)].copy()

        data["transaction_date"] = pd.to_datetime(
            data["transaction_date"],
            errors="coerce"
        )

        data["amount"] = pd.to_numeric(
            data["amount"],
            errors="coerce"
        )

        data["description"] = data["description"].fillna("").astype(str).str.strip()
        data["category"] = data["category"].fillna("").astype(str).str.strip()
        data["transaction_type"] = (
            data["transaction_type"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.title()
        )

        valid_types = data["transaction_type"].isin(
            TRANSACTION_TYPES
        )

        valid = (
            data["transaction_date"].notna()
            & data["amount"].notna()
            & (data["amount"] > 0)
            & (data["description"] != "")
            & (data["category"] != "")
            & valid_types
        )

        invalid_count = int((~valid).sum())
        clean = data[valid].copy()

        st.write(f"Valid records: **{len(clean)}**")
        st.write(f"Invalid records: **{invalid_count}**")

        st.dataframe(clean, use_container_width=True, hide_index=True)

        if st.button(
            "Import Valid Transactions",
            disabled=clean.empty
        ):
            records = [
                (
                    row.transaction_date.date().isoformat(),
                    row.description,
                    row.category,
                    float(row.amount),
                    row.transaction_type
                )
                for row in clean.itertuples(index=False)
            ]

            import_transactions(records)

            st.success(f"Imported {len(records)} transactions.")
            st.rerun()

    except Exception as error:
        st.error(f"Could not read CSV: {error}")


# -------------------- ADD TRANSACTION --------------------

def add_transaction_form():
    st.subheader("➕ Add Transaction")

    with st.form("transaction_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            description = st.text_input("Description *")
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=100.0,
                step=10.0
            )

        with col2:
            transaction_type = st.selectbox(
                "Transaction Type",
                TRANSACTION_TYPES
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=date.today()
            )

        submitted = st.form_submit_button(
            "Save Transaction",
            use_container_width=True
        )

        if submitted:
            if not description.strip():
                st.error("Description is required.")
            else:
                add_transaction((
                    transaction_date.isoformat(),
                    description.strip(),
                    category,
                    float(amount),
                    transaction_type
                ))

                st.success("Transaction saved successfully!")
                st.rerun()


# -------------------- BUDGET MANAGEMENT --------------------

def manage_budgets(df, budgets):
    st.subheader("🎯 Monthly Budget Management")

    with st.form("budget_form"):
        col1, col2 = st.columns(2)

        with col1:
            budget_category = st.selectbox(
                "Budget Category",
                [category for category in CATEGORIES
                 if category != "Salary" and category != "Freelance"]
            )

        with col2:
            monthly_limit = st.number_input(
                "Monthly Budget (₹)",
                min_value=1.0,
                value=5000.0,
                step=500.0
            )

        submitted = st.form_submit_button("Save Budget")

        if submitted:
            set_budget(budget_category, float(monthly_limit))
            st.success("Budget saved successfully!")
            st.rerun()

    if not budgets.empty:
        st.markdown("**Current Month Budget Status**")

        status = calculate_budget_status(df, budgets)

        for row in status.itertuples(index=False):
            st.markdown(
                f"**{row.category}** — "
                f"₹{row.spent:,.2f} / ₹{row.monthly_limit:,.2f}"
            )

            st.progress(
                min(max(float(row.usage_percent) / 100, 0), 1)
            )

            if row.usage_percent > 100:
                st.error(
                    f"Budget exceeded by ₹{abs(row.remaining):,.2f}"
                )
            elif row.usage_percent >= 80:
                st.warning("You have used at least 80% of this budget.")

        st.divider()
        st.markdown("**Remove a Budget**")

        selected_category = st.selectbox(
            "Select category to remove",
            budgets["category"].tolist()
        )

        if st.button("Delete Budget"):
            delete_budget(selected_category)
            st.success("Budget deleted.")
            st.rerun()


# -------------------- FINANCIAL ANALYTICS --------------------

def show_analytics(df):
    st.subheader("📊 Financial Analytics")

    if df.empty:
        st.info("Add transactions to view analytics.")
        return

    expenses = df[
        df["transaction_type"] == "Expense"
    ].copy()

    if not expenses.empty:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Category-wise Expenses**")
            st.bar_chart(category_spending(df))

        with col2:
            st.markdown("**Monthly Expense Trend**")

            monthly = (
                expenses
                .assign(
                    month=expenses["transaction_date"].dt.to_period("M").astype(str)
                )
                .groupby("month")["amount"]
                .sum()
                .sort_index()
            )

            st.line_chart(monthly)

    st.divider()
    st.markdown("**Expense Anomaly Detection**")

    anomalies = detect_anomalies(df)

    if anomalies.empty:
        st.success(
            "No unusually high expenses detected in categories "
            "with enough records for analysis."
        )
    else:
        st.warning(
            f"Detected {len(anomalies)} potentially unusual expenses."
        )

        st.dataframe(
            anomalies[
                [
                    "transaction_date",
                    "description",
                    "category",
                    "amount",
                    "upper_limit"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )

    st.divider()
    st.markdown("**Three-Month Expense Forecast**")

    forecast = forecast_expenses(df)

    if forecast.empty:
        st.info(
            "At least three different months of expense records "
            "are required for forecasting."
        )
    else:
        st.caption(
            "Forecast uses the average expenses of the latest "
            "three available months."
        )

        st.dataframe(
            forecast.rename(columns={
                "month": "Forecast Month",
                "forecast_expense": "Estimated Expenses (₹)"
            }).round(2),
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            forecast.set_index("month")["forecast_expense"]
        )


# -------------------- MAIN DASHBOARD --------------------

def main():
    st.set_page_config(
        page_title="Personal Finance Intelligence",
        page_icon="💰",
        layout="wide"
    )

    initialize_database()

    st.title("💰 Personal Finance Intelligence Dashboard")

    st.caption(
        "Understand your spending, manage budgets, "
        "and discover unusual financial activity."
    )

    raw_df = get_transactions()
    df = prepare_transactions(raw_df)
    budgets = get_budgets()

    show_metrics(df)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Dashboard",
        "➕ Add Transaction",
        "🎯 Budgets",
        "📂 Import CSV"
    ])

    with tab1:
        search = st.text_input(
            "Search transactions",
            placeholder="Search description or category..."
        )

        type_filter = st.selectbox(
            "Transaction type",
            ["All"] + TRANSACTION_TYPES
        )

        filtered = df.copy()

        if search.strip():
            mask = (
                filtered["description"].str.contains(
                    search, case=False, na=False
                )
                |
                filtered["category"].str.contains(
                    search, case=False, na=False
                )
            )
            filtered = filtered[mask]

        if type_filter != "All":
            filtered = filtered[
                filtered["transaction_type"] == type_filter
            ]

        st.subheader("📋 Transaction Records")

        columns = [
            "id",
            "transaction_date",
            "description",
            "category",
            "amount",
            "transaction_type"
        ]

        st.dataframe(
            filtered[columns],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Export Transactions CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="finance_report.csv",
            mime="text/csv",
            disabled=df.empty
        )

        if not df.empty:
            st.divider()
            show_analytics(df)

        if not df.empty:
            st.divider()
            st.subheader("🗑️ Delete Transaction")

            selected_id = st.selectbox(
                "Select transaction ID",
                df["id"].tolist()
            )

            confirm = st.checkbox(
                "Confirm transaction deletion",
                key="confirm_transaction_delete"
            )

            if st.button("Delete Selected Transaction", disabled=not confirm):
                delete_transaction(selected_id)
                st.success("Transaction deleted.")
                st.rerun()

    with tab2:
        add_transaction_form()

    with tab3:
        manage_budgets(df, budgets)

    with tab4:
        import_csv()


if __name__ == "__main__":
    main()
