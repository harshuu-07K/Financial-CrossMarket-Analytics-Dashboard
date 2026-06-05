import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# 1. Page Configuration & Custom Theme
st.set_page_config(
    page_title="Global Finance & Asset Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium UI/UX Aesthetic
st.markdown("""
    <style>
    .main {background-color: #0f1116; color: #ffffff;}
    .stTabs [data-baseweb="tab-list"] {gap: 10px; padding-left: 10px;}
    .stTabs [data-baseweb="tab"] {
        background-color: #1b1e24; 
        border-radius: 4px; 
        color: #a3a8b4; 
        padding: 10px 20px;
    }
    .stTabs [aria-selected="true"] {background-color: #ff4b4b !important; color: white !important;}
    div[data-testid="stMetricValue"] {font-size: 28px; font-weight: bold; color: #00f2fe;}
    div.css-1r6slb0 {background-color: #161920; border-radius: 10px; padding: 15px; box-shadow: 2px 2px 10px rgba(0,0,0,0.5);}
    </style>
""", unsafe_allow_html=True)

# 2. Database Connection
engine = create_engine('sqlite:///finance_data.db')

# 3. Sidebar Header
st.sidebar.title("🏁 Controls & Filters")
st.sidebar.markdown("Navigate and modulate asset parameters effortlessly.")
st.sidebar.write("---")

# Global Ticker Selections for Dynamic Filtering
selected_crypto = st.sidebar.selectbox("Select Cryptocurrency Target:", ["bitcoin", "ethereum", "binancecoin"])
selected_ticker = st.sidebar.selectbox("Select Stock Ticker Target:", ["^GSPC", "^IXIC", "NSEI"])

# Title Banner
st.title("📊 Cross-Market Financial Analytics Dashboard")
st.markdown("An all-in-one interactive platform visualizing Live Cryptocurrencies, Historical Trends, Crude Oil, and Stock Indices.")
st.write("---")

# 4. Tab Layout Configuration (Matches your assignment blocks)
tab1, tab2, tab3, tab4 = st.tabs([
    "🪙 Cryptocurrency Insights", 
    "🛢️ Crude Oil Analysis", 
    "📈 Stock Market Indices", 
    "🔗 Cross-Market Correlations"
])

# ==========================================
# TAB 1: CRYPTOCURRENCY INSIGHTS
# ==========================================
with tab1:
    st.header("🪙 Crypto-Asset Metrics & Live Snapshots")
    
    # KPI Metrics Layout
    col1, col2, col3 = st.columns(3)
    with col1:
        top_coin = pd.read_sql("SELECT coin_id, MAX(price_inr) as price FROM crypto_prices GROUP BY coin_id ORDER BY price DESC LIMIT 1", con=engine)
        if not top_coin.empty:
            st.metric(label="Dominant Asset", value=top_coin['coin_id'].iloc[0].upper(), delta=f"₹{top_coin['price'].iloc[0]:,.2f}")
    with col2:
        avg_eth = pd.read_sql("SELECT AVG(price_inr) as avg_p FROM crypto_prices WHERE coin_id='ethereum'", con=engine)
        if not avg_eth.empty and avg_eth['avg_p'].iloc[0]:
            st.metric(label="Ethereum 1-Yr Average", value=f"₹{avg_eth['avg_p'].iloc[0]:,.2f}")
    with col3:
        total_rows = pd.read_sql("SELECT COUNT(*) as count FROM crypto_prices", con=engine)
        st.metric(label="Data Points Processed", value=int(total_rows['count'].iloc[0]))

    st.write("---")
    
    # Interactive Dynamic Chart
    st.subheader(f"Historical Trendline: {selected_crypto.upper()}")
    crypto_df = pd.read_sql(f"SELECT date, price_inr FROM crypto_prices WHERE coin_id='{selected_crypto}' ORDER BY date ASC", con=engine)
    if not crypto_df.empty:
        fig_crypto = px.line(crypto_df, x='date', y='price_inr', template="plotly_dark", color_discrete_sequence=['#00f2fe'])
        st.plotly_chart(fig_crypto, use_container_width=True)
    else:
        st.info("No timeline data found. Please run the backend generator code first.")

    # Data Table View
    with st.expander("👁️ View Live Crypto Raw Database Records"):
        st.dataframe(crypto_df, use_container_width=True)

# ==========================================
# TAB 2: CRUDE OIL ANALYSIS
# ==========================================
with tab2:
    st.header("🛢️ Crude Oil Volatility & Market Tracking")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Highest vs Lowest Crash Margins")
        oil_stats = pd.read_sql("SELECT MAX(Price) as max_p, MIN(Price) as min_p FROM oil_prices", con=engine)
        if not oil_stats.empty:
            st.success(f"📈 Peak Market Value: ${oil_stats['max_p'].iloc[0]:,.2f}")
            st.error(f"📉 Historic Crash Floor: ${oil_stats['min_p'].iloc[0]:,.2f}")
    with col2:
        st.subheader("Annual Average Valuations")
        oil_yearly = pd.read_sql("SELECT Year, ROUND(AVG(Price), 2) as Avg_Price FROM oil_prices GROUP BY Year ORDER BY Year DESC", con=engine)
        st.dataframe(oil_yearly, use_container_width=True)

    st.write("---")
    st.subheader("Crude Oil Time-Series Chart")
    oil_df = pd.read_sql("SELECT Date, Price FROM oil_prices ORDER BY Date ASC", con=engine)
    if not oil_df.empty:
        fig_oil = px.area(oil_df, x='Date', y='Price', template="plotly_dark", color_discrete_sequence=['#ff4b4b'])
        st.plotly_chart(fig_oil, use_container_width=True)

# ==========================================
# TAB 3: STOCK MARKET INDICES
# ==========================================
with tab3:
    st.header("📈 Macro Equity & Global Indexes View")
    
    st.subheader(f"Index Dynamic Analytics: {selected_ticker}")
    stock_df = pd.read_sql(f"SELECT Date, Close, High, Low FROM stock_prices WHERE Ticker='{selected_ticker}' ORDER BY Date ASC", con=engine)
    
    if not stock_df.empty:
        # Multiline chart showing High/Low/Close spread
        fig_stock = px.line(stock_df, x='Date', y=['Close', 'High', 'Low'], template="plotly_dark", title=f"{selected_ticker} Performance Profile")
        st.plotly_chart(fig_stock, use_container_width=True)
    else:
        st.warning("Stock records not initialized or database empty.")

# ==========================================
# TAB 4: CROSS-MARKET CORRELATIONS (Joins)
# ==========================================
with tab4:
    st.header("🔗 Relational Joins & Asset Inter-dependencies")
    st.markdown("Executing complex SQL inner joins on the fly across macro ecosystems.")

    join_option = st.selectbox(
        "Choose Relational Analytical Model:",
        [
            "1. Bitcoin vs S&P 500 Joint Timeline Mapping",
            "2. S&P 500 Index vs Crude Oil Price Alignment",
            "3. Multi-Join Evaluation (Stocks + Oil + Bitcoin Combo)"
        ]
    )
    
    st.write("---")
    
    if "Bitcoin vs S&P 500" in join_option:
        q = """
        SELECT c.date, c.price_inr as btc_price, s.Close as sp500_close
        FROM crypto_prices c
        JOIN stock_prices s ON c.date = s.Date
        WHERE c.coin_id = 'bitcoin' AND s.Ticker = '^GSPC'
        ORDER BY c.date DESC
        """
        res = pd.read_sql(q, con=engine)
        st.subheader("Bitcoin vs S&P 500 Relational Output")
        st.dataframe(res, use_container_width=True)
        
    elif "Crude Oil Price Alignment" in join_option:
        q = """
        SELECT s.Date, s.Close as sp500_close, o.Price as oil_price
        FROM stock_prices s
        JOIN oil_prices o ON s.Date = o.Date
        WHERE s.Ticker = '^GSPC'
        ORDER BY s.Date DESC
        """
        res = pd.read_sql(q, con=engine)
        st.subheader("S&P 500 vs Crude Oil Alignment Output")
        st.dataframe(res, use_container_width=True)
        
    elif "Multi-Join Evaluation" in join_option:
        q = """
        SELECT s.Date, s.Ticker, s.Close as stock_close, o.Price as oil_price, c.price_inr as btc_price
        FROM stock_prices s
        JOIN oil_prices o ON s.Date = o.Date
        JOIN crypto_prices c ON s.Date = c.date
        WHERE c.coin_id = 'bitcoin' AND s.Ticker = '^GSPC'
        ORDER BY s.Date DESC
        """
        res = pd.read_sql(q, con=engine)
        st.subheader("3-Way Multi-Join Data Integration Table")
        st.dataframe(res, use_container_width=True)

st.sidebar.write("---")
st.sidebar.info("💡 **UX Tip:** Switch across tabs or manipulate global filters to trigger interactive data visualization cascades instantly!")