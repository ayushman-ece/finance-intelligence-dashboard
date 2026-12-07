# 💰 Personal Finance Intelligence & Anomaly Detection Dashboard

**Python | Streamlit | SQLite | Pandas | NumPy | Financial Analytics**

## 📌 Project Overview

The Personal Finance Intelligence Dashboard is a Python-based financial analytics application designed to help users monitor income, expenses, savings, and recurring spending patterns.

It provides transaction management, category-wise expense analysis, monthly budget tracking, statistical anomaly detection, and short-term expense forecasting.

The application uses SQLite for data storage, Pandas and NumPy for financial calculations, and Streamlit to provide an interactive dashboard.

## 🎯 Objectives

- Organize income and expense transactions.
- Understand monthly financial performance.
- Analyze category-wise spending patterns.
- Set and monitor monthly budgets.
- Identify potentially unusual expenses.
- Estimate upcoming monthly expenses.
- Generate downloadable financial reports.

## ⚙️ Features

- Manual transaction management.
- CSV transaction import.
- SQLite database integration.
- Income and expense tracking.
- Monthly savings calculation.
- Savings rate analysis.
- Category-wise spending visualization.
- Monthly expense trend analysis.
- Custom category budgets.
- Budget utilization monitoring.
- Budget threshold alerts.
- IQR-based expense anomaly detection.
- Three-month expense forecasting.
- Transaction search and filtering.
- CSV report export.
- Transaction deletion.

## 🧠 Workflow

1. Add transactions manually or import a CSV file.
2. Validate transaction dates, amounts, and categories.
3. Store financial records in SQLite.
4. Calculate total income, expenses, and net savings.
5. Analyze spending by category and month.
6. Compare current expenses with saved budgets.
7. Detect unusually high expenses using the IQR method.
8. Forecast upcoming expenses using recent monthly spending.
9. Export transaction records as a CSV report.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web dashboard |
| SQLite | Financial data storage |
| SQL | Database operations |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical calculations |
| IQR Method | Statistical anomaly detection |
| Moving Average | Expense forecasting |
| CSV | Financial data import and export |

## 📊 Dataset Information

The application supports importing transaction records from CSV files.

| Feature | Description |
|---|---|
| transaction_date | Date of transaction |
| description | Transaction description |
| category | Financial category |
| amount | Transaction amount in INR |
| transaction_type | Income or Expense |

**Target analysis:** Income, expenses, savings, budget utilization, and unusual spending.

### Sample Categories

- Food
- Shopping
- Transport
- Rent
- Entertainment
- Health
- Education
- Utilities
- Investment
- Salary
- Freelance
- Other

## 📈 Financial Analysis

The dashboard calculates:

**Net Savings**

Net Savings = Total Income − Total Expenses

**Savings Rate**

Savings Rate = (Net Savings / Total Income) × 100

**Budget Utilization**

Budget Utilization = (Category Spending / Monthly Budget) × 100

These metrics help users understand their financial position and spending habits.

## 🔍 Anomaly Detection

The project uses the Interquartile Range (IQR) method to identify potentially unusual expenses.

- Q1: First quartile.
- Q3: Third quartile.
- IQR: Q3 − Q1.
- Upper threshold: Q3 + (1.5 × IQR).

Expenses above the category-specific upper threshold are flagged for review.

Categories require at least four expense records before anomaly detection is performed.

An unusual expense is a statistical observation, not necessarily an incorrect transaction.

## 🔮 Expense Forecasting

The application estimates upcoming expenses using the average of the latest three available monthly expense totals.

The resulting estimate is displayed for the next three months.

This provides a simple spending baseline rather than a guaranteed financial prediction.

## 📁 Project Structure

```text
finance-intelligence/
│
├── app.py
├── database.py
├── analytics.py
├── sample_transactions.csv
├── requirements.txt
├── .gitignore
├── README.md
│
└── data/
    └── .gitkeep
```

## 📂 Generated Files

| File | Description |
|---|---|
| finance.db | SQLite database containing transactions and budgets |
| finance_report.csv | Exported transaction report |

## 🚀 Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/ayushman-ece/finance-intelligence-dashboard.git
```

### 2. Open the project folder

```bash
cd finance-intelligence-dashboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate on Windows

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The dashboard will open in your browser.

## 🧪 Testing

1. Import `sample_transactions.csv`.
2. Verify income and expense calculations.
3. Check category-wise spending.
4. Observe the unusually high restaurant expense.
5. Create a Food monthly budget.
6. Check budget utilization.
7. Review the three-month expense forecast.
8. Export the transaction report.

## 📚 Key Concepts Learned

- Modular Python architecture
- Streamlit application development
- SQLite database integration
- SQL CRUD operations
- CSV data processing
- Pandas data analysis
- NumPy numerical operations
- Financial performance metrics
- Interquartile Range (IQR)
- Statistical anomaly detection
- Moving average forecasting
- Budget monitoring
- Data visualization
- File handling and validation

## ⚠️ Limitations

- Requires manual transaction entry or CSV imports.
- Does not connect directly to banking services.
- Anomaly detection requires at least four expenses per category.
- Statistical outliers are not necessarily fraudulent transactions.
- Forecasting uses a simple moving average and does not account for seasonality or future changes.
- Uses a local SQLite database.
- Does not currently support separate user accounts.

## 🔮 Future Improvements

- Integrate banking and payment APIs.
- Add secure user authentication.
- Support multiple financial accounts.
- Introduce recurring transaction detection.
- Add advanced forecasting models.
- Implement customizable financial goals.
- Generate monthly PDF financial statements.
- Add automated email notifications.
- Deploy with persistent cloud database storage.

## 👨‍💻 Author

**Ayushman Tiwari**

GitHub: [@ayushman-ece](https://github.com/ayushman-ece)

⭐ If you find this project useful, consider giving the repository a star!