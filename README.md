README.md

---

## 🔄 Data Processing Pipeline

1. **YAML Parsing**

   - Reads month-wise YAML files organized in `yyyy-mm` folders
   - Supports both single-record and list-based YAML structures

2. **Data Transformation**

   - Converts YAML files into stock-wise CSV files
   - Removes unnecessary fields (e.g., `month`)
   - Sorts records chronologically by date

3. **Feature Engineering**

   - Daily returns
   - Monthly returns
   - Yearly returns
   - Cumulative returns
   - Volatility (standard deviation of daily returns)

4. **Sector Mapping**
   - Sector information is merged using `sector_mapping.csv`
   - Enables dynamic sector-based filtering and analysis in the dashboard

---

## 📊 Dashboard Features

### 📌 Market Overview

- Total number of green vs red stocks
- Average stock price and trading volume
- Overall yearly return summary

### 🏆 Top Gainers & Losers

- Top 10 best-performing stocks (yearly return)
- Top 10 worst-performing stocks (yearly return)

### ⚡ Volatility Analysis

- Top 10 most volatile stocks
- Risk assessment using standard deviation of daily returns

### 📈 Cumulative Return

- Performance comparison of the top 5 stocks over time
- Visualizes long-term growth trends

### 🔗 Stock Correlation

- Allows selection of any two stocks
- Displays correlation value and heatmap for comparison

### 📆 Month-wise Gainers & Losers

- Monthly top 5 gainers and top 5 losers
- Bar charts and tables for clear comparison

### 🏭 Sector-wise Performance

- Average yearly return for each sector
- Helps analyze industry-level performance trends

### ⚡ Sector-wise Volatility

- Volatility comparison across sectors
- Useful for understanding sector-level risk

---

## 🖥️ Technologies Used

- **Language**: Python
- **Libraries**: Pandas, NumPy, Matplotlib, Seaborn, PyYAML
- **Visualization**: Streamlit
- **Domain**: Finance / Data Analytics

---

## ▶️ How to Run the Project

```
streamlit run streamlit_app.py
```

### 1️⃣ Install dependencies

```bash
pip install -r requirements.txt
```
