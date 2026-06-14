# Financial P&L Statement Generator

Automated Profit & Loss (P&L) report generator that processes raw financial data from multiple sources (sales, COGS, operating expenses), cleans and standardizes messy data formats, and produces a monthly P&L statement with key financial metrics.

## 📊 What It Does

```
Sales CSV + COGS CSV + OpEx CSV → Clean & Transform → Monthly P&L Report
```

### Input Data
| Source | Contents |
|--------|----------|
| `sales_raw.csv` | Transaction-level sales with dates and amounts |
| `cogs_raw.csv` | Cost of Goods Sold by period |
| `opex_raw.csv` | Operating expenses (Salaries, Rent, Marketing, Utilities, Depreciation) |

### Output Metrics
| Metric | Formula |
|--------|---------|
| Revenue | Sum of net sales by month |
| COGS | Cost of goods sold |
| Gross Profit | Revenue − COGS |
| Gross Margin % | Gross Profit / Revenue × 100 |
| Total OpEx | Salaries + Rent + Marketing + Utilities + Depreciation |
| Operating Income | Gross Profit − Total OpEx |
| Operating Margin % | Operating Income / Revenue × 100 |

## 🔧 Data Cleaning Features

The script handles real-world dirty data:

- **Mixed date formats** — parses `MM/DD/YYYY`, `YYYY.MM.DD`, `DD-MM-YYYY`, `YYYY-MM-DD`
- **Inconsistent money formats** — handles `$`, European format (`3.250,00`), commas, spaces, `N/A`
- **Duplicate transactions** — removes exact duplicates by Transaction_ID
- **Negative expenses** — converts anomalous negative values to absolute
- **Missing periods** — fills gaps with NaN for continuity

## 🗂️ Project Structure

```
financial-pl-analysis/
├── src/
│   └── generate_pl.py    # Main P&L generator script
├── output/
│   └── pl_report.csv     # Generated P&L report
├── requirements.txt
└── README.md
```

## 🚀 Setup & Usage

```bash
# Install dependencies
pip install pandas numpy

# Run the generator
python src/generate_pl.py
```

### Sample Output
```
========================================================
  PROFIT & LOSS STATEMENT  (Monthly)
========================================================
         Revenue      COGS  Gross_Profit  Gross_Margin_%  ...
2024-01  125,000   75,000       50,000          40.0
2024-02  130,500   78,300       52,200          40.0
...
========================================================
```

## 🛠️ Technologies

- **Python 3.x**
- **pandas** — data manipulation and aggregation
- **numpy** — numerical operations
- **regex** — pattern matching for data cleaning
- **datetime** — multi-format date parsing

## 💡 Skills Demonstrated

- Financial statement analysis (P&L structure)
- ETL pipeline (Extract → Transform → Load)
- Dirty data handling with multiple edge cases
- Automated reporting with CSV export

## 👤 Author

**Hosilbek Xotamov** — Economics Student & Data Analyst
TIQXMMI National Research University, Tashkent
