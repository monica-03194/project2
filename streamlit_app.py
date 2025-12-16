import streamlit as st
import pandas as pd
import numpy as np
import glob
import seaborn as sns
import matplotlib.pyplot as plt

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Stock Performance Dashboard",
    layout="wide"
)

st.title("📈 Data-Driven Stock Performance Dashboard")

# -------------------------------------------------
# LOAD STOCK DATA
# -------------------------------------------------
@st.cache_data
def load_data():
    files = glob.glob("output/*.csv")
    dfs = []

    for file in files:
        df = pd.read_csv(file)
        df["date"] = pd.to_datetime(df["date"])
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)

# -------------------------------------------------
# LOAD SECTOR DATA
# -------------------------------------------------
@st.cache_data
def load_sector_data():
    return pd.read_csv("sector_mapping.csv")

data = load_data()
sector_df = load_sector_data()

# -------------------------------------------------
# PREPROCESSING
# -------------------------------------------------
data = data.sort_values(["Ticker", "date"])
data["daily_return"] = data.groupby("Ticker")["close"].pct_change()
data["month"] = data["date"].dt.to_period("M")

data = data.merge(sector_df, on="Ticker", how="left")
data["Sector"] = data["Sector"].fillna("Unknown")

# -------------------------------------------------
# YEARLY RETURN
# -------------------------------------------------
yearly_return = (
    data.groupby("Ticker")
    .apply(lambda x: (x.iloc[-1]["close"] - x.iloc[0]["close"]) / x.iloc[0]["close"])
    .reset_index(name="yearly_return")
)

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
st.sidebar.title("📊 Dashboard Menu")

menu = st.sidebar.radio(
    "Navigate",
    [
        "Market Overview",
        "Top Gainers & Losers",
        "Volatility Analysis",
        "Cumulative Return",
        "Correlation Heatmap",
        "Month-wise Gainers & Losers",
        "Sector-wise Performance",
        "Sector-wise Volatility"
    ]
)





# -------------------------------------------------
# MARKET OVERVIEW
# -------------------------------------------------
if menu == "Market Overview":
    st.subheader("📊 Market Overview")

    green = (yearly_return["yearly_return"] > 0).sum()
    red = (yearly_return["yearly_return"] <= 0).sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🟢 Green Stocks", green)
    col2.metric("🔴 Red Stocks", red)
    col3.metric("📉 Avg Price", round(data["close"].mean(), 2))
    col4.metric("📊 Avg Volume", int(data["volume"].mean()))

    st.markdown("### 📋 Yearly Returns")
    st.dataframe(yearly_return.sort_values("yearly_return", ascending=False))

# -------------------------------------------------
# TOP GAINERS & LOSERS
# -------------------------------------------------
elif menu == "Top Gainers & Losers":
    st.subheader("🏆 Top Gainers & Losers")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🟢 Top 10 Gainers")
        st.dataframe(
            yearly_return.sort_values("yearly_return", ascending=False).head(10)
        )

    with col2:
        st.markdown("### 🔴 Top 10 Losers")
        st.dataframe(
            yearly_return.sort_values("yearly_return").head(10)
        )

# -------------------------------------------------
# VOLATILITY ANALYSIS
# -------------------------------------------------
elif menu == "Volatility Analysis":
    st.subheader("⚡ Volatility Analysis")

    volatility = (
        data.groupby("Ticker")["daily_return"]
        .std()
        .reset_index(name="volatility")
        .sort_values("volatility", ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=volatility, x="Ticker", y="volatility", ax=ax)
    ax.set_title("Top 10 Most Volatile Stocks")
    st.pyplot(fig)

    st.dataframe(volatility)

# -------------------------------------------------
# CUMULATIVE RETURN
# -------------------------------------------------
elif menu == "Cumulative Return":
    st.subheader("📈 Cumulative Return Over Time")

    top5 = (
        yearly_return.sort_values("yearly_return", ascending=False)
        .head(5)["Ticker"]
    )

    cum_data = data[data["Ticker"].isin(top5)].copy()
    cum_data["cumulative_return"] = cum_data.groupby("Ticker")["daily_return"].cumsum()

    fig, ax = plt.subplots(figsize=(12, 5))
    for ticker in top5:
        subset = cum_data[cum_data["Ticker"] == ticker]
        ax.plot(subset["date"], subset["cumulative_return"], label=ticker)

    ax.legend()
    ax.set_title("Cumulative Return (Top 5 Stocks)")
    st.pyplot(fig)

# -------------------------------------------------
# CORRELATION HEATMAP
# -------------------------------------------------
elif menu == "Correlation Heatmap":
    st.subheader("🔗 Stock Price Correlation")

    pivot = data.pivot(index="date", columns="Ticker", values="close")

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(
        pivot.corr(),
        cmap="coolwarm",
        linewidths=0.5,
        ax=ax
    )
    ax.set_title("Stock Price Correlation Heatmap")
    st.pyplot(fig)


    tickers = sorted(data["Ticker"].unique())

    selected_stocks = st.multiselect(
        "Select exactly 2 stocks to compare",
        options=tickers,
        max_selections=2
    )

    if len(selected_stocks) != 2:
        st.info("Please select exactly **two stocks** to view correlation.")
    else:
        stock1, stock2 = selected_stocks

        # Pivot only selected stocks
        pivot = (
            data[data["Ticker"].isin(selected_stocks)]
            .pivot(index="date", columns="Ticker", values="close")
            .dropna()
        )

        corr_value = pivot.corr().iloc[0, 1]

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label=f"📊 Correlation ({stock1} vs {stock2})",
                value=round(corr_value, 4)
            )

        with col2:
            fig, ax = plt.subplots(figsize=(4, 3))
            sns.heatmap(
                pivot.corr(),
                annot=True,
                cmap="coolwarm",
                vmin=-1,
                vmax=1,
                ax=ax
            )
            ax.set_title("Correlation Heatmap")
            st.pyplot(fig)

# -------------------------------------------------
# MONTH-WISE GAINERS & LOSERS (TABLE + GRAPH)
# -------------------------------------------------
elif menu == "Month-wise Gainers & Losers":
    st.subheader("📆 Month-wise Top Gainers & Losers")

    monthly_return = (
        data.groupby(["month", "Ticker"])
        .apply(lambda x: (x.iloc[-1]["close"] - x.iloc[0]["close"]) / x.iloc[0]["close"])
        .reset_index(name="monthly_return")
    )

    selected_month = st.selectbox(
        "Select Month",
        sorted(monthly_return["month"].astype(str).unique())
    )

    month_df = monthly_return[monthly_return["month"].astype(str) == selected_month]

    gainers = month_df.sort_values("monthly_return", ascending=False).head(5)
    losers = month_df.sort_values("monthly_return").head(5)

    col1, col2 = st.columns(2)

    # ---------------- GAINERS ----------------
    with col1:
        st.markdown("### 🟢 Top 5 Gainers")

        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=gainers,
            x="Ticker",
            y="monthly_return",
            ax=ax,
            palette="Greens_r"
        )
        ax.set_ylabel("Monthly Return")
        ax.set_xlabel("Stock")
        ax.set_title("Top 5 Gainers")
        st.pyplot(fig)

        st.dataframe(gainers)

    # ---------------- LOSERS ----------------
    with col2:
        st.markdown("### 🔴 Top 5 Losers")

        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=losers,
            x="Ticker",
            y="monthly_return",
            ax=ax,
            palette="Reds"
        )
        ax.set_ylabel("Monthly Return")
        ax.set_xlabel("Stock")
        ax.set_title("Top 5 Losers")
        st.pyplot(fig)

        st.dataframe(losers)
# -------------------------------------------------
# SECTOR-WISE PERFORMANCE
# -------------------------------------------------
elif menu == "Sector-wise Performance":
    st.subheader("🏭 Sector-wise Performance")

    st.markdown("### 🏭 Sector Filter")
    selected_sectors = st.multiselect(
        "Select Sector(s)",
        options=sorted(data["Sector"].unique()),
        default=sorted(data["Sector"].unique())
    )

    filtered_data = data[data["Sector"].isin(selected_sectors)]

    sector_return = (
        filtered_data.groupby(["Sector", "Ticker"])
        .apply(lambda x: (x.iloc[-1]["close"] - x.iloc[0]["close"]) / x.iloc[0]["close"])
        .reset_index(name="yearly_return")
    )

    sector_avg = (
        sector_return.groupby("Sector")["yearly_return"]
        .mean()
        .reset_index()
        .sort_values("yearly_return", ascending=False)
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(
            data=sector_avg,
            x="Sector",
            y="yearly_return",
            ax=ax
        )
        ax.set_title("Average Yearly Return by Sector")
        ax.set_ylabel("Average Return")
        ax.set_xlabel("Sector")
        st.pyplot(fig)

    with col2:
        st.dataframe(sector_avg)

# -------------------------------------------------
# SECTOR-WISE VOLATILITY
# -------------------------------------------------
elif menu == "Sector-wise Volatility":
    st.subheader("⚡ Sector-wise Volatility")

    st.markdown("### 🏭 Sector Filter")
    selected_sectors = st.multiselect(
        "Select Sector(s)",
        options=sorted(data["Sector"].unique()),
        default=sorted(data["Sector"].unique())
    )

    filtered_data = data[data["Sector"].isin(selected_sectors)]

    sector_volatility = (
        filtered_data.groupby("Sector")["daily_return"]
        .std()
        .reset_index(name="volatility")
        .sort_values("volatility", ascending=False)
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(
            data=sector_volatility,
            x="Sector",
            y="volatility",
            ax=ax
        )
        ax.set_title("Sector-wise Volatility")
        ax.set_ylabel("Std Dev of Daily Returns")
        ax.set_xlabel("Sector")
        st.pyplot(fig)

    with col2:
        st.dataframe(sector_volatility)


# -------------------------------------------------
# FOOTER
# -------------------------------------------------
st.sidebar.success("✅ Dashboard Ready ")
