"""
Streamlit UI for Trading Agents system.
Requires FastAPI backend running: uvicorn src.api.main:app --reload
"""

import streamlit as st
import requests
import json
from datetime import datetime
import time

st.set_page_config(
    page_title="Trading Agents Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🤖 Trading Agents Dashboard")

# Configuration
API_URL = "http://localhost:8000"
TIMEOUT = 30

# Check API connection
def check_api_health():
    """Check if FastAPI backend is running."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

# Sidebar
st.sidebar.header("⚙️ Configuration")

# Check API status
api_healthy = check_api_health()
if api_healthy:
    st.sidebar.success("✅ API Connected")
else:
    st.sidebar.error(
        "❌ API Not Connected\n\n"
        "Start FastAPI with:\n"
        "`uvicorn src.api.main:app --reload`"
    )

# Tabs for different views
tab1, tab2, tab3, tab4 = st.tabs(["Analysis", "Scan", "Status", "Logs"])

# ============================================================================
# TAB 1: Single Symbol Analysis
# ============================================================================
with tab1:
    st.header("Single Symbol Analysis")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        symbol = st.text_input("Stock Symbol", value="AAPL", placeholder="e.g., AAPL, TSLA, GOOGL")
    
    with col2:
        include_paper_trade = st.checkbox("Paper Trade", value=False)
    
    if st.button("🔍 Analyze Symbol", type="primary", use_container_width=True):
        if not api_healthy:
            st.error("FastAPI backend is not running. Please start it first.")
        else:
            with st.spinner(f"Analyzing {symbol}... This may take a moment."):
                try:
                    response = requests.post(
                        f"{API_URL}/analyze/{symbol}",
                        params={"include_paper_trade": include_paper_trade},
                        timeout=TIMEOUT,
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    st.success(f"✅ Analysis complete for {symbol}")
                    
                    # Display timestamp
                    st.caption(f"Analysis timestamp: {data.get('timestamp', 'N/A')}")
                    
                    # Signals in columns
                    st.subheader("📊 Agent Signals")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        if data.get("technical_signal"):
                            signal = data["technical_signal"]
                            st.metric(
                                "Technical",
                                signal.get("signal", "N/A"),
                                signal.get("confidence", 0),
                            )
                        else:
                            st.info("No technical signal")
                    
                    with col2:
                        if data.get("fundamental_signal"):
                            signal = data["fundamental_signal"]
                            st.metric(
                                "Fundamental",
                                signal.get("signal", "N/A"),
                                signal.get("confidence", 0),
                            )
                        else:
                            st.info("No fundamental signal")
                    
                    with col3:
                        if data.get("news_signal"):
                            signal = data["news_signal"]
                            st.metric(
                                "News",
                                signal.get("signal", "N/A"),
                                signal.get("confidence", 0),
                            )
                        else:
                            st.info("No news signal")
                    
                    with col4:
                        if data.get("quant_signal"):
                            signal = data["quant_signal"]
                            st.metric(
                                "Quant",
                                signal.get("signal", "N/A"),
                                signal.get("confidence", 0),
                            )
                        else:
                            st.info("No quant signal")
                    
                    # Aggregated Signal & Trade Decision
                    st.subheader("🎯 Final Decision")
                    
                    col1, col2 = st.columns(2)
                    print(f"Data received: {data}")
                    with col1:
                        if data.get("aggregated_signal"):
                            agg = data["aggregated_signal"]
                            st.info(f"**Aggregated Signal**: {agg.get('composite_signal', 'N/A')}")
                            st.text(f"Confidence: {agg.get('composite_confidence', 0)}")
                            st.text(f"Reasoning: {agg.get('reasons', 'N/A')}")
                    
                    with col2:
                        if data.get("trade_decision"):
                            decision = data["trade_decision"]
                            action_color = {
                                "BUY": "🟢",
                                "SELL": "🔴",
                                "HOLD": "🟡",
                            }
                            action = decision.get("action", "HOLD")
                            st.info(f"**Trade Action**: {action_color.get(action, '')} {action}")
                            st.text(f"Confidence: {decision.get('confidence', 0)}")
                            st.text(f"Position Size: {decision.get('position_size', 0)}")
                    
                    # Detailed View
                    st.subheader("📋 Detailed Results")
                    
                    details_tabs = st.tabs(["Technical", "Fundamental", "News", "Quant", "Full JSON"])
                    
                    with details_tabs[0]:
                        if data.get("technical_signal"):
                            st.json(data["technical_signal"])
                        else:
                            st.info("No technical signal data")
                    
                    with details_tabs[1]:
                        if data.get("fundamental_signal"):
                            st.json(data["fundamental_signal"])
                        else:
                            st.info("No fundamental signal data")
                    
                    with details_tabs[2]:
                        if data.get("news_signal"):
                            st.json(data["news_signal"])
                        else:
                            st.info("No news signal data")
                    
                    with details_tabs[3]:
                        if data.get("quant_signal"):
                            st.json(data["quant_signal"])
                        else:
                            st.info("No quant signal data")
                    
                    with details_tabs[4]:
                        st.json(data)
                    
                    # Errors & Logs
                    if data.get("errors"):
                        st.error(f"⚠️ Errors: {data['errors']}")
                    
                    if data.get("logs"):
                        with st.expander("📝 Analysis Logs"):
                            for log in data["logs"]:
                                st.text(log)
                
                except requests.exceptions.Timeout:
                    st.error(f"❌ Request timed out. Analysis is taking too long.")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to FastAPI backend. Make sure it's running.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")


# ============================================================================
# TAB 2: Market Scan
# ============================================================================
with tab2:
    st.header("Market Scan")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        symbols_input = st.text_area(
            "Symbols to scan (one per line)",
            value="AAPL\nTSLA\nGOOGL",
            height=100,
        )
    
    with col2:
        strategy = st.selectbox("Strategy", ["daily_swing", "momentum", "mean_reversion"])
        max_results = st.slider("Max Results", 5, 50, 10)
    
    with col3:
        st.info("Scans multiple symbols in parallel and ranks by opportunity score.")
    
    if st.button("🔍 Scan Market", type="primary", use_container_width=True):
        if not api_healthy:
            st.error("FastAPI backend is not running.")
        else:
            symbols = [s.strip().upper() for s in symbols_input.split("\n") if s.strip()]
            
            if not symbols:
                st.error("Please enter at least one symbol")
            else:
                with st.spinner(f"Scanning {len(symbols)} symbols..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/scan",
                            json={
                                "symbols": symbols,
                                "strategy": strategy,
                                "max_results": max_results,
                            },
                            timeout=TIMEOUT,
                        )
                        response.raise_for_status()
                        data = response.json()
                        
                        st.success("✅ Scan complete")
                        
                        # Summary metrics
                        col1, col2, col3, col4, col5 = st.columns(5)
                        with col1:
                            st.metric("Analyzed", data["candidates_analyzed"])
                        with col2:
                            st.metric("Buy Signals", data["buy_signals"])
                        with col3:
                            st.metric("Sell Signals", data["sell_signals"])
                        with col4:
                            st.metric("Hold Signals", data["hold_signals"])
                        with col5:
                            st.metric("Errors", len(data.get("errors", [])))
                        
                        # Top candidates
                        if data.get("top_candidates"):
                            st.subheader("Top Opportunities")
                            for i, candidate in enumerate(data["top_candidates"], 1):
                                with st.expander(f"{i}. {candidate.get('symbol', 'N/A')}"):
                                    st.json(candidate)
                        else:
                            st.info("No top candidates found")
                        
                        # Errors
                        if data.get("errors"):
                            st.warning(f"⚠️ Errors during scan: {data['errors']}")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")


# ============================================================================
# TAB 3: System Status
# ============================================================================
with tab3:
    st.header("System Status")
    
    if st.button("🔄 Refresh Status", use_container_width=True):
        pass
    
    if api_healthy:
        try:
            # Health check
            health_response = requests.get(f"{API_URL}/health", timeout=5)
            health_data = health_response.json()
            st.success(f"✅ Health: {health_data['status']}")
            
            # System status
            status_response = requests.get(f"{API_URL}/status", timeout=5)
            status_data = status_response.json()
            
            st.subheader("Configuration")
            col1, col2, col3, col4 = st.columns(4)
            
            agents = status_data.get("config", {}).get("agents_enabled", {})
            with col1:
                st.metric("Technical Agent", "✅" if agents.get("technical") else "❌")
            with col2:
                st.metric("Fundamental Agent", "✅" if agents.get("fundamental") else "❌")
            with col3:
                st.metric("News Agent", "✅" if agents.get("news") else "❌")
            with col4:
                st.metric("Quant Agent", "✅" if agents.get("quant") else "❌")
            
            st.subheader("Paper Trading")
            paper_trading = status_data.get("config", {}).get("paper_trading_enabled", False)
            st.metric("Paper Trading", "✅ Enabled" if paper_trading else "❌ Disabled")
            
            st.subheader("Full Status")
            st.json(status_data)
        
        except Exception as e:
            st.error(f"❌ Error fetching status: {str(e)}")
    else:
        st.error("FastAPI backend is not running.")


# ============================================================================
# TAB 4: Instructions & Logs
# ============================================================================
with tab4:
    st.header("Getting Started")
    
    st.markdown("""
    ### Prerequisites
    1. Python 3.11+
    2. All dependencies installed from `pyproject.toml`
    3. Environment variables configured (`.env` file)
    
    ### Running the System
    
    #### Step 1: Start FastAPI Backend
    Open a terminal and run:
    ```bash
    uvicorn src.api.main:app --reload
    ```
    
    The API will be available at: `http://localhost:8000`
    
    #### Step 2: Start Streamlit Frontend (in another terminal)
    ```bash
    streamlit run streamlit_app.py
    ```
    
    The app will open at: `http://localhost:8501`
    
    ### Features
    
    📊 **Analysis Tab**
    - Analyze a single stock symbol
    - Get signals from all 4 agents (Technical, Fundamental, News, Quant)
    - See aggregated recommendation and trade decision
    
    🔍 **Scan Tab**
    - Scan multiple symbols in parallel
    - Filter by strategy (daily_swing, momentum, mean_reversion)
    - Get ranked opportunities
    
    ⚙️ **Status Tab**
    - Check system health
    - View agent configuration
    - Monitor paper trading status
    
    ### API Endpoints (Direct Access)
    
    - `GET /health` - Health check
    - `GET /status` - System status
    - `POST /analyze/{symbol}` - Analyze symbol
    - `POST /scan` - Scan market
    - `GET /trades` - Trade history
    - `POST /paper-trade/{symbol}` - Execute paper trade
    - `GET /evaluation/{agent_type}` - Agent performance
    - `GET /portfolio/metrics` - Portfolio metrics
    
    View interactive API docs at: `http://localhost:8000/docs`
    """)
    
    st.info("""
    💡 **Tip**: Open the FastAPI documentation in another tab:
    http://localhost:8000/docs
    
    This lets you test all endpoints interactively.
    """)
